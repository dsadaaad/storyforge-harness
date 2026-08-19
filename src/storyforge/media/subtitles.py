from __future__ import annotations

from pathlib import Path

from storyforge.domain.media import SubtitleCue


def _timestamp(seconds: float, separator: str) -> str:
    milliseconds = round(seconds * 1000)
    hours, remainder = divmod(milliseconds, 3_600_000)
    minutes, remainder = divmod(remainder, 60_000)
    whole_seconds, milliseconds = divmod(remainder, 1_000)
    return f"{hours:02d}:{minutes:02d}:{whole_seconds:02d}{separator}{milliseconds:03d}"


def write_srt(cues: list[SubtitleCue], path: Path) -> Path:
    blocks = [
        f"{index}\n{_timestamp(cue.start_seconds, ',')} --> "
        f"{_timestamp(cue.end_seconds, ',')}\n{cue.text}"
        for index, cue in enumerate(cues, start=1)
    ]
    path.write_text("\n\n".join(blocks) + "\n", encoding="utf-8")
    return path


def write_vtt(cues: list[SubtitleCue], path: Path) -> Path:
    blocks = [
        f"{_timestamp(cue.start_seconds, '.')} --> "
        f"{_timestamp(cue.end_seconds, '.')}\n{cue.text}"
        for cue in cues
    ]
    path.write_text("WEBVTT\n\n" + "\n\n".join(blocks) + "\n", encoding="utf-8")
    return path
