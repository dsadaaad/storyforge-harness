from __future__ import annotations

from storyforge.domain.models import (
    BudgetDecision,
    BudgetPolicy,
    NodeRun,
    NodeRunState,
    RunState,
    WorkflowRun,
)
from storyforge.persistence.database import Database
from storyforge.providers.base import (
    Capability,
    GenerationRequest,
    JobStatus,
    ProviderRegistry,
)
from storyforge.workflow.spec import WorkflowNodeSpec, WorkflowSpec


class WorkflowExecutor:
    def __init__(self, database: Database, providers: ProviderRegistry) -> None:
        self.database = database
        self.providers = providers

    def start(
        self, project_id: str, workflow: WorkflowSpec, budget: BudgetPolicy
    ) -> WorkflowRun:
        return self.database.create_run(project_id, workflow, budget)

    async def execute(self, run_id: str) -> WorkflowRun:
        self.database.recover_interrupted(run_id)
        run = self.database.update_run(run_id, state=RunState.RUNNING, pause_reason=None)
        workflow = self.database.get_workflow(run_id)
        budget = self.database.get_budget_policy(run_id)
        nodes_by_id = {node.id: node for node in workflow.nodes}

        for node_id in workflow.execution_order():
            spec = nodes_by_id[node_id]
            node = self.database.get_node_run(run_id, node_id)
            if node.state is NodeRunState.SUCCEEDED:
                continue
            if not self._dependencies_succeeded(run_id, spec):
                continue
            if spec.kind == "approval":
                return self._pause_for_gate(run_id, node)

            if node.state in {NodeRunState.FAILED, NodeRunState.PENDING}:
                node.transition(NodeRunState.READY)

            provider = self.providers.resolve(spec.kind)
            request = self._request_for(spec)
            estimate = await provider.estimate(request)
            projected = run.spent + estimate.amount
            decision = budget.decide(
                projected, override_approved=run.budget_override_approved
            )
            if decision is BudgetDecision.PAUSE:
                self.database.save_node_run(run_id, node)
                return self.database.update_run(
                    run_id, state=RunState.AWAITING_APPROVAL, pause_reason="budget"
                )

            node.transition(NodeRunState.RUNNING)
            node.attempt += 1
            self.database.save_node_run(run_id, node)
            job = await provider.submit(request, node.idempotency_key or f"{run_id}:{node_id}")
            result = await provider.poll(job)
            if result.status is not JobStatus.SUCCEEDED:
                node.error = result.error or f"provider returned {result.status}"
                node.transition(NodeRunState.FAILED)
                self.database.save_node_run(run_id, node)
                return self.database.update_run(run_id, state=RunState.FAILED)

            node.transition(NodeRunState.SUCCEEDED)
            self.database.save_node_run(run_id, node, result.payload)
            actual = result.actual_cost.amount if result.actual_cost else estimate.amount
            run = self.database.update_run(run_id, spent=run.spent + actual)

        return self.database.update_run(run_id, state=RunState.SUCCEEDED)

    def _dependencies_succeeded(self, run_id: str, spec: WorkflowNodeSpec) -> bool:
        return all(
            self.database.get_node_run(run_id, dependency).state is NodeRunState.SUCCEEDED
            for dependency in spec.depends_on
        )

    def _pause_for_gate(self, run_id: str, gate: NodeRun) -> WorkflowRun:
        if gate.state is NodeRunState.PENDING:
            gate.transition(NodeRunState.READY)
            gate.transition(NodeRunState.RUNNING)
            gate.transition(NodeRunState.AWAITING_APPROVAL)
            self.database.save_node_run(run_id, gate)
        return self.database.update_run(
            run_id, state=RunState.AWAITING_APPROVAL, pause_reason="gate"
        )

    @staticmethod
    def _request_for(spec: WorkflowNodeSpec) -> GenerationRequest:
        suffix = spec.kind.partition(".")[2]
        capability = Capability(suffix)
        prompt = str(spec.config.get("prompt", spec.id))
        return GenerationRequest(capability=capability, prompt=prompt, parameters=spec.config)
