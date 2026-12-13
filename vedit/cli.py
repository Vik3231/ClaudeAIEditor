"""Command line: `vedit <operation> INPUT OUTPUT [options]`, `vedit render EDIT.toml`, `vedit probe FILE`."""

import argparse
import inspect
import re
import sys
import types
import typing

from . import ffmpeg
from .ffmpeg import Encoding, VeditError, probe, set_encoding
from .ops import OPS
from .render import render


def _parse_doc(func) -> tuple[str, str, dict[str, str]]:
    doc = inspect.getdoc(func) or ""
    main, _, args = doc.partition("Args:")
    summary = main.strip().splitlines()[0] if main.strip() else ""
    params = dict(re.findall(r"^\s*(\w+): (.+)$", args, flags=re.M))
    return summary, main.strip(), params


def _base_type(hint):
    if isinstance(hint, types.UnionType) or typing.get_origin(hint) is typing.Union:
        hint = next(a for a in typing.get_args(hint) if a is not type(None))
    return hint


def _add_op(sub, name: str, func) -> None:
    summary, description, param_help = _parse_doc(func)
    p = sub.add_parser(name, help=summary, description=description)
    params = list(inspect.signature(func).parameters.values())
    hints = typing.get_type_hints(func)
    if params[0].name == "srcs":
        p.add_argument("inputs", nargs="+", help="clips to join, in order")
        p.add_argument("-o", "--output", required=True, help="output file")
    else:
        p.add_argument("input", help="input video")
        p.add_argument("output", help="output folder" if name == "frames" else "output file")
    for prm in params[2:]:
        flag = "--" + prm.name.replace("_", "-")
        hint = _base_type(hints[prm.name])
        help_text = param_help.get(prm.name, "")
        kw: dict = {"dest": prm.name}
        if prm.default is inspect.Parameter.empty:
            kw["required"] = True
        else:
            kw["default"] = prm.default
            if prm.default is not None and hint is not bool and "default" not in help_text:
                help_text += f" (default: {prm.default})"
        kw["help"] = help_text
        if hint is bool:
            p.add_argument(flag, action=argparse.BooleanOptionalAction, **kw)
        elif typing.get_origin(hint) is list:
            p.add_argument(flag, nargs="+", metavar=prm.name.upper(), **kw)
        else:
            p.add_argument(flag, type={int: int, float: float}.get(hint, str), **kw)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="vedit", description="Edit videos with ffmpeg from the command line or a TOML edit list.")
    parser.add_argument("-v", "--verbose", action="store_true", help="print every ffmpeg command")
    parser.add_argument("--crf", type=int, default=20,
                        help="output quality, lower is better (18 near-lossless, 23 good, 28 small)")
    parser.add_argument("--preset", default="medium",
                        help="x264 speed/size trade-off: ultrafast ... medium ... veryslow")
    sub = parser.add_subparsers(dest="command", required=True, metavar="COMMAND")

    r = sub.add_parser("render", help="render a TOML edit list (see examples/)")
    r.add_argument("edit_list")
    r.add_argument("-o", "--output", help="output file (overrides the edit list's output)")
    pr = sub.add_parser("probe", help="show duration, size, frame rate and streams of a file")
    pr.add_argument("files", nargs="+")
    for name, func in OPS.items():
        _add_op(sub, name, func)
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    ffmpeg.VERBOSE = args.verbose
    set_encoding(Encoding(crf=args.crf, preset=args.preset))
    try:
        if args.command == "probe":
            print("\n\n".join(probe(f).summary() for f in args.files))
            return 0
        if args.command == "render":
            result = render(args.edit_list, args.output)
        else:
            func = OPS[args.command]
            names = list(inspect.signature(func).parameters)[2:]
            options = {n: getattr(args, n) for n in names}
            if hasattr(args, "inputs"):
                result = func(args.inputs, args.output, **options)
            else:
                result = func(args.input, args.output, **options)
        print(result)
        return 0
    except VeditError as e:
        print(f"vedit: error: {e}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    sys.exit(main())
