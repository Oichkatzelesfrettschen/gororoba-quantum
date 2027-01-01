"""Every integer seed literal in the code directories and tracked docs probes is a reproduction seed or QRNG value.

The scan parses each Python file under ci/, tests/, gororoba_quantum/, scripts/
and kaggle_kernel/, and each git-tracked Python file under docs/ (retained
probes and replays; git ls-files leaves ignored scratch out), and collects every
integer literal in a seed position:

- a keyword argument, a function parameter default, a dict entry or an
  assignment whose name is a seed name (``seed``, ``*_seed``, ``seed_*``,
  ``random_state``; a ``*seeds`` name assigned a tuple or list contributes each
  element, and a starred ``range(...)`` element each of its values when its bounds resolve);
- the first argument of a generator constructor or seeding call
  (``default_rng``, ``seed``, ``Random``, ``RandomState``, ``SeedSequence``,
  ``PCG64``, ``MT19937``, ``Philox``, ``SFC64``);
- the ``default`` of an argparse option whose flag carries ``seed``;
- each value of a seeds-named ``range(...)``, ``tuple(range(...))`` or ``list(range(...))`` with integer literal
  arguments;
- each value of a ``range(...)`` that a seed-named ``for`` or comprehension target iterates, or that ``map`` or
  ``ordered_map`` hands to a module function whose first parameter is a seed name, when every argument is an
  integer literal or a module-level name bound once to one; a bound read at run time stays outside the scan.

A ``*seeds`` name assigned ``[CONSTANT + i for i in range(n)]``, bare or in ``tuple`` or ``list``, where CONSTANT is a
module integer, takes a ``derived`` row in ci/reproduction_seeds.json: path, name, constant and records, each retained
record with its count of circuits. The check requires a seed row for the constant, a ``base_seed`` equal to it in each
record, and circuit i of the record to carry the constant plus i. The row accounts no literal; --check and
--shrink both hold it to the records, and --shrink refuses a record that main does not retain. Other sums of a constant
and an index stay outside the scan.

Each literal is keyed by (file, seed name, value). ci/reproduction_seeds.json
lists the keys that reproduce retained records, approved plans and known
meshes, with their counts; a row naming a module constant (``constant``,
``start``, ``stop``) lists each value of the range that constant bounds, and
holds only while the file binds the constant to ``stop``; --shrink refuses a row it adds or raises over the
baseline origin/main holds. docs/evidence/qrng_seeds/allocations.json
lists each key a new seed took from a retained QRNG draw, with the draw record
and the value's index. The check requires, per key, the tree's count to equal
the baseline count plus the allocation count; each allocation's record to pass
its source's admit function (SOURCES: the ANU, Outshift and Quandela adapters
under scripts/) and hold the value at its index; each (record, index) to be
allocated once, under the canonical path docs/evidence/<source>/draw-<UTC>.json; and no
allocation to take a record that a case manifest under
results/ names, by file name, since such a case owns its whole draw.

The ``reserved`` section of allocations.json lists consumers the scan cannot key,
such as a value a helper alias seeds (``RNG(20108)``) or a mapping the seed
positions omit: rows {path, value, record, index, reason}. The check requires
the record to pass its source's admit function and hold the value at the index;
the path to be a tracked file that holds the value as an integer token and
names the record's file name; each (record, index) to appear once across
allocations, runtime and reserved together; and the scan to detect none of a
reserved row's values in its file, since a detectable literal belongs in
allocations. The scan reads Python files alone, so a reserved row may name a
record in another format (a Markdown results record, a JSON manifest) that
holds the value as text. --shrink also accepts a baseline row whose (file, name, value)
literal the base tree already holds in that file at the same or a higher count,
because such a literal predates the change; a literal the base lacks stays
refused.

The ``owned`` section lists draws a tracked file consumes whole, as seeds and as
raw sample values a per-index row cannot key: rows {record, path, reason}. The
check requires the record to be canonically spelled and admitted by its source,
owned once and named by no case manifest; the path to be a tracked file citing
the record's file name; and a nonempty reason. An owned record then counts as
claimed, so no allocation, runtime or reserved row may take one of its indices.

Usage: "$PYTHON" ci/seed_provenance.py (--check | --shrink | --runtime | --add-runtime | --self-test)
"""

from __future__ import annotations

import argparse
import ast
import functools
import json
import re
import subprocess
import sys
import zlib
from collections import Counter
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(1, str(ROOT / "gororoba_quantum"))

import parallel  # noqa: E402
import qrng_seeds  # noqa: E402

CODE_DIRS = ("ci", "tests", "gororoba_quantum", "scripts", "kaggle_kernel")
DOCS_DIR = "docs"
BASELINE = ROOT / "ci" / "reproduction_seeds.json"
ALLOCATIONS = ROOT / "docs" / "evidence" / "qrng_seeds" / "allocations.json"
MANIFEST_ROOT = ROOT / "results"
SOURCES = qrng_seeds.SOURCES
# Flags that carry "seed" yet set no seed value: counts of transpiler or QX seeds, a recompile switch and the
# retained comparison whose job rows a rewrite reuses.
PLAIN_SEED_FLAGS = frozenset(
    {
        ("gororoba_quantum/live_run.py", "--seeds"),
        ("scripts/n21_qx_conformance.py", "--seeds"),
        ("scripts/n21_conjugation_noise.py", "--all-seeds"),
        ("scripts/compare_submitted_circuits.py", "--seed"),
    }
)
# The shrink-only comparison reads the baseline main holds; the types job of pr.yml fetches this ref.
BASE_REF = "origin/main"
DRAW_NAME = qrng_seeds.DRAW_NAME
# The bytes every DRAW_NAME and qrng_seeds.REF match contains.
DRAW_MARK = b"draw-"
ARGUMENT_CALLS = ("add_argument", "add_seed_argument")
# A seed_ name with one of these suffixes counts or spaces seeds rather than seeding.
NOT_SEED_SUFFIXES = ("count", "stride", "offset", "step")
SEEDING_CALLS = frozenset(
    {"default_rng", "seed", "Random", "RandomState", "SeedSequence", "PCG64", "MT19937", "Philox", "SFC64"}
)
# Every seed position names one of these, so a file without any holds no seed literal and skips the parse.
MAP_CALLS = frozenset({"map", "ordered_map"})
SEED_TOKENS = ("seed", "random", "default_rng", "pcg64", "mt19937", "philox", "sfc64")
SEED_PATTERN = re.compile("|".join(SEED_TOKENS), re.IGNORECASE)
# The pull-request tests split the tree into this many shards by crc32 of each path, so a shard keeps
# its files across additions and deletions and each test stays inside the per-test budget.
SHARDS = 8

# Every node type that a rule over tree_nodes tests for. A rule that reads another type adds it here.
RULE_NODES = frozenset(
    {
        *(ast.Name, ast.arg, ast.alias, ast.Call, ast.Dict, ast.Lambda, ast.NamedExpr, ast.Assign, ast.AnnAssign),
        *(ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.For, ast.AsyncFor, ast.comprehension),
        *(ast.ExceptHandler, ast.MatchAs, ast.MatchStar, ast.MatchMapping, ast.Global, ast.Nonlocal),
    }
)

Key = tuple[str, str, int]
CONSTANT_ROW_FIELDS = frozenset({"path", "name", "constant", "start", "stop", "count"})
DERIVED_ROW_FIELDS = frozenset({"path", "name", "constant", "records"})


class SeedError(ValueError):
    pass


def seed_name(name: str) -> bool:
    lower = name.lower()
    if lower.startswith("seed_") and lower.endswith(NOT_SEED_SUFFIXES):
        return False
    return lower in ("seed", "random_state") or lower.endswith("_seed") or lower.startswith("seed_")


def seeds_name(name: str) -> bool:
    lower = name.lower()
    return lower == "seeds" or lower.endswith("_seeds")


def may_seed(text: str) -> bool:
    """Whether the text names any seed position. False spares the file its parse. The substring test is faster and
    equals the pattern on ASCII text; the pattern also takes a letter such as a dotless i for its ASCII form."""
    folded = text.lower()
    return any(token in folded for token in SEED_TOKENS) or (not text.isascii() and bool(SEED_PATTERN.search(text)))


def integer(node: ast.AST | None) -> int | None:
    if isinstance(node, ast.Constant) and type(node.value) is int:
        return node.value
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub | ast.UAdd):
        inner = integer(node.operand)
        return None if inner is None else -inner if isinstance(node.op, ast.USub) else inner
    return None


def target_name(node: ast.AST) -> str | None:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return node.attr
    return None


def call_name(node: ast.Call) -> str | None:
    return target_name(node.func)


def seed_functions(tree: ast.AST) -> dict[str, str]:
    """Top-level functions of the module whose first positional parameter has a seed name, mapped to that
    parameter. A method or nested function of the same name is a different callable and stays out."""
    functions: dict[str, list[str | None]] = {}
    for node in getattr(tree, "body", []):
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
            positional = node.args.posonlyargs + node.args.args
            functions.setdefault(node.name, []).append(positional[0].arg if positional else None)
    return {
        name: params[0]
        for name, params in functions.items()
        if len(params) == 1 and params[0] is not None and seed_name(params[0])
    }


@functools.lru_cache(maxsize=1)
def tree_nodes(tree: ast.AST) -> tuple[ast.AST, ...]:
    """The nodes of ast.walk that the rules test, less the names a module only reads. Kept for one file, because every
    rule goes over them."""
    return tuple(
        node
        for node in ast.walk(tree)
        if type(node) in RULE_NODES and not (type(node) is ast.Name and type(node.ctx) is ast.Load)
    )


