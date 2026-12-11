"""Left and right nullity of a sedenion against the zero-divisor predicate on 12000 integer samples.

Claim. docs/evidence/cd-astro-nulling/predictions-predicate.md states K1 to K4, written before this producer.
For a nonzero a = (p, q) of A_4 with octonion halves p and q, the nullity of left multiplication L_a is 4 when
Re p = Re q = 0, |p|^2 = |q|^2 and <p, q> = 0, and 0 otherwise; the nullity of right multiplication R_a equals
that of L_a. The record computes both nullities as 16 minus the exact rank over Q (python-flint fmpz_mat) of the
integer matrices of the cd_core product, on six classes of 2000 integer vectors drawn from a fixed seed: the
predicate true (rejection sampling with entries in -2..2, not deduplicated), each of the four conditions alone
violated, and uniform entries in -3..3. The sample sets are bound by sha256. Every statement concerns those
samples and proves nothing beyond them; the theorem is Biss, Dugger and Isaksen (arXiv math/0511691), cited in
the README of cd-astro-nulling, whose record checks the predicate on 200 points and every two-term element. This
script extends that check.

    "$PYTHON" -B -W error scripts/cd_sedenion_nullity_predicate.py --out PATH
    "$PYTHON" -B -W error scripts/cd_sedenion_nullity_predicate.py --check PATH
    "$PYTHON" -B -W error scripts/cd_sedenion_nullity_predicate.py --self-test
"""

from __future__ import annotations

import argparse
import functools
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
from flint import fmpz_mat

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
sys.path.insert(0, str(ROOT / "scripts"))

import cd_astro_nulling as astro  # noqa: E402

import cd_core  # noqa: E402
import parallel  # noqa: E402

# ANU QRNG draw-2026-11-28T081947Z, index 301 (docs/evidence/qrng_seeds/allocations.json).
SEED = 48362
DIM = 16
PER_CLASS = 2000
BATCH = 200000
CHUNK = 250
ZERO_RATE = 0.55
CLASSES = ("predicate_true", "re_p_nonzero", "re_q_nonzero", "norm_differs", "not_orthogonal", "uniform_-3_3")
CONTROLS = (("e1 + e10", (1, 10)), ("e1", (1,)))

Vector = list[int]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(f"cd_sedenion_nullity_predicate: {message}")


@functools.cache
def right_action(dim: int) -> tuple[tuple[tuple[int, int], ...], ...]:
    """Per basis index i and column j, the (row, sign) of cd_core's e_j e_i."""
    actions = []
    for index in range(dim):
        columns = []
        for column in range(dim):
            left = [0] * dim
            right = [0] * dim
            left[column] = 1
            right[index] = 1
            product = cd_core.cd_multiply_exact(dim, left, right)
            hits = [(row, int(product[row])) for row in range(dim) if product[row] != 0]
            require(len(hits) == 1 and abs(hits[0][1]) == 1, f"e_{column} e_{index} is not a signed basis unit")
            columns.append(hits[0])
        actions.append(tuple(columns))
    return tuple(actions)


def right_nullity(vector: Vector, *, flip: tuple[int, int] | None = None) -> int:
    rows = [[0] * DIM for _ in range(DIM)]
    for index, value in enumerate(vector):
        if value == 0:
            continue
        for column, (row, sign) in enumerate(right_action(DIM)[index]):
            rows[row][column] += value * (-sign if flip == (index, column) else sign)
    return DIM - int(fmpz_mat(rows).rank())


def left_nullity(vector: Vector) -> int:
    return astro.nullity(vector)


def conditions(batch: np.ndarray) -> np.ndarray:
    """Columns: Re p = 0, Re q = 0, |p| = |q|, <p, q> = 0, for every row of a batch."""
    p, q = batch[:, :8], batch[:, 8:]
    return np.stack([p[:, 0] == 0, q[:, 0] == 0, (p * p).sum(1) == (q * q).sum(1), (p * q).sum(1) == 0], axis=1)


