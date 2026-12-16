"""Drawings and charts of the interface, as SVG text: the header pin map, the stack side view, the decay curve and the
power chart. The functions draw the numbers they are given and compute nothing else than positions on the page."""

from __future__ import annotations

import math
from html import escape as esc

from .text import num, t

INK, MUTED, GRID, SURFACE = "#1b2430", "#5b6673", "#d9dee5", "#ffffff"
SERIES = ("#257de0", "#f47230", "#00b894")   # validated order: blue, orange, aqua

#: pin classes: glyph drawn in the cell (so that colour is not the only signal), fill, stroke, glyph colour
PIN_STYLE = {
    "none": ("", "#ffffff", "#c9d0d9", MUTED),
    "core": ("", "#1f4e8c", "#1f4e8c", "#ffffff"),
    "match": ("✓", "#d9efe2", "#1e7a4a", "#14532d"),
    "linked": ("↔", "#dbe8fb", "#1f4e8c", "#173a69"),
    "open": ("○", "#fdf0d2", "#9a6700", "#6b4700"),
    "hazard": ("✕", "#fbdcdc", "#b42318", "#7a1712"),
    "unchecked": ("?", "#eceff3", "#5b6673", "#3c4651"),
}


def _pin_xy(pin: str, cell: float, gap: float, x0: float, y0: float) -> tuple[float, float]:
    """Top-left corner of a pin cell: odd pins on the upper row, even pins on the lower row, pin 1 at the left."""
    number = int(pin.split("-")[1])
    col, row = (number - 1) // 2, (number - 1) % 2
    return x0 + col * (cell + gap), y0 + row * (cell + gap)


def pin_map(classes: dict[str, str], titles: dict[str, str] | None = None, labels: dict[str, str] | None = None, cell: float = 24,
            caption: str = "", numbers: bool = True) -> str:
    """The two headers H1 and H2 as two rows of 26 pins each. ``classes`` gives the class of each pin that is not ``none``;
    ``labels`` are written beside core pins (profile map); ``titles`` are the hover texts."""
    titles, labels = titles or {}, labels or {}
    gap = 2.0
    left = 34.0
    block = 2 * cell + gap
    width = left + 26 * (cell + gap) + 12

    def room(h: int, odd: bool) -> float:   # room for the slanted labels above (odd pins) or below (even pins) a header
        return 62.0 if any(p.startswith(f"H{h}-") and (int(p.split("-")[1]) % 2 == 1) == odd for p in labels) else (16.0 if odd else 6.0)

    tops = {1: room(1, True)}
    tops[2] = tops[1] + block + room(1, False) + room(2, True)
    height = tops[2] + block + room(2, False)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:.0f} {height:.0f}" width="{width:.0f}" height="{height:.0f}" role="img" class="pinmap" aria-label="{esc(caption)}">',
           f"<title>{esc(caption)}</title>"]
    for h in (1, 2):
        y0 = tops[h]
        out.append(f'<text x="4" y="{y0 + block / 2 + 4:.1f}" class="hdr">H{h}</text>')
        for number in range(1, 53):
            pin = f"H{h}-{number}"
            cls = classes.get(pin, "none")
            glyph, fill, stroke, ink = PIN_STYLE[cls]
            x, y = _pin_xy(pin, cell, gap, left, y0)
            title = titles.get(pin, pin)
            out.append(f'<g><title>{esc(title)}</title><rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="2" fill="{fill}" stroke="{stroke}" stroke-width="{1.6 if cls != "none" else 1}"/>')
            if glyph and not numbers:
                out.append(f'<text x="{x + cell / 2:.1f}" y="{y + cell / 2 + 4:.1f}" text-anchor="middle" font-size="{cell * 0.62:.0f}" style="fill:{ink}">{glyph}</text>')
            elif numbers:
                out.append(f'<text x="{x + cell / 2:.1f}" y="{y + cell / 2 + 3.5:.1f}" text-anchor="middle" font-size="{cell * 0.42:.0f}" style="fill:{ink}" font-weight="{700 if cls != "none" else 400}">{number}</text>')
            out.append("</g>")
            if pin in labels:
                upper = number % 2 == 1
                lx, ly = x + cell / 2, (y - 5 if upper else y + cell + 5)
                angle, anchor = (-50, "start") if upper else (50, "start")
                dy = "" if upper else ' dy="8"'
                out.append(f'<text x="{lx:.1f}" y="{ly:.1f}" transform="rotate({angle} {lx:.1f} {ly:.1f})" text-anchor="{anchor}" class="pinlabel"{dy}>{esc(labels[pin])}</text>')
    out.append("</svg>")
    return "".join(out)


