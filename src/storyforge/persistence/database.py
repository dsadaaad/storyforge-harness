from __future__ import annotations

import json
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path
from uuid import uuid4

from sqlalchemy import (
    Boolean,
    Column,
    Integer,
    MetaData,
    String,
    Table,
    Text,
    create_engine,
    insert,
    select,
    update,
)
from sqlalchemy.engine import Engine, RowMapping

from storyforge.domain.models import (
    Approval,
    BudgetPolicy,
    NodeRun,
    NodeRunState,
    Project,
    RunState,
    WorkflowRun,
)
from storyforge.workflow.spec import WorkflowSpec

metadata = MetaData()

projects = Table(
    "projects",
    metadata,
    Column("id", String, primary_key=True),
    Column("title", String, nullable=False),
    Column("created_at", String, nullable=False),
)
runs = Table(
    "runs",
    metadata,
    Column("id", String, primary_key=True),
    Column("project_id", String, nullable=False, index=True),
    Column("workflow_id", String, nullable=False),
    Column("workflow_version", String, nullable=False),
    Column("workflow_json", Text, nullable=False),
    Column("state", String, nullable=False),
    Column("spent", String, nullable=False),
    Column("currency", String, nullable=False),
    Column("budget_json", Text, nullable=False),
    Column("pause_reason", String, nullable=True),
    Column("budget_override_approved", Boolean, nullable=False, default=False),
    Column("created_at", String, nullable=False),
)
node_runs = Table(
    "node_runs",
    metadata,
    Column("run_id", String, primary_key=True),
    Column("node_id", String, primary_key=True),
    Column("position", Integer, nullable=False),
    Column("state", String, nullable=False),
    Column("attempt", Integer, nullable=False),
    Column("idempotency_key", String, nullable=True),
    Column("error", Text, nullable=True),
    Column("output_json", Text, nullable=True),
)
approvals = Table(
    "approvals",
    metadata,
    Column("id", String, primary_key=True),
    Column("run_id", String, nullable=False, index=True),
    Column("node_id", String, nullable=False),
    Column("actor", String, nullable=False),
    Column("kind", String, nullable=False),
    Column("created_at", String, nullable=False),
)


