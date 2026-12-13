"""Editing operations.

Every operation takes an input path and an output path first, then keyword
options, and returns the output path. The same functions back the command
line (``vedit <op> ...``) and the steps of an edit list (``vedit render``):
the CLI flags are generated from the keyword options and their docstrings.
"""

import functools
import os
import subprocess
import tempfile
from collections.abc import Callable
from dataclasses import replace as _replace
from pathlib import Path

from .ffmpeg import (
    MediaInfo, Time, VeditError, current_encoding, parse_time, probe, run, use_encoding,
)

OPS: dict[str, Callable] = {}

# Operations whose output is not a video, so they can only be the last step of a render.
TERMINAL_OPS = {"gif", "frames", "extract-audio"}


def op(func):
    OPS[func.__name__.rstrip("_").replace("_", "-")] = func
    return func


# ---------------------------------------------------------------------------
# Helpers


def _esc(value) -> str:
    """Escape a value for use as a filter option inside an ffmpeg filtergraph.

    Two levels apply: the option value (``\\ ' :``) and the graph (``\\ ' [ ] , ;``).
    """
    level1 = str(value).replace("\\", "\\\\").replace("'", "\\'").replace(":", "\\:")
    return "".join("\\" + ch if ch in "\\'[],;" else ch for ch in level1)


