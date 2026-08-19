import pytest
from pydantic import ValidationError

from storyforge.workflow.spec import WorkflowSpec


def test_workflow_returns_dependency_order() -> None:
    workflow = WorkflowSpec.model_validate(
        {
            "id": "novel-to-screen",
            "version": "1.0",
            "nodes": [
                {"id": "story", "kind": "mock.text"},
                {"id": "gate-a", "kind": "approval", "depends_on": ["story"]},
                {"id": "shots", "kind": "mock.image", "depends_on": ["gate-a"]},
            ],
        }
    )

    assert workflow.execution_order() == ["story", "gate-a", "shots"]


def test_workflow_rejects_a_dependency_cycle() -> None:
    with pytest.raises(ValidationError, match="cycle"):
        WorkflowSpec.model_validate(
            {
                "id": "broken",
                "version": "1.0",
                "nodes": [
                    {"id": "a", "kind": "mock.text", "depends_on": ["b"]},
                    {"id": "b", "kind": "mock.text", "depends_on": ["a"]},
                ],
            }
        )


def test_workflow_rejects_unknown_dependency() -> None:
    with pytest.raises(ValidationError, match="missing"):
        WorkflowSpec.model_validate(
            {
                "id": "broken",
                "version": "1.0",
                "nodes": [
                    {"id": "a", "kind": "mock.text", "depends_on": ["missing"]}
                ],
            }
        )