def draw_samples() -> dict[str, list[Vector]]:
    """Fixed-seed streams: rejection batches fill the five structured classes in stream order, then 2000 uniform."""
    rng = np.random.default_rng(SEED)
    classes: dict[str, list[Vector]] = {name: [] for name in CLASSES[:5]}
    while any(len(v) < PER_CLASS for v in classes.values()):
        zero = rng.random((BATCH, DIM)) < ZERO_RATE
        values = rng.integers(-2, 3, (BATCH, DIM))
        batch = np.where(zero, 0, values).astype(np.int64)
        batch = batch[(batch != 0).any(axis=1)]
        held = conditions(batch)
        failures = (~held).sum(axis=1)
        masks = (
            failures == 0,
            (~held[:, 0]) & (failures == 1),
            (~held[:, 1]) & (failures == 1),
            (~held[:, 2]) & (failures == 1),
            (~held[:, 3]) & (failures == 1),
        )
        for name, mask in zip(CLASSES[:5], masks, strict=True):
            room = PER_CLASS - len(classes[name])
            classes[name].extend([[int(x) for x in row] for row in batch[mask][:room]])
    uniform = np.random.default_rng(np.random.SeedSequence(SEED, spawn_key=(1,))).integers(-3, 4, (PER_CLASS, DIM))
    classes[CLASSES[5]] = [[int(x) for x in row] for row in uniform]
    return classes


def sample_digest(samples: list[Vector]) -> str:
    return hashlib.sha256(np.array(samples, dtype="<i8").tobytes()).hexdigest()


def sample_item(vector: Vector) -> tuple[int, int, bool]:
    return left_nullity(vector), right_nullity(vector), bool(astro.zero_divisor_criterion(vector))


def class_row(name: str, samples: list[Vector]) -> dict[str, Any]:
    chunks = [samples[i : i + CHUNK] for i in range(0, len(samples), CHUNK)]
    rows = [r for part in parallel.ordered_map(chunk_items, chunks, min_items=1) for r in part]
    return {
        "class": name,
        "samples": len(samples),
        "sha256": sample_digest(samples),
        "left_nullity": dict(sorted(Counter(str(r[0]) for r in rows).items())),
        "right_nullity": dict(sorted(Counter(str(r[1]) for r in rows).items())),
        "right_differs_from_left": sum(r[0] != r[1] for r in rows),
        "predicate_true": sum(r[2] for r in rows),
        "conditions_held": [int(x) for x in conditions(np.array(samples, dtype=np.int64)).sum(axis=0)],
        "predicate_mismatches": sum((r[0] == 4) != r[2] or r[0] not in (0, 4) for r in rows),
    }


def chunk_items(chunk: list[Vector]) -> list[tuple[int, int, bool]]:
    return [sample_item(v) for v in chunk]


def control_row(name: str, indices: tuple[int, ...]) -> dict[str, Any]:
    vector = [0] * DIM
    for i in indices:
        vector[i] = 1
    left, right, predicate = sample_item(vector)
    return {"control": name, "left_nullity": left, "right_nullity": right, "predicate": predicate}


def verdicts(record: dict[str, Any]) -> dict[str, bool]:
    """K1 to K4; the classes must be exactly CLASSES in order, so a missing, repeated or extra class fails K2 to K4."""
    controls = {c["control"]: c for c in record["controls"]}
    rows = {r["class"]: r for r in record["classes"]}
    complete = [r["class"] for r in record["classes"]] == list(CLASSES)
    violations = CLASSES[1:5]
    return {
        "K1_controls": (
            set(controls) == {name for name, _ in CONTROLS}
            and controls["e1 + e10"]["left_nullity"] == 4
            and controls["e1 + e10"]["right_nullity"] == 4
            and controls["e1"]["left_nullity"] == 0
            and controls["e1"]["right_nullity"] == 0
        ),
        "K2_predicate": complete and all(r["predicate_mismatches"] == 0 for r in rows.values()),
        "K3_right_equals_left": complete and all(r["right_differs_from_left"] == 0 for r in rows.values()),
        "K4_counts": complete
        and all(r["samples"] == PER_CLASS for r in rows.values())
        and rows["predicate_true"]["predicate_true"] == PER_CLASS
        and all(rows[name]["predicate_true"] == 0 for name in violations)
        and rows["predicate_true"]["conditions_held"] == [PER_CLASS] * 4
        and all(
            rows[name]["conditions_held"] == [0 if k == violated else PER_CLASS for k in range(4)]
            for violated, name in enumerate(violations)
        ),
    }


def build_record() -> dict[str, Any]:
    samples = draw_samples()
    record: dict[str, Any] = {
        "schema": "cd-sedenion-nullity-predicate/1",
        "seed": SEED,
        "classes": [class_row(name, samples[name]) for name in CLASSES],
        "controls": [control_row(name, indices) for name, indices in CONTROLS],
    }
    record["verdicts"] = verdicts(record)
    return record


