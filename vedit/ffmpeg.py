"""Thin wrappers around the ffmpeg and ffprobe binaries."""

import json
import re
import shlex
import shutil
import subprocess
import sys
from contextlib import contextmanager
from dataclasses import dataclass, replace
from pathlib import Path
from typing import NewType

# A time value: seconds ("12.5") or a clock string ("1:05", "0:01:05.250").
Time = NewType("Time", str)


class VeditError(Exception):
    """A problem with the requested edit (bad option, missing file, ...)."""


class FFmpegError(VeditError):
    """ffmpeg or ffprobe failed or is not installed."""


VERBOSE = False  # when True, every ffmpeg command is printed to stderr


def _binary(name: str) -> str:
    path = shutil.which(name)
    if not path:
        raise FFmpegError(f"{name} not found on PATH. Install ffmpeg: https://ffmpeg.org/download.html")
    return path


def run(args) -> None:
    """Run ffmpeg with the given arguments (overwrites outputs, quiet unless it fails)."""
    cmd = [_binary("ffmpeg"), "-hide_banner", "-nostdin", "-y", "-loglevel", "error", *map(str, args)]
    if VERBOSE:
        print("$ " + shlex.join(cmd), file=sys.stderr)
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise FFmpegError(
            f"ffmpeg failed (exit {proc.returncode}):\n{proc.stderr.strip()}\ncommand: {shlex.join(cmd)}"
        )


# ---------------------------------------------------------------------------
# Probing


@dataclass(frozen=True)
class MediaInfo:
    path: str
    duration: float
    width: int | None
    height: int | None
    fps: float | None
    has_video: bool
    has_audio: bool
    video_codec: str | None
    audio_codec: str | None
    size_bytes: int | None

    def summary(self) -> str:
        lines = [f"file:      {self.path}", f"duration:  {fmt_time(self.duration)} ({self.duration:.3f}s)"]
        if self.has_video:
            lines.append(f"video:     {self.width}x{self.height} @ {self.fps:g} fps ({self.video_codec})")
        else:
            lines.append("video:     none")
        lines.append(f"audio:     {self.audio_codec}" if self.has_audio else "audio:     none")
        if self.size_bytes is not None:
            lines.append(f"size:      {self.size_bytes / 1_000_000:.2f} MB")
        return "\n".join(lines)


def _rate(value: str | None) -> float | None:
    if not value or value in ("0/0", "0"):
        return None
    if "/" in value:
        num, den = value.split("/")
        return round(float(num) / float(den), 3) if float(den) else None
    return float(value)


def probe(path) -> MediaInfo:
    """Return duration, size, frame rate and stream info for a media file."""
    if not Path(path).exists():
        raise VeditError(f"file not found: {path}")
    cmd = [_binary("ffprobe"), "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(path)]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise FFmpegError(f"ffprobe could not read {path}:\n{proc.stderr.strip()}")
    data = json.loads(proc.stdout)
    streams = data.get("streams", [])
    video = next(
        (s for s in streams if s.get("codec_type") == "video" and not s.get("disposition", {}).get("attached_pic")),
        None,
    )
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    fmt = data.get("format", {})
    duration = fmt.get("duration") or (video or audio or {}).get("duration") or 0
    size = fmt.get("size")
    return MediaInfo(
        path=str(path),
        duration=float(duration),
        width=int(video["width"]) if video else None,
        height=int(video["height"]) if video else None,
        fps=(_rate(video.get("avg_frame_rate")) or _rate(video.get("r_frame_rate"))) if video else None,
        has_video=video is not None,
        has_audio=audio is not None,
        video_codec=video.get("codec_name") if video else None,
        audio_codec=audio.get("codec_name") if audio else None,
        size_bytes=int(size) if size else None,
    )


# ---------------------------------------------------------------------------
# Times


def parse_time(value) -> float | None:
    """Parse 12, 12.5, "12.5", "12.5s", "1:05", "1:02:03.5" into seconds."""
    if value is None:
        return None
    if isinstance(value, (int, float)):
        if value < 0:
            raise VeditError(f"time must not be negative: {value}")
        return float(value)
    text = str(value).strip().removesuffix("s")
    if not re.fullmatch(r"\d+(\.\d+)?|(\d+:){1,2}\d+(\.\d+)?", text):
        raise VeditError(f"not a valid time: {value!r} (use seconds like 12.5 or a clock like 1:05)")
    seconds = 0.0
    for part in text.split(":"):
        seconds = seconds * 60 + float(part)
    return seconds


def fmt_time(seconds: float) -> str:
    minutes, sec = divmod(seconds, 60)
    hours, minutes = divmod(int(minutes), 60)
    return f"{hours}:{minutes:02d}:{sec:06.3f}"


# ---------------------------------------------------------------------------
# Output encoding


@dataclass(frozen=True)
class Encoding:
    """Codec settings for re-encoded outputs. Lower crf = higher quality, bigger file."""

    crf: int = 20
    preset: str = "medium"
    audio_bitrate: str = "192k"

    def video_args(self, dst) -> list[str]:
        if Path(dst).suffix.lower() == ".webm":
            return ["-c:v", "libvpx-vp9", "-crf", str(min(63, self.crf + 12)), "-b:v", "0", "-row-mt", "1"]
        return ["-c:v", "libx264", "-preset", self.preset, "-crf", str(self.crf), "-pix_fmt", "yuv420p"]

    def audio_args(self, dst) -> list[str]:
        if Path(dst).suffix.lower() == ".webm":
            return ["-c:a", "libopus", "-b:a", "128k"]
        return ["-c:a", "aac", "-b:a", self.audio_bitrate]

    def container_args(self, dst) -> list[str]:
        if Path(dst).suffix.lower() in (".mp4", ".mov", ".m4v", ".m4a"):
            return ["-movflags", "+faststart"]
        return []


# Used for files that are only steps on the way to the final output.
INTERMEDIATE = Encoding(crf=12, preset="veryfast", audio_bitrate="320k")

_encoding = Encoding()


def current_encoding() -> Encoding:
    return _encoding


def set_encoding(enc: Encoding) -> None:
    global _encoding
    _encoding = enc


@contextmanager
def use_encoding(enc: Encoding):
    previous = _encoding
    set_encoding(enc)
    try:
        yield enc
    finally:
        set_encoding(previous)


__all__ = [
    "Encoding", "FFmpegError", "INTERMEDIATE", "MediaInfo", "Time", "VeditError", "current_encoding",
    "fmt_time", "parse_time", "probe", "replace", "run", "set_encoding", "use_encoding",
]
