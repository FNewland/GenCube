"""Command line of the web interface: ``gencube web`` (or ``python -m gencube.web``).

The interface is a single-user tool for one computer. It binds to the local machine by default and refuses any
other address unless ``--allow-remote`` is given, because it has no login.
"""

from __future__ import annotations

import argparse
import ipaddress
import os
import socket
import sys
from datetime import date
from pathlib import Path

from ..core import GencubeError
from ..core.i18n import LANGS
from ..core.store import private_root_default
from .text import t

DEFAULT_HOST = "127.0.0.1"


def is_local(host: str) -> bool:
    """True for an address of this machine only: localhost or a loopback address."""
    if host == "localhost":
        return True
    try:
        return ipaddress.ip_address(host.strip("[]")).is_loopback
    except ValueError:
        return False


def free_port(host: str) -> int:
    family = socket.AF_INET6 if ":" in host else socket.AF_INET
    with socket.socket(family, socket.SOCK_STREAM) as sock:
        sock.bind((host.strip("[]"), 0))
        return sock.getsockname()[1]


def _fill(parser: argparse.ArgumentParser, lang: str) -> None:
    def h(key: str) -> str:
        return t(f"cli.help.{key}", lang)

    parser.add_argument("--host", default=DEFAULT_HOST, help=h("host"))
    parser.add_argument("--port", type=int, default=0, help=h("port"))
    parser.add_argument("--allow-remote", action="store_true", help=h("allow_remote"))
    parser.add_argument("--mission", help=h("mission"))
    parser.add_argument("--workdir", help=h("workdir"))
    parser.add_argument("--today", help=h("today"))
    parser.add_argument("--open", action="store_true", help=h("open"))


def register(subparsers, lang: str = "en"):
    """Add the ``web`` command to a parent parser."""
    parser = subparsers.add_parser("web", help=t("cli.help.main", lang))
    _fill(parser, lang)
    parser.set_defaults(func=run)
    return parser


def build_parser(lang: str = "en") -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="gencube web", description=t("cli.help.main", lang))
    parser.add_argument("--lang", choices=LANGS, default="en", help=t("cli.help.lang", lang))
    parser.add_argument("--root", help=t("cli.help.root", lang))
    parser.add_argument("--private", help=t("cli.help.private", lang))
    parser.add_argument("--public-only", action="store_true", help=t("cli.help.public_only", lang))
    _fill(parser, lang)
    return parser


def plan(args, lang: str = "en") -> dict:
    """Check the arguments and return what to serve. Raises ValueError with a translated message when the bind is refused."""
    if not is_local(args.host) and not args.allow_remote:
        raise ValueError(t("cli.refuse_remote", lang, host=args.host))
    private = None
    if not getattr(args, "public_only", False):
        private = Path(args.private).expanduser() if getattr(args, "private", None) else private_root_default()
    workdir = Path(args.workdir).expanduser() if args.workdir else Path.home() / ".gencube" / "web"
    return {"host": args.host, "port": args.port or free_port(args.host), "private": private, "workdir": workdir, "root": getattr(args, "root", None),
            "today": date.fromisoformat(args.today) if args.today else None, "allow_remote": bool(args.allow_remote), "mission": args.mission}


def run(args, out=None) -> int:
    out = out or sys.stdout
    lang = getattr(args, "lang", "en") or "en"
    try:
        cfg = plan(args, lang)
    except ValueError as exc:
        print(t("cli.error", lang, message=str(exc)), file=sys.stderr)
        return 2
    try:
        import uvicorn

        from .app import create_app
    except ImportError as exc:
        print(t("cli.missing_extra", lang, detail=str(exc)), file=sys.stderr)
        return 2
    app = create_app(cfg["root"], cfg["private"], cfg["workdir"], cfg["today"], allow_remote=cfg["allow_remote"])
    state = app.state.gencube
    if cfg["mission"]:
        state.settings.default_mission = state.registry.open(cfg["mission"]).key
    else:
        state.settings.default_mission = next((e.key for e in state.registry.entries.values() if e.group == "worked"), None)
    shown = f"[{cfg['host']}]" if ":" in cfg["host"] and not cfg["host"].startswith("[") else cfg["host"]
    url = f"http://{shown}:{cfg['port']}/"
    print(t("cli.serving", lang, url=url), file=out)
    print(t("cli.tier_private", lang, path=str(cfg["private"])) if cfg["private"] else t("cli.tier_public", lang), file=out)
    print(t("cli.workdir", lang, path=str(cfg["workdir"])), file=out)
    if cfg["allow_remote"] and not is_local(cfg["host"]):
        print(t("cli.remote_warning", lang), file=out)
    print(t("cli.stop", lang), file=out, flush=True)
    if args.open and not os.environ.get("GENCUBE_NO_BROWSER"):
        import webbrowser

        webbrowser.open(url)
    uvicorn.run(app, host=cfg["host"].strip("[]"), port=cfg["port"], log_level="warning", access_log=False)
    return 0


def _language(argv: list[str]) -> str:
    for i, arg in enumerate(argv):
        if arg == "--lang" and i + 1 < len(argv) and argv[i + 1] in LANGS:
            return argv[i + 1]
        if arg.startswith("--lang=") and arg[7:] in LANGS:
            return arg[7:]
    return "en"


def main(argv: list[str] | None = None, out=None) -> int:
    argv = sys.argv[1:] if argv is None else list(argv)
    args = build_parser(_language(argv)).parse_args(argv)
    try:
        return run(args, out)
    except GencubeError as exc:
        print(t("cli.error", args.lang, message=exc.message(args.lang)), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
