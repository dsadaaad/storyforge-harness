import json
from decimal import Decimal

import httpx
import pytest

from storyforge.providers.base import Capability, GenerationRequest, JobStatus
from storyforge.providers.credentials import CredentialStore
from storyforge.providers.http import HttpPollingProvider
from storyforge.providers.presets import provider_manifests


class MemoryKeyring:
    def __init__(self) -> None:
        self.values: dict[tuple[str, str], str] = {}

    def set_password(self, service: str, username: str, password: str) -> None:
        self.values[(service, username)] = password

    def get_password(self, service: str, username: str) -> str | None:
        return self.values.get((service, username))

    def delete_password(self, service: str, username: str) -> None:
        self.values.pop((service, username), None)


def test_credentials_live_only_in_the_injected_system_keyring() -> None:
    backend = MemoryKeyring()
    store = CredentialStore(backend=backend)

    store.set("dashscope", "secret-value")

    assert store.get("dashscope") == "secret-value"
    assert json.dumps(store.describe("dashscope")) == '{"configured": true}'
    assert "secret-value" not in repr(store)


def test_provider_catalog_covers_the_planned_local_and_cloud_backends() -> None:
    manifests = provider_manifests()

    assert {
        "openai-compatible",
        "anthropic",
        "gemini",
        "ollama",
        "dashscope",
        "fal",
        "kling",
        "runway",
        "comfyui",
        "cosyvoice",
        "elevenlabs",
        "openai-tts",
        "whisper",
        "ace-step",
    } <= set(manifests)
    assert manifests["dashscope"].capabilities >= {Capability.IMAGE, Capability.VIDEO}
    assert manifests["fal"].capabilities >= {
        Capability.IMAGE,
        Capability.VIDEO,
        Capability.MUSIC,
    }


@pytest.mark.asyncio
async def test_dashscope_adapter_uses_async_submit_poll_and_cancel_contract() -> None:
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        if request.method == "POST":
            return httpx.Response(
                200,
                json={"output": {"task_id": "task-42", "task_status": "PENDING"}},
            )
        if request.method == "DELETE":
            return httpx.Response(204)
        return httpx.Response(
            200,
            json={
                "output": {
                    "task_status": "SUCCEEDED",
                    "results": [{"url": "https://example.invalid/result.png"}],
                }
            },
        )

    keyring = MemoryKeyring()
    credentials = CredentialStore(backend=keyring)
    credentials.set("dashscope", "test-key")
    client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    provider = HttpPollingProvider(
        provider_manifests()["dashscope"],
        credentials=credentials,
        client=client,
        unit_price=Decimal("0.25"),
    )
    request = GenerationRequest(capability=Capability.IMAGE, prompt="雨夜车站")

    job = await provider.submit(request, "stable-key")
    result = await provider.poll(job)
    await provider.cancel(job)
    await client.aclose()

    assert job.id == "task-42"
    assert result.status is JobStatus.SUCCEEDED
    assert result.payload["artifacts"] == ["https://example.invalid/result.png"]
    assert seen[0].headers["authorization"] == "Bearer test-key"
    assert seen[0].headers["x-dashscope-async"] == "enable"
    assert seen[0].headers["idempotency-key"] == "stable-key"
    assert seen[1].url.path == "/api/v1/tasks/task-42"
    assert seen[2].method == "DELETE"


@pytest.mark.asyncio
async def test_fal_adapter_reconstructs_queue_urls_after_restart() -> None:
    seen: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        if request.method == "POST":
            return httpx.Response(200, json={"request_id": "fal-job"})
        if request.url.path.endswith("/status"):
            return httpx.Response(200, json={"status": "COMPLETED"})
        return httpx.Response(200, json={"video": {"url": "https://example.invalid/clip.mp4"}})

    keyring = MemoryKeyring()
    credentials = CredentialStore(backend=keyring)
    credentials.set("fal", "fal-key")
    manifest = provider_manifests()["fal"]
    request = GenerationRequest(
        capability=Capability.VIDEO,
        prompt="云海中的飞船",
        parameters={"model": "fal-ai/minimax-video/image-to-video"},
    )
    first_client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    first = HttpPollingProvider(manifest, credentials=credentials, client=first_client)
    job = await first.submit(request, "shot-7")
    await first_client.aclose()

    second_client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    restarted = HttpPollingProvider(manifest, credentials=credentials, client=second_client)
    result = await restarted.poll(job)
    await second_client.aclose()

    assert result.status is JobStatus.SUCCEEDED
    assert result.payload["artifacts"] == ["https://example.invalid/clip.mp4"]
    assert seen[1].url.path.endswith("/requests/fal-job/status")
    assert seen[2].url.path.endswith("/requests/fal-job")
