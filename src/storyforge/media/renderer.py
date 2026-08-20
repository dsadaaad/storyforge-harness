from __future__ import annotations

import re
import subprocess
from pathlib import Path

import imageio_ffmpeg  # type: ignore[import-untyped]

from storyforge.domain.media import MediaInspection


class FFmpegRenderer:
    def __init__(self, executable: str | None = None) -> None:
        self.executable = executable or imageio_ffmpeg.get_ffmpeg_exe()

    def render_placeholder(
        self,
        output: Path,
        *,
        duration_seconds: int,
        width: int = 1920,
        height: int = 1080,
    ) -> Path:
        if duration_seconds <= 0:
            raise ValueError("duration must be positive")
        output.parent.mkdir(parents=True, exist_ok=True)
        command = [
            self.executable,
            "-y",
            "-f",
            "lavfi",
            "-i",
            f"color=c=0x111827:s={width}x{height}:r=24:d={duration_seconds}",
            "-f",
            "lavfi",
            "-i",
            f"sine=frequency=220:sample_rate=48000:duration={duration_seconds}",
            "-shortest",
            "-c:v",
            "libx264",
            "-preset",
            "ultrafast",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "96k",
            str(output),
        ]
        subprocess.run(command, check=True, capture_output=True)
        return output

    def inspect(self, path: Path) -> MediaInspection:
        process = subprocess.run(
            [self.executable, "-hide_banner", "-i", str(path)],
            check=False,
            capture_output=True,
            text=True,
        )
        diagnostic = process.stderr
        match = re.search(r"Duration: (\d+):(\d+):(\d+(?:\.\d+)?)", diagnostic)
        if match is None:
            raise ValueError(f"unable to read media duration: {path}")
        hours, minutes, seconds = match.groups()
        duration = int(hours) * 3600 + int(minutes) * 60 + float(seconds)
        return MediaInspection(
            duration_seconds=duration,
            has_video="Video:" in diagnostic,
            has_audio="Audio:" in diagnostic,
        )
