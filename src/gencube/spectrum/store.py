"""Imported occupancy data in the private store (``<private>/spectrum/<source>.json``).

Imported files are third-party data: SatNOGS under CC BY-SA 4.0, ISED extracts under their
own licence, ITU data that may not be redistributed, and IARU pages with no stated terms.
None of it goes into the repository; the store refuses a path inside it.
"""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

from gencube.core import find_repo_root
from gencube.core.errors import DataError
from gencube.core.store import is_inside, private_root_default

from .importers import Occupancy, load_formats

SCHEMA = "gencube.occupancy/1"
SOURCES = ("satnogs", "ised", "itu", "iaru")


class OccupancyStore:
    def __init__(self, private: str | Path | None = None, root: str | Path | None = None):
        self.folder = (Path(private).expanduser() if private else private_root_default()) / "spectrum"
        try:
            repo = Path(root) if root else find_repo_root()
        except DataError:
            repo = None
        if repo is not None and is_inside(self.folder, repo):
            raise DataError("error.private_in_repo", path=str(self.folder), repo=str(repo))
        self.root = root

    def path(self, source: str) -> Path:
        return self.folder / f"{source}.json"

    def save(self, source: str, records: list[Occupancy], origin: str, today: date | None = None) -> Path:
        terms = load_formats(self.root)["sources"][source]
        doc = {
            "schema": SCHEMA, "source": source, "imported": (today or date.today()).isoformat(), "file": Path(origin).name,
            "licence": terms["licence"], "redistribute": terms["redistribute"], "records": [r.as_dict() for r in records],
        }
        self.folder.mkdir(parents=True, exist_ok=True)
        self.path(source).write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
        return self.path(source)

    def info(self) -> dict[str, dict | None]:
        """Per source: import date, file name, record count and terms; None when nothing is imported."""
        out: dict[str, dict | None] = {}
        for source in SOURCES:
            if self.path(source).is_file():
                doc = json.loads(self.path(source).read_text(encoding="utf-8"))
                out[source] = {"imported": doc["imported"], "file": doc["file"], "records": len(doc["records"]), "licence": doc["licence"], "redistribute": doc["redistribute"]}
            else:
                out[source] = None
        return out

    def load(self, sources: tuple[str, ...] = SOURCES) -> list[Occupancy]:
        out: list[Occupancy] = []
        for source in sources:
            if self.path(source).is_file():
                doc = json.loads(self.path(source).read_text(encoding="utf-8"))
                out.extend(Occupancy.from_dict(r) for r in doc["records"])
        return out
