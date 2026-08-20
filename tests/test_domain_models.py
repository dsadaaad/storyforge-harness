from decimal import Decimal

import pytest

from storyforge.domain.models import (
    BudgetDecision,
    BudgetPolicy,
    GenerationProvenance,
    NodeRun,
    NodeRunState,
)


def test_node_run_rejects_transition_after_success() -> None:
    run = NodeRun(node_id="outline", state=NodeRunState.SUCCEEDED)

    with pytest.raises(ValueError, match=r"SUCCEEDED.*RUNNING"):
        run.transition(NodeRunState.RUNNING)


def test_node_run_allows_ready_node_to_start() -> None:
    run = NodeRun(node_id="outline", state=NodeRunState.READY)

    run.transition(NodeRunState.RUNNING)

    assert run.state is NodeRunState.RUNNING


def test_budget_warns_at_eighty_percent_and_pauses_at_limit() -> None:
    policy = BudgetPolicy(currency="CNY", limit=Decimal("1000"))

    assert policy.decide(Decimal("799.99")) is BudgetDecision.ALLOW
    assert policy.decide(Decimal("800")) is BudgetDecision.WARN
    assert policy.decide(Decimal("1000")) is BudgetDecision.PAUSE


def test_budget_override_allows_an_explicitly_approved_overrun() -> None:
    policy = BudgetPolicy(currency="CNY", limit=Decimal("1000"))

    assert policy.decide(Decimal("1200"), override_approved=True) is BudgetDecision.ALLOW


def test_generation_provenance_tracks_lineage_without_storing_credentials() -> None:
    provenance = GenerationProvenance(
        provider_id="dashscope",
        model="wan2.6-t2i",
        prompt_sha256="a" * 64,
        input_artifact_ids=["storyboard-1"],
        parameters={"size": "1920*1080"},
    )

    payload = provenance.model_dump_json()
    assert "storyboard-1" in payload
    assert "credential" not in payload
