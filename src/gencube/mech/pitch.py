"""Board pitch decision support: what each candidate pitch implies for connector engagement,
component heights, boards per U and the adapter blank. Arithmetic on the values of research note 10."""

from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Any

from .data import load, profile_pitch_mm, val


@dataclass
class AdapterFit:
    pair_pitch_mm: float            # lower board to upper board with the blank between them
    minimum_pair_pitch_mm: float
    fits: bool
    blank_height_mm: float | None   # top face of the blank above the top face of the lower board
    lower_engagement_mm: float | None
    upper_engagement_mm: float | None
    lift_window_mm: tuple[float, float] | None
    lower_spacer_mm: float | None
    upper_spacer_mm: float | None
    header_post_mm: float | None = None
    confidence: str = "unknown"     # rests on two connector body heights that were not read


@dataclass
class PitchRow:
    pitch_mm: float
    label: str
    spacer_length_mm: float
    socket_to_board_gap_mm: float
    engagement_mm: float
    engagement_over_catalogue_max_mm: float
    engagement_within_catalogue: bool
    free_height_mm: float
    fits_pumpkin_heights: bool
    fits_librecube_heights: bool
    top_limit_with_4mm_below_mm: float
    tie_plate_band_mm: float
    boards_per_1u: int
    boards_per_1u_with_one_blank: int
    adapter: AdapterFit
    users: str
    confidence: str

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


def engagement_mm(pitch_mm: float, data: dict | None = None) -> float:
    """Length of stack-through pin inside the socket of the board below."""
    d = data or load("pitch_options")
    c = d["stack_connector"]
    exposed = c["tail_length_mm"] - d["board_thickness_mm"]
    gap = pitch_mm - d["board_thickness_mm"] - c["body_height_mm"]
    return exposed - gap


def pitch_for_engagement(engagement: float, data: dict | None = None) -> float:
    """Inverse of :func:`engagement_mm`."""
    d = data or load("pitch_options")
    c = d["stack_connector"]
    return c["tail_length_mm"] + c["body_height_mm"] - engagement


def boards_per_height(pitch_mm: float, usable_mm: float, below_mm: float, above_mm: float, thickness_mm: float, extra_mm: float = 0.0) -> int:
    n = 0
    while below_mm + n * pitch_mm + extra_mm + thickness_mm + above_mm <= usable_mm + 1e-9:
        n += 1
    return n


def adapter_height_mm(pitch_mm: float | None = None, blank: str = "load_board") -> float:
    """Height an adapter blank adds beyond one pitch, read from the hardware design (``gencube hw height``)."""
    from gencube.hw.layout import adapter_height_mm as hw_height

    return hw_height(blank, pitch_mm)[0]


def stack_layout(slots: list[tuple[int, float]], pitch_mm: float | None = None, first_gap_mm: float | None = None,
                 last_gap_mm: float | None = None) -> tuple[list[float], float]:
    """Board heights and stack length for a list of slots, each ``(pitches, adapter height in mm)``.

    A slot takes ``pitches`` times the pitch, plus the height of its adapter, which sits under the board.
    Returns the underside of each board above the inner face of the lower end adapter, and the length
    between the inner faces of the two end adapters. The configurator and the mechanical check both use
    this function, so they state one length for one stack.
    """
    cage = load("cage")
    pitch = profile_pitch_mm() if pitch_mm is None else float(pitch_mm)
    first = val(cage["layout"]["first_gap_mm"]) if first_gap_mm is None else first_gap_mm
    last = val(cage["layout"]["last_gap_mm"]) if last_gap_mm is None else last_gap_mm
    z, start = [], float(first)
    for pitches, adapter in slots:
        z.append(round(start + float(adapter), 3))
        start += int(pitches) * pitch + float(adapter)
    if not slots:
        return [], round(first + cage["board"]["thickness_mm"] + last, 3)
    # the last board needs its own thickness and the end gap above it, not a whole pitch
    length = start - pitch + cage["board"]["thickness_mm"] + last
    return z, round(length, 3)


