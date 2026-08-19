from storyforge.media.renderer import FFmpegRenderer


def test_ffmpeg_renderer_creates_video_with_audio_and_expected_duration(tmp_path) -> None:
    output = tmp_path / "preview.mp4"
    renderer = FFmpegRenderer()

    renderer.render_placeholder(output, duration_seconds=2, width=320, height=180)
    report = renderer.inspect(output)

    assert output.stat().st_size > 1_000
    assert report.has_video is True
    assert report.has_audio is True
    assert 1.8 <= report.duration_seconds <= 2.2
