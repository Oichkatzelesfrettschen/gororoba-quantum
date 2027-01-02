"""The scan of seeds that arithmetic forms, and the rows of ci/seed_sums.json that list them."""

import copy
import gzip
import json

import box_kite_analysis as box
import pytest
import qi_ladder_line_bins as bins
import seed_sums

SITES = {
    "a constant plus an index in a constructor": ("rng = default_rng(SEED + k)\n", "SEED + k"),
    "a literal plus an index in a seeding call": ("random.seed(7 + n)\n", "7 + n"),
    "a keyword argument": ("run(c, seed_simulator=start + 16 * i + j)\n", "start + 16 * i + j"),
    "a remainder": ("run(c, seed=(start + i) % 2**31)\n", "(start + i) % 2 ** 31"),
    "a dict entry": ("job = {'seed': start + n}\n", "start + n"),
    "an assignment": ("RESAMPLE_SEED = start + 50 * STRIDE\n", "start + 50 * STRIDE"),
    "a comprehension": ("seeds = [start + i for i in range(n)]\n", "start + i"),
    "a range bound": ("for seed in range(first, first + n):\n    pass\n", "first + n"),
    "a list that a constructor takes": ("rng = default_rng([start, 1000 + k])\n", "[start, 1000 + k]"),
    "a tuple of a worker's item": ("ordered_map(work, [(text, BASE_SEED + n) for n in x])\n", "BASE_SEED + n"),
    "the constant of another module": ("use(runtime.SEED_TRANSPILER + n)\n", "runtime.SEED_TRANSPILER + n"),
    "a counter": ("seed += 1\n", "seed += 1"),
    "a counter that a shift advances": ("seed <<= 1\n", "seed <<= 1"),
    "a counter that a floor division advances": ("seed //= k\n", "seed //= k"),
    "a counter that a bit operation advances": ("seed |= 1\n", "seed |= 1"),
    "a floor division": ("rng = default_rng(start // 2)\n", "start // 2"),
    "a spawn key": ("s = SeedSequence(SEED, spawn_key=(2000 + dim,))\n", "(2000 + dim,)"),
    "a parameter of an imported function": (
        "from d_locus_nullity import zero_divisor\nzero_divisor(10_000 + n)\n",
        "10000 + n",
    ),
    "a parameter of an imported module's function": (
        "import d_locus_nullity as d\nd.zero_divisor(10_000 + n)\n",
        "10000 + n",
    ),
    "a parameter with a seed name": ("def f(x, seed):\n    pass\nf(1, 100 + k)\n", "100 + k"),
}
SILENT = {
    "a literal": "rng = default_rng(5)\n",
    "a plain list": "rng = default_rng([SEED, k])\n",
    "arithmetic outside a seed position": "seed = 3\ntotal = 1 + n\n",
    "a union of seed sets": "seeds |= more\n",
    "a longer list": "seeds += [a, b]\n",
    "a quotient": "seed = odd / total\n",
    "a counter that a quotient advances": "seed /= 2\n",
    "a bit operation on a target without a name": "f(x)[0] |= 1\n",
    "a function defined twice": "def f(seed):\n    pass\ndef f(seed):\n    pass\nf(100 + k)\n",
    "a loop over two names": "for seed, i in enumerate(range(first, first + n)):\n    pass\n",
}


@pytest.mark.parametrize("name", SITES)
def test_the_scan_reads_each_form(name: str) -> None:
    source, formula = SITES[name]
    if seed_sums.text_sums(source) != {("<module>", formula)}:
        raise AssertionError(seed_sums.text_sums(source))


@pytest.mark.parametrize("name", SILENT)
def test_the_scan_passes_over_what_is_no_sum(name: str) -> None:
    if found := seed_sums.text_sums(SILENT[name]):
        raise AssertionError(found)


def test_the_scan_follows_a_name_to_its_one_binding() -> None:
    once = "def f(seed, i):\n    base = seed + 9 * i\n    run(seed_simulator=base)\n"
    if seed_sums.text_sums(once) != {("f", "seed + 9 * i")}:
        raise AssertionError(seed_sums.text_sums(once))
    for rebound in ("base = 3", "base += k", "for base in x: pass"):
        if found := seed_sums.text_sums(once.replace("    run", f"    {rebound}\n    run")):
            raise AssertionError(found)


@pytest.mark.parametrize("name", sorted(seed_sums.CONSTRUCTORS))
def test_the_scan_knows_each_constructor(name: str) -> None:
    if seed_sums.text_sums(f"{name}(SEED + k)\n") != {("<module>", "SEED + k")}:
        raise AssertionError(name)


