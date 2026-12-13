import subprocess

import pytest

from vedit.ffmpeg import Encoding, use_encoding


def _ffmpeg(*args):
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *map(str, args)], check=True)


@pytest.fixture(scope="session")
def media(tmp_path_factory):
    """Small generated test files, made once per test run."""
    d = tmp_path_factory.mktemp("media")
    files = {
        "landscape": d / "landscape.mp4",  # 640x360, 30 fps, 4 s, with a 440 Hz tone
        "portrait": d / "portrait.mp4",    # 360x640, 25 fps, 3 s, no audio
        "logo": d / "logo.png",
        "music": d / "music.wav",          # 1.5 s, shorter than the videos so it has to loop
        "subs": d / "subs.srt",
    }
    _ffmpeg("-f", "lavfi", "-i", "testsrc2=s=640x360:r=30:d=4", "-f", "lavfi", "-i", "sine=f=440:d=4",
            "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest",
            files["landscape"])
    _ffmpeg("-f", "lavfi", "-i", "testsrc=s=360x640:r=25:d=3", "-c:v", "libx264", "-preset", "ultrafast",
            "-pix_fmt", "yuv420p", files["portrait"])
    _ffmpeg("-f", "lavfi", "-i", "color=c=red@0.5:s=100x50,format=rgba", "-frames:v", "1", files["logo"])
    _ffmpeg("-f", "lavfi", "-i", "sine=f=220:d=1.5", files["music"])
    files["subs"].write_text("1\n00:00:00,500 --> 00:00:02,000\nHello, world: it's [here]\n")
    return files


@pytest.fixture(autouse=True)
def fast_encoding():
    with use_encoding(Encoding(crf=30, preset="ultrafast")):
        yield
