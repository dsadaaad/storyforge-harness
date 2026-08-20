from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal
from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field


class NodeRunState(StrEnum):
    PENDING = "PENDING"
    READY = "READY"
    RUNNING = "RUNNING"
    AWAITING_APPROVAL = "AWAITING_APPROVAL"
    SUCCEEDED = "SUCCEEDED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


class BudgetDecision(StrEnum):
    ALLOW = "ALLOW"
    WARN = "WARN"
    PAUSE = "PAUSE"


class ArtifactKind(StrEnum):
    STORY_BIBLE = "story_bible"
    MANUSCRIPT = "manuscript"
    SCREENPLAY = "screenplay"
    STORYBOARD = "storyboard"
    IMAGE = "image"
    VIDEO = "video"
    AUDIO = "audio"
    SUBTITLE = "subtitle"
    EXPORT = "export"


class RunState(StrEnum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    AWAITING_APPROVAL = "AWAITING_APPROVAL"
    SUCCEEDED = "SUCCEEDED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


class NodeRun(BaseModel):
    model_config = ConfigDict(validate_assignment=True)

    node_id: str = Field(min_length=1)
    state: NodeRunState = NodeRunState.PENDING
    attempt: int = Field(default=0, ge=0)
    idempotency_key: str | None = None
    error: str | None = None

    def transition(self, target: NodeRunState) -> None:
        allowed = {
            NodeRunState.PENDING: {NodeRunState.READY, NodeRunState.CANCELLED},
            NodeRunState.READY: {NodeRunState.RUNNING, NodeRunState.CANCELLED},
            NodeRunState.RUNNING: {
                NodeRunState.AWAITING_APPROVAL,
                NodeRunState.SUCCEEDED,
                NodeRunState.FAILED,
                NodeRunState.CANCELLED,
            },
            NodeRunState.AWAITING_APPROVAL: {
                NodeRunState.SUCCEEDED,
                NodeRunState.FAILED,
                NodeRunState.CANCELLED,
            },
            NodeRunState.FAILED: {NodeRunState.READY, NodeRunState.CANCELLED},
            NodeRunState.SUCCEEDED: set(),
            NodeRunState.CANCELLED: set(),
        }
        if target not in allowed[self.state]:
            raise ValueError(f"invalid node transition: {self.state} -> {target}")
        self.state = target


class BudgetPolicy(BaseModel):
    currency: str = Field(default="CNY", min_length=3, max_length=3)
    limit: Decimal = Field(gt=0)
    warning_ratio: Decimal = Field(default=Decimal("0.8"), gt=0, lt=1)

    def decide(
        self, projected_total: Decimal, *, override_approved: bool = False
    ) -> BudgetDecision:
        if override_approved:
            return BudgetDecision.ALLOW
        if projected_total >= self.limit:
            return BudgetDecision.PAUSE
        if projected_total >= self.limit * self.warning_ratio:
            return BudgetDecision.WARN
        return BudgetDecision.ALLOW


class ArtifactManifest(BaseModel):
    schema_version: str = "1.0"
    id: str
    kind: ArtifactKind
    mime_type: str
    sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    uri: str
    size_bytes: int = Field(ge=0)
    parent_ids: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class GenerationProvenance(BaseModel):
    schema_version: str = "1.0"
    provider_id: str
    model: str
    prompt_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    input_artifact_ids: list[str] = Field(default_factory=list)
    parameters: dict[str, object] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class Project(BaseModel):
    schema_version: str = "1.0"
    id: str
    title: str = Field(min_length=1)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class WorkflowRun(BaseModel):
    schema_version: str = "1.0"
    id: str
    project_id: str
    workflow_id: str
    workflow_version: str
    state: RunState = RunState.PENDING
    spent: Decimal = Field(default=Decimal("0"), ge=0)
    currency: str = "CNY"
    pause_reason: str | None = None
    budget_override_approved: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class Approval(BaseModel):
    schema_version: str = "1.0"
    id: str
    run_id: str
    node_id: str
    actor: str
    kind: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
