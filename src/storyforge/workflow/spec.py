from __future__ import annotations

from collections import deque

from pydantic import BaseModel, Field, model_validator


class WorkflowNodeSpec(BaseModel):
    id: str = Field(min_length=1, pattern=r"^[a-z0-9][a-z0-9-]*$")
    kind: str = Field(min_length=1)
    depends_on: list[str] = Field(default_factory=list)
    config: dict[str, object] = Field(default_factory=dict)


class WorkflowSpec(BaseModel):
    id: str = Field(min_length=1, pattern=r"^[a-z0-9][a-z0-9-]*$")
    version: str = Field(min_length=1)
    nodes: list[WorkflowNodeSpec] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_graph(self) -> WorkflowSpec:
        ids = [node.id for node in self.nodes]
        if len(ids) != len(set(ids)):
            raise ValueError("workflow contains duplicate node ids")
        known = set(ids)
        for node in self.nodes:
            missing = set(node.depends_on) - known
            if missing:
                raise ValueError(f"node {node.id} depends on missing nodes: {sorted(missing)}")
            if len(node.depends_on) != len(set(node.depends_on)):
                raise ValueError(f"node {node.id} contains duplicate dependencies")
        if len(self.execution_order()) != len(self.nodes):
            raise ValueError("workflow dependency cycle detected")
        return self

    def execution_order(self) -> list[str]:
        position = {node.id: index for index, node in enumerate(self.nodes)}
        incoming = {node.id: len(node.depends_on) for node in self.nodes}
        children: dict[str, list[str]] = {node.id: [] for node in self.nodes}
        for node in self.nodes:
            for dependency in node.depends_on:
                children[dependency].append(node.id)

        ready = deque(node.id for node in self.nodes if incoming[node.id] == 0)
        ordered: list[str] = []
        while ready:
            current = ready.popleft()
            ordered.append(current)
            for child in sorted(children[current], key=position.__getitem__):
                incoming[child] -= 1
                if incoming[child] == 0:
                    ready.append(child)
        return ordered

