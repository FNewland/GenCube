"""Helpers of the configurator tests: a throw-away GenCube root with the real profiles, contracts and form-factor tables."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest
import yaml

from gencube.core import Catalogue, MissionProject

REPO = Path(__file__).resolve().parents[2]
PRIVATE = Path("/home/claude/gencube_private")

CORE = {
    "H1-1": {"function": "CAN_A_L"}, "H1-3": {"function": "CAN_A_H"},
    "H1-41": {"function": "I2C_A_SDA"}, "H1-43": {"function": "I2C_A_SCL"},
    "H2-25": {"function": "P5V", "direction": "in"}, "H2-26": {"function": "P5V", "direction": "in"},
    "H2-27": {"function": "P3V3", "direction": "in"}, "H2-28": {"function": "P3V3", "direction": "in"},
    "H2-29": {"function": "GND"}, "H2-30": {"function": "GND"}, "H2-32": {"function": "GND"},
}
DONE = {g: {"status": "complete"} for g in ("pins", "electrical_limits", "grounding", "command_set", "mechanical_drawing", "thermal_limits", "inhibits")}


def board(part_id: str, category: str = "custom", pins: dict | None = None, **extra) -> dict:
    """A complete stack board: core pins only, 1 W class T0, 60 g, every data group complete."""
    record = {
        "schema": "gencube.part/1", "id": part_id, "identity": {"vendor": "Test", "model": part_id, "revision": "A"}, "category": category,
        "provenance": {"source": {"title": "test fixture"}, "confidence": "assumed"},
        "stack": {"type": "PC104-H1H2", "pins": dict(CORE if pins is None else pins)},
        "mechanical": {"hole_pattern": "pc104", "mass": {"value": 60, "unit": "g"}, "height_above_mm": 6.0, "height_below_mm": 2.0},
        "power": {"loads": {"nominal": {"value": 0.5, "unit": "W"}}},
        "thermal": {"thermal_class": "T0"}, "grounding": {"grounding_class": "rc_tied"}, "export_control": {"status": "none_known"},
        "completeness": dict(DONE),
    }
    record.update(extra)
    return record


def unit(part_id: str, category: str = "sun_sensor", **extra) -> dict:
    """A complete unit outside the stack with one CAN port."""
    record = board(part_id, category, pins={}, **extra)
    record["stack"] = {"type": "none"}
    record.setdefault("connectors", {"J1": {"type": "4-pin", "pins": {"1": {"function": "P5V"}, "2": {"function": "GND"}, "3": {"function": "CAN_A_H"}, "4": {"function": "CAN_A_L"}}}})
    record.setdefault("ports", {"main": {"port_class": "P3", "connector": "J1"}})
    record["mechanical"] = {"mounting": "tray", "mass": {"value": 30, "unit": "g"}, "size_mm": {"value": [40, 40, 20], "unit": "mm"}}
    return record


class Sandbox:
    def __init__(self, tmp: Path):
        self.root = tmp / "repo"
        self.private_dir = tmp / "private"
        (self.root / "catalogue" / "parts").mkdir(parents=True)
        shutil.copytree(REPO / "data", self.root / "data")

    def public(self, record: dict) -> str:
        (self.root / "catalogue" / "parts" / f"{record['id']}.yaml").write_text(yaml.safe_dump(record, sort_keys=False), encoding="utf-8")
        return record["id"]

    def private(self, record_id: str, overlay: dict) -> None:
        path = self.private_dir / "parts" / f"{record_id}.yaml"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(yaml.safe_dump({"schema": "gencube.part/1", "id": record_id, **overlay}, sort_keys=False), encoding="utf-8")

    def cat(self, use_private: bool = True) -> Catalogue:
        return Catalogue(root=self.root, private=self.private_dir, use_private=use_private)

    def mission(self, parts: list[dict], size: str = "1U", profile: str = "GC-A", **extra) -> MissionProject:
        raw = {"schema": "gencube.mission/1", "id": "test-mission", "identity": {"name": "Test mission"}, "size": size, "profile": profile, "parts": parts}
        raw.update(extra)
        return MissionProject.model_validate(raw)


def codes(design, severity: str | None = None) -> set[str]:
    return {n.code for n in design.notes if severity is None or n.severity == severity}


@pytest.fixture
def box(tmp_path) -> Sandbox:
    """A throw-away GenCube root. Test modules import this fixture by name."""
    return Sandbox(tmp_path)
