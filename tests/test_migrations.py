import os
import subprocess
import sys

from sqlalchemy import create_engine, inspect


def test_alembic_baseline_creates_persistent_harness_tables(tmp_path) -> None:
    database_path = tmp_path / "migrated.db"
    environment = {
        **os.environ,
        "STORYFORGE_DATABASE_URL": f"sqlite:///{database_path.as_posix()}",
    }

    subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", "head"],
        check=True,
        capture_output=True,
        text=True,
        env=environment,
    )

    engine = create_engine(environment["STORYFORGE_DATABASE_URL"])
    assert {"projects", "runs", "node_runs", "approvals"} <= set(inspect(engine).get_table_names())
    engine.dispose()
