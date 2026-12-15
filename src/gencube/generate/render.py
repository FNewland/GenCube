"""Document model of the generators and its Markdown and YAML writers.

A generator returns a :class:`Doc`: a title, blocks (headings, paragraphs, tables, lists) whose text is
held as i18n keys, and a ``data`` dictionary that becomes the machine-readable YAML. The same Doc renders
in English and in French.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from gencube.analysis.common import _plain
from gencube.analysis.i18n import LANGS, Translator, number
from gencube.core import local

t = Translator(Path(__file__).parent / "i18n")
GENERATED_SCHEMA = "gencube.generated/1"


@dataclass
class L:
    """Text held as an i18n key with parameters; parameters may themselves be localisable."""

    key: str
    params: dict = field(default_factory=dict)

    def text(self, lang: str) -> str:
        return t(self.key, lang, **{k: cell_text(v, lang) for k, v in self.params.items()})


def T(key: str, **params) -> L:
    return L(key, params)


@dataclass
class Loc:
    """Text that already exists in several languages (catalogue names, mission descriptions)."""

    value: Any

    def text(self, lang: str) -> str:
        return local(self.value, lang)


@dataclass
class Num:
    value: float | None
    digits: int = 2
    unit: str = ""

    def text(self, lang: str) -> str:
        if self.value is None:
            return t("common.unknown", lang)
        out = number(self.value, self.digits, lang)
        return f"{out}\u00a0{self.unit}" if self.unit else out


@dataclass
class Sig:
    """A number shown with its significant digits (spectrum breakpoints), with a decimal comma in French."""

    value: float

    def text(self, lang: str) -> str:
        out = f"{self.value:g}"
        return out.replace(".", ",") if lang == "fr" else out


@dataclass
class Join:
    """Several cells joined by a separator."""

    parts: list
    sep: str = "; "

    def text(self, lang: str) -> str:
        sep = self.sep
        if lang == "fr" and sep == "; ":
            sep = " ; "
        return sep.join(cell_text(p, lang) for p in self.parts if p is not None)


@dataclass
class Upload:
    """A missing data item of a part, written by the loader as "group: item"; shown with the core's wording."""

    designator: str
    entry: str

    def text(self, lang: str) -> str:
        group, _, item = self.entry.partition(": ")
        try:
            from gencube.core.completeness import item_text

            item = item_text(item, lang)
        except Exception:  # the core wording is optional; the bare key is still correct
            pass
        sep = " : " if lang == "fr" else ": "
        return f"{self.designator}{sep}{item} ({group})"


def cell_text(cell: Any, lang: str) -> str:
    if cell is None:
        return t("common.unknown", lang)
    if hasattr(cell, "text"):
        return cell.text(lang)
    if isinstance(cell, bool):
        return t("common.is_yes" if cell else "common.is_no", lang)
    if isinstance(cell, float):
        return number(cell, 2, lang)
    return str(cell)


def conf(confidence: str | None) -> L:
    return T(f"confidence.{confidence or 'unknown'}")


def status(value: str) -> L:
    return T(f"status.{value}")


@dataclass
class Doc:
    id: str
    title: L
    blocks: list = field(default_factory=list)
    data: dict = field(default_factory=dict)
    legal: bool = False        # carries legal, licensing or export content
    design: Any = None

    def h(self, key: str, level: int = 2, **params) -> None:
        self.blocks.append(("h", level, T(key, **params)))

    def p(self, key: str, **params) -> None:
        self.blocks.append(("p", T(key, **params)))

    def text(self, cell) -> None:
        self.blocks.append(("p", cell))

    def table(self, headers: list[str], rows: list[list]) -> None:
        self.blocks.append(("table", [T(h) for h in headers], rows))

    def items(self, cells: list) -> None:
        self.blocks.append(("list", cells))


def _escape(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ")


def render_markdown(doc: Doc, lang: str) -> str:
    out = [f"# {doc.title.text(lang)}", ""]
    d = doc.design
    if d is not None:
        out += [t("common.mission_line", lang, name=d.name, id=d.mission_id, version=d.version, size=d.size, profile=d.profile), ""]
    out += ["> " + t("common.statement", lang), ""]
    for block in doc.blocks:
        kind = block[0]
        if kind == "h":
            out += ["#" * block[1] + " " + block[2].text(lang), ""]
        elif kind == "p":
            out += [cell_text(block[1], lang), ""]
        elif kind == "list":
            out += [f"- {cell_text(c, lang)}" for c in block[1]] + [""]
        elif kind == "table":
            headers, rows = block[1], block[2]
            out.append("| " + " | ".join(_escape(h.text(lang)) for h in headers) + " |")
            out.append("|" + "---|" * len(headers))
            for row in rows:
                out.append("| " + " | ".join(_escape(cell_text(c, lang)) for c in row) + " |")
            out.append("")
    out += ["---", "", t("common.footer_analysis", lang), ""]
    if doc.legal:
        out += [t("common.legal_notice", lang), ""]
    out += [t("common.generated_by", lang), ""]
    return "\n".join(out)


def render_yaml(doc: Doc) -> str:
    d = doc.design
    body = {
        "schema": GENERATED_SCHEMA,
        "document": doc.id,
        "title": {lang: doc.title.text(lang) for lang in LANGS},
        "mission": None if d is None else {"id": d.mission_id, "name": d.name, "version": d.version, "size": d.size, "profile": d.profile},
        "status": "analysis",
        "status_note": {lang: t("common.statement", lang) for lang in LANGS},
        "data": doc.data,
    }
    if doc.legal:
        body["legal_notice"] = {lang: t("common.legal_notice", lang) for lang in LANGS}
    return yaml.safe_dump(_plain(body), sort_keys=False, allow_unicode=True, width=160)


def write(doc: Doc, out_dir: str | Path, langs=LANGS) -> list[Path]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for lang in langs:
        path = out_dir / f"{doc.id}.{lang}.md"
        path.write_text(render_markdown(doc, lang), encoding="utf-8")
        paths.append(path)
    path = out_dir / f"{doc.id}.yaml"
    path.write_text(render_yaml(doc), encoding="utf-8")
    paths.append(path)
    return paths