class Database:
    def __init__(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.engine: Engine = create_engine(f"sqlite:///{path.as_posix()}")
        metadata.create_all(self.engine)

    def close(self) -> None:
        self.engine.dispose()

    def create_project(self, title: str) -> Project:
        project = Project(id=str(uuid4()), title=title)
        with self.engine.begin() as connection:
            connection.execute(
                insert(projects).values(
                    id=project.id,
                    title=project.title,
                    created_at=project.created_at.isoformat(),
                )
            )
        return project

    def get_project(self, project_id: str) -> Project:
        with self.engine.connect() as connection:
            row = (
                connection.execute(select(projects).where(projects.c.id == project_id))
                .mappings()
                .one()
            )
        return Project(
            id=row["id"],
            title=row["title"],
            created_at=datetime.fromisoformat(row["created_at"]),
        )

    def create_run(
        self, project_id: str, workflow: WorkflowSpec, budget: BudgetPolicy
    ) -> WorkflowRun:
        now = datetime.now(UTC)
        run = WorkflowRun(
            id=str(uuid4()),
            project_id=project_id,
            workflow_id=workflow.id,
            workflow_version=workflow.version,
            currency=budget.currency,
            created_at=now,
        )
        with self.engine.begin() as connection:
            connection.execute(
                insert(runs).values(
                    id=run.id,
                    project_id=project_id,
                    workflow_id=workflow.id,
                    workflow_version=workflow.version,
                    workflow_json=workflow.model_dump_json(),
                    state=run.state.value,
                    spent=str(run.spent),
                    currency=run.currency,
                    budget_json=budget.model_dump_json(),
                    pause_reason=None,
                    budget_override_approved=False,
                    created_at=now.isoformat(),
                )
            )
            connection.execute(
                insert(node_runs),
                [
                    {
                        "run_id": run.id,
                        "node_id": node.id,
                        "position": position,
                        "state": NodeRunState.PENDING.value,
                        "attempt": 0,
                        "idempotency_key": f"{run.id}:{node.id}",
                    }
                    for position, node in enumerate(workflow.nodes)
                ],
            )
        return run

    def get_run(self, run_id: str) -> WorkflowRun:
        with self.engine.connect() as connection:
            row = connection.execute(select(runs).where(runs.c.id == run_id)).mappings().one()
        return self._run_from_row(row)

    def get_workflow(self, run_id: str) -> WorkflowSpec:
        with self.engine.connect() as connection:
            raw = connection.execute(
                select(runs.c.workflow_json).where(runs.c.id == run_id)
            ).scalar_one()
        return WorkflowSpec.model_validate_json(raw)

    def get_budget_policy(self, run_id: str) -> BudgetPolicy:
        with self.engine.connect() as connection:
            raw = connection.execute(
                select(runs.c.budget_json).where(runs.c.id == run_id)
            ).scalar_one()
        return BudgetPolicy.model_validate_json(raw)

    def get_node_runs(self, run_id: str) -> list[NodeRun]:
        with self.engine.connect() as connection:
            rows = connection.execute(
                select(node_runs).where(node_runs.c.run_id == run_id).order_by(node_runs.c.position)
            ).mappings()
            return [self._node_from_row(row) for row in rows]

    def get_node_run(self, run_id: str, node_id: str) -> NodeRun:
        with self.engine.connect() as connection:
            row = (
                connection.execute(
                    select(node_runs).where(
                        node_runs.c.run_id == run_id, node_runs.c.node_id == node_id
                    )
                )
                .mappings()
                .one()
            )
        return self._node_from_row(row)

    def save_node_run(
        self, run_id: str, node: NodeRun, output: dict[str, object] | None = None
    ) -> None:
        values: dict[str, object] = {
            "state": node.state.value,
            "attempt": node.attempt,
            "idempotency_key": node.idempotency_key,
            "error": node.error,
        }
        if output is not None:
            values["output_json"] = json.dumps(output, ensure_ascii=False)
        with self.engine.begin() as connection:
            connection.execute(
                update(node_runs)
                .where(node_runs.c.run_id == run_id, node_runs.c.node_id == node.node_id)
                .values(**values)
            )

    def update_run(
        self,
        run_id: str,
        *,
        state: RunState | None = None,
        pause_reason: str | None = None,
        spent: Decimal | None = None,
    ) -> WorkflowRun:
        values: dict[str, object] = {"pause_reason": pause_reason}
        if state is not None:
            values["state"] = state.value
        if spent is not None:
            values["spent"] = str(spent)
        with self.engine.begin() as connection:
            connection.execute(update(runs).where(runs.c.id == run_id).values(**values))
        return self.get_run(run_id)

    def approve(self, run_id: str, node_id: str, *, actor: str) -> Approval:
        node = self.get_node_run(run_id, node_id)
        node.transition(NodeRunState.SUCCEEDED)
        self.save_node_run(run_id, node)
        approval = Approval(
            id=str(uuid4()), run_id=run_id, node_id=node_id, actor=actor, kind="gate"
        )
        with self.engine.begin() as connection:
            connection.execute(
                insert(approvals).values(
                    **approval.model_dump(mode="json", exclude={"schema_version"})
                )
            )
        return approval

    def approve_budget(self, run_id: str, *, actor: str) -> Approval:
        approval = Approval(
            id=str(uuid4()), run_id=run_id, node_id="budget", actor=actor, kind="budget"
        )
        with self.engine.begin() as connection:
            connection.execute(
                update(runs)
                .where(runs.c.id == run_id)
                .values(budget_override_approved=True, pause_reason=None)
            )
            connection.execute(
                insert(approvals).values(
                    **approval.model_dump(mode="json", exclude={"schema_version"})
                )
            )
        return approval

    def recover_interrupted(self, run_id: str) -> None:
        for node in self.get_node_runs(run_id):
            if node.state is NodeRunState.RUNNING:
                node.transition(NodeRunState.FAILED)
                node.transition(NodeRunState.READY)
                self.save_node_run(run_id, node)

    @staticmethod
    def _node_from_row(row: RowMapping) -> NodeRun:
        return NodeRun(
            node_id=row["node_id"],
            state=NodeRunState(row["state"]),
            attempt=row["attempt"],
            idempotency_key=row["idempotency_key"],
            error=row["error"],
        )

    @staticmethod
    def _run_from_row(row: RowMapping) -> WorkflowRun:
        return WorkflowRun(
            id=row["id"],
            project_id=row["project_id"],
            workflow_id=row["workflow_id"],
            workflow_version=row["workflow_version"],
            state=RunState(row["state"]),
            spent=Decimal(row["spent"]),
            currency=row["currency"],
            pause_reason=row["pause_reason"],
            budget_override_approved=bool(row["budget_override_approved"]),
            created_at=datetime.fromisoformat(row["created_at"]),
        )
