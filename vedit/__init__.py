"""vedit: a small ffmpeg editing toolkit.

Use it from the shell (`vedit --help`) or from Python:

    from vedit import ops
    ops.trim("in.mp4", "clip.mp4", start="0:05", end="0:12")
    ops.text("clip.mp4", "titled.mp4", text="Summer Sale", end=3, position="top")
"""

from . import ops
from .ffmpeg import Encoding, FFmpegError, MediaInfo, VeditError, probe, use_encoding
from .render import render

__version__ = "0.1.0"
__all__ = ["Encoding", "FFmpegError", "MediaInfo", "VeditError", "ops", "probe", "render", "use_encoding"]