def test_the_scan_reads_an_annotated_binding() -> None:
    once = "def f(i):\n    base: int = 123 + i\n    default_rng(base)\n"
    if seed_sums.text_sums(once) != {("f", "123 + i")}:
        raise AssertionError(seed_sums.text_sums(once))
    for rebound in ("base: int = 3", "base, other = 3, 4", "with x as base: pass", "for base, other in x: pass"):
        if found := seed_sums.text_sums(once.replace("    default", f"    {rebound}\n    default")):
            raise AssertionError(rebound, found)


def test_the_counter_of_the_synthetic_scenarios_lists_what_their_circuits_take() -> None:
    """scenario_jobs() of both self-tests, over the tracked case manifests."""
    starts = [(1000 * n, name, scenario) for n, (name, scenario) in enumerate(box.SCENARIOS.items())]
    lines = enumerate(bins.SCENARIOS.items())
    starts += [(7000 + 1000 * n, name, {**box.LADDER_ONLY, "line": params}) for n, (name, params) in lines]
    items = [job[3] for start, name, scenario in starts for job in box.scenario_jobs(name, scenario, start)]
    taken = {item[1] if isinstance(item[0], str) else item[0] for item in items}
    row = next(row for row in seed_sums.load()["sums"] if row["formula"] == "seed += 1")
    if not taken or taken != set(row["values"]):
        raise AssertionError(sorted(taken ^ set(row["values"])))


