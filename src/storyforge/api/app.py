from __future__ import annotations

import json
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from decimal import Decimal
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel, Field

from storyforge.domain.models import BudgetPolicy
from storyforge.persistence.database import Database
from storyforge.providers.base import ProviderRegistry
from storyforge.providers.credentials import CredentialStore
from storyforge.providers.mock import MockProvider
from storyforge.providers.presets import provider_manifests
from storyforge.workflow.catalog import WorkflowCatalog
from storyforge.workflow.executor import WorkflowExecutor


class AppSettings(BaseModel):
    data_dir: Path = Path("workspace")
    workflows_dir: Path | None = None
    static_dir: Path | None = None


class ProjectCreate(BaseModel):
    title: str = Field(min_length=1)


class RunCreate(BaseModel):
    project_id: str
    workflow_id: str
    budget_limit: Decimal = Field(gt=0)


class ApprovalCreate(BaseModel):
    node_id: str
    actor: str = Field(min_length=1)


def create_app(settings: AppSettings | None = None) -> FastAPI:
    config = settings or AppSettings()
    config.data_dir.mkdir(parents=True, exist_ok=True)
    database = Database(config.data_dir / "storyforge.db")
    workflow_root = config.workflows_dir or Path(__file__).resolve().parents[3] / "workflows"
    catalog = WorkflowCatalog(workflow_root)
    providers = ProviderRegistry()
    providers.register("mock", MockProvider())
    credentials = CredentialStore()
    executor = WorkflowExecutor(database, providers)

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        yield
        database.close()

    app = FastAPI(title="StoryForge Harness", version="0.1.0", lifespan=lifespan)

    @app.post("/api/v1/projects", status_code=201)
    def create_project(payload: ProjectCreate) -> dict[str, object]:
        return database.create_project(payload.title).model_dump(mode="json")

    @app.get("/api/v1/projects/{project_id}")
    def get_project(project_id: str) -> dict[str, object]:
        try:
            return database.get_project(project_id).model_dump(mode="json")
        except Exception as error:
            raise HTTPException(status_code=404, detail="project not found") from error

    @app.get("/api/v1/workflows")
    def list_workflows() -> list[dict[str, object]]:
        return [workflow.model_dump(mode="json") for workflow in catalog.list()]

    @app.post("/api/v1/runs", status_code=201)
    def create_run(payload: RunCreate) -> dict[str, object]:
        try:
            workflow = catalog.get(payload.workflow_id)
            run = executor.start(
                payload.project_id,
                workflow,
                BudgetPolicy(currency="CNY", limit=payload.budget_limit),
            )
            return run.model_dump(mode="json")
        except KeyError as error:
            raise HTTPException(status_code=404, detail=str(error)) from error

    @app.get("/api/v1/runs/{run_id}")
    def get_run(run_id: str) -> dict[str, object]:
        try:
            run = database.get_run(run_id)
            return {
                **run.model_dump(mode="json"),
                "nodes": [node.model_dump(mode="json") for node in database.get_node_runs(run_id)],
            }
        except Exception as error:
            raise HTTPException(status_code=404, detail="run not found") from error

    @app.post("/api/v1/runs/{run_id}/execute")
    async def execute_run(run_id: str) -> dict[str, object]:
        try:
            return (await executor.execute(run_id)).model_dump(mode="json")
        except Exception as error:
            raise HTTPException(status_code=400, detail=str(error)) from error

    @app.post("/api/v1/runs/{run_id}/approve")
    def approve_run(run_id: str, payload: ApprovalCreate) -> dict[str, object]:
        try:
            if payload.node_id == "budget":
                approval = database.approve_budget(run_id, actor=payload.actor)
            else:
                approval = database.approve(run_id, payload.node_id, actor=payload.actor)
            return approval.model_dump(mode="json")
        except Exception as error:
            raise HTTPException(status_code=400, detail=str(error)) from error

    @app.get("/api/v1/providers")
    async def list_providers() -> list[dict[str, object]]:
        result: list[dict[str, object]] = []
        for provider_id, provider in providers.items():
            health = await provider.healthcheck()
            result.append({"id": provider_id, **health.model_dump(mode="json")})
        for provider_id, manifest in sorted(provider_manifests().items()):
            credential_id = manifest.credential_name or provider_id
            result.append(
                {
                    "id": provider_id,
                    "display_name": manifest.display_name,
                    "capabilities": sorted(item.value for item in manifest.capabilities),
                    "configured": manifest.local or credentials.get(credential_id) is not None,
                    "local": manifest.local,
                }
            )
        return result

    @app.get("/api/v1/artifacts")
    def list_artifacts() -> list[object]:
        return []

    @app.get("/api/v1/exports")
    def list_exports() -> list[object]:
        return []

    @app.get("/api/v1/runs/{run_id}/events")
    def run_events(run_id: str, once: bool = False) -> StreamingResponse:
        async def stream() -> AsyncIterator[str]:
            payload = get_run(run_id)
            yield f"event: run.snapshot\ndata: {json.dumps(payload, ensure_ascii=False)}\n\n"
            if not once:
                yield "event: stream.end\ndata: {}\n\n"

        return StreamingResponse(stream(), media_type="text/event-stream")

    static_root = config.static_dir or Path(__file__).resolve().parents[3] / "apps" / "web" / "dist"
    if (static_root / "index.html").is_file():
        resolved_root = static_root.resolve()

        @app.get("/{full_path:path}", include_in_schema=False)
        def workbench(full_path: str) -> FileResponse:
            if full_path == "api" or full_path.startswith("api/"):
                raise HTTPException(status_code=404, detail="not found")
            candidate = (resolved_root / full_path).resolve()
            if candidate.is_relative_to(resolved_root) and candidate.is_file():
                return FileResponse(candidate)
            return FileResponse(resolved_root / "index.html")

    return app


app = create_app()
