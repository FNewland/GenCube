#!/usr/bin/env python3
"""Write docs/CORE_SCHEMA.md and docs/CORE_SCHEMA.fr.md from the models.

Field tables come from the pydantic models (English descriptions) and from
docs/fields.fr.yaml (French descriptions). Prose and worked examples come from
docs/schema_text.yaml. Run after any change to a model:

    python tools/gen_schema_doc.py            # write both files
    python tools/gen_schema_doc.py --list     # print Model.field keys with their English text
"""

from __future__ import annotations

import sys
import typing
from enum import Enum
from pathlib import Path

import yaml
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from gencube.core import vocab  # noqa: E402
from gencube.core.io import MODELS  # noqa: E402
from gencube.core.values import Provenance  # noqa: E402

INHERITED = set(Provenance.model_fields)


def sub_models(annotation) -> list[type[BaseModel]]:
    found = []
    if isinstance(annotation, type) and issubclass(annotation, BaseModel):
        found.append(annotation)
    for arg in typing.get_args(annotation):
        found += sub_models(arg)
    return found


def models_in_order() -> dict[str, list[type[BaseModel]]]:
    """Schema key -> its root model followed by the models it uses, each model listed once overall."""
    seen: set[str] = set()
    out: dict[str, list[type[BaseModel]]] = {}

    def walk(model, bucket):
        if model.__name__ in seen:
            return
        seen.add(model.__name__)
        bucket.append(model)
        for field in model.model_fields.values():
            for sub in sub_models(field.annotation):
                walk(sub, bucket)

    shared: list[type[BaseModel]] = []
    for name in ("Source", "Provenance", "Value", "Range"):
        from gencube.core import values

        walk(getattr(values, name), shared)
    out["shared"] = shared
    for key, model in MODELS.items():
        bucket: list[type[BaseModel]] = []
        walk(model, bucket)
        out[key] = bucket
    return out


def own_fields(model) -> list[tuple[str, object]]:
    inherits = issubclass(model, Provenance) and model is not Provenance
    return [(n, f) for n, f in model.model_fields.items() if not (inherits and n in INHERITED)]


def field_key(model, name: str) -> str:
    return f"{model.__name__}.{name}"


TYPE_WORDS = {
    "en": {"str": "text", "int": "integer", "float": "number", "bool": "true/false", "list": "list of {0}", "map": "map of {0} to {1}",
           "scalar": "scalar", "any": "any", "null": "null"},
    "fr": {"str": "texte", "int": "entier", "float": "nombre", "bool": "vrai/faux", "list": "liste de {0}", "map": "table de {0} vers {1}",
           "scalar": "scalaire", "any": "quelconque", "null": "null"},
}
SCALARS = {bool, int, float, str}


def type_text(annotation, lang: str = "en") -> str:
    words = TYPE_WORDS[lang]
    if annotation is type(None):
        return words["null"]
    if annotation is typing.Any:
        return words["any"]
    if isinstance(annotation, type):
        if issubclass(annotation, Enum):
            return annotation.__name__
        return words.get(annotation.__name__, annotation.__name__)
    origin = typing.get_origin(annotation)
    args = typing.get_args(annotation)
    if origin is typing.Literal:
        return " \\| ".join(f"`{a}`" for a in args)
    if origin is list:
        return words["list"].format(type_text(args[0], lang))
    if origin is dict:
        return words["map"].format(type_text(args[0], lang), type_text(args[1], lang))
    if args:
        plain = [a for a in args if a is not type(None)]
        if SCALARS <= set(plain):
            rest = [a for a in plain if a not in SCALARS]
            parts = [words["scalar"]] + [type_text(a, lang) for a in rest]
        else:
            parts = [type_text(a, lang) for a in plain]
        return " \\| ".join(dict.fromkeys(parts))
    return str(annotation)


def external_name(name: str, field) -> str:
    return field.alias or name


def all_keys() -> dict[str, str]:
    keys = {}
    for bucket in models_in_order().values():
        for model in bucket:
            for name, field in own_fields(model):
                keys[field_key(model, name)] = field.description
    return keys


WORDS = {
    "en": dict(field="Field", type="Type", req="Required", desc="Meaning", yes="yes", no="no", example="Worked example",
               also="Also carries the provenance fields `source`, `confidence`, `tier`, `note` (see Provenance).",
               vocab="Controlled vocabularies", word="Word", values="Values"),
    "fr": dict(field="Champ", type="Type", req="Obligatoire", desc="Signification", yes="oui", no="non", example="Exemple commenté",
               also="Porte aussi les champs de provenance `source`, `confidence`, `tier`, `note` (voir Provenance).",
               vocab="Vocabulaires contrôlés", word="Liste", values="Valeurs"),
}


def model_table(model, lang: str, fr: dict[str, str]) -> list[str]:
    w = WORDS[lang]
    lines = [f"#### `{model.__name__}`", ""]
    if issubclass(model, Provenance) and model is not Provenance:
        lines += [w["also"], ""]
    lines += [f"| {w['field']} | {w['type']} | {w['req']} | {w['desc']} |", "|---|---|---|---|"]
    for name, field in own_fields(model):
        text = field.description if lang == "en" else fr[field_key(model, name)]
        required = w["yes"] if field.is_required() else w["no"]
        lines.append(f"| `{external_name(name, field)}` | {type_text(field.annotation, lang)} | {required} | {text} |")
    return lines + [""]


def render(lang: str) -> str:
    text = yaml.safe_load((ROOT / "docs" / "schema_text.yaml").read_text(encoding="utf-8"))
    fr = yaml.safe_load((ROOT / "docs" / "fields.fr.yaml").read_text(encoding="utf-8"))
    w = WORDS[lang]
    out = [text["title"][lang], "", text["intro"][lang].rstrip(), ""]
    for key, bucket in models_in_order().items():
        section = text["sections"][key]
        out += [f"## {section['title'][lang]}", "", section["body"][lang].rstrip(), ""]
        if key != "shared":
            out += [f"### `{key}`", ""]
        for model in bucket:
            out += model_table(model, lang, fr)
        out += [f"### {w['example']}", "", section["example_note"][lang].rstrip(), "", "```yaml", section["example"].rstrip(), "```", ""]
    out += [f"## {w['vocab']}", "", text["vocab_intro"][lang].rstrip(), "", f"| {w['word']} | {w['values']} |", "|---|---|"]
    for name in sorted(vars(vocab)):
        obj = getattr(vocab, name)
        if isinstance(obj, type) and issubclass(obj, Enum) and obj is not vocab.StrEnum and obj.__module__ == vocab.__name__:
            out.append(f"| `{name}` | {', '.join(f'`{m.value}`' for m in obj)} |")
    out += ["", text["closing"][lang].rstrip(), ""]
    return "\n".join(out)


def main(argv: list[str]) -> int:
    if "--list" in argv:
        for key, description in all_keys().items():
            print(f"{key}: {description}")
        return 0
    for lang, name in (("en", "CORE_SCHEMA.md"), ("fr", "CORE_SCHEMA.fr.md")):
        (ROOT / "docs" / name).write_text(render(lang), encoding="utf-8")
        print(f"wrote docs/{name}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