def serialize(record: dict[str, Any]) -> str:
    return json.dumps(record, indent=1, sort_keys=True) + "\n"


def self_test() -> None:
    require(control_row("e1 + e10", (1, 10))["left_nullity"] == 4, "left nullity of e1 + e10")
    require(control_row("e1", (1,))["right_nullity"] == 0, "right nullity of e1")
    rng = np.random.default_rng(np.random.SeedSequence(SEED, spawn_key=(2,)))
    for _ in range(4):
        a = [int(x) for x in rng.integers(-3, 4, DIM)]
        v = [int(x) for x in rng.integers(-3, 4, DIM)]
        table = right_action(DIM)
        image = [0] * DIM
        for index, value in enumerate(a):
            for column, (row, sign) in enumerate(table[index]):
                image[row] += value * sign * v[column]
        require(image == [int(x) for x in cd_core.cd_multiply_exact(DIM, v, a)], "right action against cd_core")
    unit = [0] * DIM
    unit[1] = unit[10] = 1
    require(right_nullity(unit, flip=(1, 3)) != 4, "a corrupted right operator kept nullity 4")
    real, _ = astro.left_parts(DIM, astro.real_terms(unit), flip=(1, 3))
    require(DIM - int(fmpz_mat(real).rank()) != 4, "a corrupted left operator kept nullity 4")
    good = {
        "controls": [
            {"control": "e1 + e10", "left_nullity": 4, "right_nullity": 4},
            {"control": "e1", "left_nullity": 0, "right_nullity": 0},
        ],
        "classes": [
            {
                "class": name,
                "samples": PER_CLASS,
                "predicate_true": PER_CLASS if name == "predicate_true" else 0,
                "conditions_held": held_pattern(name),
                "predicate_mismatches": 0,
                "right_differs_from_left": 0,
            }
            for name in CLASSES
        ],
    }
    require(all(verdicts(good).values()), "a passing record")

    def with_class(name: str, **changes: Any) -> dict[str, Any]:
        classes = [{**c, **changes} if c["class"] == name else c for c in good["classes"]]
        return {**good, "classes": classes}

    swapped = held_pattern("re_p_nonzero")
    cases = [
        ("an empty record", {**good, "classes": []}),
        ("a mismatch", with_class("re_p_nonzero", predicate_mismatches=1)),
        ("a right-left difference", with_class("re_q_nonzero", right_differs_from_left=1)),
        ("a short class", with_class("norm_differs", samples=PER_CLASS - 1)),
        ("a misclassified class", with_class("re_q_nonzero", conditions_held=swapped)),
        ("a predicate class without the predicate", with_class("predicate_true", predicate_true=0)),
        ("a violation class with the predicate", with_class("not_orthogonal", predicate_true=1)),
        ("a repeated class", {**good, "classes": [*good["classes"], good["classes"][1]]}),
        ("a dropped class", {**good, "classes": good["classes"][:-1]}),
        ("a reordered class", {**good, "classes": [good["classes"][1], good["classes"][0], *good["classes"][2:]]}),
    ]
    for label, mutated in cases:
        require(not all(verdicts(mutated).values()), f"{label} passed")
    require(
        not any(
            verdicts({**good, "classes": [good["classes"][0]]})[k] for k in ("K2_predicate", "K3_right_equals_left")
        ),
        "a one-class record passed K2 or K3",
    )


def held_pattern(name: str) -> list[int]:
    """conditions_held a class must show: all four for the predicate class, all but the violated one for a violation."""
    violated = {"re_p_nonzero": 0, "re_q_nonzero": 1, "norm_differs": 2, "not_orthogonal": 3}.get(name)
    return [0 if k == violated else PER_CLASS for k in range(4)]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    mode.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    self_test()
    if args.self_test:
        print("self-test passed")
        return
    record = build_record()
    require(all(record["verdicts"].values()), f"a verdict failed: {record['verdicts']}")
    if args.out:
        args.out.write_text(serialize(record), encoding="utf-8")
        print(f"wrote {args.out}")
        return
    require(
        args.check.read_text(encoding="utf-8") == serialize(record), f"{args.check} differs from the recomputed record"
    )
    print(f"{args.check} replays")


if __name__ == "__main__":
    main()
