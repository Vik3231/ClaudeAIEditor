# ClaudeAIEditor — `vedit`

A small video editing toolkit built on [ffmpeg](https://ffmpeg.org). Use it two ways:

- **One edit at a time** from the shell: `vedit trim in.mp4 out.mp4 --start 0:05 --end 0:12`
- **A whole edit** described in a TOML edit list: `vedit render edit.toml`

No Python dependencies beyond the standard library; it needs Python 3.11+ and ffmpeg/ffprobe on your PATH
(ffmpeg 6.1+ centres multi-line titles line by line; older versions work but align them left).

## Install

```bash
pip install -e .
```

Or run it without installing, from the repo folder:

```bash
python -m vedit --help
```

## One-line edits

Every command is `vedit COMMAND INPUT OUTPUT [options]`; `vedit COMMAND --help` lists the options.
Times can be seconds (`12.5`) or clock style (`1:05`, `0:01:05.250`).

| Command | What it does | Example |
|---|---|---|
| `trim` | Keep one section | `vedit trim in.mp4 out.mp4 --start 0:05 --end 0:12` |
| `cut` | Delete sections, close the gaps | `vedit cut in.mp4 out.mp4 --remove 0:00-0:03 1:14-1:21` |
| `concat` | Join clips (optional crossfade) | `vedit concat a.mp4 b.mp4 c.mp4 -o joined.mp4 --transition 0.5` |
| `fit` | Change size / aspect ratio | `vedit fit in.mp4 reel.mp4 --aspect 9:16 --mode blur` |
| `crop` | Cut out a rectangle | `vedit crop in.mp4 out.mp4 --width 1080 --height 1080` |
| `rotate` / `flip` | Rotate 90/180/270, mirror | `vedit rotate in.mp4 out.mp4 --degrees 90` |
| `speed` | Faster or slower (pitch kept) | `vedit speed in.mp4 out.mp4 --factor 2` |
| `reverse` | Play backwards | `vedit reverse in.mp4 out.mp4` |
| `fade` | Fade in/out (picture and sound) | `vedit fade in.mp4 out.mp4 --fade-in 0.5 --fade-out 1` |
| `text` | Title or caption | `vedit text in.mp4 out.mp4 --text "Summer Sale" --end 3 --position top` |
| `overlay` | Logo / watermark image | `vedit overlay in.mp4 out.mp4 --image logo.png --opacity 0.8` |
| `subtitles` | Burn in .srt/.ass/.vtt | `vedit subtitles in.mp4 out.mp4 --file captions.srt` |
| `volume` | Louder / quieter | `vedit volume in.mp4 out.mp4 --db -6` |
| `mute` | Remove audio | `vedit mute in.mp4 out.mp4` |
| `music` | Background music, looped to length | `vedit music in.mp4 out.mp4 --audio song.mp3 --volume-db -16` |
| `normalize` | Even out loudness (-14 LUFS) | `vedit normalize in.mp4 out.mp4` |
| `extract-audio` | Save the soundtrack | `vedit extract-audio in.mp4 sound.mp3` |
| `gif` | Animated GIF | `vedit gif in.mp4 out.gif --start 2 --duration 3 --width 480` |
| `frames` | Still frames as JPEGs | `vedit frames in.mp4 stills/ --count 6` |
| `compress` | Smaller file, or fit a size limit | `vedit compress in.mp4 small.mp4 --target-mb 25` |
| `convert` | Re-encode by extension (.mp4 .mov .mkv .webm) | `vedit convert in.mov out.webm` |
| `probe` | Duration, size, fps, streams | `vedit probe in.mp4` |

Global options go before the command: `-v` prints each ffmpeg command,
`--crf` sets quality (lower is better, default 20), `--preset` trades speed for file size.

```bash
vedit -v --crf 18 fit in.mp4 out.mp4 --aspect 1:1 --mode crop
```

## Edit lists

For anything with more than one or two steps, describe the edit in a TOML file and render it.
Relative paths are read from the edit list's folder.

```toml
output = "out/promo.mp4"

[[clips]]                 # trimmed and joined in order
src = "footage/a.mp4"
start = "0:05"
end = "0:12"

[[clips]]
src = "footage/b.mp4"
start = 3
duration = 4

[timeline]
transition = 0.5          # crossfade between clips

[[steps]]                 # applied in order to the joined video
op = "fit"
aspect = "9:16"
mode = "blur"

[[steps]]
op = "text"
text = "Summer Sale"
end = 3
position = "top"
```

```bash
vedit render promo.toml
```

- Use `input = "file.mp4"` instead of `[[clips]]` for a single source.
- Each step's `op` is any command name above, and its options are the command's flags with
  underscores: `fade_in = 0.5`, `volume_db = -16`.
- `gif`, `frames` and `extract-audio` don't output video, so they can only be the last step.
- Steps between the first and last are saved at very high quality, so stacking steps costs almost no quality;
  `[settings]` (`crf`, `preset`, `audio_bitrate`) sets the quality of the final file.
- Mistakes (an unknown op or option, a missing required option) are reported before anything renders.

See [`examples/`](examples/) for a vertical Reel and a talking-head clean-up.

## From Python

```python
from vedit import ops, probe

ops.trim("in.mp4", "clip.mp4", start="0:05", end="0:12")
ops.text("clip.mp4", "titled.mp4", text="Summer Sale", end=3, position="top")
print(probe("titled.mp4").summary())
```

## Tests

```bash
pip install -e '.[test]'
pytest
```

The tests generate their own small clips with ffmpeg, run every operation and check the results
(duration, size, streams) with ffprobe.
