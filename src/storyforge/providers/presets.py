from __future__ import annotations

from storyforge.providers.base import Capability, ProviderManifest, ProviderProtocol


def _manifest(
    provider_id: str,
    name: str,
    protocol: ProviderProtocol,
    capabilities: set[Capability],
    base_url: str,
    *,
    credential: str | None = None,
    local: bool = False,
) -> ProviderManifest:
    return ProviderManifest(
        id=provider_id,
        display_name=name,
        protocol=protocol,
        capabilities=capabilities,
        base_url=base_url,
        credential_name=credential,
        local=local,
    )


def provider_manifests() -> dict[str, ProviderManifest]:
    text = {Capability.TEXT}
    image_video = {Capability.IMAGE, Capability.VIDEO}
    manifests = [
        _manifest(
            "openai-compatible",
            "OpenAI-compatible",
            ProviderProtocol.OPENAI_COMPATIBLE,
            {Capability.TEXT, Capability.IMAGE},
            "https://api.openai.com",
            credential="openai-compatible",
        ),
        _manifest(
            "anthropic",
            "Anthropic",
            ProviderProtocol.ANTHROPIC,
            text,
            "https://api.anthropic.com",
            credential="anthropic",
        ),
        _manifest(
            "gemini",
            "Google Gemini",
            ProviderProtocol.GEMINI,
            text,
            "https://generativelanguage.googleapis.com",
            credential="gemini",
        ),
        _manifest(
            "ollama",
            "Ollama",
            ProviderProtocol.OLLAMA,
            text,
            "http://127.0.0.1:11434",
            local=True,
        ),
        ProviderManifest(
            id="dashscope",
            display_name="DashScope / Wanx / CosyVoice",
            protocol=ProviderProtocol.DASHSCOPE,
            capabilities={Capability.TEXT, Capability.IMAGE, Capability.VIDEO, Capability.SPEECH},
            base_url="https://dashscope.aliyuncs.com",
            credential_name="dashscope",
            default_models={
                Capability.IMAGE: "wan2.6-t2i",
                Capability.VIDEO: "wan2.6-i2v",
            },
            submit_paths={
                Capability.IMAGE: "/api/v1/services/aigc/text2image/image-synthesis",
                Capability.VIDEO: "/api/v1/services/aigc/video-generation/video-synthesis",
            },
        ),
        ProviderManifest(
            id="fal",
            display_name="fal.ai",
            protocol=ProviderProtocol.FAL_QUEUE,
            capabilities={Capability.IMAGE, Capability.VIDEO, Capability.SPEECH, Capability.MUSIC},
            base_url="https://queue.fal.run",
            credential_name="fal",
            default_models={
                Capability.IMAGE: "fal-ai/flux/dev",
                Capability.VIDEO: "fal-ai/minimax-video/image-to-video",
                Capability.MUSIC: "fal-ai/ace-step/prompt-to-audio",
            },
        ),
        _manifest(
            "kling",
            "Kling / 可灵",
            ProviderProtocol.GENERIC_ASYNC,
            {Capability.VIDEO},
            "https://api.klingai.com",
            credential="kling",
        ),
        _manifest(
            "runway",
            "Runway",
            ProviderProtocol.GENERIC_ASYNC,
            {Capability.VIDEO},
            "https://api.dev.runwayml.com",
            credential="runway",
        ),
        _manifest(
            "comfyui",
            "ComfyUI HTTP",
            ProviderProtocol.COMFYUI,
            image_video,
            "http://127.0.0.1:8188",
            local=True,
        ),
        _manifest(
            "cosyvoice",
            "CosyVoice",
            ProviderProtocol.GENERIC_ASYNC,
            {Capability.SPEECH},
            "http://127.0.0.1:50000",
            local=True,
        ),
        _manifest(
            "elevenlabs",
            "ElevenLabs",
            ProviderProtocol.GENERIC_ASYNC,
            {Capability.SPEECH},
            "https://api.elevenlabs.io",
            credential="elevenlabs",
        ),
        _manifest(
            "openai-tts",
            "OpenAI TTS",
            ProviderProtocol.OPENAI_COMPATIBLE,
            {Capability.SPEECH},
            "https://api.openai.com",
            credential="openai-compatible",
        ),
        _manifest(
            "whisper",
            "Whisper",
            ProviderProtocol.GENERIC_ASYNC,
            {Capability.TRANSCRIPTION},
            "http://127.0.0.1:9000",
            local=True,
        ),
        _manifest(
            "ace-step",
            "ACE-Step",
            ProviderProtocol.GENERIC_ASYNC,
            {Capability.MUSIC},
            "http://127.0.0.1:8001",
            local=True,
        ),
    ]
    return {manifest.id: manifest for manifest in manifests}
