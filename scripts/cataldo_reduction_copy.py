"""Stored copy of the generic reduction of scripts/cataldo_wormhole_stability.py for the pull-request tests.

generic_reduction() linearizes the Einstein equations about a generic static background in SymPy and takes about
4.2 s of CPU in a cold process, which every cold test worker paid in the first test that built a Cataldo closure.
The tests read this copy instead. The copy holds the srepr string of each value of the reduction, the sha256 of the
pinned script and the SymPy version that wrote it. load refuses a copy written for other script bytes or another
SymPy release, and it rebuilds each value through an allow-list parser that calls SymPy classes on literal arguments
alone, so the file carries data and no code. No random draw enters.

    "$PYTHON" -B -W error scripts/cataldo_reduction_copy.py --out tests/scripts/data/cataldo_generic_reduction.json.gz
    "$PYTHON" -B -W error scripts/cataldo_reduction_copy.py --check tests/scripts/data/cataldo_generic_reduction.json.gz
    "$PYTHON" -B -W error scripts/cataldo_reduction_copy.py --self-test
"""

from __future__ import annotations

import argparse
import ast
import gzip
import hashlib
import json
import sys
from functools import cache
from pathlib import Path
from typing import Any

import cataldo_wormhole_stability as cws
import sympy as sp

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "scripts" / "cataldo_wormhole_stability.py"
COPY = ROOT / "tests" / "scripts" / "data" / "cataldo_generic_reduction.json.gz"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def source_sha256() -> str:
    return hashlib.sha256(SOURCE.read_bytes()).hexdigest()


def text(reduction: dict[str, Any]) -> str:
    """The JSON text of the copy; the comparisons read this text, since zlib builds compress it to different bytes."""
    body = {
        "reduction": {key: sp.srepr(value) for key, value in reduction.items()},
        "script_sha256": source_sha256(),
        "sympy": sp.__version__,
    }
    return json.dumps(body, indent=1, sort_keys=True, allow_nan=False) + "\n"


@cache
def _constructors() -> dict[str, Any]:
    """Every SymPy class srepr can name: the Basic subclasses the sympy namespace exports, Function among them."""
    found = {}
    for name in dir(sp):
        value = getattr(sp, name)
        if isinstance(value, type) and issubclass(value, sp.Basic):
            found[name] = value
    return found


def _build(node: ast.AST) -> Any:
    if isinstance(node, ast.Constant) and type(node.value) in (int, str, bool):
        return node.value
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub) and isinstance(node.operand, ast.Constant):
        require(type(node.operand.value) is int, "a negated literal that is not an integer")
        return -node.operand.value
    if isinstance(node, ast.Tuple):
        return tuple(_build(item) for item in node.elts)
    if isinstance(node, ast.Call):
        if isinstance(node.func, ast.Name):
            require(node.func.id in _constructors(), f"constructor {node.func.id} is not a SymPy class")
            func = _constructors()[node.func.id]
        else:
            # An applied undefined function, srepr Function('n0')(Symbol('y')).
            func = _build(node.func)
            require(isinstance(func, sp.core.function.UndefinedFunction), "a call of a value that is no function")
        args = [_build(item) for item in node.args]
        kwargs = {item.arg: _build(item.value) for item in node.keywords}
        # A constructor that sympifies a string evaluates it (Tuple does), so a string enters only as the name of a
        # symbol or undefined function, and a keyword only as a boolean assumption.
        names = isinstance(func, type) and issubclass(func, (sp.Symbol, sp.Dummy)) or func is sp.Function
        require(all(type(a) is not str or (i == 0 and names) for i, a in enumerate(args)), "a string outside a name")
        require(
            all(key is not None and type(v) is bool for key, v in kwargs.items()), "a keyword that is no assumption"
        )
        return func(*args, **kwargs)
    raise RuntimeError(f"syntax {type(node).__name__} is outside srepr")


def parse(source: str) -> Any:
    """The SymPy value of one srepr string, built from SymPy classes and literals alone."""
    return _build(ast.parse(source, mode="eval").body)


def decode(data: bytes) -> dict[str, Any]:
    body = json.loads(gzip.decompress(data))
    require(
        body["script_sha256"] == source_sha256(),
        "the stored reduction was written for other bytes of scripts/cataldo_wormhole_stability.py: rerun --out",
    )
    require(body["sympy"] == sp.__version__, f"the stored reduction was written by SymPy {body['sympy']}: rerun --out")
    return {key: parse(value) for key, value in body["reduction"].items()}


@cache
def stored_reduction() -> dict[str, Any]:
    """The tests' stand-in for cws.generic_reduction, read once per process."""
    return decode(COPY.read_bytes())


def validate(reduction: dict[str, Any], written: str) -> None:
    rebuilt = {key: parse(value) for key, value in json.loads(written)["reduction"].items()}
    require(rebuilt.keys() == reduction.keys(), "the copy lost a key of the reduction")
    for key, value in reduction.items():
        require(rebuilt[key] == value, f"{key} does not survive the srepr round trip")


def self_test() -> None:
    y = sp.Symbol("y", real=True)
    sample = (sp.Function("n0")(y), sp.Derivative(sp.Function("X")(y), (y, 2)) * sp.Rational(-3, 2) + sp.exp(y))
    require(parse(sp.srepr(sample)) == sample, "a sample expression does not survive the round trip")
    refusals = (
        "__import__('os')",
        "Symbol('y').subs",
        "eval('1')",
        "Symbol(*('y',))",
        "Integer(1.5)",
        "[1]",
        "Tuple('1 + 1')",
        "Symbol('y', real='True')",
        "Symbol('y', **{'real': True})",
    )
    for refused in refusals:
        try:
            parse(refused)
        except RuntimeError:
            continue
        raise RuntimeError(f"the parser accepted {refused}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    mode.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        print("self-test passed")
        return
    reduction = cws.generic_reduction()
    written = text(reduction)
    validate(reduction, written)
    if args.out:
        args.out.write_bytes(gzip.compress(written.encode(), compresslevel=9, mtime=0))
        print(f"wrote {args.out}")
        return
    stored = gzip.decompress(args.check.read_bytes()).decode()
    if stored != written:
        sys.exit(f"{args.check} differs from the reduction the pinned script computes")
    print(f"{args.check} matches")


if __name__ == "__main__":
    main()
