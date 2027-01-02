"""The replacements of scripts/pinned_replay.py return what the digest-pinned functions return."""

from __future__ import annotations

import importlib.util
import os
import random
import subprocess
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
ARCS = ROOT / "docs/evidence/a5-exceptional-fibers"
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum"), str(ARCS / "arcs")]

import a5_nullity_transitions  # noqa: E402
import cd_gram_fixed_space as gram  # noqa: E402
import pinned_replay  # noqa: E402


def fresh(path: Path, name: str) -> Any:
    """A second copy of a module, which a patch of the imported one leaves alone."""
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise AssertionError(path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def test_series_arithmetic_agrees_with_the_pinned_class(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "path", list(sys.path))
    pinned = fresh(ARCS / "arcs/arclib.py", "pinned_arclib")
    patched = fresh(ARCS / "arcs/arclib.py", "arclib")
    pinned_replay.use_series()
    draw = random.Random(56908)
    prime, precision = 32009, 12
    for length in (0, 1, 7, precision, precision + 3):
        a = [draw.randrange(prime) for _ in range(length)]
        b = [draw.randrange(prime) for _ in range(precision)]
        b[3:] = [(-x) % prime for x in a[3:precision]] + b[max(3, length) :]
        results = []
        for module in (pinned, patched):
            x, y = module.Series(a, precision, prime), module.Series(b[:precision], precision, prime)
            values = (x * y, x + y, x * -5, 7 * y, x + 3, 3 + x, (x * y + y) * x - y)
            results.append([(v.N, v.p, [int(c) for c in v.c.coeffs()], v.val()) for v in values])
        if results[0] != results[1]:
            raise AssertionError((length, results))


@pytest.mark.parametrize(("n", "support"), [(5, (1, 2, 4, 9)), (6, (1, 2, 3, 5, 8, 14)), (6, tuple(range(1, 9)))])
def test_the_gram_route_agrees_with_the_pinned_functions(
    n: int, support: tuple[int, ...], monkeypatch: pytest.MonkeyPatch
) -> None:
    expected = [gram.group_route(n, support, flip) for flip in (False, True)]
    monkeypatch.setattr(gram, "mask", pinned_replay.sign_mask)
    monkeypatch.setattr(gram, "reduce_into", pinned_replay.reduce_by_lead)
    if [gram.group_route(n, support, flip) for flip in (False, True)] != expected:
        raise AssertionError(support)


def test_a_sign_mask_sets_the_bit_of_each_negative_sign() -> None:
    sign = np.ones(70, dtype=np.int64)
    sign[[0, 9, 69]] = -1
    if pinned_replay.sign_mask(sign) != 1 | 1 << 9 | 1 << 69:
        raise AssertionError(pinned_replay.sign_mask(sign))
    if pinned_replay.sign_mask(np.ones(70)) != 0 or pinned_replay.reduce_by_lead({3: 9}, 0) != 0:
        raise AssertionError("no negative sign, or nothing to reduce")


def test_the_type_of_each_named_w8_point_matches_the_sympy_route(monkeypatch: pytest.MonkeyPatch) -> None:
    pinned = a5_nullity_transitions.sampled_item
    monkeypatch.setattr(a5_nullity_transitions, "sampled_item", pinned)
    pinned_replay.use_census()
    compared = set()
    for name, (point, kind) in a5_nullity_transitions.W8_POINTS.items():
        base = tuple(sorted(point.items()))
        row = a5_nullity_transitions.sampled_item(base)
        if row.get("type") != a5_nullity_transitions.KINDS[kind]:
            raise AssertionError((name, row))
        # The SymPy route takes a second a point, so it runs once for each of the three types.
        if kind not in compared and pinned(base) != row:
            raise AssertionError((name, row))
        compared.add(kind)
    if compared != set(a5_nullity_transitions.KINDS):
        raise AssertionError(compared)


def test_the_rank_agrees_with_the_pinned_loop(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "path", [str(ARCS / "arc-jets"), *sys.path])
    pinned = fresh(ARCS / "arc-jets/jet_rank.py", "pinned_jet_rank")
    pinned_replay.use_series()
    draw = random.Random(6216)
    prime = 32009
    rows = [[draw.randrange(prime) for _ in range(9)] for _ in range(6)]
    rows += [[(3 * x - y) % prime for x, y in zip(rows[0], rows[1], strict=True)], [0] * 9]
    rows += [[draw.randrange(prime) for _ in range(9)] for _ in range(5)]
    rank = sys.modules["jet_rank"].rank
    # Growing prefixes, a prefix asked again, a shorter one, other rows, and another prime.
    for part in (rows[:1], rows[:6], rows[:8], rows[:8], rows, rows[:3], rows[7:]):
        if rank(part, 9, prime) != pinned.rank(part, 9, prime):
            raise AssertionError(len(part))
    if rank([[1, 1], [1, 4]], 2, 3) != 1 or rank([[1, 1], [1, 4]], 2, 5) != 2:
        raise AssertionError("prime")
    if rank([[2**53 + 1, 3], [1, 1]], 2, 5) != 1:
        raise AssertionError("entries above 2^53")
    with pytest.raises(ValueError, match="exact range"):
        rank([[1, 1]], 2, 2**31 - 1)


def test_the_pair_census_agrees_with_the_pinned_chunk(monkeypatch: pytest.MonkeyPatch) -> None:
    import a5_pencil_types_and_loci as pencil

    draw = random.Random(14103)
    points = [tuple(1 if k in (1, 10) else 0 for k in range(16)), tuple(draw.randint(-2, 2) for _ in range(16))]
    points += [tuple(a * x for x in points[0]) for a in (2, -3)]
    for first, second, sign in ((2, 9, -1), (4, 15, 1), (5, 14, -1), (3, 8, 1), (1, 10, -1), (6, 13, 1), (7, 12, 1)):
        points.append(tuple(1 if k == first else sign if k == second else 0 for k in range(16)))
    monkeypatch.setattr(pencil, "SAMPLE_MODULUS", 5)
    # Set to themselves, so the fixture puts the pinned functions back after use_pairs().
    monkeypatch.setattr(pencil, "census_chunk", pencil.census_chunk)
    monkeypatch.setattr(a5_nullity_transitions, "structure_item", a5_nullity_transitions.structure_item)
    cases = [(0, 1, 1), (1, 2, 1), (1, 3, 2)]
    point = (32, ((1, 1), (10, 1)))
    dimensions = a5_nullity_transitions.structure_item(point)

    def rows() -> list[list[tuple[int, int, int]]]:
        found = []
        for chunk, chunks, stride in cases:
            monkeypatch.setattr(pencil, "CENSUS_CHUNKS", chunks)
            monkeypatch.setattr(pencil.certificates, "CENSUS_STRIDE", stride)
            found.append(pencil.census_chunk((chunk, tuple(points))))
        return found

    expected = rows()
    pinned_replay.use_pairs()
    if rows() != expected or not {0, 2, 4} <= {dim for *_, dim in expected[0]} or not all(expected):
        raise AssertionError(expected)
    # type_item reads these two entries alone.
    for name, value in a5_nullity_transitions.structure_item(point).items():
        if dimensions[name] != value:
            raise AssertionError(name)


def test_the_screen_flags_every_dependent_batch_member() -> None:
    batch = np.random.default_rng(58455).integers(-9, 9, size=(40, 16, 4))
    batch[3, :, 2] = 2 * batch[3, :, 0] - batch[3, :, 1]
    batch[8] = 0
    batch[11, 2:] = 0
    # Dependent modulo the prime alone: the screen asks for the exact rank.
    batch[20] = 0
    batch[20, range(4), range(4)] = (1, 1, 1, pinned_replay.SCREEN_PRIME)
    if np.flatnonzero(pinned_replay.may_drop_rank(batch)).tolist() != [3, 8, 11, 20]:
        raise AssertionError(np.flatnonzero(pinned_replay.may_drop_rank(batch)))
    narrow = np.random.default_rng(23645).integers(0, 400_000, size=(50, 6, 3), dtype=np.int32)
    narrow[:, :, 2] = narrow[:, :, 0] + narrow[:, :, 1]
    if not pinned_replay.may_drop_rank(narrow).all() or not pinned_replay.may_drop_rank(batch[:, :3]).all():
        raise AssertionError("int32 entries, or fewer rows than columns")


def test_a_pool_worker_runs_the_replacement() -> None:
    command = [
        sys.executable,
        "-c",
        "import os, runpy, sys; os.environ['GOROROBA_PINNED_PROGRAM'] = sys.argv[1];"
        "runpy.run_path(sys.argv[2], run_name='__mp_main__');"
        "import cd_gram_fixed_space as g; print(g.mask.__name__)",
        str(ROOT / "scripts/cd_gram_fixed_space.py"),
        str(ROOT / "scripts/pinned_replay.py"),
    ]
    done = subprocess.run(command, capture_output=True, text=True, check=True, cwd=ROOT)
    if done.stdout.strip() != "sign_mask":
        raise AssertionError(done.stdout)


def test_a_spawned_pool_takes_the_installed_functions(tmp_path: Path) -> None:
    if len(os.sched_getaffinity(0)) < 2:
        pytest.skip("a pool needs two CPUs; one runs the map in place")
    script = tmp_path / "launch.py"
    script.write_text(
        f"import sys; sys.path[:0] = [{str(ROOT / 'scripts')!r}, {str(ROOT / 'gororoba_quantum')!r}]\n"
        "import pinned_replay; pinned_replay.use_pairs()\n"
        "import a5_nullity_transitions as a, parallel\n"
        "if __name__ == '__main__':\n"
        "    jobs = [(16, ((1, 1), (10, 1)))] * 2\n"
        "    print([sorted(r) for r in parallel.ordered_map(a.structure_item, jobs, 1)])\n"
    )
    environment = {**os.environ, "GOROROBA_WORKERS": "2"}
    done = subprocess.run(
        [sys.executable, str(script)], capture_output=True, text=True, check=False, cwd=ROOT, env=environment
    )
    if done.stdout.strip() != str([["commutant_dimension", "lie_closure_dimension"]] * 2):
        raise AssertionError(done.stdout + done.stderr)


def test_the_environment_does_not_choose_the_program() -> None:
    command = [sys.executable, str(ROOT / "scripts/pinned_replay.py"), "scripts/a5_nullity_transitions.py", "--help"]
    environment = {**os.environ, "GOROROBA_PINNED_PROGRAM": str(ROOT / "scripts/cd_gram_fixed_space.py")}
    done = subprocess.run(command, capture_output=True, text=True, check=True, cwd=ROOT, env=environment)
    if "a5_nullity_transitions.py" not in done.stdout:
        raise AssertionError(done.stdout)


def test_an_unlisted_program_is_refused() -> None:
    command = [sys.executable, str(ROOT / "scripts/pinned_replay.py"), "scripts/ghost_run.py", "--self-test"]
    done = subprocess.run(command, capture_output=True, text=True, check=False, cwd=ROOT)
    if done.returncode == 0 or "the programs are" not in done.stderr:
        raise AssertionError(done.stderr)
