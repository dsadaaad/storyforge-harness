from decimal import Decimal

import pytest
from fastapi.testclient import TestClient

from storyforge.api.app import AppSettings, create_app


def _client(tmp_path) -> TestClient:
    app = create_app(AppSettings(data_dir=tmp_path / "data"))
    return TestClient(app)


def test_api_creates_project_and_returns_it(tmp_path) -> None:
    with _client(tmp_path) as client:
        created = client.post("/api/v1/projects", json={"title": "星海纪元"})

        assert created.status_code == 201
        project_id = created.json()["id"]
        fetched = client.get(f"/api/v1/projects/{project_id}")
        assert fetched.status_code == 200
        assert fetched.json()["title"] == "星海纪元"


def test_api_runs_workflow_to_first_approval_gate_and_resumes(tmp_path) -> None:
    with _client(tmp_path) as client:
        project_id = client.post("/api/v1/projects", json={"title": "单集"}).json()["id"]
        created = client.post(
            "/api/v1/runs",
            json={
                "project_id": project_id,
                "workflow_id": "episode-anime",
                "budget_limit": str(Decimal("1000")),
            },
        )
        run_id = created.json()["id"]

        paused = client.post(f"/api/v1/runs/{run_id}/execute")

        assert paused.status_code == 200
        assert paused.json()["state"] == "AWAITING_APPROVAL"
        assert paused.json()["pause_reason"] == "gate"
        detail = client.get(f"/api/v1/runs/{run_id}").json()
        assert detail["nodes"][0]["state"] == "SUCCEEDED"
        assert detail["nodes"][1]["state"] == "AWAITING_APPROVAL"

        approved = client.post(
            f"/api/v1/runs/{run_id}/approve",
            json={"node_id": "gate-a", "actor": "creator"},
        )
        assert approved.status_code == 200
        resumed = client.post(f"/api/v1/runs/{run_id}/execute")
        assert resumed.json()["state"] == "AWAITING_APPROVAL"


def test_api_exposes_versioned_provider_health_and_workflow_catalog(tmp_path) -> None:
    with _client(tmp_path) as client:
        providers = client.get("/api/v1/providers")
        workflows = client.get("/api/v1/workflows")

        by_id = {item["id"]: item for item in providers.json()}
        assert by_id["mock"] == {
            "id": "mock",
            "available": True,
            "detail": "deterministic built-in provider",
        }
        assert by_id["dashscope"]["capabilities"] == ["image", "speech", "text", "video"]
        assert by_id["fal"]["configured"] is False
        assert {item["id"] for item in workflows.json()} == {
            "episode-anime",
            "episode-live-action",
            "novel-production",
        }


def test_sse_snapshot_uses_event_stream_media_type(tmp_path) -> None:
    with _client(tmp_path) as client:
        project_id = client.post("/api/v1/projects", json={"title": "事件"}).json()["id"]
        run_id = client.post(
            "/api/v1/runs",
            json={
                "project_id": project_id,
                "workflow_id": "novel-production",
                "budget_limit": "1000",
            },
        ).json()["id"]

        response = client.get(f"/api/v1/runs/{run_id}/events?once=true")

        assert response.headers["content-type"].startswith("text/event-stream")
        assert "event: run.snapshot" in response.text
        assert run_id in response.text


def test_api_serves_built_workbench_with_spa_fallback(tmp_path) -> None:
    static_dir = tmp_path / "dist"
    static_dir.mkdir()
    (static_dir / "index.html").write_text(
        "<html><title>StoryForge 工作台</title></html>", encoding="utf-8"
    )
    app = create_app(AppSettings(data_dir=tmp_path / "data", static_dir=static_dir))

    with TestClient(app) as client:
        root = client.get("/")
        nested = client.get("/projects/demo")
        missing_api = client.get("/api/v1/does-not-exist")

    assert root.status_code == 200
    assert "StoryForge 工作台" in root.text
    assert nested.status_code == 200
    assert missing_api.status_code == 404


@pytest.mark.parametrize("workflow_id", ["episode-anime", "episode-live-action"])
def test_mock_episode_workflows_cross_all_three_gates_and_finish(
    tmp_path, workflow_id: str
) -> None:
    with _client(tmp_path) as client:
        project_id = client.post("/api/v1/projects", json={"title": workflow_id}).json()["id"]
        run_id = client.post(
            "/api/v1/runs",
            json={
                "project_id": project_id,
                "workflow_id": workflow_id,
                "budget_limit": "1000",
            },
        ).json()["id"]

        for gate in ["gate-a", "gate-b", "gate-c"]:
            paused = client.post(f"/api/v1/runs/{run_id}/execute").json()
            assert paused["state"] == "AWAITING_APPROVAL"
            assert (
                client.post(
                    f"/api/v1/runs/{run_id}/approve",
                    json={"node_id": gate, "actor": "acceptance-test"},
                ).status_code
                == 200
            )

        completed = client.post(f"/api/v1/runs/{run_id}/execute").json()

    assert completed["state"] == "SUCCEEDED"