@functools.lru_cache(maxsize=1)
def binding_counts(tree: ast.AST) -> Counter[str]:
    """How often each name is bound anywhere in the module: assignment and augmented-assignment targets, walrus
    and loop targets, parameters, imports and definitions. A constant rebound in any scope has no single value.
    Callers treat the cached result as read-only."""
    counts: Counter[str] = Counter()
    for node in tree_nodes(tree):
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store | ast.Del):
            counts[node.id] += 1
        elif isinstance(node, ast.arg):
            counts[node.arg] += 1
        elif isinstance(node, ast.alias):
            counts[(node.asname or node.name).split(".")[0]] += 1
        elif isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef):
            counts[node.name] += 1
        elif isinstance(node, ast.ExceptHandler) and node.name:
            counts[node.name] += 1
        elif isinstance(node, ast.MatchAs | ast.MatchStar) and node.name:
            counts[node.name] += 1
        elif isinstance(node, ast.MatchMapping) and node.rest:
            counts[node.rest] += 1
        elif isinstance(node, ast.Global | ast.Nonlocal):
            counts.update({name: 2 for name in node.names})
    return counts


def literal_bindings(tree: ast.AST) -> Iterator[str]:
    """Each name an integer literal binds: an assignment target, an unpacked element of a literal tuple or list,
    or a walrus target."""
    for node in tree_nodes(tree):
        if isinstance(node, ast.NamedExpr) and integer(node.value) is not None:
            yield node.target.id
        if not isinstance(node, ast.Assign | ast.AnnAssign) or node.value is None:
            continue
        for target in node.targets if isinstance(node, ast.Assign) else [node.target]:
            if isinstance(target, ast.Name) and integer(node.value) is not None:
                yield target.id
            elif (
                isinstance(target, ast.Tuple | ast.List)
                and isinstance(node.value, ast.Tuple | ast.List)
                and len(target.elts) == len(node.value.elts)
            ):
                for element, value in zip(target.elts, node.value.elts, strict=True):
                    if isinstance(element, ast.Name) and integer(value) is not None:
                        yield element.id


def rebound_integers(tree: ast.AST) -> frozenset[str]:
    """Names an integer literal binds somewhere in the module that are not module constants bound once: a name
    rebound in any scope or branch, unpacked from a literal tuple or bound by a walrus, or a local bound once
    inside a function, has no value the literal scan reads."""
    return frozenset(literal_bindings(tree)) - module_integers(tree).keys()


def range_call(node: ast.AST | None) -> ast.Call | None:
    """The range(...) call of range(...), or of tuple(), list(), reversed() or sorted() of one, which take the same
    values in another order; None for anything else."""
    while (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id in ("tuple", "list", "reversed", "sorted")
        and len(node.args) == 1
        and not node.keywords
    ):
        node = node.args[0]
    if (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "range"
        and 1 <= len(node.args) <= 3
        and not node.keywords
    ):
        return node
    return None


def refuse_rebound_bound(node: ast.AST | None, rebound: frozenset[str]) -> None:
    """A seed range whose bounds are literals and module integer names, one of them rebound somewhere in the
    module, takes seeds no literal scan can count, so it fails closed. A bound computed at run time, such as a CLI
    seed plus a count, stays outside the scan."""
    call = range_call(node)
    if call is None or not all(isinstance(a, ast.Name) or integer(a) is not None for a in call.args):
        return
    names = sorted({a.id for a in call.args if isinstance(a, ast.Name) and a.id in rebound})
    if names:
        raise SeedError(
            f"a seed range is bounded by {names}, which the module rebinds or binds inside a function;"
            " bind it once at module level"
        )


@functools.lru_cache(maxsize=1)
def module_integers(tree: ast.AST) -> dict[str, int]:
    """Module-level names bound to an integer literal by their only binding in the whole module. Callers treat the
    cached result as read-only."""
    counts = binding_counts(tree)
    constants: dict[str, int] = {}
    for node in getattr(tree, "body", []):
        if isinstance(node, ast.Assign | ast.AnnAssign) and node.value is not None:
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            value = integer(node.value)
            for target in targets:
                if isinstance(target, ast.Name) and counts[target.id] == 1 and value is not None:
                    constants[target.id] = value
    return constants


def range_bounds(node: ast.AST | None, constants: dict[str, int] | None = None) -> tuple[int, ...] | None:
    """The integer arguments of range(...), tuple(range(...)) or list(range(...)), each a literal or a name of
    constants, or None."""
    call = range_call(node)
    if call is None:
        return None
    known = constants or {}
    bounds = [known.get(argument.id) if isinstance(argument, ast.Name) else integer(argument) for argument in call.args]
    if any(bound is None for bound in bounds):
        return None
    resolved = tuple(b for b in bounds if b is not None)
    return None if len(resolved) == 3 and resolved[2] == 0 else resolved


def target_ranges(target: ast.AST, iterable: ast.AST, constants: dict[str, int]) -> Iterator[tuple[str, range]]:
    """(seed name, values) for each seed-named loop target that takes the values of a range: a bare target over a
    range, the second target of enumerate(range(...)), or each target of zip over ranges, which stops at the
    shortest; a zip with an argument of unresolved length adds no seed."""
    if isinstance(target, ast.Name | ast.Attribute):
        name = target_name(target)
        if name and seed_name(name) and (bounds := range_bounds(iterable, constants)) is not None:
            yield name, range(*bounds)
        return
    if not (isinstance(target, ast.Tuple) and isinstance(iterable, ast.Call) and isinstance(iterable.func, ast.Name)):
        return
    if iterable.func.id == "enumerate" and len(target.elts) == 2 and len(iterable.args) >= 1:
        yield from target_ranges(target.elts[1], iterable.args[0], constants)
    elif iterable.func.id == "zip" and len(target.elts) == len(iterable.args) and not iterable.keywords:
        spans = [range_bounds(argument, constants) for argument in iterable.args]
        if any(bounds is None for bounds in spans):
            return
        values = [range(*bounds) for bounds in spans if bounds is not None]
        shortest = min(len(v) for v in values)
        for element, taken in zip(target.elts, values, strict=True):
            name = target_name(element) if isinstance(element, ast.Name | ast.Attribute) else None
            if name and seed_name(name):
                yield name, taken[:shortest]


def literals(tree: ast.AST) -> Iterator[tuple[str, int]]:
    """(seed name, value) for every integer literal in a seed position."""
    constants = module_integers(tree)
    rebound = rebound_integers(tree)
    counts = binding_counts(tree)
    # A function name that a parameter, assignment or import also binds may name another callable at a map site.
    seeded = {name: parameter for name, parameter in seed_functions(tree).items() if counts[name] == 1}
    for node in tree_nodes(tree):
        if isinstance(node, ast.Call) and call_name(node) in MAP_CALLS and len(node.args) >= 2:
            # map(f, range(...)) hands each value to the seed-named first parameter of f, a bare name of a
            # top-level function of this module; an attribute such as other.f names another callable.
            mapped = node.args[0].id if isinstance(node.args[0], ast.Name) else None
            if mapped in seeded:
                for inner in ast.walk(node.args[1]):
                    refuse_rebound_bound(inner, rebound)
            if mapped in seeded and (bounds := range_bounds(node.args[1], constants)) is not None:
                yield from ((seeded[mapped], value) for value in range(*bounds))
        if isinstance(node, ast.For | ast.AsyncFor | ast.comprehension):
            # A seed-named loop target over a range takes each value of the range as a seed, whether the bound
            # is a literal or a module-level integer constant; a bound read at run time stays outside the scan.
            loop_targets = (n for n in ast.walk(node.target) if isinstance(n, ast.Name | ast.Attribute))
            if any(seed_name(target_name(n) or "") for n in loop_targets):
                # Every range inside the iterable, bare or under enumerate, zip or a wrapper, fails closed alike.
                for inner in ast.walk(node.iter):
                    refuse_rebound_bound(inner, rebound)
            for loop_name, taken in target_ranges(node.target, node.iter, constants):
                yield from ((loop_name, value) for value in taken)
        if isinstance(node, ast.Call):
            name = call_name(node)
            if name in SEEDING_CALLS and node.args and (value := integer(node.args[0])) is not None:
                yield name, value
            for keyword in node.keywords:
                if keyword.arg and seed_name(keyword.arg) and (value := integer(keyword.value)) is not None:
                    yield keyword.arg, value
            if name in ARGUMENT_CALLS:
                flags = [a.value for a in node.args if isinstance(a, ast.Constant) and isinstance(a.value, str)]
                flag = next((f for f in flags if "seed" in f.lower()), None)
                for keyword in node.keywords:
                    if flag and keyword.arg == "default" and (value := integer(keyword.value)) is not None:
                        yield flag, value
        elif isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef | ast.Lambda):
            arguments = node.args
            positional = arguments.posonlyargs + arguments.args
            pairs = list(zip(positional[len(positional) - len(arguments.defaults) :], arguments.defaults, strict=True))
            pairs += [(a, d) for a, d in zip(arguments.kwonlyargs, arguments.kw_defaults, strict=True) if d]
            for argument, default in pairs:
                if seed_name(argument.arg) and (value := integer(default)) is not None:
                    yield argument.arg, value
        elif isinstance(node, ast.Dict):
            for key, item in zip(node.keys, node.values, strict=True):
                if isinstance(key, ast.Constant) and isinstance(key.value, str) and seed_name(key.value):
                    if (value := integer(item)) is not None:
                        yield key.value, value
        elif isinstance(node, ast.Assign | ast.AnnAssign):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            for target in targets:
                name = target_name(target)
                if name is None:
                    continue
                if seeds_name(name) and node.value is not None:
                    for inner in ast.walk(node.value):
                        refuse_rebound_bound(inner, rebound)
                if seed_name(name) and (value := integer(node.value)) is not None:
                    yield name, value
                elif seeds_name(name) and isinstance(node.value, ast.Tuple | ast.List):
                    for element in node.value.elts:
                        if isinstance(element, ast.Starred):
                            if (bounds := range_bounds(element.value, constants)) is not None:
                                yield from ((name, value) for value in range(*bounds))
                        elif (value := integer(element)) is not None:
                            yield name, value
                elif seeds_name(name) and range_call(node.value) is not None:
                    # A range of seeds, bare or wrapped in tuple() or list(), generates values that no draw index
                    # names; each one is accounted as a literal.
                    if (bounds := range_bounds(node.value, constants)) is not None:
                        yield from ((name, value) for value in range(*bounds))


