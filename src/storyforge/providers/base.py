from __future__ import annotations

from decimal import Decimal
from enum import StrEnum
from typing import Protocol

from pydantic import BaseModel, Field


class Capability(StrEnum):
    TEXT = "text"
    IMAGE = "image"
    VIDEO = "video"
    SPEECH = "speech"
    MUSIC = "music"
    TRANSCRIPTION = "transcription"


class JobStatus(StrEnum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    SUCCEEDED = "SUCCEEDED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


class ProviderHealth(BaseModel):
    available: bool
    detail: str = ""


class CostEstimate(BaseModel):
    amount: Decimal = Field(ge=0)
    currency: str = "CNY"


class GenerationRequest(BaseModel):
    capability: Capability
    prompt: str = ""
    inputs: dict[str, object] = Field(default_factory=dict)
    parameters: dict[str, object] = Field(default_factory=dict)


class ProviderJob(BaseModel):
    id: str
    provider: str
    capability: Capability
    idempotency_key: str


class ProviderResult(BaseModel):
    status: JobStatus
    payload: dict[str, object] = Field(default_factory=dict)
    error: str | None = None
    actual_cost: CostEstimate | None = None


class Provider(Protocol):
    async def healthcheck(self) -> ProviderHealth: ...

    async def estimate(self, request: GenerationRequest) -> CostEstimate: ...

    async def submit(
        self, request: GenerationRequest, idempotency_key: str
    ) -> ProviderJob: ...

    async def poll(self, job: ProviderJob) -> ProviderResult: ...

    async def cancel(self, job: ProviderJob) -> None: ...


class ProviderRegistry:
    def __init__(self) -> None:
        self._providers: dict[str, Provider] = {}

    def register(self, name: str, provider: Provider) -> None:
        if name in self._providers:
            raise ValueError(f"provider already registered: {name}")
        self._providers[name] = provider

    def resolve(self, node_kind: str) -> Provider:
        provider_name = node_kind.partition(".")[0]
        try:
            return self._providers[provider_name]
        except KeyError as error:
            raise KeyError(f"provider not registered: {provider_name}") from error
