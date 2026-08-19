import subprocess
from pathlib import Path


REPOSITORY = Path(__file__).resolve().parents[1]


def test_source_media_package_is_not_ignored_but_workspace_media_is_ignored() -> None:
    source = subprocess.run(
        ["git", "check-ignore", "src/storyforge/media/renderer.py"],
        cwd=REPOSITORY,
        check=False,
        capture_output=True,
        text=True,
    )
    workspace = subprocess.run(
        ["git", "check-ignore", "--no-index", "media/generated.mp4"],
        cwd=REPOSITORY,
        check=False,
        capture_output=True,
        text=True,
    )

    assert source.returncode == 1
    assert workspace.returncode == 0
