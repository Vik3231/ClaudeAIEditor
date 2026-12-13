import pytest

from vedit import ops
from vedit.ffmpeg import VeditError, parse_time, probe


def close(a, b, tol=0.15):
    return abs(a - b) <= tol


@pytest.mark.parametrize("value,expected", [
    (12, 12.0), ("12.5", 12.5), ("12.5s", 12.5), ("1:05", 65.0), ("1:02:03.5", 3723.5), (None, None),
])
def test_parse_time(value, expected):
    assert parse_time(value) == expected


@pytest.mark.parametrize("value", ["abc", "1:2:3:4", "-5", "1,5"])
def test_parse_time_rejects(value):
    with pytest.raises(VeditError):
        parse_time(value)


def test_escape_handles_filtergraph_specials():
    assert ops._esc("a:b") == r"a\\:b"
    assert ops._esc("one, two") == r"one\, two"
    assert ops._esc("it's") == r"it\\\'s"


def test_trim_end_and_duration(media, tmp_path):
    out = ops.trim(media["landscape"], tmp_path / "a.mp4", start="0:01", end="0:03")
    assert close(probe(out).duration, 2.0)
    out = ops.trim(media["landscape"], tmp_path / "b.mp4", start=1, duration=1.5)
    assert close(probe(out).duration, 1.5)


def test_trim_copy(media, tmp_path):
    out = ops.trim(media["landscape"], tmp_path / "c.mp4", start=0, end=2, copy=True)
    assert probe(out).duration <= 2.2


def test_trim_rejects_end_before_start(media, tmp_path):
    with pytest.raises(VeditError):
        ops.trim(media["landscape"], tmp_path / "x.mp4", start=3, end=1)


def test_cut_removes_sections(media, tmp_path):
    out = ops.cut(media["landscape"], tmp_path / "cut.mp4", remove=["0:00.5-0:01.5", "2.5-3"])
    info = probe(out)
    assert close(info.duration, 2.5, 0.2) and info.has_audio


def test_concat_mixed_sizes_and_silent_clip(media, tmp_path):
    out = ops.concat([media["landscape"], media["portrait"]], tmp_path / "joined.mp4")
    info = probe(out)
    assert (info.width, info.height) == (640, 360)
    assert close(info.duration, 7.0, 0.25) and info.has_audio


def test_concat_with_crossfade(media, tmp_path):
    out = ops.concat([media["landscape"], media["landscape"]], tmp_path / "x.mp4", transition=1)
    assert close(probe(out).duration, 7.0, 0.25)


@pytest.mark.parametrize("mode", ["pad", "crop", "blur", "stretch"])
def test_fit_vertical(media, tmp_path, mode):
    out = ops.fit(media["landscape"], tmp_path / f"{mode}.mp4", aspect="9:16", mode=mode)
    info = probe(out)
    assert (info.width, info.height) == (1080, 1920)


def test_fit_with_width(media, tmp_path):
    info = probe(ops.fit(media["landscape"], tmp_path / "sq.mp4", aspect="1:1", width=500))
    assert (info.width, info.height) == (500, 500)


def test_crop_rotate_flip(media, tmp_path):
    assert (probe(ops.crop(media["landscape"], tmp_path / "c.mp4", width=200, height=100)).width) == 200
    r = probe(ops.rotate(media["landscape"], tmp_path / "r.mp4", degrees=90))
    assert (r.width, r.height) == (360, 640)
    assert probe(ops.flip(media["landscape"], tmp_path / "f.mp4")).width == 640


def test_speed(media, tmp_path):
    assert close(probe(ops.speed(media["landscape"], tmp_path / "fast.mp4", factor=2)).duration, 2.0)
    assert close(probe(ops.speed(media["landscape"], tmp_path / "slow.mp4", factor=0.25)).duration, 16.0, 0.3)


def test_reverse_and_fade(media, tmp_path):
    assert close(probe(ops.reverse(media["landscape"], tmp_path / "rev.mp4")).duration, 4.0)
    assert close(probe(ops.fade(media["landscape"], tmp_path / "fade.mp4", fade_in=1, fade_out=1)).duration, 4.0)


def test_text_with_special_characters(media, tmp_path):
    out = ops.text(media["landscape"], tmp_path / "t.mp4", text="50% off: it's [today], \\n only!",
                   start=0.5, end="0:02", position="top-left")
    assert probe(out).has_audio


def test_text_bad_position(media, tmp_path):
    with pytest.raises(VeditError, match="position"):
        ops.text(media["landscape"], tmp_path / "t.mp4", text="hi", position="middle")


def test_overlay(media, tmp_path):
    out = ops.overlay(media["landscape"], tmp_path / "o.mp4", image=media["logo"], opacity=0.7, start=1)
    info = probe(out)
    assert info.width == 640 and info.has_audio


def test_subtitles(media, tmp_path):
    out = ops.subtitles(media["landscape"], tmp_path / "s.mp4", file=media["subs"], style="FontSize=20,Outline=2")
    assert close(probe(out).duration, 4.0)


def test_audio_ops(media, tmp_path):
    assert probe(ops.volume(media["landscape"], tmp_path / "v.mp4", db=-6)).has_audio
    assert not probe(ops.mute(media["landscape"], tmp_path / "m.mp4")).has_audio
    assert probe(ops.normalize(media["landscape"], tmp_path / "n.mp4")).has_audio
    mp3 = probe(ops.extract_audio(media["landscape"], tmp_path / "a.mp3"))
    assert mp3.audio_codec == "mp3" and not mp3.has_video


def test_music_loops_to_video_length(media, tmp_path):
    out = probe(ops.music(media["portrait"], tmp_path / "m.mp4", audio=media["music"]))
    assert out.has_audio and close(out.duration, 3.0)
    out = probe(ops.music(media["landscape"], tmp_path / "m2.mp4", audio=media["music"], replace=True))
    assert close(out.duration, 4.0)


def test_normalize_needs_audio(media, tmp_path):
    with pytest.raises(VeditError):
        ops.normalize(media["portrait"], tmp_path / "n.mp4")


def test_gif_and_frames(media, tmp_path):
    g = ops.gif(media["landscape"], tmp_path / "a.gif", width=200, duration=1)
    assert probe(g).width == 200
    assert len(list(ops.frames(media["landscape"], tmp_path / "f1", count=3).glob("*.jpg"))) == 3
    assert len(list(ops.frames(media["landscape"], tmp_path / "f2", at=["0:01", 2.5]).glob("*.jpg"))) == 2
    assert len(list(ops.frames(media["landscape"], tmp_path / "f3", every=1).glob("*.jpg"))) >= 4


def test_compress(media, tmp_path):
    small = ops.compress(media["landscape"], tmp_path / "c.mp4", crf=35, max_width=320)
    assert probe(small).width == 320
    sized = probe(ops.compress(media["landscape"], tmp_path / "t.mp4", target_mb=0.3))
    assert sized.size_bytes < 0.3 * 1_000_000 * 1.15


def test_convert_webm(media, tmp_path):
    info = probe(ops.convert(media["landscape"], tmp_path / "x.webm"))
    assert info.video_codec == "vp9" and info.audio_codec == "opus"


def test_missing_input(tmp_path):
    with pytest.raises(VeditError, match="not found"):
        ops.trim(tmp_path / "nope.mp4", tmp_path / "x.mp4", start=0)
