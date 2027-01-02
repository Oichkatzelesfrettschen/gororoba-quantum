"""Holds each arithmetic seed expression that the scan reads to a row of ci/seed_sums.json with its values.

ci/seed_provenance.py accounts a seed that stands as a literal. A seed such as SEED + index has no literal of its own;
this scan reads each arithmetic expression in a seed position of the Python files that seed_provenance.scanned_files
lists outside tests/, and of the tracked Python files under results/:

- the first argument of a generator constructor or seeding call, or an element of the list it takes;
- a keyword argument, dict entry, assignment or range bound whose name is a seed name, and the return value of a
  function with a seed name;
- the spawn_key of a SeedSequence, and a counter with a seed name that arithmetic advances;
- a positional argument whose parameter has a seed name, in a function of the same file or a top-level one that the file
  imports from scripts/, gororoba_quantum/ or ci/;
- a name that such a position reads and that its function binds once, to an arithmetic expression;
- arithmetic on a module integer whose name ends in SEED, SEED_BASE, SEED_TRANSPILER or SEED_SIMULATOR.

Outside the scan stay a seed that passes through a second name, a method or a string, a quotient with `/`, a set
operation on a name for several seeds, an argument of a function that its file defines more than once, and a range whose
loop binds more than one name. An index set of values rests on
the reading that its source names, and one of a constant or a record is read again on each check.

Each expression is keyed by (file, function, text) and takes one row of ci/seed_sums.json:

- sums: over gives the index set of each term that is no module integer, and values lists each seed. The check
  evaluates the text again over the sets and compares every value.
- open: the index is given at run time and no retained record holds it; the row states where it comes from.
- other: the expression sets no generator, or a retained rule outside this file accounts it; the row states which.

An index set is one of:

- {"range": N}, with N an integer or a module constant, or "key" for one entry of a module dict;
- {"constant": NAME}, an integer or the elements of a tuple; "positions": true takes the positions of a tuple or dict,
  and "file" names another module that binds it;
- {"values": [...], "source": TEXT}, or {"ranges": [[START, STOP], ...], "source": TEXT};
- {"record": PATH, "field": "rows[].witness"}, whose field walks keys and lists, values[1] being one element;
  "positions": true takes the positions of what it reaches.

A term "i, j" takes pairs. A counter such as seed += 1 is evaluated as seed + 1, over the values that seed has before.
A row with recorded, {"record": PATH, "field": FIELD}, is held to the seeds that a retained
record states: they are the values, less the "missing" ones that the retained run did not reach; "with" names the files
whose rows hold the other seeds of the field.

Usage: "$PYTHON" ci/seed_sums.py (--check | --write | --list)
--write evaluates the rows again and writes their values. --check --no-records reads no record: a row
with an index set in one stays unevaluated, and no row is held to one; it serves a sparse checkout.
"""

from __future__ import annotations

import argparse
import ast
import functools
import gzip
import itertools
import json
import operator
import re
import sys
from collections import defaultdict
from collections.abc import Callable, Iterator
from typing import Any

import seed_provenance as provenance

sys.path.insert(0, str(provenance.ROOT / "gororoba_quantum"))

import parallel

LEDGER = provenance.ROOT / "ci" / "seed_sums.json"
CONSTRUCTORS = frozenset(
    ("default_rng", "SeedSequence", "Random", "RandomState", "seed", "PCG64", "PCG64DXSM", "MT19937", "Philox", "SFC64")
    + ("manual_seed", "random_seed")
)
SEED_CONSTANT = re.compile(r"(^|_)SEED(_BASE|_TRANSPILER|_SIMULATOR)?$")
IMPORTED = re.compile(r"^\s*(?:from|import)\s+(\w+)", re.MULTILINE)
OPERATORS: dict[type[ast.operator], Callable[[Any, Any], Any]] = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.BitXor: operator.xor,
    ast.BitAnd: operator.and_,
    ast.BitOr: operator.or_,
    ast.FloorDiv: operator.floordiv,
    ast.LShift: operator.lshift,
    ast.RShift: operator.rshift,
}
# Node types without a visitor below and without a child that has one; most nodes of a module are among them.
LEAVES = frozenset(
    {ast.Name, ast.Constant, ast.Load, ast.Store, ast.Del}
    | {kind for base in (ast.operator, ast.unaryop, ast.cmpop, ast.boolop) for kind in base.__subclasses__()}
)
Key = tuple[str, str, str]


