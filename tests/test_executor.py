from decimal import Decimal

from storyforge.domain.models import BudgetPolicy, NodeRunState, RunState
from storyforge.persistence.database import Database
from storyforge.providers.base import ProviderRegistry
from storyforge.providers.mock import MockProvider
from storyforge.workflow.executor import WorkflowExecutor
from storyforge.workflow.spec import WorkflowSpec


def _production_workflow() -> WorkflowSpec:
    return WorkflowSpec.model_validate(
        {
            "id": "episode",
            "version": "1.0",
            "nodes": [
                {"id": "story", "kind": "mock.text", "config": {"prompt": "故事"}},
                {"id": "gate-a", "kind": "approval", "depends_on": ["story"]},
                {
                    "id": "storyboard",
                    "kind": "mock.image",
                    "depends_on": ["gate-a"],
                    "config": {"prompt": "分镜"},
                },
            ],
        }
    )


async def test_executor_stops_at_gate_and_resumes_without_repeating_completed_node(
    tmp_path,
) -> None:
    database = Database(tmp_path / "storyforge.db")
    project = database.create_project("单集")
    provider = MockProvider()
    registry = ProviderRegistry()
    registry.register("mock", provider)
    executor = WorkflowExecutor(database, registry)
    run = executor.start(project.id, _production_workflow(), BudgetPolicy(limit=Decimal("1000")))

    paused = await executor.execute(run.id)

    assert paused.state is RunState.AWAITING_APPROVAL
    assert database.get_node_run(run.id, "story").state is NodeRunState.SUCCEEDED
    assert database.get_node_run(run.id, "gate-a").state is NodeRunState.AWAITING_APPROVAL
    assert database.get_node_run(run.id, "storyboard").state is NodeRunState.PENDING
    assert provider.submission_count == 1

    database.approve(run.id, "gate-a", actor="creator")
    completed = await executor.execute(run.id)

    assert completed.state is RunState.SUCCEEDED
    assert provider.submission_count == 2
    assert all(node.state is NodeRunState.SUCCEEDED for node in database.get_node_runs(run.id))


async def test_executor_pauses_before_provider_call_when_budget_limit_would_be_reached(
    tmp_path,
) -> None:
    database = Database(tmp_path / "storyforge.db")
    project = database.create_project("预算")
    provider = MockProvider(cost_per_request=Decimal("1000"))
    registry = ProviderRegistry()
    registry.register("mock", provider)
    executor = WorkflowExecutor(database, registry)
    workflow = WorkflowSpec.model_validate(
        {"id": "costly", "version": "1.0", "nodes": [{"id": "shot", "kind": "mock.video"}]}
    )
    run = executor.start(project.id, workflow, BudgetPolicy(limit=Decimal("1000")))

    paused = await executor.execute(run.id)

    assert paused.state is RunState.AWAITING_APPROVAL
    assert paused.pause_reason == "budget"
    assert provider.submission_count == 0

    database.approve_budget(run.id, actor="creator")
    completed = await executor.execute(run.id)

    assert completed.state is RunState.SUCCEEDED
    assert provider.submission_count == 1