def derived_lists(tree: ast.AST) -> list[tuple[str, str, int, int | None]]:
    """(name, constant, value, bound) of each seeds-named assignment to a comprehension CONSTANT + i for i in range(n),
    where CONSTANT is a module integer. The bound is n as a literal or a module integer, or None where n is read at run
    time and the length of the list stands in the records alone."""
    found: list[tuple[str, str, ast.expr]] = []
    for node in tree_nodes(tree):
        if not isinstance(node, ast.Assign | ast.AnnAssign) or node.value is None:
            continue
        targets = node.targets if isinstance(node, ast.Assign) else [node.target]
        names = [name for name in map(target_name, targets) if name and seeds_name(name)]
        value: ast.expr = node.value
        if isinstance(value, ast.Call) and target_name(value.func) in {"tuple", "list"} and len(value.args) == 1:
            value = value.args[0]
        for listed in [value] if names else []:
            if not isinstance(listed, ast.ListComp | ast.GeneratorExp) or len(listed.generators) != 1:
                continue
            loop, sum_ = listed.generators[0], listed.elt
            if not (isinstance(sum_, ast.BinOp) and isinstance(sum_.op, ast.Add) and not loop.ifs):
                continue
            if not isinstance(loop.iter, ast.Call) or len(loop.iter.args) != 1 or loop.iter.keywords:
                continue
            if not (isinstance(loop.iter.func, ast.Name) and loop.iter.func.id == "range"):
                continue
            sides = [side.id for side in (sum_.left, sum_.right) if isinstance(side, ast.Name)]
            if isinstance(loop.target, ast.Name) and len(sides) == 2 and sides.count(loop.target.id) == 1:
                sides.remove(loop.target.id)
                found.extend((name, sides[0], loop.iter.args[0]) for name in names)
    constants = module_integers(tree) if found else {}

    def bound(expression: ast.expr) -> int | None:
        if isinstance(expression, ast.Name):
            return constants.get(expression.id)
        return integer(expression)

    return [(name, start, constants[start], bound(stop)) for name, start, stop in found if start in constants]


def derived_problems(
    found: dict[tuple[str, str, str], tuple[int, set[int]]],
    rows: list[dict[str, Any]],
    accounted: set[tuple[str, str, int]],
    read: Callable[[str], str],
) -> list[str]:
    """Each derived list without a row, each row without a list or with other fields, a constant without a ledger row
    of its own, each count that differs from a bound the source states, and each record whose circuit seeds are not the
    constant plus the index of the circuit. found maps a list to the value of its constant and its stated bounds."""
    problems, seen = [], set()
    for row in rows:
        if set(row) != DERIVED_ROW_FIELDS or not row["records"]:
            problems.append(f"ci/reproduction_seeds.json: a derived row holds {sorted(row)} or no record")
            continue
        key = (row["path"], row["name"], row["constant"])
        label = f"{key[0]}: {key[1]} from {key[2]}"
        if key in seen or key not in found:
            problems.append(f"{label}: the derived row stands twice or its list left the file")
            continue
        seen.add(key)
        base, bounds = found[key]
        if (key[0], key[2], base) not in accounted:
            problems.append(f"{label}: no seed row accounts {key[2]} = {base}")
        for record, count in sorted(row["records"].items()):
            if bounds - {count}:
                problems.append(f"{record}: the row counts {count} circuits, the source {sorted(bounds)}")
                continue
            data = json.loads(read(record))
            seeds = [circuit["seed"] for circuit in data["circuits"]]
            wanted = range(base, base + count) if type(count) is int and count > 0 else None
            if wanted is None or [*map(repr, [data["base_seed"], *seeds])] != [*map(repr, [base, *wanted])]:
                problems.append(
                    f"{record}: the circuit seeds are not {count} values of {key[2]} = {base} plus the index"
                )
    named = {(row.get("path"), row.get("name"), row.get("constant")) for row in rows}
    for path, name, constant in sorted(found.keys() - named):
        problems.append(
            f"{path}: {name} adds an index to {constant}; name its records in a derived row of "
            "ci/reproduction_seeds.json"
        )
    return problems


def derived_scan(relative: str) -> list[tuple[str, str, int, int | None]]:
    text = (ROOT / relative).read_text(encoding="utf-8")
    # Each form holds both words, whatever its layout, so a file without one is spared its parse.
    return derived_lists(ast.parse(text)) if "range" in text and "seeds" in text.lower() else []


def retained_text(relative: str) -> str:
    """The file of the tree, or its blob at HEAD where a sparse checkout leaves it out."""
    path = ROOT / relative
    if path.is_file():
        return path.read_text(encoding="utf-8")
    shown = subprocess.run(["git", "-C", str(ROOT), "show", f"HEAD:{relative}"], capture_output=True, check=False)
    if shown.returncode != 0:
        raise SeedError(f"{relative}: a derived row names it, and HEAD holds no such file")
    return shown.stdout.decode("utf-8")


def check_derived() -> None:
    files = scanned_files()
    listed = zip(files, parallel.ordered_map(derived_scan, files), strict=True)
    found: dict[tuple[str, str, str], tuple[int, set[int]]] = {}
    for path, items in listed:
        for name, constant, value, bound in items:
            found.setdefault((path, name, constant), (value, set()))[1].update(set() if bound is None else {bound})
    allocations = retained_text(ALLOCATIONS.relative_to(ROOT).as_posix())
    rows = [*load(BASELINE, "seeds"), *parse_rows(allocations, ALLOCATIONS, "allocations")]
    accounted = {(row["path"], row["name"], row["value"]) for row in rows if {"path", "name", "value"} <= set(row)}
    derived = load(BASELINE, "derived")
    if problems := derived_problems(found, derived, accounted, retained_text):
        raise SeedError("\n".join(problems))


def shard_of(relative: str) -> int:
    return zlib.crc32(relative.encode()) % SHARDS


def plain_seed_flags(tree: ast.AST) -> Iterator[str]:
    """Flags carrying "seed" that a bare add_argument declares instead of add_seed_argument."""
    for node in tree_nodes(tree):
        if isinstance(node, ast.Call) and call_name(node) == "add_argument":
            for argument in node.args:
                if isinstance(argument, ast.Constant) and isinstance(argument.value, str) and "seed" in argument.value:
                    yield argument.value


def file_literals(relative: str) -> tuple[list[Key], list[tuple[str, str]]]:
    return text_literals(relative, (ROOT / relative).read_text(encoding="utf-8"))


def text_literals(relative: str, text: str) -> tuple[list[Key], list[tuple[str, str]]]:
    """The seed literals and bare seed flags of one file's text, keyed under its repository path."""
    if not may_seed(text):
        return [], []
    tree = ast.parse(text, filename=relative)
    try:
        keys = [(relative, name, value) for name, value in literals(tree)]
    except SeedError as error:
        raise SeedError(f"{relative}: {error}") from error
    return keys, [(relative, flag) for flag in plain_seed_flags(tree)]


def tracked_files() -> frozenset[str]:
    """Every git-tracked path, so ignored scratch under docs/ never enters the scan."""
    listed = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, text=True)
    if listed.returncode != 0:
        raise SeedError(f"git ls-files failed: {listed.stderr.strip()}")
    return frozenset(path for path in listed.stdout.split("\0") if path)


def scanned_files() -> list[str]:
    """The Python files of the code directories and the tracked docs probes."""
    tracked_docs = sorted(path for path in tracked_files() if path.startswith(f"{DOCS_DIR}/") and path.endswith(".py"))
    return [
        path.relative_to(ROOT).as_posix()
        for directory in CODE_DIRS
        for path in sorted((ROOT / directory).rglob("*.py"))
    ] + [path for path in tracked_docs if (ROOT / path).is_file()]


def scan(shard: int | None = None) -> tuple[Counter[Key], list[tuple[str, str]]]:
    """Seed literal counts and bare seed flags over the scanned files, or over one shard of them."""
    selected = [path for path in scanned_files() if shard is None or shard_of(path) == shard]
    results = parallel.ordered_map(file_literals, selected)
    return Counter(key for keys, _ in results for key in keys), [flag for _, flags in results for flag in flags]


