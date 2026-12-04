"""Contract between ci/gates.json and the derivation index: a gate's derivation field names a tracked Markdown section,
and each section of docs/notes/topics/flagship-derivations.md lists exactly the gates that point at it.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import manifest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import check_markdown_links as links  # noqa: E402

INDEX = "docs/notes/topics/flagship-derivations.md"
GATE_NAME = re.compile(r"`((?:core|sources)-[a-z0-9-]+)`")


def pointers() -> dict[str, str]:
    return {gate["name"]: gate["derivation"] for gate in manifest.gates(ROOT) if "derivation" in gate}


def listed_gates(text: str) -> dict[str, set[str]]:
    """Gate ids on the Gates line of each second-level section, keyed by the section's anchor."""
    listed: dict[str, set[str]] = {}
    anchor = ""
    for line in text.splitlines():
        if line.startswith("## "):
            anchor = links.slugify(links.heading_text(line[3:]))
            listed[anchor] = set()
        elif anchor and line.startswith("- **Gates.**"):
            listed[anchor] |= set(GATE_NAME.findall(line))
    return listed


def test_every_derivation_names_a_tracked_section() -> None:
    found = pointers()
    if not found:
        raise AssertionError("no gate carries a derivation field")
    for name, pointer in found.items():
        path, _, anchor = pointer.partition("#")
        target = ROOT / path
        if not target.is_file() or not anchor:
            raise AssertionError(f"{name}: {pointer} names no file with a section")
        if anchor not in links.anchors_of(target.read_text(encoding="utf-8")):
            raise AssertionError(f"{name}: {path} has no heading with anchor {anchor}")


def test_index_sections_and_gate_pointers_agree() -> None:
    listed = listed_gates((ROOT / INDEX).read_text(encoding="utf-8"))
    pointing: dict[str, set[str]] = {anchor: set() for anchor in listed}
    for name, pointer in pointers().items():
        path, _, anchor = pointer.partition("#")
        if path == INDEX:
            pointing.setdefault(anchor, set()).add(name)
    if listed != pointing:
        raise AssertionError(f"index lists {listed}, gates point at {pointing}")


def test_listing_reads_one_gates_line_per_section() -> None:
    text = "## First part\n- **Gates.** `core-1`, `sources-a-b`.\n## Second\n- **Gates.** None.\n"
    if listed_gates(text) != {"first-part": {"core-1", "sources-a-b"}, "second": set()}:
        raise AssertionError(listed_gates(text))
