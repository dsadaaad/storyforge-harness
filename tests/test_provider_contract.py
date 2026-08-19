from decimal import Decimal

from storyforge.providers.base import (
    Capability,
    GenerationRequest,
    JobStatus,
)
from storyforge.providers.mock import MockProvider


async def test_mock_provider_returns_deterministic_result_for_idempotency_key() -> None:
    provider = MockProvider()
    request = GenerationRequest(capability=Capability.TEXT, prompt="写一个开场")

    first = await provider.submit(request, "run-1:opening")
    second = await provider.submit(request, "run-1:opening")
    result = await provider.poll(first)

    assert first.id == second.id
    assert result.status is JobStatus.SUCCEEDED
    assert result.payload["text"] == "MOCK TEXT: 写一个开场"


async def test_mock_provider_exposes_cost_before_submission() -> None:
    provider = MockProvider(cost_per_request=Decimal("12.50"))

    estimate = await provider.estimate(
        GenerationRequest(capability=Capability.VIDEO, prompt="雨夜追逐")
    )

    assert estimate.amount == Decimal("12.50")
    assert estimate.currency == "CNY"