class SumError(Exception):
    """A seed expression without a row, or a row that differs from its source."""


@functools.cache
def seedy(name: str | None) -> bool:
    return name is not None and (provenance.seed_name(name) or provenance.seeds_name(name))


def constant_name(node: ast.AST) -> str | None:
    return node.id if isinstance(node, ast.Name) else node.attr if isinstance(node, ast.Attribute) else None


def on_seed_constant(node: ast.AST) -> bool:
    """Arithmetic with a term that is a constant with a seed name."""
    if not isinstance(node, ast.BinOp):
        return False
    return any(
        on_seed_constant(side) or bool(SEED_CONSTANT.search(constant_name(side) or ""))
        for side in (node.left, node.right)
    )


def arithmetic(node: ast.AST) -> Iterator[ast.BinOp]:
    """The expression, the elements of the list or tuple it is, or the element of its comprehension."""
    if isinstance(node, ast.BinOp):
        if not isinstance(node.op, ast.Div):
            yield node
    elif isinstance(node, ast.List | ast.Tuple):
        for element in node.elts:
            yield from arithmetic(element)
    elif isinstance(node, ast.ListComp | ast.GeneratorExp):
        yield from arithmetic(node.elt)


@functools.cache
def parameters(module: str) -> dict[str, list[str]]:
    """The positional parameters of each top-level function of a module in the directories the scripts import from."""
    for directory in ("scripts", "gororoba_quantum", "ci"):
        if module.isidentifier() and (path := provenance.ROOT / directory / f"{module}.py").is_file():
            return {
                node.name: [a.arg for a in node.args.posonlyargs + node.args.args]
                for node in ast.parse(path.read_bytes()).body
                if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef)
            }
    return {}


@functools.cache
def takes_seed(module: str) -> bool:
    return any(seedy(name) for names in parameters(module).values() for name in names)


def statements(node: ast.AST) -> Iterator[ast.stmt]:
    """Every statement below a node; expressions, which hold none, are not walked."""
    for block in ("body", "handlers", "cases", "orelse", "finalbody"):
        for child in getattr(node, block, None) or []:
            if isinstance(child, ast.stmt):
                yield child
            yield from statements(child)


