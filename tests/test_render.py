import pytest

from vedit.cli import main
from vedit.ffmpeg import VeditError, probe
from vedit.render import render


def write(path, text):
    path.write_text(text)
    return path


def test_render_clips_and_steps(media, tmp_path):
    (tmp_path / "logo.png").write_bytes(media["logo"].read_bytes())
    spec = write(tmp_path / "edit.toml", f'''
output = "out/final.mp4"

[settings]
crf = 30
preset = "ultrafast"

[[clips]]
src = "{media['landscape']}"
start = "0:00.5"
end = 2.5

[[clips]]
src = "{media['portrait']}"
duration = 2

[timeline]
transition = 0.5

[[steps]]
op = "fit"
aspect = "9:16"
mode = "blur"

[[steps]]
op = "text"
text = "Summer Sale"
end = 2
position = "top"

[[steps]]
op = "overlay"
image = "logo.png"
position = "bottom-right"
''')
    out = render(spec)
    assert out == tmp_path / "out" / "final.mp4"
    info = probe(out)
    assert (info.width, info.height) == (1080, 1920)
    assert abs(info.duration - 3.5) < 0.25


def test_render_single_input_no_steps(media, tmp_path):
    spec = write(tmp_path / "e.toml", f'input = "{media["landscape"]}"\noutput = "copy.mp4"\n')
    assert abs(probe(render(spec)).duration - 4.0) < 0.15


def test_render_terminal_step(media, tmp_path):
    spec = write(tmp_path / "e.toml", f'''
input = "{media["landscape"]}"
output = "a.gif"
[[steps]]
op = "speed"
factor = 2
[[steps]]
op = "gif"
width = 160
''')
    assert probe(render(spec)).width == 160


@pytest.mark.parametrize("body,message", [
    ('[[steps]]\nop = "sparkle"', "unknown op"),
    ('[[steps]]\nop = "text"\ntxt = "hi"', "unknown option"),
    ('[[steps]]\nop = "speed"', "missing required"),
    ('[[steps]]\nop = "gif"\n[[steps]]\nop = "mute"', "must be the last step"),
])
def test_render_validation(media, tmp_path, body, message):
    spec = write(tmp_path / "e.toml", f'input = "{media["landscape"]}"\noutput = "x.mp4"\n{body}\n')
    with pytest.raises(VeditError, match=message):
        render(spec)


def test_cli_op_and_errors(media, tmp_path, capsys):
    out = tmp_path / "cli.mp4"
    assert main(["--preset", "ultrafast", "trim", str(media["landscape"]), str(out), "--end", "1"]) == 0
    assert abs(probe(out).duration - 1.0) < 0.15
    assert main(["cut", str(media["landscape"]), str(tmp_path / "c.mp4"), "--remove", "0-1", "2-3"]) == 0
    assert main(["concat", str(media["landscape"]), str(media["portrait"]), "-o", str(tmp_path / "j.mp4")]) == 0
    assert main(["probe", str(out)]) == 0
    assert "duration" in capsys.readouterr().out
    assert main(["speed", str(media["landscape"]), str(tmp_path / "s.mp4"), "--factor", "0"]) == 1
    assert "factor must be" in capsys.readouterr().err
