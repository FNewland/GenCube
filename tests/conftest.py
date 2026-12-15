"""Shared fixtures: the real repository (read-only, public tier) and a throw-away root with a private store."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest
import yaml

from gencube.core import Catalogue

REPO = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session")
def repo() -> Path:
    return REPO


@pytest.fixture(scope="session")
def public_cat() -> Catalogue:
    """The repository's own catalogue with the private store switched off."""
    return Catalogue(root=REPO, use_private=False)


def board(part_id: str, category: str = "custom", pins: dict | None = None, **extra) -> dict:
    """A minimal part record with a stack pin table."""
    record = {
        "schema": "gencube.part/1",
        "id": part_id,
        "identity": {"vendor": "Test", "model": part_id},
        "category": category,
        "provenance": {"source": {"title": "test fixture"}, "confidence": "assumed"},
        "stack": {"type": "PC104-H1H2", "pins": pins or {}},
    }
    record.update(extra)
    return record


CORE_PINS = {
    "H1-1": {"function": "CAN_A_L"}, "H1-3": {"function": "CAN_A_H"},
    "H1-41": {"function": "I2C_A_SDA"}, "H1-43": {"function": "I2C_A_SCL"},
    "H2-25": {"function": "P5V"}, "H2-26": {"function": "P5V"},
    "H2-27": {"function": "P3V3"}, "H2-28": {"function": "P3V3"},
    "H2-29": {"function": "GND"}, "H2-30": {"function": "GND"}, "H2-32": {"function": "GND"},
    "H2-45": {"function": "VBAT"}, "H2-46": {"function": "VBAT"},
}


class Sandbox:
    """A temporary GenCube root with its own private store."""

    def __init__(self, tmp: Path):
        self.root = tmp / "repo"
        self.private_dir = tmp / "private"
        (self.root / "catalogue" / "parts").mkdir(parents=True)
        (self.root / "data" / "profiles").mkdir(parents=True)
        (self.root / "data" / "payload_contracts").mkdir(parents=True)
        shutil.copy(REPO / "data" / "profiles" / "gc-a.yaml", self.root / "data" / "profiles")
        shutil.copy(REPO / "data" / "port_classes.yaml", self.root / "data")

    def public(self, record: dict) -> Path:
        path = self.root / "catalogue" / "parts" / f"{record['id']}.yaml"
        path.write_text(yaml.safe_dump(record, sort_keys=False), encoding="utf-8")
        return path

    def private(self, record_id: str, overlay: dict) -> Path:
        path = self.private_dir / "parts" / f"{record_id}.yaml"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(yaml.safe_dump({"schema": "gencube.part/1", "id": record_id, **overlay}, sort_keys=False), encoding="utf-8")
        return path

    def cat(self, use_private: bool = True) -> Catalogue:
        return Catalogue(root=self.root, private=self.private_dir, use_private=use_private)

    def repo_files_text(self) -> str:
        return "\n".join(p.read_text(encoding="utf-8") for p in self.root.rglob("*") if p.is_file())


@pytest.fixture
def sandbox(tmp_path) -> Sandbox:
    return Sandbox(tmp_path)