def row_values(row: dict[str, Any]) -> range:
    """The values a row lists: its value, or range(start, stop) of a row named by the module constant that bounds
    a loop over seeds."""
    if "constant" in row:
        return range(row["start"], row["stop"])
    return range(row["value"], row["value"] + 1)


def baseline_counts(rows: list[dict[str, Any]]) -> Counter[Key]:
    counts: Counter[Key] = Counter()
    single: set[Key] = set()
    for row in rows:
        for value in row_values(row):
            key = (row["path"], row["name"], value)
            if "constant" not in row:
                if key in single:
                    raise SeedError(f"reproduction seed {key} is listed twice")
                single.add(key)
            counts[key] += row["count"]
    return counts


def constant_row_problems(rows: list[dict[str, Any]], read: Callable[[str], str]) -> list[str]:
    """A constant row holds only while its file still binds the constant to the row's stop, so a changed bound
    fails here rather than widening or narrowing the row."""
    problems = []
    seen: set[tuple[str, str, str]] = set()
    for row in rows:
        if "constant" not in row:
            continue
        identity = (row["path"], row["name"], row["constant"])
        if set(row) != CONSTANT_ROW_FIELDS:
            problems.append(f"ci/reproduction_seeds.json: constant row {identity} holds fields {sorted(row)}")
            continue
        if not (row["start"] < row["stop"] and row["count"] > 0):
            problems.append(f"ci/reproduction_seeds.json: constant row {identity} lists no seed")
        if identity in seen:
            problems.append(f"ci/reproduction_seeds.json: constant row {identity} is listed twice")
        seen.add(identity)
        bound = module_integers(ast.parse(read(row["path"]))).get(row["constant"])
        if bound != row["stop"]:
            problems.append(
                f"ci/reproduction_seeds.json: {row['path']} binds {row['constant']} to {bound}, "
                f"and its row lists range({row['start']}, {row['stop']})"
            )
    return problems


def draw_text(path: str) -> str | None:
    """The text of a retained file that names a draw record, None for a file that names none.

    DRAW_NAME and qrng_seeds.REF both contain the literal `draw-`, so a file without those bytes holds no claim and
    no reference; the retained tree is several gigabytes of raw provider records, and the byte search spares their
    decoding and both pattern scans. UTF-16 text hides the marker between NUL bytes, so a file that opens with a
    UTF-16 byte-order mark is rejected; any other file without the marker is skipped undecoded."""
    data = Path(path).read_bytes()
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        raise SeedError(f"{path} is UTF-16; a retained record is UTF-8")
    return data.decode("utf-8") if DRAW_MARK in data else None


def text_claims(text: str) -> list[str]:
    """Draw file names a retained file names without an index. A file that references a draw by index (a run
    record, or a scripts/kaggle_run.py manifest whose bundle inventory also names the draw file) consumes indices,
    not the whole draw."""
    indexed = {Path(match.group(1)).name for match in qrng_seeds.REF.finditer(text)}
    return sorted(set(DRAW_NAME.findall(qrng_seeds.REF.sub("", text))) - indexed)


def file_claims(path: str) -> list[str]:
    text = draw_text(path)
    return [] if text is None else text_claims(text)


def manifest_files(manifest_root: Path) -> list[str]:
    return [str(path) for path in sorted(manifest_root.rglob("*.json"))] if manifest_root.is_dir() else []


def claimed_records(manifest_root: Path) -> set[str]:
    """File names of the draw records that retained case files name without an index; such a case owns its
    whole draw, while a qrng:<draw>#<index> reference consumes that one index."""
    return {name for names in parallel.ordered_map(file_claims, manifest_files(manifest_root)) for name in names}


def seed_sources(text: str) -> list[dict[str, Any]]:
    """Every seed_source entry (qrng_seeds.seed_record) inside a record's JSON text. The parser hands over each object
    as it closes, so an inner entry stands before its outer one and the long number arrays need no second pass."""
    entries: list[dict[str, Any]] = []

    def collect(node: dict[str, Any]) -> dict[str, Any]:
        if {"script", "flag", "experiment", "sources"} <= node.keys() and isinstance(node["sources"], list):
            entries.append(node)
        return node

    json.loads(text, object_hook=collect)
    return entries


Consumer = tuple[str, str, str]


def text_references(text: str) -> tuple[list[tuple[str, int]], list[tuple[str, int, Consumer]]]:
    """A retained file's qrng references, and the (record, index, consumer) its seed_source entries declare."""
    found = sorted({(match.group(1), int(match.group(2))) for match in qrng_seeds.REF.finditer(text)})
    if not found:
        return [], []
    declared = []
    for entry in seed_sources(text):
        for source in entry["sources"]:
            if isinstance(source, str) and (match := qrng_seeds.REF.fullmatch(source)):
                consumer = (entry["script"], entry["flag"], entry["experiment"])
                declared.append((match.group(1), int(match.group(2)), consumer))
    return found, declared


def file_references(path: str) -> tuple[list[tuple[str, int]], list[tuple[str, int, Consumer]]]:
    text = draw_text(path)
    return ([], []) if text is None else text_references(text)


Scan = tuple[list[str], list[tuple[str, int]], list[tuple[str, int, Consumer]]]


def file_scan(path: str) -> Scan:
    """The claims and the references of one retained file, from one read."""
    text = draw_text(path)
    return ([], [], []) if text is None else (text_claims(text), *text_references(text))


def manifest_scan(
    manifest_root: Path,
) -> tuple[dict[tuple[str, int], set[Consumer]], dict[str, set[tuple[str, int]]], set[str]]:
    """runtime_consumption and claimed_records of the root from one pass over its files."""
    paths = manifest_files(manifest_root)
    scans = parallel.ordered_map(file_scan, paths)
    references = [(found, declared) for _, found, declared in scans]
    return (*consumption(manifest_root, paths, references), {name for names, _, _ in scans for name in names})


@functools.cache
def tree_scan(
    manifest_root: Path,
) -> tuple[dict[tuple[str, int], set[Consumer]], dict[str, set[tuple[str, int]]], set[str]]:
    """manifest_scan of the root, read once per process; callers treat the result as read-only. Every check of the
    tree reads the same retained files, several gigabytes: one pass took 20 to 42 s on the macOS arm64 runner and 2
    to 6 s on Linux arm64 (hypothesis: the macOS runner's page cache cannot hold the tree)."""
    return manifest_scan(manifest_root)


def tree_claims() -> set[str]:
    """claimed_records of MANIFEST_ROOT from the one tree_scan read, as a fresh set."""
    return set(tree_scan(MANIFEST_ROOT)[2])


def runtime_consumption(
    manifest_root: Path,
) -> tuple[dict[tuple[str, int], set[Consumer]], dict[str, set[tuple[str, int]]]]:
    """(record, index) -> the (script, flag, experiment) keys of every retained qrng reference, and the
    references of each file that no seed_source entry under the root declares."""
    paths = manifest_files(manifest_root)
    return consumption(manifest_root, paths, parallel.ordered_map(file_references, paths))


def consumption(
    manifest_root: Path,
    paths: list[str],
    references: list[tuple[list[tuple[str, int]], list[tuple[str, int, Consumer]]]],
) -> tuple[dict[tuple[str, int], set[Consumer]], dict[str, set[tuple[str, int]]]]:
    """runtime_consumption from the per-file references of paths, in the order of paths."""
    consumed: dict[tuple[str, int], set[Consumer]] = {}
    mentions: dict[str, set[tuple[str, int]]] = {}
    for path, (found, declared) in zip(paths, references, strict=True):
        if found:
            mentions[Path(path).relative_to(manifest_root.parent).as_posix()] = set(found)
        for record_path, index, consumer in declared:
            consumed.setdefault((record_path, index), set()).add(consumer)
    # A replay command, a wrapper manifest (scripts/kaggle_run.py submission.json args) or a copy may repeat a
    # reference; a reference that no seed_source under the root declares is stray.
    stray = {path: rest for path, found in mentions.items() if (rest := found - set(consumed))}
    return consumed, stray


def ledger_consumers(row: dict[str, Any], problems: list[str]) -> set[Consumer]:
    """The consumers one runtime row admits: its experiment and the resubmissions it declares.

    A resubmission is the approved dry run of a later submission of the same approved envelope, re-planned on the
    calibration then in force after an earlier submission that sent nothing usable; it repeats the experiment's
    question and so its QRNG values. A row that lists resubmissions names that envelope.
    """
    resubmissions = row.get("resubmissions", [])
    slot = f"index {row['index']} of {row['record']}"
    if resubmissions:
        if not (isinstance(resubmissions, list) and all(isinstance(e, str) and e for e in resubmissions)):
            problems.append(f"runtime ledger: {slot} lists resubmissions that are not experiment names")
            return set()
        if len(set(resubmissions)) != len(resubmissions) or row["experiment"] in resubmissions:
            problems.append(f"runtime ledger: {slot} repeats an experiment among its resubmissions")
        if not isinstance(row.get("envelope"), str) or not row["envelope"]:
            problems.append(f"runtime ledger: {slot} lists resubmissions without the envelope that approves them")
    return {(row["script"], row["flag"], e) for e in [row["experiment"], *resubmissions]}