def test_each_operator_evaluates() -> None:
    row = {
        "path": "ci/seed_sums.py",
        "formula": "(((7 + n) * 3 - 1 ^ 2) % 2**4 << 3 >> 1) // 2 & 30 | 1",
        "over": {"n": {"range": 4}},
    }
    if seed_sums.row_values(row) != [(((7 + n) * 3 - 1 ^ 2) % 2**4 << 3 >> 1) // 2 & 30 | 1 for n in range(4)]:
        raise AssertionError(seed_sums.row_values(row))


@pytest.mark.parametrize("shard", range(seed_sums.provenance.SHARDS))
def test_the_ledger_lists_every_value_of_the_tree(shard: int) -> None:
    faults, left = seed_sums.problems(seed_sums.scan(shard), seed_sums.shard_rows(seed_sums.load(), shard))
    if faults or left:
        raise AssertionError("\n".join(faults) or f"{left} rows unevaluated")


def test_the_ledger_equals_its_rendering() -> None:
    ledger = seed_sums.load()
    if seed_sums.LEDGER.read_text(encoding="utf-8") != seed_sums.render(ledger):
        raise AssertionError("ci/seed_sums.json differs from its rendering; run ci/seed_sums.py --write")


ROW = {
    "path": "a.py",
    "function": "f",
    "formula": "SEED + 10 * i + j",
    "over": {"i": {"range": "ROUNDS"}, "j": {"record": "r.json.gz", "field": "rows[].at"}},
    "recorded": {"record": "r.json.gz", "field": "rows[].seed", "missing": [118]},
    "values": [105, 108, 115, 118],
}


@pytest.fixture
def tree(tmp_path, monkeypatch):
    (tmp_path / "a.py").write_text("SEED = 100\nROUNDS = 2\ndef f(i, j):\n    return Random(SEED + 10 * i + j)\n")
    rows = [{"at": at, "seed": value} for at, value in zip((5, 8, 5), ROW["values"], strict=False)]
    (tmp_path / "r.json.gz").write_bytes(gzip.compress(json.dumps({"rows": rows}).encode()))
    monkeypatch.setattr(seed_sums.provenance, "ROOT", tmp_path)
    return tmp_path


def test_a_row_holds_with_its_source_and_its_record(tree) -> None:
    ledger = {"sums": [ROW], "open": [], "other": []}
    if (found := seed_sums.problems({seed_sums.key(ROW)}, ledger)) != ([], 0):
        raise AssertionError(found)
    if seed_sums.problems({seed_sums.key(ROW)}, ledger, records=False) != ([], 1):
        raise AssertionError("a row bound to a record was evaluated without records")


@pytest.mark.parametrize(
    ("change", "fragment"),
    [
        ({"values": [105, 108, 115]}, "lists 3 values"),
        ({"values": [105, 108, 115, 119]}, "lists 4 values"),
        ({"over": {"i": {"range": "ROUNDS"}}}, "the term j has no index set"),
        ({"over": {"i": {"range": 3}, "j": {"values": [5], "source": "s"}}}, "lists 4 values"),
        ({"recorded": {"record": "r.json.gz", "field": "rows[].seed"}}, "lacks [118]"),
        ({"recorded": {"record": "r.json.gz", "field": "rows[].at"}}, "states no seed"),
        ({"recorded": {"record": "r.json.gz", "field": "rows[].seed", "with": ["b.py"]}}, "lacks [118]"),
        ({"recorded": {"record": "r.json.gz", "field": "rows[].at", "missing": ROW["values"]}}, "states no seed"),
        ({"over": {"i": {"range": 2}, "j": {"values": [5, 8], "source": ""}}}, "names no source"),
        ({"over": {"i": {"range": 2}, "j": {"range": 1}, "k": {"range": 2}}}, "has no term ['k']"),
        ({"over": {"i": {"range": 2}, "j": {"values": [5, 8, 5], "source": "s"}}}, "repeats one"),
        ({"note": "x"}, "a sums row holds"),
    ],
)
def test_a_changed_row_fails(tree, change, fragment) -> None:
    row = copy.deepcopy(ROW) | change
    faults, _left = seed_sums.problems({seed_sums.key(row)}, {"sums": [row], "open": [], "other": []})
    if len(faults) != 1 or fragment not in faults[0]:
        raise AssertionError(faults)


def test_a_record_with_other_seeds_fails_unless_the_row_says_so(tree) -> None:
    recorded: dict[str, object] = {"record": "r.json.gz", "field": "rows[].seed"}
    over = {"i": {"range": 1}, "j": {"values": [5, 8], "source": "s"}}
    row = copy.deepcopy(ROW) | {"over": over, "values": [105, 108], "recorded": recorded}
    faults, _left = seed_sums.problems({seed_sums.key(row)}, {"sums": [row], "open": [], "other": []})
    if len(faults) != 1 or "states [115] besides" not in faults[0]:
        raise AssertionError(faults)
    other = {"path": "b.py", "function": "g", "formula": "SEED + 1", "over": {}, "values": [115]}
    recorded["with"] = ["b.py"]
    if seed_sums.problems({seed_sums.key(row)}, {"sums": [row, other], "open": [], "other": []})[0] != [
        "b.py: g: SEED + 1: the file holds no such expression"
    ]:
        raise AssertionError("the seeds of the named file were refused")


def test_a_value_of_another_type_fails(tree) -> None:
    row = copy.deepcopy(ROW) | {"over": {"i": {"values": [-10], "source": "s"}, "j": {"range": 1}}, "values": [False]}
    del row["recorded"]
    faults, _left = seed_sums.problems({seed_sums.key(row)}, {"sums": [row], "open": [], "other": []})
    if len(faults) != 1 or "lists 1 values" not in faults[0]:
        raise AssertionError(faults)


def test_a_field_takes_one_element(tree) -> None:
    if seed_sums.record_field("r.json.gz", "rows[1].seed") != [108]:
        raise AssertionError(seed_sums.record_field("r.json.gz", "rows[1].seed"))


def test_a_run_without_records_still_checks_the_rest(tree) -> None:
    row = copy.deepcopy(ROW) | {"over": {"i": {"range": 1}, "j": {"values": [5], "source": "s"}}, "values": [106]}
    faults, left = seed_sums.problems({seed_sums.key(row)}, {"sums": [row], "open": [], "other": []}, records=False)
    if left != 1 or len(faults) != 1 or "lists 1 values" not in faults[0]:
        raise AssertionError((faults, left))


def test_each_expression_takes_one_row() -> None:
    reason = {"path": "a.py", "function": "f", "formula": "7 + n", "reason": "n is an option"}
    at = seed_sums.key(reason)
    empty: dict[str, list[dict[str, object]]] = {"sums": [], "open": [], "other": []}
    for ledger, found, fragment in (
        (empty, {at}, "has no row"),
        (empty | {"open": [reason]}, set(), "holds no such expression"),
        (empty | {"open": [reason], "other": [reason]}, {at}, "has two rows"),
        (empty | {"open": [reason | {"reason": ""}]}, {at}, "a row without values"),
    ):
        faults, _left = seed_sums.problems(found, ledger)
        if len(faults) != 1 or fragment not in faults[0]:
            raise AssertionError(faults)


def test_no_leaf_type_has_a_visitor() -> None:
    visited = {name.removeprefix("visit_") for name in dir(seed_sums.Reader) if name.startswith("visit_")}
    if missed := sorted(kind.__name__ for kind in seed_sums.LEAVES if kind.__name__ in visited):
        raise AssertionError(f"generic_visit passes over {missed}, which a visitor reads")