def stack_view(lanes: list[dict], usable_mm: float | None, lang: str, caption: str) -> str:
    """Side view of the stacks, one lane per column, the reference end at the left.

    A lane holds ``blocks`` (kind board, adapter, payload or spare, with start_mm, length_mm and a label), ``ties``
    (z_mm with a proposed flag) and the lane ``title``. Lengths are drawn to scale along the stack axis.
    """
    longest = max([usable_mm or 0.0] + [b["start_mm"] + b["length_mm"] for lane in lanes for b in lane["blocks"]] + [1.0])
    left, right, plot = 20.0, 20.0, 1040.0
    scale = plot / longest
    lane_h, body_h, top = 200.0, 62.0, 62.0
    width, height = left + plot + right, max(1, len(lanes)) * lane_h + 12
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:.0f} {height:.0f}" width="100%" role="img" class="stackview" aria-label="{esc(caption)}">',
           f"<title>{esc(caption)}</title>",
           '<defs><pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="6" height="6" fill="#dbe8fb"/><line x1="0" y1="0" x2="0" y2="6" stroke="#1f4e8c" stroke-width="2"/></pattern>'
           '<pattern id="dots" width="8" height="8" patternUnits="userSpaceOnUse"><rect width="8" height="8" fill="#f4f6f8"/><circle cx="4" cy="4" r="1" fill="#9aa5b1"/></pattern></defs>']
    fills = {"board": ("#e7ebf0", INK), "adapter": ("url(#hatch)", "#1f4e8c"), "payload": ("#efe7f8", "#5b3a8c"), "spare": ("url(#dots)", "#9aa5b1")}
    for i, lane in enumerate(lanes):
        y = i * lane_h + top
        out.append(f'<text x="{left}" y="{y - 42:.0f}" class="lanetitle">{esc(lane["title"])}</text>')
        if usable_mm:
            ux = left + usable_mm * scale
            out.append(f'<rect x="{left}" y="{y - 6:.0f}" width="{usable_mm * scale:.1f}" height="{body_h + 12:.0f}" fill="none" stroke="{INK}" stroke-width="1.5"/>')
            out.append(f'<text x="{ux:.1f}" y="{y - 42:.0f}" text-anchor="end" class="dim">{esc(t("stack.usable", lang, length=num(usable_mm, 1, lang)))}</text>')
        slot = 0
        for b in lane["blocks"]:
            x, w = left + b["start_mm"] * scale, b["length_mm"] * scale
            fill, stroke = fills[b["kind"]]
            out.append(f'<g><title>{esc(b.get("title", b["label"]))}</title><rect x="{x:.1f}" y="{y:.0f}" width="{max(w, 1):.1f}" height="{body_h:.0f}" fill="{fill}" stroke="{stroke}" stroke-width="1.2"/></g>')
            if b["kind"] == "adapter":
                continue
            cx = x + w / 2
            if w >= 90:
                out.append(f'<rect x="{cx - 44:.1f}" y="{y + body_h / 2 - 17:.0f}" width="88" height="36" rx="2" fill="#ffffff" fill-opacity="0.85"/>')
                out.append(f'<text x="{cx:.1f}" y="{y + body_h / 2 - 2:.0f}" text-anchor="middle" class="blk">{esc(b["label"])}</text>')
                out.append(f'<text x="{cx:.1f}" y="{y + body_h / 2 + 14:.0f}" text-anchor="middle" class="dim">{esc(num(b["length_mm"], 1, lang))} mm</text>')
            else:   # a narrow board: label below, on alternating rows, with a leader
                ly = y + body_h + 22 + (slot % 3) * 26
                slot += 1
                out.append(f'<line x1="{cx:.1f}" y1="{y + body_h:.0f}" x2="{cx:.1f}" y2="{ly - 11:.0f}" stroke="{MUTED}" stroke-width="1"/>')
                out.append(f'<text x="{cx:.1f}" y="{ly:.0f}" text-anchor="middle" class="blk">{esc(b["label"])}</text>')
                out.append(f'<text x="{cx:.1f}" y="{ly + 13:.0f}" text-anchor="middle" class="dim">{esc(b.get("sub", ""))}</text>')
        for tie in lane.get("ties", []):
            x = left + tie["z_mm"] * scale
            dash = ' stroke-dasharray="5 3"' if tie.get("proposed") else ""
            out.append(f'<g><title>{esc(tie["label"])}</title><line x1="{x:.1f}" y1="{y - 6:.0f}" x2="{x:.1f}" y2="{y + body_h + 6:.0f}" stroke="#b42318" stroke-width="2"{dash}/>'
                       f'<path d="M{x - 5:.1f} {y - 6:.0f} L{x + 5:.1f} {y - 6:.0f} L{x:.1f} {y + 2:.0f} Z" fill="#b42318"/></g>')
            out.append(f'<line x1="{x:.1f}" y1="{y - 6:.0f}" x2="{x:.1f}" y2="{y - 22:.0f}" stroke="#b42318" stroke-width="1"/>')
            out.append(f'<text x="{x + 5:.1f}" y="{y - 14:.0f}" class="dim" style="fill:#7a1712">{esc(tie["label"])}</text>')
    out.append("</svg>")
    return "".join(out)