def adapter_fit(pitch_mm: float, data: dict | None = None) -> AdapterFit:
    """The adapter blank between two boards: they are one pitch plus the adapter height apart (hardware design)."""
    d = data or load("pitch_options")
    c, a, t = d["stack_connector"], d["adapter_blank"], d["board_thickness_mm"]
    hdr, sock = val(a["lower_header"]["body_height_mm"]), val(a["upper_socket"]["body_height_mm"])
    exposed = c["tail_length_mm"] - t
    ins_lo, ins_hi = c["insertion_depth_mm"]["min"], c["insertion_depth_mm"]["max"]
    ssm_lo, ssm_hi = a["upper_socket"]["insertion_depth_mm"]["min"], a["upper_socket"]["insertion_depth_mm"]["max"]
    seated_top = c["body_height_mm"] + hdr + a["thickness_mm"]            # blank top face, header body on the socket
    minimum = seated_top + sock + (exposed - ssm_hi) + t
    pair = pitch_mm + adapter_height_mm(pitch_mm)
    e_up0 = exposed - (pair - t - seated_top - sock)                       # upper pin in the blank's socket, blank seated
    for post in sorted(a["lower_header"]["post_lengths_mm"]):
        lift_lo = max(0.0, ssm_lo - e_up0, post - ins_hi)
        lift_hi = min(post - ins_lo, ssm_hi - e_up0)
        if pair >= minimum - 1e-9 and lift_lo <= lift_hi + 1e-9:
            top = seated_top + lift_lo
            return AdapterFit(pair_pitch_mm=pair, minimum_pair_pitch_mm=minimum, fits=True, blank_height_mm=top,
                              lower_engagement_mm=post - lift_lo, upper_engagement_mm=e_up0 + lift_lo, lift_window_mm=(lift_lo, lift_hi),
                              lower_spacer_mm=top - a["thickness_mm"], upper_spacer_mm=pair - t - top, header_post_mm=post)
    return AdapterFit(pair, minimum, False, None, None, None, None, None, None)


def pitch_row(pitch_mm: float, label: str | None = None, users: str = "", confidence: str = "confirmed") -> PitchRow:
    d = load("pitch_options")
    c, t = d["stack_connector"], d["board_thickness_mm"]
    clr = val(d["clearance_mm"])
    eng = engagement_mm(pitch_mm, d)
    free = pitch_mm - t
    pk, lc = d["height_rules"]["pumpkin"], d["height_rules"]["librecube"]
    usable = val(d["usable_stack_height_1u_mm"])
    gaps = d["end_gaps_mm"]
    return PitchRow(
        pitch_mm=pitch_mm, label=label or f"{pitch_mm:g}", spacer_length_mm=free,
        socket_to_board_gap_mm=free - c["body_height_mm"], engagement_mm=eng,
        engagement_over_catalogue_max_mm=eng - c["insertion_depth_mm"]["max"],
        engagement_within_catalogue=c["insertion_depth_mm"]["min"] - 1e-9 <= eng <= c["insertion_depth_mm"]["max"] + 1e-9,
        free_height_mm=free,
        fits_pumpkin_heights=pk["top_mm"] + pk["bottom_mm"] + clr <= free + 1e-9,
        fits_librecube_heights=lc["top_mm"] + lc["bottom_mm"] + clr <= free + 1e-9,
        top_limit_with_4mm_below_mm=free - pk["bottom_mm"] - clr,
        tie_plate_band_mm=free - pk["top_mm"] - pk["bottom_mm"],
        boards_per_1u=boards_per_height(pitch_mm, usable, gaps["below_first_board"], gaps["above_last_board"], t) ,
        boards_per_1u_with_one_blank=boards_per_height(pitch_mm, usable, gaps["below_first_board"], gaps["above_last_board"], t, extra_mm=adapter_height_mm(pitch_mm)),
        adapter=adapter_fit(pitch_mm, d), users=users, confidence=confidence,
    )


def pitch_table() -> list[PitchRow]:
    d = load("pitch_options")
    rows = [pitch_row(p, users=d["conventions"].get(f"{p}", {}).get("users", ""),
                      confidence=d["conventions"].get(f"{p}", {}).get("confidence", "confirmed")) for p in d["candidates_mm"]]
    extra = d["derived_candidate"]
    rows.append(pitch_row(extra["pitch_mm"], label=f"{extra['pitch_mm']:g} (15.24 mm spacer)", users="PC/104 if 0.600 in is the spacer length", confidence=extra["confidence"]))
    return rows


def proposal() -> dict[str, Any]:
    d = load("pitch_options")
    return {"pitch_mm": profile_pitch_mm(), "status": d["proposal"]["status"],
            "catalogue_compliant_pitch_range_mm": (pitch_for_engagement(d["stack_connector"]["insertion_depth_mm"]["max"], d),
                                                   pitch_for_engagement(d["stack_connector"]["insertion_depth_mm"]["min"], d))}
