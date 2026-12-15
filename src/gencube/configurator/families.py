"""The "fewest interface boards" analysis.

Each stack board of a set of catalogue parts is checked alone against a backbone profile, which
gives its adapter build. Boards whose builds are identical can share one build file. Two
counts are reported:

* ``strict``: same blank, same blocked pins and same connections and links (the definition
  asked for in the build brief);
* ``physical``: same blank, same connections and links. An adapter blank is open by default,
  so a pin that one board uses and another does not is open on both builds; boards that
  differ only in their blocked pins can be served by one physical build.

* ``merged``: one build may close a connection that a board does not need, provided that board
  has nothing on the pin concerned. Boards are grouped so that no connection of the group's
  build lands on a pin another member uses otherwise. This gives the fewest builds, and it
  holds only if every pin table is complete: a pin that a table leaves out is taken as
  unconnected on the board, which the source does not always say.

Options are taken at their defaults. A board without a recorded pin table cannot be placed.
"""

from __future__ import annotations

from ..core import Catalogue, apply_options, check_boards, proposal_to_build
from ..core.adapter import AdapterBuild
from ..core.part import stack_pin_names
from ..core.vocab import AdapterBlank, Category, function_kind
from .text import t

SKIP = {Category.mechanical_adapter, Category.reference_backbone, Category.structure}


def signature(build: AdapterBuild) -> tuple:
    """Strict identity of a build: blank, blocked pins, and connections with their links."""
    order = stack_pin_names().index
    return (str(build.blank), tuple(sorted(build.blocked_pins, key=order)), _connections(build))


def physical_signature(build: AdapterBuild) -> tuple:
    """Identity of the built hardware: blank and connections. Blocked pins are open on every build."""
    return (str(build.blank), _connections(build))


def _connections(build: AdapterBuild) -> tuple:
    return tuple(sorted((str(m.function), m.backbone_pin, m.board_pin, bool(m.link)) for m in build.mapping))


def adapter_families(cat: Catalogue, part_ids: list[str] | None = None, profile_id: str = "GC-A") -> dict:
    """Group the stack boards of ``part_ids`` (every catalogue part when None) by identical adapter build."""
    profile = cat.profile(profile_id)
    ids = list(part_ids) if part_ids else cat.ids("part")
    strict: dict[tuple, list[str]] = {}
    physical: dict[tuple, list[str]] = {}
    boards: list[dict] = []
    none_needed, no_table, not_stack, skipped = [], [], [], []
    for part_id in ids:
        part = cat.part(part_id)
        if part.category in SKIP:
            skipped.append(part.id)
            continue
        part = apply_options(part, {})
        if not part.stack.pins:
            (no_table if part.stack.type in ("PC104-H1H2", "unknown") else not_stack).append(part.id)
            continue
        result = check_boards(profile, [(part.id, part)])
        build = proposal_to_build(result.adapters[part.id], profile)
        if build.blank == AdapterBlank.none:
            none_needed.append(part.id)
            continue
        strict.setdefault(signature(build), []).append(part.id)
        physical.setdefault(physical_signature(build), []).append(part.id)
        boards.append({
            "id": part.id, "blank": str(build.blank), "connections": {(m.backbone_pin, m.board_pin) for m in build.mapping},
            "used": {pin for pin, pa in part.stack.pins.items() if function_kind(pa.function) != "none"},
        })
    merged = _merge(boards)

    def rows(groups: dict[tuple, list[str]], with_blocked: bool) -> list[dict]:
        out = []
        for sig, boards in sorted(groups.items(), key=lambda kv: (-len(kv[1]), kv[1][0])):
            connections = sig[-1]
            out.append({
                "blank": sig[0], "boards": sorted(boards), "connections": len(connections), "links": sum(1 for c in connections if c[3]),
                **({"blocked_pins": len(sig[1])} if with_blocked else {}),
            })
        return out

    analysed = sum(len(v) for v in strict.values())
    by_blank: dict[str, dict[str, int]] = {}
    for sig, boards in strict.items():
        by_blank.setdefault(sig[0], {"boards": 0, "builds_strict": 0, "builds_physical": 0})
        by_blank[sig[0]]["boards"] += len(boards)
        by_blank[sig[0]]["builds_strict"] += 1
    for sig in physical:
        by_blank[sig[0]]["builds_physical"] += 1
    for group in merged:
        by_blank[group["blank"]]["builds_merged"] = by_blank[group["blank"]].get("builds_merged", 0) + 1
    return {
        "profile": profile.id, "parts_considered": len(ids), "boards_needing_adapter": analysed, "boards_without_adapter": sorted(none_needed),
        "no_pin_table": sorted(no_table), "not_stack_boards": sorted(not_stack), "skipped": sorted(skipped),
        "builds_strict": rows(strict, True), "builds_physical": rows(physical, False), "builds_merged": merged, "by_blank": by_blank,
        "private_data_used": cat.private is not None,
    }


