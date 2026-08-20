from __future__ import annotations

import hashlib
from decimal import Decimal

from storyforge.providers.base import (
    Capability,
    CostEstimate,
    GenerationRequest,
    JobStatus,
    ProviderHealth,
    ProviderJob,
    ProviderResult,
)


class MockProvider:
    def __init__(self, *, cost_per_request: Decimal = Decimal("0")) -> None:
        self.cost_per_request = cost_per_request
        self.submission_count = 0
        self._requests: dict[str, GenerationRequest] = {}

    async def healthcheck(self) -> ProviderHealth:
        return ProviderHealth(available=True, detail="deterministic built-in provider")

    async def estimate(self, request: GenerationRequest) -> CostEstimate:
        return CostEstimate(amount=self.cost_per_request, currency="CNY")

    async def submit(self, request: GenerationRequest, idempotency_key: str) -> ProviderJob:
        job_id = hashlib.sha256(idempotency_key.encode("utf-8")).hexdigest()[:24]
        if job_id not in self._requests:
            self._requests[job_id] = request
            self.submission_count += 1
        return ProviderJob(
            id=job_id,
            provider="mock",
            capability=request.capability,
            idempotency_key=idempotency_key,
        )

    async def poll(self, job: ProviderJob) -> ProviderResult:
        request = self._requests[job.id]
        key = "text" if request.capability is Capability.TEXT else "uri"
        value = (
            f"MOCK TEXT: {request.prompt}"
            if request.capability is Capability.TEXT
            else f"mock://{request.capability.value}/{job.id}"
        )
        return ProviderResult(
            status=JobStatus.SUCCEEDED,
            payload={key: value},
            actual_cost=CostEstimate(amount=self.cost_per_request, currency="CNY"),
        )

    async def cancel(self, job: ProviderJob) -> None:
        self._requests.pop(job.id, None)
