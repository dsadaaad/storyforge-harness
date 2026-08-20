from typer.testing import CliRunner

from storyforge.cli import app

runner = CliRunner()


def test_doctor_reports_local_runtime_components() -> None:
    result = runner.invoke(app, ["doctor"])

    assert result.exit_code == 0
    assert "Python 3.12" in result.stdout
    assert "FFmpeg" in result.stdout
    assert "SQLite FTS5" in result.stdout


def test_init_creates_local_project_database(tmp_path) -> None:
    workspace = tmp_path / "workspace"

    result = runner.invoke(app, ["init", "星海纪元", "--workspace", str(workspace)])

    assert result.exit_code == 0
    assert (workspace / "storyforge.db").exists()
    assert "星海纪元" in result.stdout
