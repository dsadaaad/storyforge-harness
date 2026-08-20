from __future__ import annotations

from decimal import Decimal
from typing import Any

import httpx

from storyforge.providers.base import (
    Capability,
    CostEstimate,
    GenerationRequest,
    JobStatus,
    ProviderHealth,
    ProviderJob,
    ProviderManifest,
    ProviderProtocol,
    ProviderResult,
)
from storyforge.providers.credentials import CredentialStore


class HttpPollingProvider:
    """Contract-tested adapter for reconstructable asynchronous HTTP jobs."""

    def __init__(
        self,
        manifest: ProviderManifest,
        *,
        credentials: CredentialStore,
        client: httpx.AsyncClient | None = None,
        unit_price: Decimal = Decimal("0"),
    ) -> None:
        self.manifest = manifest
        self.credentials = credentials
        self.client = client or httpx.AsyncClient(timeout=60)
        self.unit_price = unit_price

    async def healthcheck(self) -> ProviderHealth:
        if self.manifest.local:
            try:
                response = await self.client.get(self.manifest.base_url)
                return ProviderHealth(
                    available=response.status_code < 500,
                    detail=f"local HTTP {response.status_code}",
                )
            except httpx.HTTPError as error:
                return ProviderHealth(available=False, detail=str(error))
        configured = self._secret() is not None
        return ProviderHealth(
            available=configured,
            detail="credential configured" if configured else "credential not configured",
        )

    async def estimate(self, request: GenerationRequest) -> CostEstimate:
        self._check_capability(request.capability)
        return CostEstimate(amount=self.unit_price, currency="CNY")

    async def submit(self, request: GenerationRequest, idempotency_key: str) -> ProviderJob:
        self._check_capability(request.capability)
        protocol = self.manifest.protocol
        if protocol is ProviderProtocol.DASHSCOPE:
            return await self._submit_dashscope(request, idempotency_key)
        if protocol is ProviderProtocol.FAL_QUEUE:
            return await self._submit_fal(request, idempotency_key)
        raise NotImplementedError(
            f"provider protocol {protocol.value} requires a service-specific adapter"
        )

    async def poll(self, job: ProviderJob) -> ProviderResult:
        self._check_job(job)
        if self.manifest.protocol is ProviderProtocol.DASHSCOPE:
            response = await self.client.get(
                f"{self.manifest.base_url}/api/v1/tasks/{job.id}",
                headers=self._headers(),
            )
            response.raise_for_status()
            output = response.json().get("output", {})
            return self._dashscope_result(output)
        if self.manifest.protocol is ProviderProtocol.FAL_QUEUE:
            route = self._require_route(job)
            root = f"{self.manifest.base_url}/{route}/requests/{job.id}"
            status_response = await self.client.get(f"{root}/status", headers=self._headers())
            status_response.raise_for_status()
            status = str(status_response.json().get("status", "IN_QUEUE"))
            if status != "COMPLETED":
                return ProviderResult(status=self._map_status(status))
            result_response = await self.client.get(root, headers=self._headers())
            result_response.raise_for_status()
            return ProviderResult(
                status=JobStatus.SUCCEEDED,
                payload={"artifacts": self._collect_urls(result_response.json())},
                actual_cost=CostEstimate(amount=self.unit_price, currency="CNY"),
            )
        raise NotImplementedError(self.manifest.protocol.value)

    async def cancel(self, job: ProviderJob) -> None:
        self._check_job(job)
        if not self.manifest.supports_cancel:
            raise NotImplementedError(f"{self.manifest.id} does not support cancellation")
        if self.manifest.protocol is ProviderProtocol.DASHSCOPE:
            url = f"{self.manifest.base_url}/api/v1/tasks/{job.id}"
        elif self.manifest.protocol is ProviderProtocol.FAL_QUEUE:
            route = self._require_route(job)
            url = f"{self.manifest.base_url}/{route}/requests/{job.id}/cancel"
        else:
            raise NotImplementedError(self.manifest.protocol.value)
        response = await self.client.delete(url, headers=self._headers())
        response.raise_for_status()

    async def _submit_dashscope(
        self, request: GenerationRequest, idempotency_key: str
    ) -> ProviderJob:
        try:
            path = self.manifest.submit_paths[request.capability]
        except KeyError as error:
            raise ValueError(f"no DashScope route for {request.capability.value}") from error
        model = str(
            request.parameters.get("model")
            or self.manifest.default_models.get(request.capability, "")
        )
        parameters = {key: value for key, value in request.parameters.items() if key != "model"}
        response = await self.client.post(
            f"{self.manifest.base_url}{path}",
            headers={
                **self._headers(),
                "X-DashScope-Async": "enable",
                "Idempotency-Key": idempotency_key,
            },
            json={
                "model": model,
                "input": {"prompt": request.prompt, **request.inputs},
                "parameters": parameters,
            },
        )
        response.raise_for_status()
        job_id = str(response.json()["output"]["task_id"])
        return ProviderJob(
            id=job_id,
            provider=self.manifest.id,
            capability=request.capability,
            idempotency_key=idempotency_key,
        )

    async def _submit_fal(self, request: GenerationRequest, idempotency_key: str) -> ProviderJob:
        model = str(
            request.parameters.get("model")
            or self.manifest.default_models.get(request.capability, "")
        )
        if not model:
            raise ValueError(f"fal model is required for {request.capability.value}")
        parameters = {key: value for key, value in request.parameters.items() if key != "model"}
        response = await self.client.post(
            f"{self.manifest.base_url}/{model}",
            headers={**self._headers(), "Idempotency-Key": idempotency_key},
            json={"prompt": request.prompt, **request.inputs, **parameters},
        )
        response.raise_for_status()
        return ProviderJob(
            id=str(response.json()["request_id"]),
            provider=self.manifest.id,
            capability=request.capability,
            idempotency_key=idempotency_key,
            route=model,
        )

    def _headers(self) -> dict[str, str]:
        headers = {"Content-Type": "application/json"}
        secret = self._secret()
        if secret is not None:
            headers["Authorization"] = f"Bearer {secret}"
        return headers

    def _secret(self) -> str | None:
        if self.manifest.credential_name is None:
            return None
        return self.credentials.get(self.manifest.credential_name)

    def _check_capability(self, capability: Capability) -> None:
        if capability not in self.manifest.capabilities:
            raise ValueError(f"{self.manifest.id} does not support {capability.value}")

    def _check_job(self, job: ProviderJob) -> None:
        if job.provider != self.manifest.id:
            raise ValueError(f"job belongs to {job.provider}, not {self.manifest.id}")

    @staticmethod
    def _require_route(job: ProviderJob) -> str:
        if not job.route:
            raise ValueError("provider job route is missing")
        return job.route

    def _dashscope_result(self, output: dict[str, Any]) -> ProviderResult:
        status = self._map_status(str(output.get("task_status", "PENDING")))
        payload: dict[str, object] = {}
        if status is JobStatus.SUCCEEDED:
            payload["artifacts"] = self._collect_urls(output.get("results", []))
        return ProviderResult(
            status=status,
            payload=payload,
            error=str(output.get("message")) if status is JobStatus.FAILED else None,
            actual_cost=(
                CostEstimate(amount=self.unit_price, currency="CNY")
                if status is JobStatus.SUCCEEDED
                else None
            ),
        )

    @staticmethod
    def _map_status(status: str) -> JobStatus:
        normalized = status.upper()
        if normalized in {"SUCCEEDED", "COMPLETED"}:
            return JobStatus.SUCCEEDED
        if normalized in {"FAILED", "ERROR"}:
            return JobStatus.FAILED
        if normalized in {"CANCELLED", "CANCELED"}:
            return JobStatus.CANCELLED
        if normalized in {"RUNNING", "IN_PROGRESS"}:
            return JobStatus.RUNNING
        return JobStatus.PENDING

    @classmethod
    def _collect_urls(cls, value: object) -> list[str]:
        urls: list[str] = []
        if isinstance(value, dict):
            for key, child in value.items():
                if key in {"url", "uri"} and isinstance(child, str):
                    urls.append(child)
                else:
                    urls.extend(cls._collect_urls(child))
        elif isinstance(value, list):
            for child in value:
                urls.extend(cls._collect_urls(child))
        return urls