def check_runtime(
    consumed: dict[tuple[str, int], set[Consumer]],
    stray: dict[str, set[tuple[str, int]]],
    runtime: list[dict[str, Any]],
    allocations: list[dict[str, Any]],
    claimed: set[str],
    read_record: Callable[[str], dict[str, Any]],
) -> None:
    """Every retained qrng reference has one consumer and one ledger row, and every ledger row one reference.

    A written case (case_meta.json) names every seed of its run, so it may also name an index that an allocation row
    gives to a code literal.
    """
    literals_of_code = {(row["record"], row["index"]) for row in allocations if "name" in row}
    problems = [
        f"{path}: a qrng reference outside a seed_source entry"
        for path, rest in stray.items()
        if Path(path).name != "case_meta.json" or rest - literals_of_code
    ]
    code = {(row["record"], row["index"]) for row in allocations}
    rows: dict[tuple[str, int], dict[str, Any]] = {}
    for row in runtime:
        slot = (row["record"], row["index"])
        if slot in rows:
            problems.append(f"runtime ledger: index {slot[1]} of {slot[0]} is listed twice")
            continue
        rows[slot] = row
        if slot in code:
            problems.append(f"runtime ledger: index {slot[1]} of {slot[0]} also seeds a code literal")
        if Path(slot[0]).name in claimed:
            problems.append(f"runtime ledger: {slot[0]} belongs to a case manifest under results/ or an owned row")
        qrng_seeds.source_directory(slot[0])
        values = read_record(slot[0])["values"]
        if not 0 <= slot[1] < len(values) or values[slot[1]] != row["value"]:
            problems.append(f"runtime ledger: value {row['value']} is not index {slot[1]} of {slot[0]}")
    for slot, consumers in sorted(consumed.items()):
        ledger_row = rows.get(slot)
        expected = None if ledger_row is None else ledger_consumers(ledger_row, problems)
        if len(consumers) > 1 and consumers != expected:
            problems.append(f"index {slot[1]} of {slot[0]} seeds {len(consumers)} experiments: {sorted(consumers)}")
        if ledger_row is None:
            problems.append(
                f"index {slot[1]} of {slot[0]} has no runtime ledger row; run ci/seed_provenance.py --add-runtime"
            )
        elif expected != consumers:
            problems.append(f"runtime ledger: index {slot[1]} of {slot[0]} names another consumer than its records")
    problems += [
        f"runtime ledger: index {i} of {r} has no retained reference" for r, i in sorted(set(rows) - set(consumed))
    ]
    if problems:
        raise SeedError("\n".join(problems))


def admit_row(
    key: Any,
    row: dict[str, Any],
    claimed: set[str],
    records: dict[str, dict[str, Any]],
    read_record: Callable[[str], dict[str, Any]],
) -> None:
    """One ledger row's record is canonically spelled, free of a case manifest, admitted by its source and
    holds the row's value at the row's index."""
    record_path = row["record"]
    name = Path(record_path).name
    directory = record_path.rpartition("/")[0]
    if not DRAW_NAME.fullmatch(name) or directory not in SOURCES or record_path != f"{directory}/{name}":
        raise SeedError(f"{key}: record {record_path!r} is not spelled <source directory>/draw-<UTC>.json")
    if name in claimed:
        raise SeedError(f"{key}: {record_path} belongs to a case manifest under results/ or an owned row")
    if record_path not in records:
        record = read_record(record_path)
        SOURCES[directory](record)
        records[record_path] = record
    index = row["index"]
    values = records[record_path]["values"]
    if not 0 <= index < len(values) or values[index] != row["value"]:
        raise SeedError(f"{key}: value {row['value']} is not index {index} of {record_path}")


def value_token(value: int) -> re.Pattern[str]:
    """The integer ``value`` as a whole token, so 7190 never matches inside 71900 or a longer name."""
    return re.compile(rf"(?<![\w.]){value}(?![\w.])")


def check_reserved(
    reserved: list[dict[str, Any]],
    allocations: list[dict[str, Any]],
    runtime: list[dict[str, Any]],
    claimed: set[str],
    read_record: Callable[[str], dict[str, Any]],
    files: dict[str, tuple[str, frozenset[int]]],
) -> None:
    """Admit every runtime and reserved row, and refuse an index that two rows of the three sections take. files maps
    each tracked path to its text and the values the scan detects in it; an untracked path is absent."""
    records: dict[str, dict[str, Any]] = {}
    owners: dict[tuple[str, int], str] = {}
    for section, rows in (("allocations", allocations), ("runtime", runtime)):
        for row in rows:
            slot = (row["record"], row["index"])
            label = f"{section} index {slot[1]} of {slot[0]}"
            if section == "runtime":
                admit_row(label, row, claimed, records, read_record)
            if slot in owners:
                raise SeedError(f"{label} is already taken in {owners[slot]}")
            owners[slot] = section
    for row in reserved:
        key = (row["path"], row["value"])
        slot = (row["record"], row["index"])
        admit_row(key, row, claimed, records, read_record)
        if not str(row.get("reason", "")).strip():
            raise SeedError(f"reserved {key}: reason is empty")
        if slot in owners:
            raise SeedError(f"reserved {key}: index {slot[1]} of {slot[0]} is already taken in {owners[slot]}")
        owners[slot] = "reserved"
        if row["path"] not in files:
            raise SeedError(f"reserved {key}: {row['path']} is not a tracked file")
        text, detected = files[row["path"]]
        if row["value"] in detected:
            raise SeedError(f"reserved {key}: the scan detects {row['value']} in {row['path']}; list it in allocations")
        if not value_token(row["value"]).search(text):
            raise SeedError(f"reserved {key}: {row['path']} holds no integer token {row['value']}")
        if Path(row["record"]).name not in text:
            raise SeedError(f"reserved {key}: {row['path']} does not cite {Path(row['record']).name}")


def reserved_values(path: str, text: str) -> frozenset[int]:
    """The seed values the scan detects in one reserved row's file. scan() reads Python files alone, so detection
    applies to .py files; any other record (Markdown, JSON) is read as text, and a literal it holds is one the scan
    never counts."""
    if not path.endswith(".py"):
        return frozenset()
    return frozenset(value for _, _, value in text_literals(path, text)[0])


def reserved_file(path: str) -> tuple[str, tuple[str, frozenset[int]]] | None:
    """One tracked reserved row's file as (path, (text, detected values)), or None when it is absent on disk."""
    if not (ROOT / path).is_file():
        return None
    text = (ROOT / path).read_text(encoding="utf-8")
    return path, (text, reserved_values(path, text))


def check_owned(
    owned: list[dict[str, Any]],
    manifest_claimed: set[str],
    read_record: Callable[[str], dict[str, Any]],
    texts: dict[str, str],
) -> set[str]:
    """Admit every owned row and return the owned records' file names. texts maps each tracked path to its text;
    an untracked path is absent."""
    names: set[str] = set()
    for row in owned:
        record_path = row["record"]
        key = ("owned", record_path)
        name = Path(record_path).name
        directory = record_path.rpartition("/")[0]
        if not DRAW_NAME.fullmatch(name) or directory not in SOURCES or record_path != f"{directory}/{name}":
            raise SeedError(f"{key}: record {record_path!r} is not spelled <source directory>/draw-<UTC>.json")
        if name in manifest_claimed:
            raise SeedError(f"{key}: {record_path} belongs to a case manifest under results/")
        if name in names:
            raise SeedError(f"{key}: {record_path} is owned twice")
        SOURCES[directory](read_record(record_path))
        if not str(row.get("reason", "")).strip():
            raise SeedError(f"{key}: reason is empty")
        if row["path"] not in texts:
            raise SeedError(f"{key}: {row['path']} is not a tracked file")
        if name not in texts[row["path"]]:
            raise SeedError(f"{key}: {row['path']} does not cite {name}")
        names.add(name)
    return names


def owned_records(validate: bool, manifest_claimed: set[str] | None = None) -> set[str]:
    """File names of the owned draws in allocations.json, each row admitted first when validate is set."""
    owned = load(ALLOCATIONS, "owned")
    if not validate:
        return {Path(row["record"]).name for row in owned}
    tracked = tracked_files()
    paths = sorted({row["path"] for row in owned if row["path"] in tracked and (ROOT / row["path"]).is_file()})
    texts = {path: (ROOT / path).read_text(encoding="utf-8") for path in paths}
    if manifest_claimed is None:
        manifest_claimed = tree_claims()
    return check_owned(owned, manifest_claimed, read_tree_record, texts)


def check(
    found: Counter[Key],
    baseline: list[dict[str, Any]],
    allocations: list[dict[str, Any]],
    claimed: set[str],
    read_record: Callable[[str], dict[str, Any]],
    shard: int | None = None,
    plain_flags: list[tuple[str, str]] | None = None,
) -> None:
    """Admit every allocation; compare counts and bare seed flags for every file, or for one shard's files."""
    expected = baseline_counts(baseline)
    taken: set[tuple[str, int]] = set()
    records: dict[str, dict[str, Any]] = {}
    for row in allocations:
        key = (row["path"], row["name"], row["value"])
        record_path = row["record"]
        admit_row(key, row, claimed, records, read_record)
        index = row["index"]
        if (record_path, index) in taken:
            raise SeedError(f"{key}: index {index} of {record_path} is allocated twice")
        taken.add((record_path, index))
        expected[key] += 1
    problems = []
    flags = set(plain_flags or [])
    in_shard = {item for item in PLAIN_SEED_FLAGS if shard is None or shard_of(item[0]) == shard}
    problems += [
        f"{path}: {flag} is declared by add_argument; declare it with qrng_seeds.add_seed_argument"
        for path, flag in sorted(flags - PLAIN_SEED_FLAGS)
    ]
    if plain_flags is not None:
        problems += [
            f"{path}: {flag} is listed in PLAIN_SEED_FLAGS and no longer exists"
            for path, flag in sorted(in_shard - flags)
        ]
    for key in sorted(set(found) | set(expected)):
        if shard is not None and shard_of(key[0]) != shard:
            continue
        if found[key] > expected[key]:
            problems.append(
                f"{key[0]}: seed {key[1]}={key[2]} appears {found[key]} times, {expected[key]} accounted; "
                "draw it from a QRNG source (docs/notes/qrng/README.md) and add its index to "
                "docs/evidence/qrng_seeds/allocations.json, "
                "or import the existing seed constant when the job reproduces its result"
            )
        elif found[key] < expected[key]:
            problems.append(
                f"{key[0]}: seed {key[1]}={key[2]} appears {found[key]} times, {expected[key]} listed; "
                "lower the stale count in ci/reproduction_seeds.json or allocations.json"
            )
    if problems:
        raise SeedError("\n".join(problems))