def _ticks_log(lo: float, hi: float) -> list[float]:
    out = []
    for e in range(math.floor(math.log10(lo)), math.ceil(math.log10(hi)) + 1):
        for m in (1, 2, 5):
            v = m * 10 ** e
            if lo * 0.999 <= v <= hi * 1.001:
                out.append(v)
    return out


def decay_chart(curve: dict, lang: str) -> str:
    """Decay time against altitude in the three solar activity cases, on a logarithmic time axis, with the disposal limit."""
    pts = curve["points"]
    names = {"low": t("chart.activity.low", lang), "mean": t("chart.activity.mean", lang), "high": t("chart.activity.high", lang)}
    left, right, top, bottom, w, h = 64.0, 190.0, 20.0, 46.0, 800.0, 340.0
    xs = [p["altitude_km"] for p in pts]
    values = [p[k] for p in pts for k in names] + [curve["limit_years"]] + ([curve["planned_years"]] if curve.get("planned_years") else [])
    lo, hi = min(values) * 0.8, max(values) * 1.25
    x_of = lambda a: left + (a - xs[0]) / (xs[-1] - xs[0] or 1) * (w - left - right)                       # noqa: E731
    y_of = lambda v: top + (math.log10(hi) - math.log10(v)) / (math.log10(hi) - math.log10(lo)) * (h - top - bottom)  # noqa: E731
    title = t("chart.decay.title", lang, bc=num(curve["ballistic_kg_m2"], 1, lang))
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}" width="100%" role="img" class="chart" aria-label="{esc(title)}"><title>{esc(title)}</title>']
    for v in _ticks_log(lo, hi):
        y = y_of(v)
        out.append(f'<line x1="{left}" y1="{y:.1f}" x2="{w - right}" y2="{y:.1f}" stroke="{GRID}" stroke-width="1"/>'
                   f'<text x="{left - 8}" y="{y + 4:.1f}" text-anchor="end" class="tick">{esc(num(v, 1 if v < 1 else 0, lang))}</text>')
    for a in xs:
        out.append(f'<text x="{x_of(a):.1f}" y="{h - bottom + 18}" text-anchor="middle" class="tick">{a:.0f}</text>'
                   f'<line x1="{x_of(a):.1f}" y1="{h - bottom}" x2="{x_of(a):.1f}" y2="{h - bottom + 5}" stroke="{MUTED}"/>')
    out.append(f'<line x1="{left}" y1="{h - bottom}" x2="{w - right}" y2="{h - bottom}" stroke="{MUTED}"/>')
    out.append(f'<text x="{(left + w - right) / 2:.0f}" y="{h - 6}" text-anchor="middle" class="axis">{esc(t("chart.decay.x", lang))}</text>')
    out.append(f'<text x="14" y="{(top + h - bottom) / 2:.0f}" transform="rotate(-90 14 {(top + h - bottom) / 2:.0f})" text-anchor="middle" class="axis">{esc(t("chart.decay.y", lang))}</text>')
    # reference lines: the disposal limit and the planned life
    side: list[tuple[float, str, str | None]] = []   # labels at the right of the plot: y, text, swatch colour
    yl = y_of(curve["limit_years"])
    out.append(f'<line x1="{left}" y1="{yl:.1f}" x2="{w - right}" y2="{yl:.1f}" stroke="{INK}" stroke-width="1.5" stroke-dasharray="7 4"/>')
    side.append((yl, t("chart.decay.limit", lang, years=num(curve["limit_years"], 0, lang)), None))
    if curve.get("planned_years"):
        yp = y_of(curve["planned_years"])
        out.append(f'<line x1="{left}" y1="{yp:.1f}" x2="{w - right}" y2="{yp:.1f}" stroke="{MUTED}" stroke-width="1" stroke-dasharray="2 3"/>')
        side.append((yp, t("chart.decay.planned", lang, years=num(curve["planned_years"], 1, lang)), None))
    alt = curve.get("altitude_km")
    if alt is not None and xs[0] <= alt <= xs[-1]:
        xa = x_of(alt)
        out.append(f'<line x1="{xa:.1f}" y1="{top}" x2="{xa:.1f}" y2="{h - bottom}" stroke="{MUTED}" stroke-width="1" stroke-dasharray="2 3"/>'
                   f'<text x="{xa + 5:.1f}" y="{top + 10}" class="ref">{esc(t("chart.decay.mission", lang, altitude=num(alt, 0, lang)))}</text>')
    markers = {"low": "circle", "mean": "square", "high": "triangle"}
    for (key, name), colour in zip(names.items(), SERIES):
        path = " ".join(f'{"M" if i == 0 else "L"}{x_of(p["altitude_km"]):.1f} {y_of(p[key]):.1f}' for i, p in enumerate(pts))
        out.append(f'<path d="{path}" fill="none" stroke="{colour}" stroke-width="2"/>')
        for p in pts:
            x, y = x_of(p["altitude_km"]), y_of(p[key])
            tip = f'{p["altitude_km"]:.0f} km, {name}: {num(p[key], 2, lang)} a'
            if markers[key] == "circle":
                mark = f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{colour}" stroke="{SURFACE}" stroke-width="2"/>'
            elif markers[key] == "square":
                mark = f'<rect x="{x - 4.5:.1f}" y="{y - 4.5:.1f}" width="9" height="9" fill="{colour}" stroke="{SURFACE}" stroke-width="2"/>'
            else:
                mark = f'<path d="M{x:.1f} {y - 5.5:.1f} L{x + 5.5:.1f} {y + 4.5:.1f} L{x - 5.5:.1f} {y + 4.5:.1f} Z" fill="{colour}" stroke="{SURFACE}" stroke-width="2"/>'
            out.append(f"<g><title>{esc(tip)}</title>{mark}</g>")
        side.append((y_of(pts[-1][key]), name, colour))
    # the labels at the right are kept at least 15 px apart, in the order of their lines
    side.sort(key=lambda item: item[0])
    last = -1e9
    for y, text, colour in side:
        y = max(y, last + 15)
        last = y
        if colour:
            out.append(f'<rect x="{w - right + 8}" y="{y - 5:.1f}" width="10" height="10" fill="{colour}"/><text x="{w - right + 23}" y="{y + 4:.1f}" class="ref">{esc(text)}</text>')
        else:
            out.append(f'<text x="{w - right + 8}" y="{y + 4:.1f}" class="ref">{esc(text)}</text>')
    out.append("</svg>")
    return "".join(out)


