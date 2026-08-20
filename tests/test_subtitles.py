from storyforge.domain.media import SubtitleCue
from storyforge.media.subtitles import write_srt, write_vtt


def test_subtitle_export_uses_standard_timecodes(tmp_path) -> None:
    cues = [
        SubtitleCue(start_seconds=0, end_seconds=2.5, text="我们出发。"),
        SubtitleCue(start_seconds=62.25, end_seconds=65, text="信标亮了。"),
    ]

    srt = write_srt(cues, tmp_path / "episode.srt")
    vtt = write_vtt(cues, tmp_path / "episode.vtt")

    assert "00:01:02,250 --> 00:01:05,000" in srt.read_text(encoding="utf-8")
    assert vtt.read_text(encoding="utf-8").startswith("WEBVTT\n\n")
    assert "00:01:02.250 --> 00:01:05.000" in vtt.read_text(encoding="utf-8")