def raised_rows(base: list[dict[str, Any]], head: list[dict[str, Any]]) -> list[tuple[Key, int, int]]:
    """(key, head count, base count) for every row the head baseline adds or raises over the base baseline."""
    before = baseline_counts(base)
    return [(key, count, before[key]) for key, count in sorted(baseline_counts(head).items()) if count > before[key]]


def shrink_problems(
    base: list[dict[str, Any]], head: list[dict[str, Any]], base_literals: dict[str, Counter[Key]]
) -> list[str]:
    """Rows the head baseline adds or raises over the base baseline; an exemption only ever goes away. A row
    whose literal base_literals (the base tree's literals of that file) already holds at the row's count
    predates the change and is no new seed."""
    raised = [
        f"ci/reproduction_seeds.json: {key} count {count} exceeds {before} on {BASE_REF}; "
        "a new seed takes a QRNG value through docs/evidence/qrng_seeds/allocations.json"
        for key, count, before in raised_rows(base, head)
        if base_literals.get(key[0], Counter())[key] < count
    ]
    # A value row enters the preflight admission and a constant row does not, so a value that only a constant
    # row of the base lists stays on a constant row.
    base_values = {(r["path"], r["name"], r["value"]) for r in base if "constant" not in r}
    constant_keys = {(r["path"], r["name"], v) for r in base if "constant" in r for v in row_values(r)}
    moved = [
        f"ci/reproduction_seeds.json: value row {key} re-lists a value of a constant row on {BASE_REF}"
        for r in head
        if "constant" not in r
        and (key := (r["path"], r["name"], r["value"])) in constant_keys
        and key not in base_values
    ]
    return raised + moved