def power_chart(modes: list[dict], generated_min_w: float | None, generated_mean_w: float | None, lang: str) -> str:
    """Load of each mode as a bar, against the power generated on the least favourable day and on the mean day."""
    left, right, top, bottom, w, h = 56.0, 290.0, 22.0, 58.0, 840.0, 320.0
    values = [m["power_w"] for m in modes] + [v for v in (generated_min_w, generated_mean_w) if v is not None]
    hi = max(values + [0.1]) * 1.18
    step = 10 ** math.floor(math.log10(hi)) / 2
    step = step * 2 if hi / step > 9 else step
    y_of = lambda v: top + (1 - v / hi) * (h - top - bottom)   # noqa: E731
    title = t("chart.power.title", lang)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}" width="100%" role="img" class="chart" aria-label="{esc(title)}"><title>{esc(title)}</title>',
           '<defs><pattern id="lb" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="6" height="6" fill="#cfe1f8"/><line x1="0" y1="0" x2="0" y2="6" stroke="#257de0" stroke-width="2"/></pattern></defs>']
    v = 0.0
    while v <= hi:
        y = y_of(v)
        out.append(f'<line x1="{left}" y1="{y:.1f}" x2="{w - right}" y2="{y:.1f}" stroke="{GRID}"/><text x="{left - 8}" y="{y + 4:.1f}" text-anchor="end" class="tick">{esc(num(v, 1, lang))}</text>')
        v += step
    out.append(f'<text x="14" y="{(top + h - bottom) / 2:.0f}" transform="rotate(-90 14 {(top + h - bottom) / 2:.0f})" text-anchor="middle" class="axis">{esc(t("chart.power.y", lang))}</text>')
    band = (w - left - right) / max(1, len(modes))
    bar = min(64.0, band * 0.55)
    base = y_of(0)
    for i, m in enumerate(modes):
        x = left + band * (i + 0.5) - bar / 2
        y = y_of(m["power_w"])
        fill = "url(#lb)" if m.get("unknown") else SERIES[0]
        tip = f'{m["name"]}: {num(m["power_w"], 2, lang)} W' + (f' ({t("chart.power.lower_bound", lang)})' if m.get("unknown") else "")
        out.append(f'<g><title>{esc(tip)}</title><path d="M{x:.1f} {base:.1f} V{y + 4:.1f} Q{x:.1f} {y:.1f} {x + 4:.1f} {y:.1f} H{x + bar - 4:.1f} Q{x + bar:.1f} {y:.1f} {x + bar:.1f} {y + 4:.1f} V{base:.1f} Z" fill="{fill}"/></g>')
        out.append(f'<text x="{x + bar / 2:.1f}" y="{y - 6:.1f}" text-anchor="middle" class="val">{esc(("≥ " if m.get("unknown") else "") + num(m["power_w"], 2, lang))} W</text>')
        out.append(f'<text x="{x + bar / 2:.1f}" y="{base + 18:.1f}" text-anchor="middle" class="tick">{esc(m["name"])}</text>')
        if m.get("duty") is not None:
            out.append(f'<text x="{x + bar / 2:.1f}" y="{base + 33:.1f}" text-anchor="middle" class="dim">{esc(t("chart.power.duty", lang, duty=num(100 * m["duty"], 0, lang)))}</text>')
    out.append(f'<line x1="{left}" y1="{base:.1f}" x2="{w - right}" y2="{base:.1f}" stroke="{MUTED}"/>')
    labels = []
    if generated_min_w is not None:
        y = y_of(generated_min_w)
        out.append(f'<line x1="{left}" y1="{y:.1f}" x2="{w - right}" y2="{y:.1f}" stroke="{INK}" stroke-width="2"/>')
        labels.append((y, t("chart.power.gen_min", lang, power=num(generated_min_w, 2, lang))))
    if generated_mean_w is not None:
        y = y_of(generated_mean_w)
        out.append(f'<line x1="{left}" y1="{y:.1f}" x2="{w - right}" y2="{y:.1f}" stroke="{INK}" stroke-width="1.5" stroke-dasharray="7 4"/>')
        labels.append((y, t("chart.power.gen_mean", lang, power=num(generated_mean_w, 2, lang))))
    labels.sort()
    if len(labels) == 2 and labels[1][0] - labels[0][0] < 15:   # keep the two labels apart
        labels = [(labels[0][0] - (15 - (labels[1][0] - labels[0][0])) / 2, labels[0][1]), (labels[1][0] + (15 - (labels[1][0] - labels[0][0])) / 2, labels[1][1])]
    for y, text in labels:
        out.append(f'<text x="{w - right + 8}" y="{y + 4:.1f}" class="ref">{esc(text)}</text>')
    out.append("</svg>")
    return "".join(out)
