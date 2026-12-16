"""Capture every page of the GenCube web interface as a full-page screenshot, with a manifest.

Usage (from the root of the repository):

    PYTHONPATH=src python3 tools/capture_gui.py [--out docs/gui/screenshots] [--width 1440]

The script starts the interface on the worked 3U example with the PUBLIC tier only (the private store is never
read, so no private value can appear in an image), on a free local port, with the date fixed so that the images
do not change from one day to the next. It captures each page in English, and three pages in French, then stops
the server. Needs the web extra and Playwright with a Chromium build (``pip install playwright``,
``playwright install chromium``). With Pillow installed the images are stored with a palette of 256 colours.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import tempfile
import threading
import time
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MISSION = "worked-3u-teaching"
TODAY = date(2026, 12, 15)

#: (file stem, path, language, what the image shows)
PAGES = [
    ("01-start", "/", "en", "Start: missions, status strip of the current mission, open, upload and create"),
    ("01b-new-mission", "/missions/new", "en", "Form that creates a mission file"),
    ("02-overview", f"/m/{MISSION}", "en", "Mission overview: status strip, open lines by stage, files, parts"),
    ("03-catalogue", "/catalogue", "en", "Catalogue: filters and data completeness by group"),
    ("03b-part-open-hardware", "/catalogue/acubesat.obc-adcs.v2-5", "en", "Part page of an open-hardware board with a public pin table"),
    ("03c-part-headline-record", "/catalogue/isispace.iceps2-ieps-compact-eps", "en", "Part page of a commercial part known by headline facts, with its define-or-upload list"),
    ("04-backbone", f"/m/{MISSION}/backbone", "en", "Backbone pin map, boards against the backbone, adapter proposals, stack side view"),
    ("05-adapters", f"/m/{MISSION}/adapters", "en", "Adapter builds with the hardware checks and files"),
    ("06-mechanical", f"/m/{MISSION}/mechanical", "en", "Stack check on catalogue masses"),
    ("06b-mechanical-working-masses-tie", f"/m/{MISSION}/mechanical?stack=main&masses=184+80+200+90&tie=41.1", "en", "Stack check with the masses of the engineering file and the proposed tie"),
    ("07-analysis", f"/m/{MISSION}/analysis", "en", "Envelope checks with numbers, limits, margins and charts"),
    ("08-documents", f"/m/{MISSION}/documents", "en", "List of generated documents"),
    ("08b-document-mass-budget", f"/m/{MISSION}/documents/mass_budget/view", "en", "A generated document read in the browser"),
    ("09-regulatory", f"/m/{MISSION}/regulatory", "en", "Route, timeline, debris checklist, filings and blank fields"),
    ("09b-filing-draft", f"/m/{MISSION}/regulatory/debris-assessment/view", "en", "A filing draft read in the browser"),
    ("10-spectrum", f"/m/{MISSION}/spectrum", "en", "Frequency search on the SYNTHETIC sample data"),
    ("11-flight-software", f"/m/{MISSION}/fsw", "en", "Units and addresses, stand-in records, mode table, dictionary"),
    ("12-findings", f"/m/{MISSION}/findings", "en", "Everything not closed across the chain"),
    ("02-overview.fr", f"/m/{MISSION}", "fr", "Vue d'ensemble de la mission"),
    ("07-analysis.fr", f"/m/{MISSION}/analysis", "fr", "Analyse d'enveloppe"),
    ("12-findings.fr", f"/m/{MISSION}/findings", "fr", "Constats"),
]


def start_server():
    import uvicorn

    sys.path.insert(0, str(ROOT / "src"))
    from gencube.web.app import create_app
    from gencube.web.cli import free_port

    port = free_port("127.0.0.1")
    app = create_app(root=ROOT, private=None, workdir=tempfile.mkdtemp(prefix="gencube-capture-"), today=TODAY, default_mission=MISSION)
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning", access_log=False))
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    for _ in range(100):
        if server.started:
            break
        time.sleep(0.1)
    return server, thread, f"http://127.0.0.1:{port}"


def shrink(path: Path) -> None:
    """Rewrite a screenshot with a palette of 256 colours when Pillow is there: a third of the size, the same text."""
    try:
        from PIL import Image
    except ImportError:
        return
    image = Image.open(path).convert("RGB")
    image.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(path, optimize=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", default=str(ROOT / "docs" / "gui" / "screenshots"))
    parser.add_argument("--width", type=int, default=1440)
    parser.add_argument("--only", action="append", help="file stem to capture (repeatable); default: all")
    args = parser.parse_args(argv)
    from playwright.sync_api import sync_playwright

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    server, thread, base = start_server()
    entries, problems = [], []
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            for stem, path, lang, what in PAGES:
                if args.only and stem not in args.only:
                    continue
                context = browser.new_context(viewport={"width": args.width, "height": 900}, device_scale_factor=1, locale="fr-CA" if lang == "fr" else "en-CA")
                page = context.new_page()
                errors: list[str] = []
                page.on("pageerror", lambda exc: errors.append(str(exc)))
                page.on("requestfailed", lambda req: errors.append(f"request failed: {req.url}"))
                response = page.goto(base + path + ("&" if "?" in path else "?") + f"lang={lang}", wait_until="networkidle")
                target = out / f"{stem}.png"
                page.screenshot(path=str(target), full_page=True)
                size = page.evaluate("[document.documentElement.scrollWidth, document.documentElement.scrollHeight]")
                shrink(target)
                if response is None or response.status != 200:
                    problems.append(f"{stem}: HTTP {response.status if response else '?'}")
                if size[0] > args.width:
                    problems.append(f"{stem}: page is {size[0]} px wide, wider than the window")
                problems += [f"{stem}: {e}" for e in errors]
                entries.append({"file": target.name, "path": path, "language": lang, "shows": what, "title": page.title(), "width_px": size[0], "height_px": size[1],
                                "sha256": hashlib.sha256(target.read_bytes()).hexdigest()})
                context.close()
                print(f"{target.name}  {size[0]} x {size[1]}")
            browser.close()
    finally:
        server.should_exit = True
        thread.join(timeout=10)
    if not args.only:
        manifest = {"schema": "gencube.gui_screenshots/1", "mission": MISSION, "data_tier": "public only (the private store is not read)", "date_fixed_to": TODAY.isoformat(),
                    "window_width_px": args.width, "note": "Analysis only. Nothing shown has been tested on hardware. The spectrum page shows SYNTHETIC sample data.",
                    "written_by": "tools/capture_gui.py", "screenshots": entries}
        (out / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    for p in problems:
        print("PROBLEM", p)
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