def base_renames() -> dict[str, str]:
    """Pre-move path to present path for every file the change moves since BASE_REF. The diff reads the working tree,
    as the baseline and allocation reads do, and carries no pathspec, since a pathspec hides the deleted source from
    the rename detector. A move that leaves a file at the old path is no rename here, and its rows are refused."""
    named = subprocess.run(
        ["git", "diff", "--name-status", "-z", "-M", "--diff-filter=R", BASE_REF],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if named.returncode != 0:
        return {}
    fields = named.stdout.split("\0")
    return dict(zip(fields[1::3], fields[2::3], strict=False))


def base_file_literals(path: str) -> Counter[Key]:
    """The seed literal counts of one file as BASE_REF holds it; empty when BASE_REF lacks the file."""
    shown = subprocess.run(["git", "show", f"{BASE_REF}:{path}"], cwd=ROOT, capture_output=True, text=True)
    if shown.returncode != 0:
        return Counter()
    return Counter(text_literals(path, shown.stdout)[0])


def base_allocated() -> Counter[Key]:
    """Allocation counts per literal key in BASE_REF's allocations.json; empty when BASE_REF lacks the file."""
    relative = ALLOCATIONS.relative_to(ROOT).as_posix()
    shown = subprocess.run(["git", "show", f"{BASE_REF}:{relative}"], cwd=ROOT, capture_output=True, text=True)
    if shown.returncode != 0:
        return Counter()
    return Counter(
        (row["path"], row["name"], row["value"]) for row in parse_rows(shown.stdout, relative, "allocations")
    )


def moved_draw_problems(head: list[dict[str, Any]], moved: set[str], drawn: set[int]) -> list[str]:
    """Rows of a moved file that list a value allocated on BASE_REF. The rename detector pairs files by similarity and
    may give a moved consumer of a draw another deleted file's rows, so any drawn value is refused, kept or not."""
    return [
        f"ci/reproduction_seeds.json: {row['path']} {row['name']} lists {value}, a draw allocated on {BASE_REF}"
        for row in head
        if row["path"] in moved
        for value in row_values(row)
        if value in drawn
    ]


def unaccounted(literals: dict[str, Counter[Key]], allocated: Counter[Key]) -> dict[str, Counter[Key]]:
    """Base-tree literals less the ones a base allocation already accounts for: a QRNG consumer allocated on the
    base never becomes a reproduction seed, since dropping its allocation would free an index it still uses."""
    return {path: Counter({key: n - allocated[key] for key, n in counts.items()}) for path, counts in literals.items()}


def base_baseline() -> list[dict[str, Any]] | None:
    """The baseline at BASE_REF, or None when BASE_REF predates the file."""
    relative = BASELINE.relative_to(ROOT).as_posix()
    resolved = subprocess.run(
        ["git", "rev-parse", "--verify", "--quiet", f"{BASE_REF}^{{commit}}"], cwd=ROOT, capture_output=True, text=True
    )
    if resolved.returncode != 0:
        raise SeedError(f"{BASE_REF} is absent; fetch it (git fetch origin main) for the shrink-only comparison")
    shown = subprocess.run(["git", "show", f"{BASE_REF}:{relative}"], cwd=ROOT, capture_output=True, text=True)
    if shown.returncode != 0:
        return None
    return parse_rows(shown.stdout, relative, "seeds")


def grown_records(derived: list[dict[str, Any]]) -> list[str]:
    """Each record of a derived row whose seeds BASE_REF does not retain in the same order, under its path there. A
    derived row exempts the seeds of its records from an allocation, so it covers evidence that main holds alone."""
    problems = []
    past = {present: before for before, present in base_renames().items()} if derived else {}
    for record, count in sorted(item for row in derived for item in row["records"].items()):
        blob = f"{BASE_REF}:{past.get(record, record)}"
        shown = subprocess.run(["git", "show", blob], cwd=ROOT, capture_output=True, text=True)
        texts = [shown.stdout if shown.returncode == 0 else '{"circuits": []}', retained_text(record)]
        held, stated = ([circuit["seed"] for circuit in json.loads(text)["circuits"]][:count] for text in texts)
        if len(held) < count or held != stated:
            problems.append(
                f"{record}: {BASE_REF} does not retain the {count} seeds a derived row exempts; draw new seeds from a "
                "QRNG source (docs/notes/qrng/README.md)"
            )
    return problems


def check_shrink() -> int:
    """A moved file keeps the baseline rows it had and gains none: its base rows are read under its present path, and
    the exemption for literals that the base tree holds covers only files that did not move."""
    base = base_baseline()
    head = load(BASELINE, "seeds")
    problems = grown_records(json.loads(BASELINE.read_text(encoding="utf-8")).get("derived", []))
    if base is not None:
        renames = base_renames()
        base = [{**row, "path": renames.get(row["path"], row["path"])} for row in base]
        paths = sorted({key[0] for key, _, _ in raised_rows(base, head)})
        still = [path for path in paths if path not in renames and path not in renames.values()]
        literals = dict(zip(still, parallel.ordered_map(base_file_literals, still), strict=True))
        allocated = base_allocated() if paths or renames else Counter()
        problems += shrink_problems(base, head, unaccounted(literals, allocated))
        problems += moved_draw_problems(head, set(renames.values()), {value for _, _, value in allocated})
    if problems:
        raise SeedError("\n".join(problems))
    print(f"seed provenance: reproduction seeds only shrink against {BASE_REF}")
    return 0


def parse_rows(text: str, path: Path | str, field: str) -> list[dict[str, Any]]:
    data = json.loads(text)
    rows = data[field]
    if not isinstance(rows, list):
        raise SeedError(f"{path}: {field} is not a list")
    return rows


def load(path: Path, field: str) -> list[dict[str, Any]]:
    return parse_rows(path.read_text(encoding="utf-8"), path, field)


def read_tree_record(record_path: str) -> dict[str, Any]:
    return qrng_seeds.read_record(record_path, ROOT)


def check_tree(shard: int | None = None, retained: bool = True) -> int:
    """Account every seed literal of the tree, or of one shard; the whole tree also runs check_tree_once.

    Without retained, every row skips the one test that reads the retained tree under results/: that no case
    manifest there owns its draw. The pull-request tests run that form; the full form, with the tree, runs in the
    audit tests of gate core-behavior-01 and through --check."""
    found, flags = scan(shard)
    claimed = (tree_claims() if retained else set()) | owned_records(validate=False)
    baseline = load(BASELINE, "seeds")
    in_shard = [row for row in baseline if shard is None or shard_of(row["path"]) == shard]
    if problems := constant_row_problems(in_shard, lambda path: (ROOT / path).read_text(encoding="utf-8")):
        raise SeedError("\n".join(problems))
    check(found, baseline, load(ALLOCATIONS, "allocations"), claimed, read_tree_record, shard, flags)
    if shard is None:
        check_tree_once(retained)
    print(f"seed provenance: {sum(found.values())} seed literals accounted")
    return 0


def check_tree_once(retained: bool = True) -> None:
    """The checks no shard repeats: owned-draw validation and the reserved rows. The pull-request tests run it
    as its own test, so no shard carries it on top of its scan; without retained, the rows skip the case-manifest
    ownership test, as in check_tree."""
    manifest_claimed = tree_claims() if retained else set()
    claimed = manifest_claimed | owned_records(validate=True, manifest_claimed=manifest_claimed)
    allocations = load(ALLOCATIONS, "allocations")
    reserved = load(ALLOCATIONS, "reserved")
    tracked = tracked_files()
    paths = sorted({row["path"] for row in reserved if row["path"] in tracked})
    files = {item[0]: item[1] for item in parallel.ordered_map(reserved_file, paths) if item is not None}
    check_reserved(reserved, allocations, load(ALLOCATIONS, "runtime"), claimed, read_tree_record, files)


def check_runtime_tree() -> int:
    consumed, stray, manifest_claimed = tree_scan(MANIFEST_ROOT)
    allocations = load(ALLOCATIONS, "allocations")
    runtime = load(ALLOCATIONS, "runtime")
    allocations = allocations + load(ALLOCATIONS, "reserved")
    claimed = manifest_claimed | owned_records(validate=False)
    check_runtime(consumed, stray, runtime, allocations, claimed, read_tree_record)
    print(f"seed provenance: {len(consumed)} retained qrng references match the runtime ledger")
    return 0


def add_runtime() -> int:
    """Append a ledger row for every retained qrng reference that lacks one; the check then runs as usual."""
    consumed, _ = runtime_consumption(MANIFEST_ROOT)
    ledger = json.loads(ALLOCATIONS.read_text(encoding="utf-8"))
    present = {(row["record"], row["index"]) for row in ledger["runtime"]}
    added = 0
    for (record_path, index), consumers in sorted(consumed.items()):
        if (record_path, index) in present or len(consumers) != 1:
            continue
        script, flag, experiment = next(iter(consumers))
        value = read_tree_record(record_path)["values"][index]
        ledger["runtime"].append(
            {
                "record": record_path,
                "index": index,
                "value": value,
                "script": script,
                "flag": flag,
                "experiment": experiment,
            }
        )
        added += 1
    ledger["runtime"].sort(key=lambda row: (row["record"], row["index"]))
    ALLOCATIONS.write_text(json.dumps(ledger, indent=1) + "\n", encoding="utf-8")
    print(f"seed provenance: {added} runtime ledger rows added")
    return check_runtime_tree()


def self_test() -> int:
    source = (
        "import numpy as np\n"
        "SEED = 5\n"
        "SEEDS = 8\n"
        "rng = np.random.default_rng(3)\n"
        "def f(seed_simulator=4):\n"
        "    run(seed_transpiler=-1, shots=9, options={'seed': 2}, seed=SEED)\n"
        "parser.add_argument('--seed', type=int, default=6)\n"
        "TRIAL_SEEDS = (10, 11)\n"
    )
    missed = [name for name in SEEDING_CALLS if not may_seed(name)]
    if missed:
        raise SystemExit(f"self-test: the file prefilter skips {missed}")
    got = sorted(literals(ast.parse(source)))
    want = sorted(
        [
            ("SEED", 5),
            ("default_rng", 3),
            ("seed_simulator", 4),
            ("seed_transpiler", -1),
            ("seed", 2),
            ("--seed", 6),
            ("TRIAL_SEEDS", 10),
            ("TRIAL_SEEDS", 11),
        ]
    )
    if got != want:
        raise SystemExit(f"self-test: scan found {got}, expected {want}")
    # The newest retained ANU draw holding the three values the allocation, runtime and reservation checks index.
    draws = [
        json.loads(path.read_text(encoding="utf-8"))
        for path in sorted((ROOT / "docs/evidence/anu_qrng").glob("draw-*.json"))
    ]
    record = next(draw for draw in reversed(draws) if len(draw["values"]) >= 3)
    record_path = "docs/evidence/anu_qrng/draw-2000-01-01T000000Z.json"
    value = record["values"][0]
    good = Counter({("a.py", "SEED", 5): 1, ("b.py", "seed", value): 1})
    baseline = [{"path": "a.py", "name": "SEED", "value": 5, "count": 1}]
    allocation = {"path": "b.py", "name": "seed", "value": value, "record": record_path, "index": 0}

    def run(found: Counter[Key], base: list[dict[str, Any]], allocs: list[dict[str, Any]], claimed: set[str]) -> None:
        check(found, base, allocs, claimed, lambda path: record if path == record_path else {})

    run(good, baseline, [allocation], set())
    # Every registered source admits a retained draw of its own.
    for directory, admit_record in SOURCES.items():
        for draw_path in sorted((ROOT / directory).glob("draw-*.json"))[:1]:
            admit_record(json.loads(draw_path.read_text(encoding="utf-8")))
    # Each mutation and the fragment of the refusal it must raise.
    mutations = {
        "accounted": (good + Counter({("c.py", "seed", 7): 1}), baseline, [allocation], set()),
        "listed": (Counter({("b.py", "seed", value): 1}), baseline, [allocation], set()),
        "is not index": (good, baseline, [dict(allocation, index=len(record["values"]))], set()),
        "allocated twice": (
            good + Counter({("d.py", "seed", value): 1}),
            baseline,
            [allocation, dict(allocation, path="d.py")],
            set(),
        ),
        "belongs to a case": (good, baseline, [allocation], {Path(record_path).name}),
        "<source directory>": (
            good,
            baseline,
            [dict(allocation, record="docs/evidence/unregistered/draw-2000-01-01T000000Z.json")],
            set(),
        ),
        "is not spelled": (
            good + Counter({("d.py", "seed", value): 1}),
            baseline,
            [allocation, dict(allocation, path="d.py", record="./" + record_path)],
            set(),
        ),
    }
    for fragment, (found, base, allocs, claimed) in mutations.items():
        try:
            run(found, base, allocs, claimed)
        except SeedError as error:
            if fragment in str(error):
                continue
            raise SystemExit(f"self-test: the {fragment!r} mutation raised {error}") from None
        raise SystemExit(f"self-test: the {fragment!r} mutation was admitted")
    raised = dict(baseline[0], count=2)
    added = {"path": "c.py", "name": "SEED", "value": 12345, "count": 1}
    if shrink_problems(baseline, [], {}) or shrink_problems(baseline, baseline, {}):
        raise SystemExit("self-test: a kept or removed reproduction seed was refused")
    # A base tree holding the literal at the row's count admits the row; a new literal or higher count stays refused.
    held = {"a.py": Counter({("a.py", "SEED", 5): 1}), "c.py": Counter({("c.py", "SEED", 12345): 1})}
    for name, head, literals_held in (
        ("a raised count", [raised], held),
        ("an added row", [*baseline, added], {}),
        ("an added row over another file's literal", [*baseline, added], {"a.py": held["a.py"]}),
        ("an added row over a lower base count", [*baseline, dict(added, count=2)], held),
    ):
        if not shrink_problems(baseline, head, literals_held):
            raise SystemExit(f"self-test: {name} in ci/reproduction_seeds.json was admitted")
    if not shrink_problems(baseline, [*baseline, added], unaccounted(held, Counter({("c.py", "SEED", 12345): 1}))):
        raise SystemExit("self-test: a base-allocated QRNG literal entered ci/reproduction_seeds.json")
    held_twice = {"a.py": Counter({("a.py", "SEED", 5): 2})}
    for name, head, literals_held in (
        ("an added row", [*baseline, added], held),
        ("a raised count", [raised], held_twice),
    ):
        if shrink_problems(baseline, head, literals_held):
            raise SystemExit(f"self-test: {name} over a base-tree literal was refused")
    runtime_refusals = (
        runtime_self_test(record_path, record)
        + reserved_self_test(record_path, record)
        + owned_self_test(record_path, record)
        + 1
    )
    flag_tree = ast.parse(
        "p.add_argument('--seed', type=int)\n"
        "p.add_argument('--seeds', type=int)\n"
        "add_seed_argument(p, '--x-seed', default=4)\n"
    )
    flags = [("x.py", flag) for flag in plain_seed_flags(flag_tree)]
    if flags != [("x.py", "--seed"), ("x.py", "--seeds")]:
        raise SystemExit(f"self-test: bare seed flags read as {flags}")
    if ("--x-seed", 4) not in list(literals(flag_tree)):
        raise SystemExit("self-test: an add_seed_argument default escaped the literal scan")
    try:
        check(Counter(), [], [], set(), lambda path: {}, None, flags)
    except SeedError as error:
        if "add_seed_argument" not in str(error):
            raise SystemExit(f"self-test: a bare seed flag raised {error}") from None
    else:
        raise SystemExit("self-test: a bare seed flag was admitted")
    total = len(mutations) + 5 + runtime_refusals + 1
    print(f"seed_provenance self-test: scan matched, {total} mutations rejected")
    return 0


def owned_self_test(record_path: str, record: dict[str, Any]) -> int:
    """The owned section admits one whole-draw consumer and refuses each defect; returns the refusal count."""
    name = Path(record_path).name
    row = {"record": record_path, "path": "p.py", "reason": "sample points"}
    texts = {"p.py": f"DRAW = {record_path!r}\n"}

    def run(rows: list[dict[str, Any]], claimed: set[str] | None = None, tracked: dict[str, str] | None = None) -> None:
        check_owned(rows, claimed or set(), lambda path: record, texts if tracked is None else tracked)

    if check_owned([row], set(), lambda path: record, texts) != {name}:
        raise SystemExit("self-test: an owned draw was not admitted")
    refusals: dict[str, Any] = {
        "is owned twice": ([row, dict(row, path="p.py")], None, None),
        "belongs to a case manifest": ([row], {name}, None),
        "is not a tracked file": ([row], None, {}),
        "does not cite": ([row], None, {"p.py": "DRAW = None\n"}),
        "reason is empty": ([dict(row, reason="")], None, None),
        "is not spelled": ([dict(row, record="draws/" + name)], None, None),
    }
    for fragment, (rows, claimed, tracked) in refusals.items():
        try:
            run(rows, claimed, tracked)
        except SeedError as error:
            if fragment in str(error):
                continue
            raise SystemExit(f"self-test: the {fragment!r} owned mutation raised {error}") from None
        raise SystemExit(f"self-test: the {fragment!r} owned mutation was admitted")
    allocation = {"path": "a.py", "name": "SEED", "value": record["values"][0], "record": record_path, "index": 0}
    try:
        admit_row(("a.py", "SEED", allocation["value"]), allocation, {name}, {}, lambda path: record)
    except SeedError as error:
        if "or an owned row" not in str(error):
            raise SystemExit(f"self-test: an allocation on an owned draw raised {error}") from None
    else:
        raise SystemExit("self-test: an allocation on an owned draw was admitted")
    return len(refusals) + 1


def reserved_self_test(record_path: str, record: dict[str, Any]) -> int:
    """The reserved section admits one alias consumer per index and refuses each defect; returns the refusal count."""
    value = record["values"][2]
    name = Path(record_path).name
    row = {"path": "p.py", "value": value, "record": record_path, "index": 2, "reason": "RNG alias"}
    text = f"# {name}\nrng = RNG({value})\n"
    files: dict[str, tuple[str, frozenset[int]]] = {"p.py": (text, frozenset())}
    taken = {"record": record_path, "index": 2, "value": value}
    slot = f"index 2 of {record_path}"

    def run(
        rows: list[dict[str, Any]],
        allocs: list[dict[str, Any]] | None = None,
        runtime: list[dict[str, Any]] | None = None,
        tracked: dict[str, tuple[str, frozenset[int]]] | None = None,
        claimed: frozenset[str] = frozenset(),
    ) -> None:
        check_reserved(
            rows, allocs or [], runtime or [], set(claimed), lambda path: record, files if tracked is None else tracked
        )

    run([row])
    refusals: dict[str, Any] = {
        "is not index": ([dict(row, value=value + 1)], None, None, None),
        "is not a tracked file": ([row], None, None, {}),
        "already taken in allocations": ([row], [taken], None, None),
        "already taken in runtime": ([row], None, [taken], None),
        f"runtime {slot} is already taken in allocations": ([], [taken], [taken], None),
        f"runtime {slot} is already taken in runtime": ([], None, [taken, dict(taken)], None),
        f"allocations {slot} is already taken in allocations": ([], [taken, dict(taken)], None, None),
        f"runtime {slot}: value": ([], None, [dict(taken, value=value + 1)], None),
        f"runtime index 2 of ./{record_path}: record": ([], [taken], [dict(taken, record=f"./{record_path}")], None),
        "already taken in reserved": ([row, dict(row, path="q.py")], None, None, {**files, "q.py": files["p.py"]}),
        "the scan detects": ([row], None, None, {"p.py": (text, frozenset({value}))}),
        "holds no integer token": ([row], None, None, {"p.py": (f"# {name}\nrng = RNG({value}0)\n", frozenset())}),
        "does not cite": ([row], None, None, {"p.py": (f"rng = RNG({value})\n", frozenset())}),
        "reason is empty": ([dict(row, reason=" ")], None, None, None),
    }
    for fragment, (rows, allocs, runtime, tracked) in refusals.items():
        try:
            run(rows, allocs, runtime, tracked)
        except SeedError as error:
            if fragment in str(error):
                continue
            raise SystemExit(f"self-test: the {fragment!r} reserved mutation raised {error}") from None
        raise SystemExit(f"self-test: the {fragment!r} reserved mutation was admitted")
    try:
        run([], None, [taken], None, frozenset({name}))
    except SeedError as error:
        if f"runtime {slot}: {record_path} belongs to" not in str(error):
            raise SystemExit(f"self-test: a runtime row on an owned draw raised {error}") from None
    else:
        raise SystemExit("self-test: a runtime row on an owned draw was admitted")
    detected = reserved_values("p.py", f"# {name}\nrng = np.random.default_rng({value})\n")
    if detected != {value}:
        raise SystemExit("self-test: the scan misses a default_rng literal that a reserved row would hide")
    record_text = f"Seed: `qrng:{name}#2` (value {value}), passed on the command line.\n"
    if reserved_values("r.md", record_text):
        raise SystemExit("self-test: a Markdown record that names a seed yields detected literals")
    run([dict(row, path="r.md")], None, None, {"r.md": (record_text, reserved_values("r.md", record_text))})
    manifest_text = f'{{"seed": {value}, "draw": "{name}"}}\n'
    if reserved_values("r.json", manifest_text):
        raise SystemExit("self-test: a JSON manifest with a seed key yields detected literals")
    run([dict(row, path="r.json")], None, None, {"r.json": (manifest_text, reserved_values("r.json", manifest_text))})
    return len(refusals) + 1


def runtime_self_test(record_path: str, record: dict[str, Any]) -> int:
    """The runtime ledger admits one consumer per index and refuses each defect; returns the refusal count."""
    value = record["values"][1]
    consumer = ("scripts/x.py", "--seed", "case-a")
    consumed = {(record_path, 1): {consumer}}
    row = {
        "record": record_path,
        "index": 1,
        "value": value,
        "script": "scripts/x.py",
        "flag": "--seed",
        "experiment": "case-a",
    }

    def run(
        consumed: dict[tuple[str, int], set[Consumer]],
        stray: dict[str, set[tuple[str, int]]],
        rows: list[dict[str, Any]],
        code: list[dict[str, Any]],
        claimed: set[str],
    ) -> None:
        check_runtime(consumed, stray, rows, code, claimed, lambda path: record)

    run(consumed, {}, [row], [], set())
    literal = {"path": "scripts/y.py", "name": "SEED", "value": record["values"][0], "record": record_path, "index": 0}
    named = {(record_path, 0)}
    run(consumed, {"results/a/case_meta.json": named}, [row], [literal], set())
    resubmitted = {(record_path, 1): {consumer, ("scripts/x.py", "--seed", "case-b")}}
    run(resubmitted, {}, [dict(row, resubmissions=["case-b"], envelope="docs/design/x.md")], [], set())
    refusals = {
        "outside a seed_source": (consumed, {"results/x.json": named}, [row], [literal], set()),
        "case_meta.json: a qrng reference": (consumed, {"results/a/case_meta.json": named}, [row], [], set()),
        "experiments": ({(record_path, 1): {consumer, ("scripts/x.py", "--seed", "case-b")}}, {}, [row], [], set()),
        "no runtime ledger row": (consumed, {}, [], [], set()),
        "is not index": (consumed, {}, [dict(row, value=value + 1)], [], set()),
        "also seeds a code literal": (consumed, {}, [row], [{"record": record_path, "index": 1}], set()),
        "belongs to a case": (consumed, {}, [row], [], {Path(record_path).name}),
        "no retained reference": ({}, {}, [row], [], set()),
        "another consumer": (consumed, {}, [dict(row, experiment="case-b")], [], set()),
        "without the envelope": (
            {(record_path, 1): {consumer, ("scripts/x.py", "--seed", "case-b")}},
            {},
            [dict(row, resubmissions=["case-b"])],
            [],
            set(),
        ),
        "repeats an experiment": (consumed, {}, [dict(row, resubmissions=["case-a"], envelope="d.md")], [], set()),
    }
    for fragment, arguments in refusals.items():
        try:
            run(*arguments)
        except SeedError as error:
            if fragment in str(error):
                continue
            raise SystemExit(f"self-test: the {fragment!r} runtime mutation raised {error}") from None
        raise SystemExit(f"self-test: the {fragment!r} runtime mutation was admitted")
    text = json.dumps(
        {
            "seed_source": qrng_seeds.seed_record(
                "scripts/x.py", "--seed", "case-a", [f"qrng:{record_path}#1", "default"]
            )
        }
    )
    if [entry["experiment"] for entry in seed_sources(text)] != ["case-a"]:
        raise SystemExit("self-test: a seed_source entry was not found")
    if Path(record_path).name in DRAW_NAME.findall(qrng_seeds.REF.sub("", text)):
        raise SystemExit("self-test: an indexed reference claimed its whole draw")
    return len(refusals) + 2


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check", action="store_true")
    group.add_argument("--shrink", action="store_true")
    group.add_argument("--runtime", action="store_true")
    group.add_argument("--add-runtime", action="store_true")
    group.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    try:
        if args.shrink:
            check_derived()
            return check_shrink()
        if args.runtime:
            return check_runtime_tree()
        if args.add_runtime:
            return add_runtime()
        if args.self_test:
            return self_test()
        check_derived()
        return check_tree()
    except SeedError as error:
        raise SystemExit(str(error)) from None


if __name__ == "__main__":
    sys.exit(main())
