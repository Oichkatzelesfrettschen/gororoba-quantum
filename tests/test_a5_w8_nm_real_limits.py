"""The W8 -> N- arc controls: the arcs satisfy their germ equations, and the verdict rejects a mutant record."""

import importlib.util
import json
import sys
from pathlib import Path
from types import ModuleType

import sympy

RUN = Path(__file__).resolve().parents[1] / "docs/evidence/a5-exceptional-fibers/working/runs/w8-nm-real-limits"


def load() -> ModuleType:
    spec = importlib.util.spec_from_file_location("w8_nm_real_limits", RUN / "w8_nm_real_limits.py")
    if spec is None or spec.loader is None:
        raise ImportError(RUN)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def _on_arc(mod: ModuleType, name: str, germ: str) -> list[sympy.Expr]:
    r = sympy.Symbol("r")
    values = {
        sympy.Symbol(s): sympy.sympify(x.replace("^", "**"), locals={"r": r})
        for s, x in zip(mod.SLICE, mod.ARCS[name], strict=True)
    }
    return [sympy.expand(sympy.sympify(g.replace("^", "**")).subs(values)) for g in germ.split(",")]


def test_the_arcs_lie_where_the_record_says() -> None:
    mod = load()
    r = sympy.Symbol("r")
    for name in ("a", "b", "c", "iso", "b-tangent"):
        if any(_on_arc(mod, name, mod.J_W8)):
            raise AssertionError(f"{name}: J_W8 does not vanish")
    residuals = {name: _on_arc(mod, name, "s8") for name in ("a", "b", "c", "iso", "b-tangent")}
    if residuals != {"a": [11 * r], "b": [5 * r**3], "c": [7 * r**3], "iso": [0], "b-tangent": [0]}:
        raise AssertionError(f"Iso residuals differ from the README: {residuals}")
    if _on_arc(mod, "b-flip", mod.J_W8)[2] != 80 * r**4:
        raise AssertionError("the flipped arc should leave V(J_W8) at order 4")


def test_the_retained_record_passes_and_a_mutant_fails() -> None:
    mod = load()
    record = json.loads((RUN / "result.json").read_text(encoding="utf-8"))
    if mod.verdicts(record) or not record["predictions_held"]:
        raise AssertionError(mod.verdicts(record))
    record["arcs"]["b"]["pfaffian10_order"] = 2
    record["arcs"]["iso"]["iso_on_arc"][3] = "r"
    failed = mod.verdicts(record)
    if not any("b: ten-Pfaffian order 2" in f for f in failed) or not any(f.startswith("iso:") for f in failed):
        raise AssertionError(failed)
