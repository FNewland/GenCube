"""Build every document of one design."""

from __future__ import annotations

from pathlib import Path

from gencube.analysis import envelope
from gencube.analysis.design import load_engineering, resolve
from gencube.analysis.i18n import LANGS
from gencube.core import Catalogue

from . import budgets, campaign, icd, launch_package
from .render import Doc, write

DOCUMENTS = ["envelope_check", "mass_budget", "power_budget", "energy_budget", "link_budget", "data_budget", "electrical_icd", "harness_list",
             "test_campaign", "launch_package", "mass_properties_sheet", "materials_list", "battery_inhibit_description", "hazard_summary"]


def build_all(design, engineering: dict | None = None, catalogue: Catalogue | None = None, root=None) -> dict[str, Doc]:
    """Return every document of the design, by id."""
    cat = catalogue or Catalogue(use_private=False)
    results = envelope.check(design, root)
    docs = [
        launch_package.envelope_report(design, results),
        budgets.mass_budget(design, root),
        budgets.power_budget(design, root),
        budgets.energy_budget(design, results, root),
        budgets.link_budget(design, results, root),
        budgets.data_budget(design, results, root),
        icd.electrical_icd(design, cat),
        icd.harness_list(design, cat),
        campaign.build_campaign(design, root),
        launch_package.launch_package(design, root),
        launch_package.mass_properties_sheet(design, root),
        launch_package.materials_list(design, engineering, root),
        launch_package.battery_inhibit_description(design, root),
        launch_package.hazard_summary(design, root),
    ]
    return {d.id: d for d in docs}


def generate(mission, engineering=None, out_dir="out", langs=LANGS, only: list[str] | None = None, catalogue: Catalogue | None = None, root=None,
             design_report=None) -> list[Path]:
    """Resolve a mission and write its documents. Returns the paths written.

    ``mission`` is a mission file or a configurator design report; ``design_report`` gives the report beside a mission file.
    """
    cat = catalogue or Catalogue(use_private=False)
    eng = load_engineering(engineering) if not isinstance(engineering, dict) else engineering
    design = resolve(mission, eng, cat, design_report=design_report)
    docs = build_all(design, eng, cat, root)
    paths = []
    for doc_id, doc in docs.items():
        if only and doc_id not in only:
            continue
        paths += write(doc, out_dir, langs)
    return paths
