"""Loader of the tables in ``data/mech``. Values may be bare or ``{value: ..., confidence: ...}``."""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml


def repo_root() -> Path:
    env = os.environ.get("GENCUBE_ROOT")
    if env:
        return Path(env).resolve()
    here = Path(__file__).resolve()
    for folder in here.parents:
        if (folder / "data" / "mech").is_dir():
            return folder
    raise FileNotFoundError("data/mech not found; set GENCUBE_ROOT")


def data_dir() -> Path:
    return repo_root() / "data" / "mech"


@lru_cache(maxsize=None)
def load(name: str) -> dict[str, Any]:
    """Load ``data/mech/<name>.yaml`` and check that it carries a schema key."""
    path = data_dir() / f"{name}.yaml"
    with open(path, encoding="utf-8") as fh:
        doc = yaml.safe_load(fh)
    if not isinstance(doc, dict) or not str(doc.get("schema", "")).startswith("gencube.mech."):
        raise ValueError(f"{path} has no gencube.mech schema key")
    return doc


def profile_pitch_mm(profile: str = "gc-a") -> float:
    """The board pitch of a backbone profile (``data/profiles``). The profile is its only source."""
    path = repo_root() / "data" / "profiles" / f"{profile.lower()}.yaml"
    with open(path, encoding="utf-8") as fh:
        node = yaml.safe_load(fh)["board_pitch"]
    if node.get("value") is None:
        raise ValueError(f"{path}: board_pitch is undecided; define it in the profile")
    return float(node["value"])


def val(node: Any) -> Any:
    """Return the bare value of a value-with-provenance node."""
    if isinstance(node, dict) and "value" in node:
        return node["value"]
    return node


def conf(node: Any, default: str = "unknown") -> str:
    """Return the confidence word of a node, or the default."""
    if isinstance(node, dict) and "confidence" in node:
        return str(node["confidence"])
    return default


def material(name: str) -> dict[str, Any]:
    mats = load("materials")["materials"]
    if name not in mats:
        raise KeyError(f"unknown material {name!r}")
    m = dict(mats[name])
    m["conductivity_w_mk"] = val(m.get("conductivity_w_mk"))
    return m
