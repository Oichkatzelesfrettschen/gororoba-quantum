"""Every seed literal in the code directories is a listed reproduction seed or an allocated ANU QRNG value."""

from __future__ import annotations

import ast
import json
import subprocess
from pathlib import Path
from typing import Any

import pytest
import seed_provenance

import qrng_seeds


@pytest.fixture(scope="module")
def retained_tree() -> None:
    """The retained-tree read of this worker (seed_provenance.tree_scan caches it per process), made in setup so no
    tree check's call phase carries it."""
    seed_provenance.tree_scan(seed_provenance.MANIFEST_ROOT)


def test_seed_provenance_self_test() -> None:
    if seed_provenance.self_test() != 0:
        raise AssertionError("seed_provenance self-test failed")


@pytest.mark.parametrize(
    ("text", "seeds"),
    [
        ("RANDOM_STATE = 1", True),
        ("rng = Philox(key)", True),
        ("rng = Ph\N{LATIN SMALL LETTER DOTLESS I}lox(key)", True),
        ("\N{LATIN SMALL LETTER LONG S}eed = 1", True),
        ("width = 1", False),
        ("caf\N{LATIN SMALL LETTER E WITH ACUTE} = 1", False),
    ],
)
def test_the_prefilter_passes_every_spelling_the_pattern_takes(text: str, seeds: bool) -> None:
    if seed_provenance.may_seed(text) is not seeds or bool(seed_provenance.SEED_PATTERN.search(text)) is not seeds:
        raise AssertionError(f"the prefilter misreads {text!r}")


@pytest.mark.parametrize("shard", range(seed_provenance.SHARDS))
def test_code_seeds_are_accounted(shard: int) -> None:
    """Every seed literal of the shard is accounted, and every allocation row is admitted except for the case-manifest
    ownership of its draw, which reads the retained tree (test_tree_seeds_are_accounted)."""
    seed_provenance.check_tree(shard, retained=False)


# The checks marked audit read the retained tree under results/, several gigabytes (ci/AGENTS.md, "Behavioral
# suite"), and run in gate core-behavior-01; the unmarked forms keep the ledger checks that need no tree in every
# pull request.
@pytest.mark.audit
@pytest.mark.usefixtures("retained_tree")
def test_tree_seeds_are_accounted() -> None:
    seed_provenance.check_tree()


def test_owned_and_reserved_rows_validate() -> None:
    """Every owned and reserved row is admitted except for the case-manifest ownership of its draw."""
    seed_provenance.check_tree_once(retained=False)


@pytest.mark.audit
@pytest.mark.usefixtures("retained_tree")
def test_owned_draws_and_reserved_rows_validate() -> None:
    seed_provenance.check_tree_once()


def test_owned_validation_reuses_manifest_claims(monkeypatch: pytest.MonkeyPatch) -> None:
    scans: list[object] = []

    def claimed(root: object) -> set[str]:
        scans.append(root)
        return {"draw-claimed.json"}

    monkeypatch.setattr(seed_provenance, "tree_claims", lambda: claimed(seed_provenance.MANIFEST_ROOT))
    monkeypatch.setattr(seed_provenance, "load", lambda _path, _field: [])
    monkeypatch.setattr(seed_provenance, "tracked_files", lambda: [])
    monkeypatch.setattr(seed_provenance, "check_reserved", lambda *_args: None)
    seed_provenance.check_tree_once()
    if len(scans) != 1:
        raise AssertionError("owned and reserved validation must share one manifest claim scan")


def test_reproduction_seeds_only_shrink() -> None:
    seed_provenance.check_shrink()