class Reader(ast.NodeVisitor):
    """Collects (function, text) of each arithmetic seed expression of one module."""

    def __init__(self, tree: ast.Module) -> None:
        self.found: set[tuple[str, str]] = set()
        self.function = "<module>"
        self.scope: ast.AST | None = None
        self.bindings: dict[ast.AST, dict[str, list[ast.expr]]] = {}
        signatures: dict[str, list[list[str]]] = defaultdict(list)
        below = list(statements(tree))
        for node in below:
            if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
                signatures[node.name].append([a.arg for a in node.args.posonlyargs + node.args.args])
        self.signatures = {name: found[0] for name, found in signatures.items() if len(found) == 1}
        self.modules: dict[str, str] = {}
        for node in below:
            if isinstance(node, ast.ImportFrom) and node.module and not node.level:
                known = parameters(node.module)
                self.signatures |= {a.asname or a.name: known[a.name] for a in node.names if a.name in known}
            elif isinstance(node, ast.Import):
                self.modules |= {a.asname or a.name: a.name for a in node.names}

    def generic_visit(self, node: ast.AST) -> None:
        """ast.NodeVisitor.generic_visit without the leaves."""
        for field in node._fields:
            value = getattr(node, field, None)
            for child in value if isinstance(value, list) else (value,):
                if isinstance(child, ast.AST) and type(child) not in LEAVES:
                    self.visit(child)

    def parameters_of(self, function: ast.expr) -> list[str]:
        if isinstance(function, ast.Attribute) and isinstance(function.value, ast.Name):
            return parameters(self.modules.get(function.value.id, "")).get(function.attr, [])
        return self.signatures.get(function.id, []) if isinstance(function, ast.Name) else []

    def take(self, node: ast.AST, listed: bool = False) -> None:
        if listed and isinstance(node, ast.List | ast.Tuple) and any(isinstance(e, ast.BinOp) for e in node.elts):
            self.found.add((self.function, ast.unparse(node)))
            return
        if isinstance(node, ast.Name) and len(values := self.bound(node.id)) == 1:
            node = values[0]
        for expression in arithmetic(node):
            self.found.add((self.function, ast.unparse(expression)))

    def bound(self, name: str) -> list[ast.expr]:
        """What the enclosing function binds to a name; one that a loop, a with or a tuple binds counts twice."""
        if self.scope is None:
            return []
        if self.scope not in self.bindings:
            table = self.bindings[self.scope] = defaultdict(list)
            for child in statements(self.scope):
                if isinstance(child, ast.Assign):
                    targets: list[ast.expr] = child.targets
                elif isinstance(child, ast.AnnAssign | ast.AugAssign | ast.For | ast.AsyncFor):
                    targets = [child.target]
                elif isinstance(child, ast.With | ast.AsyncWith):
                    targets = [item.optional_vars for item in child.items if item.optional_vars]
                else:
                    continue
                if (
                    isinstance(child, ast.Assign | ast.AnnAssign)
                    and isinstance(targets[0], ast.Name)
                    and not targets[1:]
                ):
                    table[targets[0].id] += [child.value] if child.value else []
                    continue
                for node in (node for target in targets for node in ast.walk(target) if isinstance(node, ast.Name)):
                    table[node.id] += [node, node]
        return self.bindings[self.scope].get(name, [])

    def function_scope(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> None:
        outer = self.function, self.scope
        self.function, self.scope = node.name, node
        self.generic_visit(node)
        self.function, self.scope = outer

    visit_FunctionDef = function_scope
    visit_AsyncFunctionDef = function_scope

    def visit_Call(self, node: ast.Call) -> None:
        name = provenance.call_name(node) or ""
        if name in CONSTRUCTORS and node.args:
            self.take(node.args[0], listed=True)
        for keyword in node.keywords:
            if seedy(keyword.arg) or keyword.arg == "spawn_key":
                self.take(keyword.value, listed=keyword.arg == "spawn_key")
        for parameter, argument in zip(self.parameters_of(node.func), node.args, strict=False):
            if seedy(parameter):
                self.take(argument)
        self.generic_visit(node)

    def visit_Assign(self, node: ast.Assign) -> None:
        if any(seedy(provenance.target_name(target)) for target in node.targets):
            self.take(node.value)
        self.generic_visit(node)

    def visit_AugAssign(self, node: ast.AugAssign) -> None:
        name = provenance.target_name(node.target)
        whole = isinstance(node.value, ast.Constant | ast.Name | ast.BinOp)
        union = isinstance(node.op, ast.BitOr | ast.BitAnd) and name is not None and provenance.seeds_name(name)
        if whole and not union and type(node.op) in OPERATORS and seedy(name):
            self.found.add((self.function, ast.unparse(node)))
        self.generic_visit(node)

    def visit_AnnAssign(self, node: ast.AnnAssign) -> None:
        if node.value is not None and seedy(provenance.target_name(node.target)):
            self.take(node.value)
        self.generic_visit(node)

    def visit_Dict(self, node: ast.Dict) -> None:
        for key, value in zip(node.keys, node.values, strict=True):
            if isinstance(key, ast.Constant) and isinstance(key.value, str) and seedy(key.value):
                self.take(value)
        self.generic_visit(node)

    def visit_Return(self, node: ast.Return) -> None:
        if node.value is not None and seedy(self.function):
            self.take(node.value)
        self.generic_visit(node)

    def loop(self, node: ast.For | ast.comprehension) -> None:
        name = provenance.target_name(node.target) if isinstance(node.target, ast.Name) else None
        if seedy(name) and isinstance(node.iter, ast.Call) and provenance.call_name(node.iter) == "range":
            for bound in node.iter.args:
                self.take(bound)
        self.generic_visit(node)

    visit_For = loop
    visit_comprehension = loop

    def visit_BinOp(self, node: ast.BinOp) -> None:
        if on_seed_constant(node):
            self.found.add((self.function, ast.unparse(node)))
        else:
            self.generic_visit(node)


def text_sums(text: str) -> set[tuple[str, str]]:
    if not provenance.may_seed(text) and not any(map(takes_seed, set(IMPORTED.findall(text)))):
        return set()
    tree = ast.parse(text)
    reader = Reader(tree)
    reader.visit(tree)
    return reader.found


def file_sums(relative: str) -> list[tuple[str, str]]:
    return sorted(text_sums((provenance.ROOT / relative).read_text(encoding="utf-8")))


def scanned_files() -> list[str]:
    results = sorted(p for p in provenance.tracked_files() if p.startswith("results/") and p.endswith(".py"))
    present = [path for path in results if (provenance.ROOT / path).is_file()]
    return [path for path in provenance.scanned_files() if not path.startswith("tests/")] + present


def scan(shard: int | None = None) -> set[Key]:
    """The expressions of every scanned file, or of one shard of them (seed_provenance.shard_of)."""
    files = [path for path in scanned_files() if shard is None or provenance.shard_of(path) == shard]
    found = zip(files, parallel.ordered_map(file_sums, files), strict=True)
    return {(path, function, text) for path, sums in found for function, text in sums}


def module_constant(relative: str, name: str, entry: str | None = None) -> Any:
    """The literal a module binds to a name once at its top level: one entry of a dict, or the texts of its keys."""
    tree = ast.parse((provenance.ROOT / relative).read_text(encoding="utf-8"))
    bound = [
        node.value
        for node in tree.body
        if isinstance(node, ast.Assign | ast.AnnAssign)
        and node.value is not None
        and name
        in {provenance.target_name(t) for t in (node.targets if isinstance(node, ast.Assign) else [node.target])}
    ]
    if len(bound) != 1:
        raise SumError(f"{relative}: {name} is bound {len(bound)} times")
    if entry is not None:
        return ast.literal_eval(bound[0])[entry]
    if isinstance(bound[0], ast.Dict):
        return [ast.unparse(key) if key is not None else None for key in bound[0].keys]
    return ast.literal_eval(bound[0])


def record_field(record: str, field: str) -> list[Any]:
    """The values a field path of a retained JSON record reaches: rows[].witness walks each element of rows."""
    if record.endswith(".gz"):
        data = json.loads(gzip.decompress((provenance.ROOT / record).read_bytes()))
    else:
        data = json.loads(provenance.retained_text(record))
    reached = [data]
    for step in field.split("."):
        name, _, place = step.removesuffix("]").partition("[")
        reached = [value for item in reached for value in (item.values() if name == "*" else [item[name]])]
        if place:
            reached = [item[int(place)] for item in reached]
        elif step.endswith("[]"):
            reached = [value for item in reached for value in item]
    return reached


def index_set(relative: str, source: dict[str, Any]) -> list[Any]:
    if "values" in source:
        return list(source["values"])
    if "ranges" in source:
        return list(dict.fromkeys(value for start, stop in source["ranges"] for value in range(start, stop)))
    if "record" in source:
        reached = record_field(source["record"], source["field"])
        return list(range(len(reached))) if source.get("positions") else list(dict.fromkeys(map(hashable, reached)))
    path = source.get("file", relative)
    if "range" in source:
        bound = source["range"]
        return list(range(bound if isinstance(bound, int) else module_constant(path, bound, source.get("key"))))
    value = module_constant(path, source["constant"])
    if source.get("positions"):
        return list(range(len(value)))
    return [value] if isinstance(value, int) else list(value)


def hashable(value: Any) -> Any:
    return tuple(value) if isinstance(value, list) else value


def evaluate(node: ast.AST, terms: dict[str, Any]) -> Any:
    text = ast.unparse(node)
    if text in terms:
        return terms[text]
    if isinstance(node, ast.Constant) and type(node.value) is int:
        return node.value
    if isinstance(node, ast.List | ast.Tuple):
        return [evaluate(element, terms) for element in node.elts]
    if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
        return OPERATORS[type(node.op)](evaluate(node.left, terms), evaluate(node.right, terms))
    raise SumError(f"the term {text} has no index set")


def expression(formula: str) -> ast.expr:
    """The value that a formula gives; for a counter, the one that it leaves in its target."""
    statement = ast.parse(formula).body[0]
    if isinstance(statement, ast.AugAssign):
        return ast.BinOp(statement.target, statement.op, statement.value)
    if isinstance(statement, ast.Expr):
        return statement.value
    raise SumError(f"{formula} is no expression")


def row_values(row: dict[str, Any]) -> list[Any]:
    """Each seed of a row once, in the order of its index sets."""
    relative = row["path"]
    constants = provenance.module_integers(ast.parse((provenance.ROOT / relative).read_text(encoding="utf-8")))
    formula = expression(row["formula"])
    names, sets = list(row["over"]), [index_set(relative, source) for source in row["over"].values()]
    values: dict[Any, None] = {}
    for chosen in itertools.product(*sets):
        terms: dict[str, Any] = dict(constants)
        for name, value in zip(names, chosen, strict=True):
            parts = name.split(", ")
            terms |= {name: value} if len(parts) == 1 else dict(zip(parts, value, strict=True))
        values[hashable(evaluate(formula, terms))] = None
    return [list(value) if isinstance(value, tuple) else value for value in values]


def records_of(row: dict[str, Any]) -> list[str]:
    sources = [*row["over"].values(), row.get("recorded", {})]
    return [source["record"] for source in sources if "record" in source]


def load() -> dict[str, Any]:
    ledger: dict[str, Any] = json.loads(LEDGER.read_text(encoding="utf-8"))
    return ledger


def shard_rows(ledger: dict[str, Any], shard: int) -> dict[str, Any]:
    """The rows of one shard's files, with every sums row beside them for the records that rows share."""
    return {"every": ledger["sums"]} | {
        name: [row for row in ledger[name] if provenance.shard_of(row["path"]) == shard]
        for name in ("sums", "open", "other")
    }


def key(row: dict[str, Any]) -> Key:
    return row["path"], row["function"], row["formula"]


def row_problem(item: tuple[dict[str, Any], bool, set[Any]]) -> str | None:
    """Pool worker: the fault of one sums row; beside holds the seeds that the rows of its "with" files list."""
    row, records, beside = item
    label = ": ".join(key(row))
    if set(row) - {"recorded"} != {"path", "function", "formula", "over", "values"}:
        return f"{label}: a sums row holds {sorted(row)}"
    formula = expression(row["formula"])
    texts = {ast.unparse(node) for node in ast.walk(formula)}
    if idle := [name for name in row["over"] if not texts.issuperset(name.split(", "))]:
        return f"{label}: the formula has no term {idle}"
    if not records and any("record" in source for source in row["over"].values()):
        return None
    try:
        values = row_values(row)
    except (SumError, KeyError, ValueError, OSError, TypeError) as error:
        return f"{label}: {type(error).__name__}: {error}"
    for source in row["over"].values():
        if {"values", "ranges"} & set(source) and not source.get("source"):
            return f"{label}: an index set of values names no source"
        if "values" in source and len({json.dumps(value) for value in source["values"]}) != len(source["values"]):
            return f"{label}: an index set of values repeats one"
    if not values or json.dumps(row["values"]) != json.dumps(values):
        return f"{label}: the row lists {len(row['values'])} values, and its index sets give {len(values)} others"
    recorded = row.get("recorded")
    if recorded and records:
        stated = set(map(hashable, record_field(recorded["record"], recorded["field"])))
        if not stated & set(map(hashable, values)):
            return f"{label}: {recorded['record']} states no seed of the row"
        if set(values) - stated != set(recorded.get("missing", [])):
            return f"{label}: {recorded['record']} lacks {sorted(set(values) - stated)}"
        if unlisted := stated - set(values) - beside:
            return f"{label}: {recorded['record']} states {sorted(unlisted)[:5]} besides"
    return None


def problems(found: set[Key], ledger: dict[str, Any], records: bool = True) -> tuple[list[str], int]:
    """Each fault of the ledger against the expressions found, and the rows left unevaluated without records."""
    rows = [row for section in ("sums", "open", "other") for row in ledger[section]]
    keys = [key(row) for row in rows]
    faults = [f"{': '.join(k)}: has no row in ci/seed_sums.json" for k in sorted(found - set(keys))]
    faults += [f"{': '.join(k)}: the file holds no such expression" for k in sorted(set(keys) - found)]
    faults += [f"{': '.join(k)}: has two rows" for k in sorted({k for k in keys if keys.count(k) > 1})]
    for row in ledger["open"] + ledger["other"]:
        if set(row) != {"path", "function", "formula", "reason"} or not row["reason"]:
            faults.append(f"{': '.join(key(row))}: a row without values holds {sorted(row)}")

    listed: dict[str, set[Any]] = defaultdict(set)
    for row in ledger.get("every", ledger["sums"]):
        listed[row["path"]].update(map(hashable, row["values"]))
    held = [row for row in ledger["sums"] if key(row) in found]
    items = [
        (row, records, set().union(*(listed[path] for path in row.get("recorded", {}).get("with", [])))) for row in held
    ]
    faults += filter(None, parallel.ordered_map(row_problem, items))
    return faults, 0 if records else sum(bool(records_of(row)) for row in held)


def render(ledger: dict[str, Any]) -> str:
    """The ledger with one line for each field of a row, so a value list stays on its own line."""
    sections = []
    for name in ("sums", "open", "other"):
        rows = []
        for row in sorted(ledger[name], key=key):
            fields = ",\n".join(f'   "{field}": {json.dumps(value)}' for field, value in row.items())
            rows.append("  {\n" + fields + "\n  }")
        sections.append(f' "{name}": [\n' + ",\n".join(rows) + "\n ]")
    head = f' "schema": {ledger["schema"]},\n "description": {json.dumps(ledger["description"])},\n'
    return "{\n" + head + ",\n".join(sections) + "\n}\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").partition("\n")[0])
    action = parser.add_mutually_exclusive_group(required=True)
    for name in ("check", "write", "list"):
        action.add_argument(f"--{name}", action="store_true")
    parser.add_argument("--no-records", action="store_true", help="read no retained record")
    args = parser.parse_args()
    if args.list:
        for item in sorted(scan()):
            print(*item, sep="\t")
        return 0
    ledger = load()
    if args.write:
        for row in ledger["sums"]:
            row["values"] = row_values(row)
        LEDGER.write_text(render(ledger), encoding="utf-8")
    faults, left = problems(scan(), ledger, records=not args.no_records)
    if faults:
        print(*faults, sep="\n", file=sys.stderr)
        return 1
    values = sum(len(row["values"]) for row in ledger["sums"])
    print(f"seed_sums: {len(ledger['sums'])} sums list {values} seeds; {left} rows name a record left unread")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