def _even(n: float) -> int:
    return max(2, int(round(n)) // 2 * 2)


def _enable(start, end) -> str | None:
    a, b = parse_time(start), parse_time(end)
    if a is None and b is None:
        return None
    if b is None:
        expr = f"gte(t,{a})"
    elif a is None:
        expr = f"lte(t,{b})"
    else:
        expr = f"between(t,{a},{b})"
    return f"enable={_esc(expr)}"


def _input(src) -> MediaInfo:
    info = probe(src)
    if not info.has_video:
        raise VeditError(f"{src} has no video stream")
    return info


def _prep(dst) -> None:
    Path(dst).parent.mkdir(parents=True, exist_ok=True)


def _simple(src, dst, *, vf=None, af=None, copy_video=False, copy_audio=False,
            input_args=(), output_args=(), info=None) -> Path:
    """Run a one-input edit with an optional video filter and audio filter."""
    info = info or _input(src)
    _prep(dst)
    enc = current_encoding()
    args = [*input_args, "-i", src]
    if vf:
        args += ["-vf", vf]
    if af and info.has_audio:
        args += ["-af", af]
    args += ["-c:v", "copy"] if copy_video else enc.video_args(dst)
    if info.has_audio:
        args += ["-c:a", "copy"] if copy_audio else enc.audio_args(dst)
    else:
        args += ["-an"]
    args += [*enc.container_args(dst), *output_args, dst]
    run(args)
    return Path(dst)


def _parse_range(value) -> tuple[float, float]:
    if isinstance(value, (list, tuple)) and len(value) == 2:
        a, b = value
    elif isinstance(value, str) and value.count("-") == 1:
        a, b = value.split("-")
    else:
        raise VeditError(f"not a time range: {value!r} (use START-END, e.g. 0:05-0:08)")
    a, b = parse_time(a), parse_time(b)
    if b <= a:
        raise VeditError(f"range end must be after its start: {value!r}")
    return a, b


@functools.cache
def _default_font() -> str | None:
    try:
        out = subprocess.run(["fc-match", "-f", "%{file}", "sans:bold"],
                             capture_output=True, text=True, timeout=10).stdout.strip()
        return out or None
    except (OSError, subprocess.SubprocessError):
        return None


@functools.cache
def _drawtext_has(option: str) -> bool:
    try:
        out = subprocess.run(["ffmpeg", "-hide_banner", "-h", "filter=drawtext"],
                             capture_output=True, text=True, timeout=10).stdout
    except (OSError, subprocess.SubprocessError):
        return False
    return f" {option} " in out


def _font_option(font) -> list[str]:
    font = font or _default_font()
    if not font:
        return []
    if Path(font).exists():
        return [f"fontfile={_esc(font)}"]
    return [f"font={_esc(font)}"]  # a font name resolved by fontconfig


def _xy(position: str, positions: dict, margin: int) -> tuple[str, str]:
    if position not in positions:
        raise VeditError(f"unknown position {position!r}; choose from: {', '.join(positions)}")
    x, y = positions[position]
    return x.format(m=margin), y.format(m=margin)


ASPECTS = {"16:9": (1920, 1080), "9:16": (1080, 1920), "1:1": (1080, 1080), "4:5": (1080, 1350),
           "4:3": (1440, 1080), "3:4": (1080, 1440), "21:9": (2560, 1080)}


def _target_size(aspect, width, height) -> tuple[int, int]:
    if width and height:
        return _even(width), _even(height)
    if not aspect:
        raise VeditError("give an aspect (e.g. 9:16) or both width and height")
    try:
        a, b = (float(x) for x in aspect.split(":"))
    except ValueError:
        raise VeditError(f"not an aspect ratio: {aspect!r} (use W:H, e.g. 9:16)") from None
    if width:
        return _even(width), _even(width * b / a)
    if height:
        return _even(height * a / b), _even(height)
    if aspect in ASPECTS:
        return ASPECTS[aspect]
    short = 1080
    return (_even(short * a / b), short) if a >= b else (short, _even(short * b / a))


# ---------------------------------------------------------------------------
# Cutting and joining


@op
def trim(src, dst, *, start: Time = "0", end: Time | None = None, duration: Time | None = None,
         copy: bool = False):
    """Keep one section of a video.

    Args:
        start: where the section starts (seconds or 1:05 style)
        end: where it ends; leave out to keep to the end
        duration: length of the section, instead of --end
        copy: skip re-encoding: instant and lossless, but cuts land on keyframes, not exact frames
    """
    s = parse_time(start) or 0.0
    if end is not None and duration is not None:
        raise VeditError("give either end or duration, not both")
    length = None
    if end is not None:
        length = parse_time(end) - s
        if length <= 0:
            raise VeditError(f"end ({end}) must be after start ({start})")
    elif duration is not None:
        length = parse_time(duration)
    out = ["-t", f"{length}"] if length else []
    if copy:
        _input(src)
        _prep(dst)
        run(["-ss", f"{s}", "-i", src, *out, "-c", "copy", "-avoid_negative_ts", "make_zero", dst])
        return Path(dst)
    return _simple(src, dst, input_args=["-ss", f"{s}"], output_args=out)


@op
def cut(src, dst, *, remove: list[str]):
    """Delete one or more sections and close the gaps.

    Args:
        remove: sections to delete as START-END, e.g. 0:05-0:08 12-14.5
    """
    ranges = [_parse_range(r) for r in remove]
    keep = _esc("not(" + "+".join(f"between(t,{a},{b})" for a, b in ranges) + ")")
    return _simple(src, dst, vf=f"select={keep},setpts=N/FRAME_RATE/TB",
                   af=f"aselect={keep},asetpts=N/SR/TB")


@op
def concat(srcs, dst, *, width: int | None = None, height: int | None = None, fps: float | None = None,
           transition: float = 0.0):
    """Join clips end to end. Clips of other sizes are letterboxed to match.

    Args:
        width: output width (default: the first clip's)
        height: output height (default: the first clip's)
        fps: output frame rate (default: the first clip's)
        transition: crossfade length in seconds between clips (0 = hard cut)
    """
    if not srcs:
        raise VeditError("concat needs at least one input")
    infos = [_input(s) for s in srcs]
    w, h = _even(width or infos[0].width), _even(height or infos[0].height)
    rate = fps or infos[0].fps or 30
    n = len(srcs)
    if transition > 0 and n > 1 and transition >= min(i.duration for i in infos):
        raise VeditError("transition must be shorter than every clip")

    args: list = []
    for s in srcs:
        args += ["-i", s]
    audio_in = []
    extra = n
    for i, info in enumerate(infos):
        if info.has_audio:
            audio_in.append(f"{i}:a")
        else:  # give silent clips a silent track so the audio stays in sync
            args += ["-f", "lavfi", "-t", f"{info.duration}", "-i", "anullsrc=r=48000:cl=stereo"]
            audio_in.append(f"{extra}:a")
            extra += 1

    graph = []
    for i in range(n):
        graph.append(f"[{i}:v]scale={w}:{h}:force_original_aspect_ratio=decrease,"
                     f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1,fps={rate},format=yuv420p[v{i}]")
        graph.append(f"[{audio_in[i]}]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo[a{i}]")
    if transition > 0 and n > 1:
        v, a, offset = "v0", "a0", 0.0
        for i in range(1, n):
            offset += infos[i - 1].duration - transition
            graph.append(f"[{v}][v{i}]xfade=transition=fade:duration={transition}:offset={offset:.3f}[xv{i}]")
            graph.append(f"[{a}][a{i}]acrossfade=d={transition}[xa{i}]")
            v, a = f"xv{i}", f"xa{i}"
        graph[-2] = graph[-2].rsplit("[", 1)[0] + "[vout]"
        graph[-1] = graph[-1].rsplit("[", 1)[0] + "[aout]"
    else:
        graph.append("".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[vout][aout]")

    enc = current_encoding()
    _prep(dst)
    run([*args, "-filter_complex", ";".join(graph), "-map", "[vout]", "-map", "[aout]",
         *enc.video_args(dst), *enc.audio_args(dst), *enc.container_args(dst), dst])
    return Path(dst)


# ---------------------------------------------------------------------------
# Framing


@op
def fit(src, dst, *, aspect: str | None = None, width: int | None = None, height: int | None = None,
        mode: str = "pad", color: str = "black"):
    """Resize to a new size or aspect ratio, e.g. 16:9 footage to 9:16 for Reels.

    Args:
        aspect: target ratio such as 9:16, 16:9, 1:1, 4:5 (presets give 1080p sizes)
        width: target width in pixels
        height: target height in pixels
        mode: pad (bars), blur (blurred copy behind), crop (fill and cut edges) or stretch
        color: bar colour for pad mode
    """
    w, h = _target_size(aspect, width, height)
    if mode == "pad":
        vf = f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color={_esc(color)}"
    elif mode == "crop":
        vf = f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}"
    elif mode == "stretch":
        vf = f"scale={w}:{h}"
    elif mode == "blur":
        vf = (f"split[bg][fg];[bg]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},"
              f"gblur=sigma=30[back];[fg]scale={w}:{h}:force_original_aspect_ratio=decrease[front];"
              f"[back][front]overlay=(W-w)/2:(H-h)/2")
    else:
        raise VeditError(f"unknown mode {mode!r}; choose pad, blur, crop or stretch")
    return _simple(src, dst, vf=vf + ",setsar=1")


@op
def crop(src, dst, *, width: int, height: int, x: int | None = None, y: int | None = None):
    """Cut out a rectangle of the picture (centred unless x/y are given).

    Args:
        width: width of the kept area in pixels
        height: height of the kept area in pixels
        x: left edge of the kept area (default: centred)
        y: top edge of the kept area (default: centred)
    """
    pos = f":{x if x is not None else '(iw-ow)/2'}:{y if y is not None else '(ih-oh)/2'}"
    return _simple(src, dst, vf=f"crop={_even(width)}:{_even(height)}{pos}")


@op
def rotate(src, dst, *, degrees: int = 90):
    """Rotate the picture clockwise.

    Args:
        degrees: 90, 180 or 270
    """
    filters = {90: "transpose=1", 180: "hflip,vflip", 270: "transpose=2", -90: "transpose=2"}
    if degrees not in filters:
        raise VeditError("degrees must be 90, 180 or 270")
    return _simple(src, dst, vf=filters[degrees])


@op
def flip(src, dst, *, direction: str = "horizontal"):
    """Mirror the picture.

    Args:
        direction: horizontal (left-right) or vertical (upside down)
    """
    filters = {"horizontal": "hflip", "vertical": "vflip"}
    if direction not in filters:
        raise VeditError("direction must be horizontal or vertical")
    return _simple(src, dst, vf=filters[direction])


# ---------------------------------------------------------------------------
# Time


def _atempo(factor: float) -> str:
    parts = []
    while factor > 2.0:
        parts.append("atempo=2.0")
        factor /= 2.0
    while factor < 0.5:
        parts.append("atempo=0.5")
        factor /= 0.5
    parts.append(f"atempo={factor:.6f}")
    return ",".join(parts)


@op
def speed(src, dst, *, factor: float):
    """Speed up or slow down video and audio (audio keeps its pitch).

    Args:
        factor: 2 = twice as fast, 0.5 = half speed
    """
    if factor <= 0:
        raise VeditError("factor must be greater than 0")
    return _simple(src, dst, vf=f"setpts=PTS/{factor}", af=_atempo(factor))


@op
def reverse(src, dst):
    """Play the clip backwards. Loads the whole clip into memory: use on short clips."""
    return _simple(src, dst, vf="reverse", af="areverse")


@op
def fade(src, dst, *, fade_in: float = 0.5, fade_out: float = 0.5, color: str = "black"):
    """Fade picture and sound in at the start and out at the end.

    Args:
        fade_in: fade-in length in seconds (0 = none)
        fade_out: fade-out length in seconds (0 = none)
        color: colour to fade from and to
    """
    info = _input(src)
    vf, af = [], []
    if fade_in > 0:
        vf.append(f"fade=t=in:st=0:d={fade_in}:color={_esc(color)}")
        af.append(f"afade=t=in:st=0:d={fade_in}")
    if fade_out > 0:
        st = max(0.0, info.duration - fade_out)
        vf.append(f"fade=t=out:st={st:.3f}:d={fade_out}:color={_esc(color)}")
        af.append(f"afade=t=out:st={st:.3f}:d={fade_out}")
    return _simple(src, dst, vf=",".join(vf) or "null", af=",".join(af) or None, info=info)


# ---------------------------------------------------------------------------
# Text, images and subtitles


_TEXT_POSITIONS = {
    "center": ("(w-text_w)/2", "(h-text_h)/2"),
    "top": ("(w-text_w)/2", "{m}"),
    "bottom": ("(w-text_w)/2", "h-text_h-{m}"),
    "top-left": ("{m}", "{m}"),
    "top-right": ("w-text_w-{m}", "{m}"),
    "bottom-left": ("{m}", "h-text_h-{m}"),
    "bottom-right": ("w-text_w-{m}", "h-text_h-{m}"),
}

_IMAGE_POSITIONS = {
    "center": ("(W-w)/2", "(H-h)/2"),
    "top": ("(W-w)/2", "{m}"),
    "bottom": ("(W-w)/2", "H-h-{m}"),
    "top-left": ("{m}", "{m}"),
    "top-right": ("W-w-{m}", "{m}"),
    "bottom-left": ("{m}", "H-h-{m}"),
    "bottom-right": ("W-w-{m}", "H-h-{m}"),
}


@op
def text(src, dst, *, text: str, start: Time | None = None, end: Time | None = None,
         position: str = "bottom", size: int | None = None, color: str = "white", box: bool = True,
         box_color: str = "black@0.55", font: str | None = None):
    """Draw a title or caption on the video.

    Args:
        text: the words to show; \\n starts a new line
        start: when the text appears (default: from the start)
        end: when it disappears (default: to the end)
        position: center, top, bottom, top-left, top-right, bottom-left or bottom-right
        size: font size in pixels (default: 1/14 of the frame's shorter side, smaller if a line would not fit)
        color: text colour (name or #RRGGBB)
        box: draw a translucent box behind the text (--no-box for an outline instead)
        box_color: box colour, with @opacity
        font: a font file path or font name (default: the system bold sans)
    """
    info = _input(src)
    text = text.replace("\\n", "\n")
    if not size:
        # 1/14 of the shorter side, shrunk so the longest line fits in 90% of the width.
        longest = max(len(line) for line in text.splitlines() or [""]) or 1
        size = max(12, round(min(info.height / 14, info.width / 14, info.width * 0.9 / (0.6 * longest))))
    x, y = _xy(position, _TEXT_POSITIONS, round(min(info.width, info.height) * 0.06))
    opts = [f"text={_esc(text)}", "expansion=none", *_font_option(font),
            f"fontsize={size}", f"fontcolor={_esc(color)}", f"line_spacing={round(size * 0.2)}",
            f"x={x}", f"y={y}"]
    if _drawtext_has("text_align"):  # ffmpeg 6.1+: centre or right-align every line, not just the block
        align = "right" if position.endswith("right") else "left" if position.endswith("left") else "center"
        opts.append(f"text_align={align}")
    if box:
        opts += ["box=1", f"boxcolor={_esc(box_color)}", f"boxborderw={max(2, round(size * 0.35))}"]
    else:
        opts += [f"borderw={max(1, round(size / 18))}", "bordercolor=black"]
    if enable := _enable(start, end):
        opts.append(enable)
    return _simple(src, dst, vf="drawtext=" + ":".join(opts), copy_audio=True, info=info)


@op
def overlay(src, dst, *, image: str, position: str = "top-right", scale: float = 0.15, opacity: float = 1.0,
            start: Time | None = None, end: Time | None = None, margin: float = 0.04):
    """Put an image (a logo or watermark, PNG transparency kept) on top of the video.

    Args:
        image: path to the image
        position: center, top, bottom, top-left, top-right, bottom-left or bottom-right
        scale: image width as a fraction of the video width
        opacity: 0 (invisible) to 1 (solid)
        start: when the image appears (default: from the start)
        end: when it disappears (default: to the end)
        margin: gap from the edges as a fraction of the video height
    """
    info = _input(src)
    probe(image)
    x, y = _xy(position, _IMAGE_POSITIONS, round(info.height * margin))
    enable = _enable(start, end)
    graph = (f"[1:v]scale={_even(info.width * scale)}:-1,format=rgba,colorchannelmixer=aa={opacity}[logo];"
             f"[0:v][logo]overlay=x={x}:y={y}" + (f":{enable}" if enable else "") + "[v]")
    enc = current_encoding()
    _prep(dst)
    run(["-i", src, "-i", image, "-filter_complex", graph, "-map", "[v]", "-map", "0:a?",
         *enc.video_args(dst), "-c:a", "copy", *enc.container_args(dst), dst])
    return Path(dst)


@op
def subtitles(src, dst, *, file: str, style: str | None = None):
    """Burn subtitles (.srt, .ass or .vtt) into the picture.

    Args:
        file: the subtitle file
        style: ASS style overrides, e.g. "FontSize=24,Outline=2,MarginV=40"
    """
    probe(src)
    if not Path(file).exists():
        raise VeditError(f"file not found: {file}")
    vf = f"subtitles=filename={_esc(file)}" + (f":force_style={_esc(style)}" if style else "")
    return _simple(src, dst, vf=vf, copy_audio=True)


# ---------------------------------------------------------------------------
# Audio


@op
def volume(src, dst, *, db: float):
    """Make the audio louder or quieter.

    Args:
        db: change in decibels: 6 is about twice as loud, -6 about half
    """
    return _simple(src, dst, af=f"volume={db}dB", copy_video=True)


@op
def mute(src, dst):
    """Remove the audio track."""
    _input(src)
    _prep(dst)
    run(["-i", src, "-c:v", "copy", "-an", dst])
    return Path(dst)


@op
def music(src, dst, *, audio: str, volume_db: float = -12.0, replace: bool = False, fade_out: float = 2.0):
    """Add background music, looped or cut to the video's length.

    Args:
        audio: the music file
        volume_db: music level in decibels (negative keeps it under speech)
        replace: drop the original sound instead of mixing the music under it
        fade_out: fade the music out over the last N seconds
    """
    info = _input(src)
    probe(audio)
    chain = f"[1:a]volume={volume_db}dB,atrim=0:{info.duration:.3f},asetpts=PTS-STARTPTS"
    if fade_out > 0:
        chain += f",afade=t=out:st={max(0.0, info.duration - fade_out):.3f}:d={fade_out}"
    if replace or not info.has_audio:
        graph = chain + "[a]"
    else:
        graph = chain + "[m];[0:a][m]amix=inputs=2:duration=first:normalize=0[a]"
    enc = current_encoding()
    _prep(dst)
    run(["-i", src, "-stream_loop", "-1", "-i", audio, "-filter_complex", graph, "-map", "0:v", "-map", "[a]",
         "-c:v", "copy", *enc.audio_args(dst), *enc.container_args(dst), dst])
    return Path(dst)


@op
def normalize(src, dst, *, lufs: float = -14.0):
    """Even out loudness to a target (EBU R128).

    Args:
        lufs: target loudness: -14 suits YouTube, Spotify and most social apps; -23 is broadcast
    """
    if not probe(src).has_audio:
        raise VeditError(f"{src} has no audio to normalize")
    return _simple(src, dst, af=f"loudnorm=I={lufs}:TP=-1.5:LRA=11,aresample=48000", copy_video=True)


_AUDIO_CODECS = {
    ".mp3": ["-c:a", "libmp3lame", "-q:a", "2"],
    ".wav": ["-c:a", "pcm_s16le"],
    ".flac": ["-c:a", "flac"],
    ".m4a": ["-c:a", "aac", "-b:a", "192k"],
    ".aac": ["-c:a", "aac", "-b:a", "192k"],
    ".ogg": ["-c:a", "libopus", "-b:a", "160k"],
    ".opus": ["-c:a", "libopus", "-b:a", "160k"],
}


@op
def extract_audio(src, dst):
    """Save the soundtrack as an audio file (.mp3, .wav, .m4a, .flac or .ogg)."""
    ext = Path(dst).suffix.lower()
    if ext not in _AUDIO_CODECS:
        raise VeditError(f"unsupported audio format {ext!r}; use one of {', '.join(_AUDIO_CODECS)}")
    if not probe(src).has_audio:
        raise VeditError(f"{src} has no audio")
    _prep(dst)
    run(["-i", src, "-vn", *_AUDIO_CODECS[ext], dst])
    return Path(dst)


# ---------------------------------------------------------------------------
# Export


@op
def gif(src, dst, *, fps: int = 12, width: int = 480, start: Time | None = None, duration: Time | None = None):
    """Make an animated GIF with an optimised colour palette.

    Args:
        fps: frames per second (lower = smaller file)
        width: width in pixels
        start: where to start (default: the beginning)
        duration: how many seconds to include (default: all)
    """
    _input(src)
    _prep(dst)
    pre = ["-ss", f"{parse_time(start)}"] if start is not None else []
    post = ["-t", f"{parse_time(duration)}"] if duration is not None else []
    vf = (f"fps={fps},scale={width}:-1:flags=lanczos,split[a][b];"
          f"[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4")
    run([*pre, "-i", src, *post, "-vf", vf, "-loop", "0", dst])
    return Path(dst)


@op
def frames(src, dst, *, every: float | None = None, at: list[str] | None = None, count: int | None = None):
    """Save still frames as JPEGs into a folder (thumbnails, contact sheets, checking an edit).

    Args:
        every: one frame every N seconds
        at: frames at these times, e.g. 0:01 0:05.5 12
        count: this many frames spread evenly across the video (default: 6)
    """
    info = _input(src)
    out = Path(dst)
    out.mkdir(parents=True, exist_ok=True)
    if sum(x is not None for x in (every, at, count)) > 1:
        raise VeditError("give only one of every, at or count")
    if every is not None:
        if every <= 0:
            raise VeditError("every must be greater than 0")
        run(["-i", src, "-vf", f"fps=1/{every}", "-q:v", "2", out / "frame_%04d.jpg"])
        return out
    if at is not None:
        times = [parse_time(t) for t in at]
    else:
        n = count or 6
        times = [info.duration * (i + 0.5) / n for i in range(n)]
    for i, t in enumerate(times, 1):
        run(["-ss", f"{t:.3f}", "-i", src, "-frames:v", "1", "-q:v", "2", out / f"frame_{i:03d}_{t:.2f}s.jpg"])
    return out


@op
def compress(src, dst, *, target_mb: float | None = None, crf: int = 28, max_width: int | None = None):
    """Make the file smaller, by quality level or to fit a size limit.

    Args:
        target_mb: aim for this file size in megabytes (two-pass encode); overrides --crf
        crf: quality when no target size is given: 18 near-lossless, 23 good, 28 small, 32 tiny
        max_width: also scale down to at most this width
    """
    info = _input(src)
    vf = f"scale=w={_esc(f'trunc(min(iw,{max_width})/2)*2')}:h=-2" if max_width else None
    enc = current_encoding()
    if target_mb is None:
        with use_encoding(_replace(enc, crf=crf, audio_bitrate="128k")):
            return _simple(src, dst, vf=vf, info=info)
    audio_kbps = 128 if info.has_audio else 0
    video_kbps = int(target_mb * 8000 / info.duration * 0.97) - audio_kbps
    if video_kbps < 50:
        raise VeditError(f"{target_mb} MB is too small for {info.duration:.0f}s of video")
    _prep(dst)
    with tempfile.TemporaryDirectory(prefix="vedit-") as tmp:
        common = ["-i", src, *(["-vf", vf] if vf else []), "-c:v", "libx264", "-preset", enc.preset,
                  "-b:v", f"{video_kbps}k", "-pix_fmt", "yuv420p", "-passlogfile", str(Path(tmp) / "pass")]
        run([*common, "-pass", "1", "-an", "-f", "null", os.devnull])
        audio = ["-c:a", "aac", "-b:a", "128k"] if info.has_audio else ["-an"]
        run([*common, "-pass", "2", *audio, "-movflags", "+faststart", dst])
    return Path(dst)


@op
def convert(src, dst):
    """Re-encode to the format of the output name (.mp4, .mov, .mkv or .webm)."""
    return _simple(src, dst)