def test_the_tree_checks_read_each_retained_file_once(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = tmp_path / "results"
    root.mkdir()
    for name in ("a.json", "b.json"):
        (root / name).write_text('{"draw": "none"}', encoding="utf-8")
    reads: list[str] = []
    draw_text = seed_provenance.draw_text

    def counted(path: str) -> str | None:
        reads.append(path)
        return draw_text(path)

    monkeypatch.setattr(seed_provenance, "draw_text", counted)
    monkeypatch.setattr(seed_provenance, "MANIFEST_ROOT", root)
    monkeypatch.setattr(seed_provenance, "load", lambda _path, _field: [])
    monkeypatch.setattr(seed_provenance, "tracked_files", frozenset)
    monkeypatch.setattr(seed_provenance, "check_reserved", lambda *_args: None)
    seed_provenance.check_tree_once()
    seed_provenance.check_tree_once()
    seed_provenance.owned_records(validate=True)
    if sorted(reads) != sorted(str(path) for path in root.iterdir()):
        raise AssertionError(f"the retained files were read as {reads}")


@pytest.mark.audit
@pytest.mark.usefixtures("retained_tree")
def test_retained_qrng_references_match_the_runtime_ledger() -> None:
    seed_provenance.check_runtime_tree()


@pytest.mark.audit
def test_tracked_docs_probes_enter_the_scan() -> None:
    probe = "docs/evidence/c5_zero_divisor_code/replay.py"
    if probe not in seed_provenance.tracked_files():
        raise AssertionError(f"{probe} is not tracked")
    keys, _ = seed_provenance.file_literals(probe)
    if (probe, "SEED", 314) not in keys:
        raise AssertionError(f"the scan reads {keys} in {probe}")


RECORD = "docs/evidence/anu_qrng/draw-2026-10-25T095947Z.json"
SYNTHETIC = {"values": [11, 22, 33]}
ROW = {"path": "p.py", "value": 22, "record": RECORD, "index": 1, "reason": "RNG alias"}
TEXT = f"# {RECORD.rsplit('/', 1)[1]}\nrng = RNG(22)\n"


def admit_synthetic(record: dict[str, object]) -> None:
    del record


def run_reserved(
    allocations: list[dict[str, object]], files: dict[str, tuple[str, frozenset[int]]], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setitem(seed_provenance.SOURCES, "docs/evidence/anu_qrng", admit_synthetic)
    seed_provenance.check_reserved([ROW], allocations, [], set(), lambda path: SYNTHETIC, files)


def test_reserved_value_the_scan_detects_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    run_reserved([], {"p.py": (TEXT, frozenset())}, monkeypatch)
    with pytest.raises(seed_provenance.SeedError, match="the scan detects"):
        run_reserved([], {"p.py": (TEXT, frozenset({22}))}, monkeypatch)


def test_allocated_index_reused_by_a_reserved_row_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    with pytest.raises(seed_provenance.SeedError, match="already taken in allocations"):
        run_reserved([{"record": RECORD, "index": 1}], {"p.py": (TEXT, frozenset())}, monkeypatch)


def test_base_tree_literal_admits_a_baseline_row() -> None:
    key = ("docs/x.py", "SEED", 314)
    head = [{"path": key[0], "name": key[1], "value": key[2], "count": 1}]
    if seed_provenance.shrink_problems([], head, {key[0]: seed_provenance.Counter({key: 1})}):
        raise AssertionError("a literal the base tree holds was refused")
    if not seed_provenance.shrink_problems([], head, {}):
        raise AssertionError("a literal the base tree lacks was admitted")


def test_base_allocated_literal_stays_out_of_the_baseline() -> None:
    key = ("scripts/x.py", "SEED", 314)
    head = [{"path": key[0], "name": key[1], "value": key[2], "count": 1}]
    held = seed_provenance.unaccounted({key[0]: seed_provenance.Counter({key: 1})}, seed_provenance.Counter({key: 1}))
    if not seed_provenance.shrink_problems([], head, held):
        raise AssertionError("a QRNG literal allocated on the base entered the reproduction baseline")


def git(root: Path, *arguments: str) -> None:
    identity = ["-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "core.hooksPath=/dev/null"]
    subprocess.run(["git", *identity, *arguments], cwd=root, check=True, capture_output=True)


def renamed_consumer(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    *,
    allocated: bool,
    head_path: str = "pack/new.py",
    text: str = "import random\n\nGENERATOR = random.Random(314)\n",
    base_rows: list[dict[str, Any]] | None = None,
    head_rows: list[dict[str, Any]] | None = None,
) -> None:
    """A repository whose HEAD moves old.py, which holds seed literals, to head_path. By default the base accounts
    for its one literal by a QRNG allocation or by a baseline row, and the head lists it under the new path."""

    ((path, name, value), *_) = seed_provenance.text_literals("old.py", text)[0]
    row = {"path": path, "name": name, "value": value}
    baseline, allocations = tmp_path / "seeds.json", tmp_path / "allocations.json"
    git(tmp_path, "init", "--quiet", "--initial-branch=base")
    (tmp_path / "old.py").write_text(text)
    allocations.write_text(json.dumps({"allocations": [row] if allocated else []}))
    seeds = base_rows if base_rows is not None else ([] if allocated else [{**row, "count": 1}])
    baseline.write_text(json.dumps({"seeds": seeds}))
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-qm", "base")
    git(tmp_path, "switch", "-qc", "head")
    (tmp_path / head_path).parent.mkdir(parents=True, exist_ok=True)
    git(tmp_path, "mv", "old.py", head_path)
    allocations.write_text(json.dumps({"allocations": []}))
    moved = head_rows if head_rows is not None else [{**row, "path": head_path, "count": 1}]
    baseline.write_text(json.dumps({"seeds": moved}))
    git(tmp_path, "commit", "-qam", "head")
    for attribute, held in (("ROOT", tmp_path), ("BASELINE", baseline), ("ALLOCATIONS", allocations)):
        monkeypatch.setattr(seed_provenance, attribute, held)
    monkeypatch.setattr(seed_provenance, "BASE_REF", "base")


def test_a_renamed_file_keeps_its_baseline_rows(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    renamed_consumer(tmp_path, monkeypatch, allocated=False)
    seed_provenance.check_shrink()


@pytest.mark.parametrize(("count", "named"), [(2, "r.json"), (3, "r.json"), (2, "new.json"), (2, "other.json")])
def test_a_derived_row_covers_a_record_that_the_base_retains(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, count: int, named: str
) -> None:
    text = '{"base_seed": 5, "circuits": [{"seed": 5}, {"seed": 6}]}'
    (tmp_path / "r.json").write_text(text)
    (tmp_path / "other.json").write_text(text.replace('"seed": 5', '"seed": 9'))
    renamed_consumer(tmp_path, monkeypatch, allocated=False)
    for name in ("new.json", "other.json"):
        (tmp_path / name).write_text(text)
    baseline = json.loads(seed_provenance.BASELINE.read_text())
    baseline["derived"] = [{"path": "a.py", "name": "seeds", "constant": "BASE", "records": {named: count}}]
    seed_provenance.BASELINE.write_text(json.dumps(baseline))
    if (count, named) == (2, "r.json"):
        seed_provenance.check_shrink()
        git(tmp_path, "mv", "r.json", "moved.json")
        seed_provenance.BASELINE.write_text(json.dumps(baseline).replace("r.json", "moved.json"))
        seed_provenance.check_shrink()
        return
    with pytest.raises(seed_provenance.SeedError, match=f"base does not retain the {count} seeds"):
        seed_provenance.check_shrink()


def test_a_rename_moves_no_allocated_draw_into_the_baseline(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    renamed_consumer(tmp_path, monkeypatch, allocated=True)
    with pytest.raises(seed_provenance.SeedError, match="exceeds 0"):
        seed_provenance.check_shrink()


def test_a_stale_row_under_the_old_path_frees_no_draw_of_the_moved_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A move to a path that sorts first, with a raised row left under the old path, still keys the allocation by
    the head path, and the old path holds no literals once its file has moved."""
    text = "import random\n\nGENERATOR = random.Random(314)\nOTHER = random.Random(271)\n"
    keys = seed_provenance.text_literals("old.py", text)[0]
    rows = [{"path": "a/new.py", "name": keys[0][1], "value": keys[0][2], "count": 1}]
    rows.append({"path": "old.py", "name": keys[1][1], "value": keys[1][2], "count": 1})
    renamed_consumer(tmp_path, monkeypatch, allocated=True, head_path="a/new.py", text=text, head_rows=rows)
    with pytest.raises(seed_provenance.SeedError) as refused:
        seed_provenance.check_shrink()
    for key in (("a/new.py", keys[0][1], keys[0][2]), ("old.py", keys[1][1], keys[1][2])):
        if str(key) not in str(refused.value):
            raise AssertionError(f"{key} passes: {refused.value}")


def test_a_rename_turns_no_constant_row_into_value_rows(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    text = "import random\n\nN = 3\nSEEDS = tuple(range(0, N))\nGENERATORS = [random.Random(seed) for seed in SEEDS]\n"
    name = seed_provenance.text_literals("old.py", text)[0][0][1]
    constant = [{"path": "old.py", "name": name, "constant": "N", "start": 0, "stop": 3, "count": 1}]
    values = [{"path": "pack/new.py", "name": name, "value": value, "count": 1} for value in range(3)]
    renamed_consumer(tmp_path, monkeypatch, allocated=False, text=text, base_rows=constant, head_rows=values)
    with pytest.raises(seed_provenance.SeedError, match="re-lists a value of a constant row"):
        seed_provenance.check_shrink()


def test_a_move_admits_no_literal_the_baseline_lacked(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A file from outside the scanned directories brings literals that no base row accounts for."""
    renamed_consumer(tmp_path, monkeypatch, allocated=False, base_rows=[])
    with pytest.raises(seed_provenance.SeedError, match="exceeds 0"):
        seed_provenance.check_shrink()


@pytest.mark.parametrize("holder", [None, "d.py"])
def test_a_move_paired_with_another_files_rows_frees_no_draw(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, holder: str | None
) -> None:
    """The change deletes a.py, which holds a reproduction seed, and moves its twin b.py, which holds the same value
    as an allocated draw; the rename detector pairs a.py with the moved file. The change drops the draw's allocation or
    hands it to another file."""
    text = "import random\n\nGENERATOR = random.Random(314)\n"
    ((_, name, value),) = seed_provenance.text_literals("a.py", text)[0]
    baseline, allocations = tmp_path / "seeds.json", tmp_path / "allocations.json"
    git(tmp_path, "init", "--quiet", "--initial-branch=base")
    for path in ("a.py", "b.py"):
        (tmp_path / path).write_text(text)
    baseline.write_text(json.dumps({"seeds": [{"path": "a.py", "name": name, "value": value, "count": 1}]}))
    allocations.write_text(json.dumps({"allocations": [{"path": "b.py", "name": name, "value": value}]}))
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-qm", "base")
    git(tmp_path, "rm", "-q", "a.py")
    git(tmp_path, "mv", "b.py", "c.py")
    baseline.write_text(json.dumps({"seeds": [{"path": "c.py", "name": name, "value": value, "count": 1}]}))
    held_on = [{"path": holder, "name": name, "value": value}] if holder else []
    allocations.write_text(json.dumps({"allocations": held_on}))
    for attribute, held in (("ROOT", tmp_path), ("BASELINE", baseline), ("ALLOCATIONS", allocations)):
        monkeypatch.setattr(seed_provenance, attribute, held)
    monkeypatch.setattr(seed_provenance, "BASE_REF", "base")
    if seed_provenance.base_renames() != {"a.py": "c.py"}:
        raise AssertionError(f"the fixture pairs {seed_provenance.base_renames()}")
    with pytest.raises(seed_provenance.SeedError, match="a draw allocated on base"):
        seed_provenance.check_shrink()


def test_a_staged_move_keeps_its_baseline_rows(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    renamed_consumer(tmp_path, monkeypatch, allocated=False)
    git(tmp_path, "reset", "--soft", "base")
    seed_provenance.check_shrink()


def test_the_rename_map_follows_a_later_commit(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    renamed_consumer(tmp_path, monkeypatch, allocated=False)
    before = set(seed_provenance.base_renames().items())
    git(tmp_path, "mv", "pack/new.py", "pack/newer.py")
    git(tmp_path, "commit", "-qm", "later")
    if set(seed_provenance.base_renames().items()) == before:
        raise AssertionError(f"the map predates the later commit: {before}")


def test_the_rename_map_follows_the_repository(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    first, second = tmp_path / "first", tmp_path / "second"
    for root, head_path in ((first, "pack/new.py"), (second, "sub/moved.py")):
        root.mkdir()
        renamed_consumer(root, monkeypatch, allocated=False, head_path=head_path)
    monkeypatch.setattr(seed_provenance, "ROOT", first)
    if seed_provenance.base_renames() != {"old.py": "pack/new.py"}:
        raise AssertionError(seed_provenance.base_renames())
    monkeypatch.setattr(seed_provenance, "ROOT", second)
    if seed_provenance.base_renames() != {"old.py": "sub/moved.py"}:
        raise AssertionError(f"the map of another repository returns: {seed_provenance.base_renames()}")


def test_manifest_scan_equals_the_two_scans(tmp_path: Path) -> None:
    root = tmp_path / "results"
    root.mkdir()
    name = RECORD.rsplit("/", 1)[1]
    ref = f"qrng:{RECORD}#1"
    declared = {"seed_source": qrng_seeds.seed_record("gororoba_quantum/compile_evidence.py", "--seeds", "x", [ref])}
    files = {
        "claims.json": json.dumps({"draw": name}).encode(),
        "declared.json": json.dumps(declared).encode(),
        "indexed.json": json.dumps({"args": [f"qrng:{RECORD}#2"]}).encode(),
        # An escaped hyphen hides the name from the text patterns and from the byte marker alike.
        "escaped.json": json.dumps({"draw": name}).replace("draw-", "draw\\u002d").encode(),
        # A file without the marker bytes is never decoded, so bytes that are no UTF-8 text pass through.
        "raw.json": b"\x80\x81 no marker here",
    }
    for file, data in files.items():
        (root / file).write_bytes(data)
    for file in files:
        path = str(root / file)
        single = (seed_provenance.file_claims(path), *seed_provenance.file_references(path))
        if seed_provenance.file_scan(path) != single:
            raise AssertionError(f"file_scan differs from the two scans on {file}")
    if seed_provenance.file_scan(str(root / "escaped.json")) != ([], [], []):
        raise AssertionError("an escaped draw name matched")
    consumed, stray, claimed = seed_provenance.manifest_scan(root)
    if (consumed, stray) != seed_provenance.runtime_consumption(root) or claimed != seed_provenance.claimed_records(
        root
    ):
        raise AssertionError("manifest_scan and the two scans disagree")
    if set(consumed) != {(RECORD, 1)} or claimed != {name} or stray != {"results/indexed.json": {(RECORD, 2)}}:
        raise AssertionError(f"consumed {consumed}, claimed {claimed}, stray {stray}")
    (root / "wide.json").write_bytes(json.dumps({"draw": name}).encode("utf-16"))
    with pytest.raises(seed_provenance.SeedError):
        seed_provenance.claimed_records(root)


def test_the_code_form_skips_only_the_manifest_claim(monkeypatch: pytest.MonkeyPatch) -> None:
    """check_tree(retained=False) never reads the retained tree, still refuses an unaccounted literal, and the full
    form refuses an allocation whose draw a case manifest owns."""
    path = "scripts/x.py"
    row = {"path": path, "name": "SEED", "value": 22, "record": RECORD, "index": 1}
    found = seed_provenance.Counter({(path, "SEED", 22): 1})
    shard = seed_provenance.shard_of(path)
    monkeypatch.setattr(seed_provenance, "scan", lambda _shard: (found, []))
    monkeypatch.setattr(seed_provenance, "load", lambda _path, field: [row] if field == "allocations" else [])
    monkeypatch.setattr(seed_provenance, "owned_records", lambda **_kwargs: set())
    monkeypatch.setattr(seed_provenance, "read_tree_record", lambda _path: SYNTHETIC)
    monkeypatch.setitem(seed_provenance.SOURCES, "docs/evidence/anu_qrng", admit_synthetic)
    monkeypatch.setattr(seed_provenance, "PLAIN_SEED_FLAGS", frozenset())

    def no_tree() -> set[str]:
        raise AssertionError("the code form read the retained tree")

    monkeypatch.setattr(seed_provenance, "tree_claims", no_tree)
    monkeypatch.setattr(seed_provenance, "tracked_files", frozenset)
    monkeypatch.setattr(seed_provenance, "check_reserved", lambda *_args: None)
    seed_provenance.check_tree(shard, retained=False)
    seed_provenance.check_tree_once(retained=False)
    monkeypatch.setattr(seed_provenance, "tree_claims", lambda: {RECORD.rsplit("/", 1)[1]})
    with pytest.raises(seed_provenance.SeedError, match="belongs to a case manifest"):
        seed_provenance.check_tree(shard)
    monkeypatch.setattr(seed_provenance, "load", lambda _path, _field: [])
    with pytest.raises(seed_provenance.SeedError, match="appears 1 times, 0 accounted"):
        seed_provenance.check_tree(shard, retained=False)


def test_a_range_of_seeds_is_accounted_value_by_value() -> None:
    keys, _flags = seed_provenance.text_literals("probe.py", "SWEEP_SEEDS = range(56793, 56796)\n")
    if keys != [("probe.py", "SWEEP_SEEDS", value) for value in (56793, 56794, 56795)]:
        raise AssertionError(keys)


def test_a_tuple_or_list_of_a_range_of_seeds_is_accounted_value_by_value() -> None:
    for wrapper in ("tuple", "list"):
        keys, _flags = seed_provenance.text_literals("probe.py", f"DEFAULT_SEEDS = {wrapper}(range(3, 5))\n")
        if keys != [("probe.py", "DEFAULT_SEEDS", value) for value in (3, 4)]:
            raise AssertionError((wrapper, keys))


@pytest.mark.parametrize(
    ("source", "values"),
    [
        ("A_SEEDS = (*range(3), 7)\n", [0, 1, 2, 7]),
        ("A_SEEDS = [*range(2, 5)]\n", [2, 3, 4]),
        ("N = 3\nA_SEEDS = (*range(N),)\n", [0, 1, 2]),
        ("A_SEEDS = (*reversed(range(2)), 5)\n", [0, 1, 5]),
    ],
)
def test_a_starred_literal_range_of_seeds_is_accounted_value_by_value(source: str, values: list[int]) -> None:
    if keys_of(source) != [("probe.py", "A_SEEDS", value) for value in values]:
        raise AssertionError(keys_of(source))


def test_a_starred_range_with_a_name_argument_follows_the_run_time_boundary() -> None:
    if keys_of("def f(n):\n    point_seeds = (*range(n),)\n    return point_seeds\n"):
        raise AssertionError("a starred run-time bound yielded a literal")
    with pytest.raises(seed_provenance.SeedError, match="the module rebinds"):
        keys_of("N = 3\nN = 4\nA_SEEDS = (*range(N),)\n")


def test_a_loop_over_a_range_of_seeds_is_accounted_value_by_value() -> None:
    keys, _flags = seed_provenance.text_literals(
        "probe.py", "import random\nfor seed in range(3):\n    random.Random(seed)\n"
    )
    if sorted(keys) != [("probe.py", "seed", value) for value in range(3)]:
        raise AssertionError(keys)


def test_a_comprehension_over_a_constant_range_of_seeds_is_accounted() -> None:
    source = "import random\nPOINTS = 4\nrows = [random.Random(seed) for seed in range(POINTS)]\n"
    keys, _flags = seed_provenance.text_literals("probe.py", source)
    if sorted(keys) != [("probe.py", "seed", value) for value in range(4)]:
        raise AssertionError(keys)


@pytest.mark.parametrize(
    ("value", "found"),
    [
        ("[BASE + i for i in range(n)]", True),
        ("tuple(i + BASE for i in range(len(n)))", True),
        ("[\n        BASE + i for i in range (n)\n    ]", True),
        ("[BASE + i for (i) in (range)(n)]", True),
        ("[BASE + i for i in range(-n)]", True),
        ("\\\n    [BASE + i for \\\n    i in range\\\n    (n)]", True),
        ("[BASE + i for i in range(n)] + [999]", False),
        ("sorted([BASE + i for i in range(n)])", False),
        ("[BASE - i for i in range(n)]", False),
        ("[BASE + i for i in range(2, n)]", False),
        ("[BASE + i for i in reversed(range(n))]", False),
        ("[BASE + i for i in range(n) if i]", False),
        ("[BASE + i for i, _ in enumerate(n)]", False),
        ("[other + i for i in range(n)]", False),
    ],
)
def test_a_seed_list_from_a_constant_and_an_index_is_read(value: str, found: bool) -> None:
    source = f"BASE = 5\ndef f(n, other):\n    run_seeds = {value}\n"
    if seed_provenance.derived_lists(ast.parse(source)) != ([("run_seeds", "BASE", 5, None)] if found else []):
        raise AssertionError(source)
    if seed_provenance.derived_lists(ast.parse(source.replace("run_seeds", "totals"))):
        raise AssertionError("a name without seeds was read")


def test_a_bound_the_source_states_binds_the_count(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    source = "BASE = 5\nN = 3\nrun_seeds = [BASE + i for (i) in range(N)]\nseeds = [BASE + i for i in range(+4)]\n"
    (tmp_path / "a.py").write_text(source)
    monkeypatch.setattr(seed_provenance, "ROOT", tmp_path)
    if seed_provenance.derived_scan("a.py") != [("run_seeds", "BASE", 5, 3), ("seeds", "BASE", 5, 4)]:
        raise AssertionError(seed_provenance.derived_scan("a.py"))
    record = '{"base_seed": 5, "circuits": [{"seed": 5}, {"seed": 6}]}'
    row = {"path": "a.py", "name": "seeds", "constant": "BASE", "records": {"r.json": 2}}
    key = ("a.py", "seeds", "BASE")
    counts = [
        len(seed_provenance.derived_problems({key: (5, bounds)}, [row], {("a.py", "BASE", 5)}, lambda _: record))
        for bounds in (set[int](), {2}, {4}, {2, 4})
    ]
    if counts != [0, 0, 1, 1]:
        raise AssertionError(counts)


def test_the_derived_check_reads_from_head_what_a_sparse_checkout_lacks(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    row = {"path": "a.py", "name": "seeds", "constant": "BASE", "records": {"r.json": 2}}
    texts = {
        "a.py": "BASE = 5\ndef f(n):\n    seeds = [BASE + i for i in range(n)]\n",
        "baseline.json": json.dumps({"seeds": [], "derived": [row]}),
        "allocations.json": '{"allocations": [{"path": "a.py", "name": "BASE", "value": 5}]}',
        "r.json": '{"base_seed": 5, "circuits": [{"seed": 5}, {"seed": 6}]}',
    }
    for name, text in texts.items():
        (tmp_path / name).write_text(text)
    identity = ["-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "core.hooksPath=/dev/null"]
    for command in (["init", "-q"], ["add", "-A"], [*identity, "commit", "-q", "-m", "tree"]):
        subprocess.run(["git", "-C", str(tmp_path), *command], check=True)
    monkeypatch.setattr(seed_provenance, "ROOT", tmp_path)
    monkeypatch.setattr(seed_provenance, "BASELINE", tmp_path / "baseline.json")
    monkeypatch.setattr(seed_provenance, "ALLOCATIONS", tmp_path / "allocations.json")
    monkeypatch.setattr(seed_provenance, "scanned_files", lambda: ["a.py"])
    monkeypatch.setattr(seed_provenance.parallel, "ordered_map", lambda function, items: list(map(function, items)))
    for name in ("allocations.json", "r.json"):
        (tmp_path / name).unlink()
    seed_provenance.check_derived()
    (tmp_path / "r.json").write_text(texts["r.json"].replace("6", "7"))
    with pytest.raises(seed_provenance.SeedError, match="not 2 values of BASE = 5"):
        seed_provenance.check_derived()


def test_each_derived_seed_list_of_the_tree_holds_with_its_records() -> None:
    seed_provenance.check_derived()


def test_a_derived_list_holds_only_with_its_records() -> None:
    row: dict[str, Any] = {"path": "a.py", "name": "seeds", "constant": "BASE", "records": {"r.json": 3}}
    accounted = {("a.py", "BASE", 5)}

    def problems(rows: list[dict[str, Any]], seeds: list[Any], base: float = 5, known: Any = accounted) -> list[str]:
        record = json.dumps({"base_seed": base, "circuits": [{"seed": seed} for seed in seeds]})
        return seed_provenance.derived_problems({("a.py", "seeds", "BASE"): (5, set())}, rows, known, lambda _: record)

    if problems([row], [5, 6, 7]):
        raise AssertionError(problems([row], [5, 6, 7]))
    refused = [
        problems([], [5, 6, 7]),
        problems([row, row], [5, 6, 7]),
        problems([row], [5, 7, 6]),
        problems([row], [5, 6]),
        problems([row], [5, 6, 7, 8]),
        problems([row], [5, 6, 7.0]),
        problems([row], [5, 6, 7], base=6),
        problems([row], [5, 6, 7], base=5.0),
        problems([row | {"records": {"r.json": 0}}], []),
        problems([row | {"records": {"r.json": -1}}], []),
        problems([row | {"records": {"r.json": True}}], [5]),
        problems([row], [5, 6, 7], known=set()),
        problems([row | {"records": {}}], [5, 6, 7]),
        problems([row | {"note": "x"}], [5, 6, 7]),
        problems([row, row | {"constant": "OTHER"}], [5, 6, 7]),
    ]
    if [len(found) for found in refused] != [1] * len(refused):
        raise AssertionError(refused)


def test_a_loop_with_an_unresolved_bound_or_a_counter_name_adds_no_seed() -> None:
    source = (
        "import random\nfor seed in range(n):\n    random.Random(seed)\n"
        "for index in range(3):\n    random.Random(index)\n"
    )
    keys, _flags = seed_provenance.text_literals("probe.py", source)
    if keys:
        raise AssertionError(keys)


def test_a_map_over_a_range_into_a_seed_parameter_is_accounted() -> None:
    source = (
        "import numpy as np\nN = 3\ndef item(seed: int) -> float:\n    return np.random.default_rng(seed).random()\n"
        "def child(index: int) -> int:\n    return index\n"
        "rows = ordered_map(item, list(range(N)))\nkids = ordered_map(child, list(range(N)))\n"
    )
    keys, _flags = seed_provenance.text_literals("probe.py", source)
    if sorted(keys) != [("probe.py", "seed", value) for value in range(3)]:
        raise AssertionError(keys)


def test_a_constant_row_lists_its_range_and_sums_with_others() -> None:
    rows = [
        {"path": "a.py", "name": "seed", "constant": "N", "start": 0, "stop": 3, "count": 1},
        {"path": "a.py", "name": "seed", "constant": "M", "start": 0, "stop": 2, "count": 1},
        {"path": "a.py", "name": "seed", "value": 7, "count": 1},
    ]
    counts = seed_provenance.baseline_counts(rows)
    if counts != {("a.py", "seed", 0): 2, ("a.py", "seed", 1): 2, ("a.py", "seed", 2): 1, ("a.py", "seed", 7): 1}:
        raise AssertionError(counts)
    with pytest.raises(seed_provenance.SeedError, match="listed twice"):
        seed_provenance.baseline_counts([rows[2], rows[2]])


def test_a_constant_row_holds_only_while_the_file_binds_its_stop() -> None:
    row = {"path": "a.py", "name": "seed", "constant": "N", "start": 0, "stop": 3, "count": 1}
    if seed_provenance.constant_row_problems([row], lambda _path: "N = 3\n"):
        raise AssertionError("a matching bound was refused")
    for text in ("N = 4\n", "M = 3\n", "N = 3\nN = 3\n"):

        def read(_path: str, text: str = text) -> str:
            return text

        if not seed_provenance.constant_row_problems([row], read):
            raise AssertionError(f"{text!r} was admitted")


def keys_of(source: str) -> list[tuple[str, str, int]]:
    return sorted(seed_provenance.text_literals("probe.py", source)[0])


SEED_RANGE = [("probe.py", "seed", value) for value in range(5)]


@pytest.mark.parametrize(
    "rebind",
    ["N += 5\n", "N, _ = 5, 0\n", "(N := 5)\n", "def f():\n    N = 5\n", "def f(N):\n    return N\n"],
)
@pytest.mark.parametrize(
    "loop", ["for seed in range(N):", "for _, seed in enumerate(range(N)):", "for seed, _ in zip(range(N), range(9)):"]
)
def test_a_constant_rebound_in_any_scope_has_no_single_value(rebind: str, loop: str) -> None:
    source = f"import random\nN = 0\n{rebind}{loop}\n    random.Random(seed)\n"
    with pytest.raises(seed_provenance.SeedError, match="probe.py: .*rebinds"):
        keys_of(source)
    row = {"path": "a.py", "name": "seed", "constant": "N", "start": 0, "stop": 3, "count": 1}

    def read(_path: str) -> str:
        return f"N = 3\n{rebind}"

    if not seed_provenance.constant_row_problems([row], read):
        raise AssertionError(f"{rebind!r} kept the constant row")


@pytest.mark.parametrize(
    "source",
    [
        "import random\nif CONDITION:\n    N = 2\nelse:\n    N = 3\nfor seed in range(N):\n    random.Random(seed)\n",
        "import random\ndef g():\n    n = 2\n    n = 3\n    for seed in range(n):\n        random.Random(seed)\n",
        "import random\nN = 3\nmatch VALUE:\n    case N:\n        pass\n"
        "for seed in range(N):\n    random.Random(seed)\n",
        "import random\nN = 3\nN = 4\nfor state.seed in range(N):\n    random.Random(state.seed)\n",
        "import random\ndef g():\n    n = 3\n    for seed in range(n):\n        random.Random(seed)\n",
        "import random\nN, M = 3, 4\nfor seed in range(N):\n    random.Random(seed)\n",
        "import random\n(N := 3)\nfor seed in range(N):\n    random.Random(seed)\n",
        "N = 2\nN = 3\nSEEDS = sorted(range(N), reverse=True)\n",
        "import random\nN = 2\nN = 3\ndef run(seed):\n    random.Random(seed)\n"
        "list(map(run, sorted(range(N), reverse=True)))\n",
    ],
    ids=[
        "branches",
        "function-local",
        "match-capture",
        "attribute-target",
        "function-local-once",
        "unpacked",
        "walrus",
        "seeds-keyword-wrapper",
        "map-keyword-wrapper",
    ],
)
def test_a_bound_rebound_in_a_branch_a_function_or_a_pattern_fails_closed(source: str) -> None:
    with pytest.raises(seed_provenance.SeedError, match="rebinds"):
        keys_of(source)


def test_a_bound_only_a_parameter_names_is_read_at_run_time() -> None:
    source = "import random\ndef g(n):\n    for seed in range(n):\n        random.Random(seed)\n"
    assert_keys = keys_of(source)
    if assert_keys:
        pytest.fail(f"a parameter bound counted seeds {assert_keys}")


@pytest.mark.parametrize(
    "loop",
    [
        "for seed in range(+5):",
        "for seed in reversed(range(5)):",
        "for seed in list(tuple(range(5))):",
        "for _, seed in enumerate(range(5)):",
        "for seed, _ in zip(range(5), range(5)):",
    ],
)
def test_wrapped_ranges_and_tuple_targets_are_accounted(loop: str) -> None:
    if keys_of(f"import random\n{loop}\n    random.Random(seed)\n") != SEED_RANGE:
        raise AssertionError(loop)


def test_a_constant_bounds_a_range_of_seeds() -> None:
    if keys_of("N = 3\nSEEDS = range(N)\n") != [("probe.py", "SEEDS", value) for value in range(3)]:
        raise AssertionError("a constant-bounded range of seeds was missed")


@pytest.mark.parametrize(
    "source",
    [
        "def f():\n    pass\nclass C:\n    def f(seed):\n        return seed\nlist(map(f, range(3)))\n",
        "def f(index):\n    return index\nclass C:\n    def f(seed):\n        return seed\nlist(map(f, range(3)))\n",
        "import other\ndef item(seed):\n    return seed\nrows = list(map(other.item, range(3)))\n",
        "if False:\n    for seed in range(0, 3, 0):\n        pass\n",
        "START = 5\ndef main(a):\n    global START\n    START = a\nfor seed in range(START, START + n):\n    pass\n",
    ],
)
def test_map_resolves_only_top_level_functions_and_a_bad_range_adds_no_seed(source: str) -> None:
    if keys_of(source):
        raise AssertionError(keys_of(source))


@pytest.mark.parametrize(
    "rows",
    [
        [{"path": "a.py", "name": "seed", "constant": "N", "start": 0, "stop": 3, "count": 1, "value": 999}],
        [{"path": "a.py", "name": "seed", "constant": "N", "start": 3, "stop": 3, "count": 1}],
        [{"path": "a.py", "name": "seed", "constant": "N", "start": 0, "stop": 3, "count": 1}] * 2,
    ],
)
def test_a_malformed_empty_or_repeated_constant_row_is_refused(rows: list[dict[str, Any]]) -> None:
    if not seed_provenance.constant_row_problems(rows, lambda _path: "N = 3\n"):
        raise AssertionError(rows)


def test_a_constant_row_value_moved_to_a_value_row_is_refused() -> None:
    base = [{"path": "a.py", "name": "seed", "constant": "N", "start": 0, "stop": 3, "count": 1}]
    head = [{"path": "a.py", "name": "seed", "value": value, "count": 1} for value in range(3)]
    problems = seed_provenance.shrink_problems(base, head, {})
    if len(problems) != 3 or not all("re-lists" in problem for problem in problems):
        raise AssertionError(problems)


def test_zip_counts_only_the_values_the_shortest_range_yields() -> None:
    if keys_of("import random\nfor seed, _ in zip(range(5), range(2)):\n    random.Random(seed)\n") != [
        ("probe.py", "seed", 0),
        ("probe.py", "seed", 1),
    ]:
        raise AssertionError("a zip over unequal ranges counted unused seeds")
    if keys_of("import random\nfor seed, row in zip(range(5), rows):\n    random.Random(seed)\n"):
        raise AssertionError("a zip with an unresolved length counted seeds")


@pytest.mark.parametrize(
    "shadow",
    ["def run(item):\n    return list(map(item, range(3)))\n", "item = abs\nrows = list(map(item, range(3)))\n"],
)
def test_a_shadowed_seed_function_name_maps_no_seed(shadow: str) -> None:
    source = f"import numpy as np\ndef item(seed):\n    return np.random.default_rng(seed)\n{shadow}"
    if keys_of(source):
        raise AssertionError(keys_of(source))
