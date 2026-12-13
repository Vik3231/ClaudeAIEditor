"""Render an edit list: a TOML file describing clips and the steps to apply.

    output = "out/promo.mp4"

    [settings]          # optional: quality of the final file
    crf = 20
    preset = "medium"

    [[clips]]           # one or more clips, joined in order
    src = "footage/a.mp4"
    start = "0:05"
    end = "0:12"

    [timeline]          # optional: how clips are joined
    transition = 0.5

    [[steps]]           # edits applied in order to the joined video
    op = "fit"
    aspect = "9:16"

Instead of [[clips]] you can give a single `input = "file.mp4"`.
Relative paths are read from the edit list's own folder.
"""

import inspect
import tempfile
import tomllib
from pathlib import Path

from .ffmpeg import INTERMEDIATE, Encoding, VeditError, current_encoding, use_encoding
from .ops import OPS, TERMINAL_OPS, concat, convert, trim

PATH_OPTIONS = {"image", "audio", "file"}
CLIP_KEYS = {"src", "start", "end", "duration"}
TIMELINE_KEYS = {"width", "height", "fps", "transition"}
SETTINGS_KEYS = {"crf", "preset", "audio_bitrate"}


def _check_keys(where: str, given: dict, allowed: set) -> None:
    unknown = set(given) - allowed
    if unknown:
        raise VeditError(f"{where}: unknown option(s) {', '.join(sorted(unknown))}; "
                         f"valid: {', '.join(sorted(allowed))}")


def load(path) -> dict:
    try:
        with open(path, "rb") as f:
            return tomllib.load(f)
    except FileNotFoundError:
        raise VeditError(f"edit list not found: {path}") from None
    except tomllib.TOMLDecodeError as e:
        raise VeditError(f"{path} is not valid TOML: {e}") from None


def _validate_step(i: int, step: dict, last: bool) -> tuple[str, dict]:
    step = dict(step)
    name = step.pop("op", None)
    where = f"step {i + 1}" + (f" ({name})" if name else "")
    if name not in OPS:
        raise VeditError(f"{where}: unknown op; choose from: {', '.join(sorted(OPS))}")
    if name == "concat":
        raise VeditError(f"{where}: join clips with [[clips]] instead of a concat step")
    if name in TERMINAL_OPS and not last:
        raise VeditError(f"{where}: {name} does not output a video, so it must be the last step")
    params = list(inspect.signature(OPS[name]).parameters.values())[2:]
    _check_keys(where, step, {p.name for p in params})
    missing = [p.name for p in params if p.default is inspect.Parameter.empty and p.name not in step]
    if missing:
        raise VeditError(f"{where}: missing required option(s): {', '.join(missing)}")
    return name, step


def render(path, output=None) -> Path:
    """Render the edit list at `path`. Returns the output path."""
    path = Path(path)
    spec = load(path)
    base = path.parent

    def resolve(p) -> str:
        p = Path(p).expanduser()
        return str(p if p.is_absolute() else base / p)

    _check_keys(str(path), spec, {"output", "input", "clips", "timeline", "settings", "steps"})
    settings = spec.get("settings", {})
    _check_keys("[settings]", settings, SETTINGS_KEYS)
    final = Encoding(**{**current_encoding().__dict__, **settings})

    out = output or spec.get("output")
    if not out:
        raise VeditError("no output: set `output = \"...\"` in the edit list or pass -o")
    out = str(Path(out)) if output else resolve(out)

    if ("input" in spec) == ("clips" in spec):
        raise VeditError("give either `input = \"file\"` or one or more [[clips]]")
    clips = [{"src": spec["input"]}] if "input" in spec else spec["clips"]
    for i, clip in enumerate(clips):
        _check_keys(f"clip {i + 1}", clip, CLIP_KEYS)
        if "src" not in clip:
            raise VeditError(f"clip {i + 1}: missing src")
    timeline = spec.get("timeline", {})
    _check_keys("[timeline]", timeline, TIMELINE_KEYS)

    steps = spec.get("steps", [])
    checked = [_validate_step(i, s, i == len(steps) - 1) for i, s in enumerate(steps)]
    for _, opts in checked:
        for key in PATH_OPTIONS & opts.keys():
            opts[key] = resolve(opts[key])

    with tempfile.TemporaryDirectory(prefix="vedit-") as tmp:
        tmp = Path(tmp)
        # 1. Source: trim each clip, then join them.
        with use_encoding(INTERMEDIATE):
            parts = []
            for i, clip in enumerate(clips):
                src = resolve(clip["src"])
                cuts = {k: clip[k] for k in ("start", "end", "duration") if k in clip}
                if cuts:
                    src = str(trim(src, tmp / f"clip_{i}.mp4", **cuts))
                parts.append(src)
            if len(parts) > 1 or timeline:
                current = str(concat(parts, tmp / "joined.mp4", **timeline))
            else:
                current = parts[0]

        # 2. Steps: each writes a temp file; the last writes the output at final quality.
        if not checked:
            with use_encoding(final):
                return convert(current, out)
        for i, (name, opts) in enumerate(checked):
            last = i == len(checked) - 1
            dst = out if last else str(tmp / f"step_{i}.mp4")
            with use_encoding(final if last else INTERMEDIATE):
                current = str(OPS[name](current, dst, **opts))
    return Path(out)
