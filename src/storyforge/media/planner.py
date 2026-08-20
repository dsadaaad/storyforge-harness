from __future__ import annotations

import re
from itertools import cycle

from storyforge.domain.media import (
    ProductionTimeline,
    Scene,
    Screenplay,
    Shot,
    TimelineClip,
    VisualMode,
)
from storyforge.domain.story import ManuscriptChapter


class ScreenplayAdapter:
    def from_chapters(self, title: str, chapters: list[ManuscriptChapter]) -> Screenplay:
        scenes: list[Scene] = []
        shot_sequence = 0
        for chapter in chapters:
            sentences = [
                sentence.strip()
                for sentence in re.split(r"[。！？!?]+", chapter.content)  # noqa: RUF001
                if sentence.strip()
            ]
            shots: list[Shot] = []
            for sentence in sentences or [chapter.title]:
                shot_sequence += 1
                shots.append(
                    Shot(
                        id=f"shot-{shot_sequence:04d}",
                        sequence=shot_sequence,
                        prompt=sentence,
                    )
                )
            scenes.append(
                Scene(
                    id=f"scene-{chapter.ordinal:04d}",
                    sequence=chapter.ordinal,
                    title=chapter.title,
                    summary=chapter.content[:200],
                    shots=shots,
                )
            )
        return Screenplay(title=title, scenes=scenes)


class TimelinePlanner:
    def plan(
        self,
        screenplay: Screenplay,
        mode: VisualMode,
        *,
        target_duration_seconds: int,
    ) -> ProductionTimeline:
        if target_duration_seconds <= 0:
            raise ValueError("target duration must be positive")
        shots = [shot for scene in screenplay.scenes for shot in scene.shots]
        clips: list[TimelineClip] = []
        elapsed = 0.0
        for index, shot in enumerate(cycle(shots)):
            remaining = target_duration_seconds - elapsed
            duration = min(shot.duration_seconds, remaining)
            treatment = self._treatment(mode, index)
            clips.append(
                TimelineClip(
                    id=f"clip-{index + 1:05d}",
                    shot_id=shot.id,
                    start_seconds=elapsed,
                    duration_seconds=duration,
                    treatment=treatment,
                    prompt=shot.prompt,
                )
            )
            elapsed += duration
            if elapsed >= target_duration_seconds:
                break
        return ProductionTimeline(mode=mode, clips=clips)

    @staticmethod
    def _treatment(mode: VisualMode, index: int) -> str:
        if mode is VisualMode.ANIME:
            return "generated-video" if index % 4 == 3 else "keyframe-pan"
        return "keyframe-pan" if index % 4 == 3 else "generated-video"
