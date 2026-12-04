"""The Iso -> N- arc controls: the arcs lie where the record says, and the verdict rejects mutant records."""

import importlib.util
import json
import sys
from pathlib import Path
from types import ModuleType

import sympy

RUN = Path(__file__).resolve().parents[1] / "docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-real-limits"


def load() -> ModuleType:
    spec = importlib.util.spec_from_file_location("iso_nm_real_limits", RUN / "iso_nm_real_limits.py")
    if spec is None or spec.loader is None:
        raise ImportError(RUN)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def _on_arc(mod: ModuleType, name: str, germ: str) -> list[sympy.Expr]:
    return list(mod._on_arc(mod.ARCS, name, germ))


def test_the_arcs_lie_where_the_record_says() -> None:
    mod = load()
    r = sympy.Symbol("r")
    for name in ("iso-line", "iso-c", "b-tangent"):
        if any(_on_arc(mod, name, mod.J_ISO)):
            raise AssertionError(f"{name}: J0 does not vanish")
    residuals = {name: _on_arc(mod, name, "s8") for name in mod.ARCS}
    expected = {"iso-line": [0], "iso-c": [0], "iso-flip": [0], "b-tangent": [0], "w8-a": [11 * r]}
    if residuals != expected:
        raise AssertionError(f"Iso residuals differ from the README: {residuals}")
    if _on_arc(mod, "iso-flip", mod.J_ISO)[3] != 218 * r**2:
        raise AssertionError("the flipped arc should leave V(J0) at order 2")
    if any(_on_arc(mod, "w8-a", mod.w8.J_W8)):
        raise AssertionError("w8-a: J_W8 does not vanish")
    if mod.check_arcs():
        raise AssertionError(mod.check_arcs())


def test_a_mutated_arc_or_germ_is_reported() -> None:
    mod = load()
    flipped = dict(mod.ARCS, **{"iso-line": mod.ARCS["iso-flip"]})
    if not mod.check_arcs(flipped):
        raise AssertionError("an Iso arc with s9 reversed passes")
    if not mod.check_arcs(germ=mod.J_ISO.replace("+4*s1*s9", "-4*s1*s9")):
        raise AssertionError("a germ with a reversed term passes")


def test_the_retained_record_passes_and_a_mutant_fails() -> None:
    mod = load()
    record = json.loads((RUN / "result.json").read_text(encoding="utf-8"))
    if mod.verdicts(record) or not record["predictions_held"]:
        raise AssertionError(mod.verdicts(record))
    record["arcs"]["iso-line"]["pfaffian10_order"] = 4
    record["limits"][1]["relations17_nonzero"] = 3
    failed = mod.verdicts(record)
    if not any("iso-line: ten-Pfaffian order 4" in f for f in failed) or not any("iso-c" in f for f in failed):
        raise AssertionError(failed)


def test_residuals_are_named_and_the_degree_20_exclusion_is_gated() -> None:
    mod = load()
    record = json.loads((RUN / "result.json").read_text(encoding="utf-8"))
    names = mod.w8.J_ISO.split(",")
    if any(list(row["iso_on_arc"]) != sorted(names) for row in record["arcs"].values()):
        raise AssertionError("iso_on_arc is not keyed by the generators of the residual set")
    if record["arcs"]["w8-a"]["iso_on_arc"]["s8"] != "11*r" or record["arcs"]["iso-flip"]["iso_on_arc"]["s8"] != "0":
        raise AssertionError("the s8 residual is not under its own name")
    record["limits"][1]["primes24"][0][2] = 0
    if not any("degree 20 expected False" in f for f in mod.verdicts(record)):
        raise AssertionError("an iso-c limit on the degree-20 prime passes")


def test_the_selection_and_script_identities_reject_a_mutant() -> None:
    mod = load()
    sel = mod.selection_check(mod.selection_of(mod.SOURCE_LOG), mod.selection_of(mod.w8.SOURCE_LOG))
    if not sel["iso_in_w8"] or sel["extra"] != list(mod.ISO_EXTRA):
        raise AssertionError(sel)
    if mod.selection_check([*sel["iso"][:-1], 127], sel["w8"])["iso_in_w8"]:
        raise AssertionError("a foreign Pfaffian passes the inclusion")
    iso_lines = mod._lines(mod.SOURCE)
    w8_lines = mod._lines(mod.w8.SOURCE)
    if mod.script_identity(iso_lines, w8_lines)["c_lines_equal"] != 105:
        raise AssertionError("the retained slice scripts differ")
    changed = list(iso_lines)
    changed[0] += " "
    if mod.script_identity(changed, w8_lines)["head_equal"]:
        raise AssertionError("a changed byte passes the identity")
