"""The result words of the interface and the mapping from each package's own states.

Five results, as in the worked example: meets, marginal, does not meet, unknown (an input is missing) and
cannot be checked. Two more say that there is no verdict: ``info`` (an output with no pass or fail) and ``na``
(not applicable). A missing value never maps to ``meets``.
"""

from __future__ import annotations

MEETS, MARGINAL, FAILS, UNKNOWN, UNCHECKABLE, INFO, NA = "meets", "marginal", "fails", "unknown", "uncheckable", "info", "na"

#: worst first
ORDER = (FAILS, UNCHECKABLE, UNKNOWN, MARGINAL, MEETS, INFO, NA)

#: text symbol shown with the word, so that colour is never the only signal
ICON = {MEETS: "✓", MARGINAL: "△", FAILS: "✕", UNKNOWN: "?", UNCHECKABLE: "⊘", INFO: "·", NA: "–"}

OPEN = (FAILS, UNCHECKABLE, UNKNOWN, MARGINAL)

ANALYSIS = {"ok": MEETS, "low": MARGINAL, "fail": FAILS, "unknown": UNKNOWN, "needs_analysis": UNCHECKABLE}
DEBRIS = {"pass": MEETS, "fail": FAILS, "unknown": UNCHECKABLE, "not_applicable": NA, "info": INFO}
TIMELINE = {"ok": MEETS, "done": MEETS, "late": FAILS, "passed": FAILS, "unknown": UNKNOWN, "info": INFO}
HW_FINDING = {"error": FAILS, "incomplete": UNCHECKABLE, "warning": MARGINAL, "info": INFO}
FILING_FIELD = {"filled": MEETS, "missing": UNKNOWN, "to_write": UNKNOWN, "not_applicable": NA}
GROUP_STATE = {"complete": MEETS, "partial": UNKNOWN, "missing": UNKNOWN, "not_applicable": NA}


def worst(statuses) -> str:
    """The worst of several results; ``na`` when there is none."""
    found = set(statuses)
    for status in ORDER:
        if status in found:
            return status
    return NA


def configurator_finding(code: str, severity: str) -> str:
    """Result word of one configurator or stack-check finding, from its severity and code."""
    if severity == "error":
        return FAILS
    if severity == "warning":
        if code in ("adapter_unknown", "no_pin_table"):
            return UNCHECKABLE
        if code.startswith("no_") or code.endswith(("_unknown", "_unsure", "_undecided", "_lower_bound", "_incomplete")):
            return UNKNOWN
        return MARGINAL
    if code.endswith("_ok") or code == "export_none":
        return MEETS
    return INFO
