"""Stored copy of the generic reduction of scripts/cataldo_wormhole_stability.py for the pull-request tests.

generic_reduction() linearizes the Einstein equations about a generic static background in SymPy; measured on the
x86-64 compute workstation with CPython 3.14.7 and SymPy 1.14.0, it takes 4.2 s of CPU in a cold process, which
every cold test worker paid in the first test that built a Cataldo closure. The tests read this copy instead. The
copy holds the srepr string of each value of the reduction, their sha256, the sha256 of the pinned script and the
SymPy version that wrote it. decode refuses a copy written for other script bytes or another SymPy release, or whose
values differ from their digest, and it rebuilds each value through a parser that calls the SymPy classes of the
srepr table on integer and boolean literals, with a string only as the name of a symbol or function, so no input
selects code. No random draw enters.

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


def _values_sha256(values: dict[str, str]) -> str:
    return hashlib.sha256(json.dumps(values, sort_keys=True).encode()).hexdigest()


def text(reduction: dict[str, Any]) -> str:
    """The JSON text of the copy; the comparisons read this text, since zlib builds compress it to different bytes."""
    values = {key: sp.srepr(value) for key, value in reduction.items()}
    body = {
        "reduction": values,
        "reduction_sha256": _values_sha256(values),
        "script_sha256": source_sha256(),
        "sympy": sp.__version__,
    }
    return json.dumps(body, indent=1, sort_keys=True, allow_nan=False) + "\n"


# The classes srepr writes for the reduction; a class outside the table is refused.
CONSTRUCTORS: dict[str, Any] = {
    cls.__name__: cls
    for cls in (sp.Add, sp.Mul, sp.Pow, sp.Integer, sp.Rational, sp.Symbol, sp.Function, sp.Derivative, sp.Tuple)
}
CONSTRUCTORS.update(exp=sp.exp, sin=sp.sin)
# Constructors whose first argument is a name: Symbol and Function take it as is, and no other position takes a
# string, since a constructor that sympifies a string evaluates it (Tuple does, also through a nested tuple).
NAMED = (sp.Symbol, sp.Function)
ASSUMPTIONS = frozenset({"real", "positive", "negative", "nonnegative", "nonzero", "integer", "commutative"})


def _build(node: ast.AST, name: bool = False) -> Any:
    if isinstance(node, ast.Constant) and type(node.value) is str:
        require(name, "a string outside the name of a symbol or function")
        return node.value
    if isinstance(node, ast.Constant) and type(node.value) in (int, bool):
        return node.value
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub) and isinstance(node.operand, ast.Constant):
        operand = node.operand.value
        if type(operand) is not int:
            raise RuntimeError("a negated literal that is not an integer")
        return -operand
    if isinstance(node, ast.Tuple):
        return tuple(_build(item) for item in node.elts)
    if isinstance(node, ast.Call):
        if isinstance(node.func, ast.Name):
            require(node.func.id in CONSTRUCTORS, f"constructor {node.func.id} is outside the srepr table")
            func = CONSTRUCTORS[node.func.id]
        else:
            # An applied undefined function, srepr Function('n0')(Symbol('y')).
            func = _build(node.func)
            require(isinstance(func, sp.core.function.UndefinedFunction), "a call of a value that is no function")
        names = func in NAMED
        # Function copies every keyword into the class it builds and takes further bases positionally, so it takes
        # one name and nothing else; Symbol takes its name and boolean assumptions from a fixed set.
        require(not names or len(node.args) == 1, "a name constructor with other positional arguments")
        require(not node.keywords or func is sp.Symbol, "keywords outside Symbol")
        args = [_build(item, name=names and i == 0) for i, item in enumerate(node.args)]
        require(not names or type(args[0]) is str, "a name constructor whose name is no string")
        kwargs: dict[str, Any] = {}
        for item in node.keywords:
            value = _build(item.value)
            require(item.arg in ASSUMPTIONS and type(value) is bool, "a keyword that is no boolean assumption")
            kwargs[str(item.arg)] = value
        return func(*args, **kwargs)
    raise RuntimeError(f"syntax {type(node).__name__} is outside srepr")


def parse(source: str) -> Any:
    """The SymPy value of one srepr string, built from SymPy classes and literals alone."""
    return _build(ast.parse(source, mode="eval").body)


def decode(data: bytes) -> dict[str, Any]:
    body = json.loads(gzip.decompress(data))
    require(isinstance(body, dict), "a copy that is no JSON object")
    require(set(body) == {"reduction", "reduction_sha256", "script_sha256", "sympy"}, "a copy with other fields")
    require(
        body["script_sha256"] == source_sha256(),
        "the stored reduction was written for other bytes of scripts/cataldo_wormhole_stability.py: rerun --out",
    )
    require(body["sympy"] == sp.__version__, f"the stored reduction was written by SymPy {body['sympy']}: rerun --out")
    values = body["reduction"]
    require(
        isinstance(values, dict) and all(type(value) is str for value in values.values()),
        "values that are no srepr text",
    )
    require(body["reduction_sha256"] == _values_sha256(values), "the stored values were edited: rerun --out")
    return {key: parse(value) for key, value in values.items()}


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
        "Tuple(('1 + 1',))",
        "Add((('1 + 1',),), Integer(1))",
        "Function('f')('1 + 1')",
        "Float(1)",
        "Symbol('y', real=1)",
        "Symbol('y', __class__=True)",
        "Function('f', ())",
        "Function('f', real=True)",
        "Function(Symbol('f', real=True))",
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
