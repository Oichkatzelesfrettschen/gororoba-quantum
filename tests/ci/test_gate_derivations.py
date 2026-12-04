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
COHORTS = {
    "conditional-ramsey": ("conditional_ramsey", "qi_coupler_zz_map.py"),
    "kingston-xx-arm": ("bit4_idle_phase.py", "bit4_xx_isa.py"),
    "photonic-herald-probability": ("a5_photonic_replay.py", "a5-photonic-crosschecks/spectrum.py"),
    "a5-spectral-clock": ("a5_spectral_clock.py",),
    "belenos-mode-swap-repeat": ("belenos_mode_swap_interleaved.py",),
    "cataldo-wormhole": ("cataldo_wormhole_",),
    "a5-zero-divisor-clock": ("a5_zero_divisor_clock.py",),
}
"""Programs of each indexed result: a gate whose command runs one carries the derivation of that section."""


def pointers() -> dict[str, str]:
    return {gate["name"]: gate["derivation"] for gate in manifest.gates(ROOT) if "derivation" in gate}


def listed_gates(text: str) -> dict[str, set[str]]:
    """Gate ids on the Gates line of each second-level section, keyed by the section's anchor."""
    listed: dict[str, set[str]] = {}
    anchor = ""
    in_gates = False
    for line in text.splitlines():
        if line.startswith("## "):
            anchor = links.slugify(links.heading_text(line[3:]))
            listed[anchor] = set()
            in_gates = False
        elif anchor and line.startswith("- "):
            in_gates = line.startswith("- **Gates.**")
        elif not line.startswith("  "):
            in_gates = False
        if anchor and in_gates:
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


def test_listing_reads_the_gates_item_of_each_section() -> None:
    text = (
        "## First part\n- **Gates.** `core-1`,\n  `sources-a-b`.\n- **Class.** `core-9`\n"
        "## Second\n- **Gates.** None.\n\n`core-8`\n"
    )
    if listed_gates(text) != {"first-part": {"core-1", "sources-a-b"}, "second": set()}:
        raise AssertionError(listed_gates(text))


def uncovered(gates: list[dict[str, str]]) -> list[str]:
    """Gates whose command runs a program of a cohort and whose derivation is not that cohort's section."""
    return [
        gate["name"]
        for gate in gates
        for anchor, programs in COHORTS.items()
        if any(program in gate["cmd"] for program in programs) and gate.get("derivation") != f"{INDEX}#{anchor}"
    ]


def test_every_gate_of_a_cohort_carries_its_derivation() -> None:
    missing = uncovered(manifest.gates(ROOT))
    if missing:
        raise AssertionError(f"gates of an indexed program without its derivation: {missing}")
    stripped = [{"name": "x", "cmd": '"$PYTHON" scripts/a5_spectral_clock.py --self-test'}]
    if uncovered(stripped) != ["x"]:
        raise AssertionError("a cohort gate without a derivation passes")
