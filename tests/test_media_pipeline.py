from storyforge.domain.media import VisualMode
from storyforge.domain.story import ManuscriptChapter
from storyforge.media.planner import ScreenplayAdapter, TimelinePlanner


def _screenplay():
    chapters = [
        ManuscriptChapter(
            ordinal=1,
            title="第一章 雨夜",
            content="林澈冲进车站。列车在身后爆炸。",
        ),
        ManuscriptChapter(
            ordinal=2,
            title="第二章 清晨",
            content="顾南在天台等他。城市恢复供电。",
        ),
    ]
    return ScreenplayAdapter().from_chapters("归航", chapters)


def test_screenplay_adapter_creates_scene_and_shot_contracts() -> None:
    screenplay = _screenplay()

    assert screenplay.title == "归航"
    assert len(screenplay.scenes) == 2
    assert screenplay.scenes[0].shots[0].prompt == "林澈冲进车站"
    assert screenplay.scenes[1].shots[-1].sequence == 4


def test_anime_timeline_fills_exact_target_with_mostly_keyframe_motion() -> None:
    timeline = TimelinePlanner().plan(
        _screenplay(), VisualMode.ANIME, target_duration_seconds=300
    )

    assert sum(clip.duration_seconds for clip in timeline.clips) == 300
    assert timeline.width == 1920
    assert timeline.height == 1080
    assert sum(clip.treatment == "keyframe-pan" for clip in timeline.clips) > sum(
        clip.treatment == "generated-video" for clip in timeline.clips
    )


def test_live_action_timeline_uses_generated_video_for_most_shots() -> None:
    timeline = TimelinePlanner().plan(
        _screenplay(), VisualMode.LIVE_ACTION, target_duration_seconds=300
    )

    assert sum(clip.duration_seconds for clip in timeline.clips) == 300
    assert sum(clip.treatment == "generated-video" for clip in timeline.clips) > sum(
        clip.treatment == "keyframe-pan" for clip in timeline.clips
    )
