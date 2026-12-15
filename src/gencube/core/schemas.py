"""Export of the JSON Schemas of every file type to ``schemas/``."""

from __future__ import annotations

import json
from pathlib import Path

from .io import MODELS


def schema_filename(schema_key: str) -> str:
    """``gencube.part/1`` -> ``gencube.part.1.schema.json``."""
    return schema_key.replace("/", ".") + ".schema.json"


def json_schema(schema_key: str) -> dict:
    schema = MODELS[schema_key].model_json_schema(by_alias=True)
    schema["$schema"] = "https://json-schema.org/draft/2020-12/schema"
    schema["$id"] = f"https://gencube.example/schemas/{schema_filename(schema_key)}"
    schema["title"] = schema_key
    return schema


def export_schemas(folder: str | Path) -> list[Path]:
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    written = []
    for key in MODELS:
        path = folder / schema_filename(key)
        path.write_text(json.dumps(json_schema(key), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        written.append(path)
    return written