def _merge(boards: list[dict]) -> list[dict]:
    """Greedy grouping of boards that one build can serve (see the module text for the condition)."""
    groups: list[dict] = []
    for board in sorted(boards, key=lambda b: (-len(b["connections"]), b["id"])):
        for group in groups:
            if group["blank"] != board["blank"]:
                continue
            ok = all(c in board["connections"] or c[1] not in board["used"] for c in group["_connections"])
            ok = ok and all(all(c in m["connections"] or c[1] not in m["used"] for m in group["_members"]) for c in board["connections"])
            if ok:
                group["_members"].append(board)
                group["_connections"] |= board["connections"]
                break
        else:
            groups.append({"blank": board["blank"], "_members": [board], "_connections": set(board["connections"])})
    out = []
    for group in sorted(groups, key=lambda g: (-len(g["_members"]), g["_members"][0]["id"])):
        out.append({"blank": group["blank"], "boards": sorted(m["id"] for m in group["_members"]), "connections": len(group["_connections"]),
                    "links": sum(1 for c in group["_connections"] if c[0] != c[1])})
    return out


def families_text(result: dict, lang: str = "en", names: bool = True) -> str:
    """Render the analysis. With ``names`` false only counts are written (safe for the repository)."""
    lines = [t("families.title", lang, profile=result["profile"]), ""]
    lines.append(t("families.counts", lang, considered=result["parts_considered"], adapter=result["boards_needing_adapter"], none=len(result["boards_without_adapter"]),
                   no_table=len(result["no_pin_table"]), not_stack=len(result["not_stack_boards"]), skipped=len(result["skipped"])))
    lines.append(t("families.builds", lang, strict=len(result["builds_strict"]), physical=len(result["builds_physical"]), merged=len(result["builds_merged"]), boards=result["boards_needing_adapter"]))
    lines += ["", f"| {t('families.col_blank', lang)} | {t('families.col_boards', lang)} | {t('families.col_strict', lang)} | {t('families.col_physical', lang)} | {t('families.col_merged', lang)} |", "|---|---|---|---|---|"]
    for blank, row in sorted(result["by_blank"].items()):
        lines.append(f"| {t('blank.' + blank, lang)} | {row['boards']} | {row['builds_strict']} | {row['builds_physical']} | {row.get('builds_merged', 0)} |")
    for key, title in (("builds_strict", "families.strict_header"), ("builds_physical", "families.physical_header"), ("builds_merged", "families.merged_header")):
        shared = [b for b in result[key] if len(b["boards"]) > 1]
        sizes: dict[int, int] = {}
        for b in result[key]:
            sizes[len(b["boards"])] = sizes.get(len(b["boards"]), 0) + 1
        lines += ["", t(title, lang, builds=len(result[key]), shared=len(shared), served=sum(len(b["boards"]) for b in shared))]
        lines += ["", f"| {t('families.col_size', lang)} | {t('families.col_count', lang)} |", "|---|---|"]
        lines += [f"| {size} | {count} |" for size, count in sorted(sizes.items(), reverse=True)]
        if names:
            lines.append("")
            for i, b in enumerate(result[key], 1):
                lines.append(t("families.build_line", lang, n=i, blank=t("blank." + b["blank"], lang), boards=", ".join(b["boards"]), connections=b["connections"], links=b["links"]))
    if names:
        for key in ("boards_without_adapter", "no_pin_table"):
            if result[key]:
                lines += ["", t(f"families.{key}", lang, boards=", ".join(result[key]))]
    return "\n".join(lines) + "\n"
