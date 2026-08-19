from decimal import Decimal

from storyforge.domain.models import BudgetPolicy, NodeRunState
from storyforge.persistence.database import Database
from storyforge.workflow.spec import WorkflowSpec


def _workflow() -> WorkflowSpec:
    return WorkflowSpec.model_validate(
        {
            "id": "simple",
            "version": "1.0",
            "nodes": [
                {"id": "draft", "kind": "mock.text"},
                {"id": "gate-a", "kind": "approval", "depends_on": ["draft"]},
            ],
        }
    )


def test_project_and_run_survive_database_reopen(tmp_path) -> None:
    path = tmp_path / "storyforge.db"
    first = Database(path)
    project = first.create_project("星海纪元")
    run = first.create_run(project.id, _workflow(), BudgetPolicy(limit=Decimal("1000")))
    first.close()

    reopened = Database(path)

    assert reopened.get_project(project.id).title == "星海纪元"
    assert reopened.get_run(run.id).workflow_id == "simple"
    assert [node.state for node in reopened.get_node_runs(run.id)] == [
        NodeRunState.PENDING,
        NodeRunState.PENDING,
    ]


def test_interrupted_running_node_is_recovered_to_ready(tmp_path) -> None:
    database = Database(tmp_path / "storyforge.db")
    project = database.create_project("恢复测试")
    run = database.create_run(project.id, _workflow(), BudgetPolicy(limit=Decimal("1000")))
    node = database.get_node_run(run.id, "draft")
    node.transition(NodeRunState.READY)
    node.transition(NodeRunState.RUNNING)
    database.save_node_run(run.id, node)

    database.recover_interrupted(run.id)

    recovered = database.get_node_run(run.id, "draft")
    assert recovered.state is NodeRunState.READY
    assert recovered.idempotency_key == node.idempotency_key
