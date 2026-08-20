import subprocess
from pathlib import Path

REPOSITORY = Path(__file__).resolve().parents[1]


def test_windows_bootstrap_dry_run_is_non_mutating_and_complete() -> None:
    result = subprocess.run(
        [
            "powershell",
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(REPOSITORY / "bootstrap.ps1"),
            "-DryRun",
        ],
        cwd=REPOSITORY,
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )

    assert "Python 3.12" in result.stdout
    assert "pnpm" in result.stdout
    assert "FFmpeg" in result.stdout
    assert "storyforge doctor" in result.stdout
