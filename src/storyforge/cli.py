from __future__ import annotations

import asyncio
import sqlite3
import sys
from decimal import Decimal
from pathlib import Path

import typer
import uvicorn

from storyforge.api.app import AppSettings, create_app
from storyforge.domain.models import BudgetPolicy
from storyforge.media.renderer import FFmpegRenderer
from storyforge.persistence.database import Database
from storyforge.providers.base import ProviderRegistry
from storyforge.providers.mock import MockProvider
from storyforge.workflow.catalog import WorkflowCatalog
from storyforge.workflow.executor import WorkflowExecutor

app = typer.Typer(help="StoryForge 本地小说、动漫与电影制作 Harness")


def _runtime(workspace: Path) -> tuple[Database, WorkflowCatalog, WorkflowExecutor]:
    workspace.mkdir(parents=True, exist_ok=True)
    database = Database(workspace / "storyforge.db")
    catalog = WorkflowCatalog(Path(__file__).resolve().parents[2] / "workflows")
    providers = ProviderRegistry()
    providers.register("mock", MockProvider())
    return database, catalog, WorkflowExecutor(database, providers)


@app.command()
def doctor() -> None:
    renderer = FFmpegRenderer()
    with sqlite3.connect(":memory:") as connection:
        connection.execute("CREATE VIRTUAL TABLE health_fts USING fts5(content)")
    typer.echo(f"[OK] Python {sys.version_info.major}.{sys.version_info.minor}")
    typer.echo(f"[OK] FFmpeg {renderer.executable}")
    typer.echo("[OK] SQLite FTS5")


@app.command("init")
def init_project(
    title: str,
    workspace: Path = typer.Option(Path("workspace"), help="本地作品工作区"),
) -> None:
    database, _, _ = _runtime(workspace)
    project = database.create_project(title)
    database.close()
    typer.echo(f"已创建项目 {project.title} ({project.id})")


@app.command()
def run(
    project_id: str,
    workflow: str = typer.Option("novel-production"),
    budget: str = typer.Option("1000"),
    workspace: Path = typer.Option(Path("workspace")),
) -> None:
    database, catalog, executor = _runtime(workspace)
    created = executor.start(
        project_id,
        catalog.get(workflow),
        BudgetPolicy(currency="CNY", limit=Decimal(budget)),
    )
    result = asyncio.run(executor.execute(created.id))
    database.close()
    typer.echo(result.model_dump_json())


@app.command()
def resume(
    run_id: str,
    workspace: Path = typer.Option(Path("workspace")),
) -> None:
    database, _, executor = _runtime(workspace)
    result = asyncio.run(executor.execute(run_id))
    database.close()
    typer.echo(result.model_dump_json())


@app.command()
def approve(
    run_id: str,
    node_id: str,
    actor: str = typer.Option("creator"),
    workspace: Path = typer.Option(Path("workspace")),
) -> None:
    database, _, _ = _runtime(workspace)
    approval = (
        database.approve_budget(run_id, actor=actor)
        if node_id == "budget"
        else database.approve(run_id, node_id, actor=actor)
    )
    database.close()
    typer.echo(approval.model_dump_json())


@app.command()
def export(
    output: Path,
    duration: int = typer.Option(300, min=1, max=900),
) -> None:
    renderer = FFmpegRenderer()
    renderer.render_placeholder(output, duration_seconds=duration)
    typer.echo(renderer.inspect(output).model_dump_json())


@app.command()
def serve(
    workspace: Path = typer.Option(Path("workspace")),
    host: str = typer.Option("127.0.0.1"),
    port: int = typer.Option(8765),
) -> None:
    uvicorn.run(create_app(AppSettings(data_dir=workspace)), host=host, port=port)


if __name__ == "__main__":
    app()
