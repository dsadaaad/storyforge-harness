from __future__ import annotations

from pathlib import Path

import yaml

from storyforge.workflow.spec import WorkflowSpec


class WorkflowCatalog:
    def __init__(self, root: Path) -> None:
        self.root = root

    def list(self) -> list[WorkflowSpec]:
        workflows = [self._load(path) for path in sorted(self.root.glob("*.yaml"))]
        ids = [workflow.id for workflow in workflows]
        if len(ids) != len(set(ids)):
            raise ValueError("workflow catalog contains duplicate ids")
        return workflows

    def get(self, workflow_id: str) -> WorkflowSpec:
        for workflow in self.list():
            if workflow.id == workflow_id:
                return workflow
        raise KeyError(f"workflow not found: {workflow_id}")

    @staticmethod
    def _load(path: Path) -> WorkflowSpec:
        return WorkflowSpec.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))
