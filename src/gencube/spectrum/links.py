"""From a frequency candidate to the filing fields it fills.

A field of a filing definition that takes part of a frequency choice carries a ``spectrum``
tag: frequency, bandwidth, emission, service, direction, band or allocation.
"""

from __future__ import annotations

from pathlib import Path

from gencube.regulatory.definitions import load_filings

TAGS = ("frequency", "bandwidth", "emission", "service", "direction", "band", "allocation")


def fields_filled(filings: list[str] | None = None, lang: str = "en", root: str | Path | None = None) -> list[dict]:
    """Filing fields that a chosen candidate fills, limited to the filings named."""
    out: list[dict] = []
    for filing in load_filings(root).values():
        if filings is not None and filing.id not in filings:
            continue
        for group, fdef in filing.all_fields():
            if fdef.spectrum:
                out.append({"filing": filing.id, "field": f"{group.id}.{fdef.id}", "label": fdef.label[lang], "takes": fdef.spectrum, "from": fdef.from_})
    return out


def mission_paths(link_id: str) -> dict[str, str]:
    """Where a chosen candidate is written so that the pack picks it up."""
    return {
        "frequency": f"mission.radio_plan[{link_id}].frequency_mhz",
        "bandwidth": f"mission.radio_plan[{link_id}].bandwidth_khz",
        "service": f"mission.radio_plan[{link_id}].service",
        "band": f"mission.radio_plan[{link_id}].band",
        "direction": f"mission.radio_plan[{link_id}].direction",
        "emission": f"inputs.links.{link_id}.modulation, inputs.links.{link_id}.data_rate_bps",
        "allocation": f"mission.radio_plan[{link_id}].frequency_mhz",
    }
