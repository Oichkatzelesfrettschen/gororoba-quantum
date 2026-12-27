"""Recheck matched-support root policies and isolate components of the Gram border model.

All support indices and random controls regenerate the retained study's streams.
The support, rather than an individual gap, is the sampling unit.
"""

from __future__ import annotations

import argparse
import itertools
import json
import math
from pathlib import Path
from statistics import mean, stdev
from typing import Any, cast

import cd_gram_level_spacing as spacing
import cd_gram_moment_levels as moments
import numpy as np
from flint import fmpz_poly
from retained_contrasts import MOMENT, SPACING, pinned

from parallel import ordered_map

ROOT = Path(__file__).resolve().parents[1]


def distinct(values: list[float], tolerance: float) -> list[float]:
    levels: list[float] = []
    for value in sorted(values):
        if not levels or value - levels[-1] > tolerance:
            levels.append(value)
    return levels


def policy_item(item: tuple[int, tuple[int, ...]]) -> dict[str, Any]:
    n, support = item
    exact = moments.gram_record.gram(n, moments.gram_record.units(support)).charpoly()
    _, factors = exact.factor()
    radical = fmpz_poly([1])
    integer_levels = []
    for factor, _ in factors:
        radical *= factor
        if factor.degree() == 1:
            integer_levels.append(-int(factor[0]))
    # python-flint returns root and multiplicity pairs. Its stub declares bare roots.
    roots = cast(list[tuple[Any, int]], radical.complex_roots())
    exact_roots = [complex(root) for root, _ in roots]
    if any(abs(root.imag) >= 1e-9 for root in exact_roots):
        raise ValueError("exact Gram levels must be real")
    exact_levels = sorted(root.real for root in exact_roots)
    t = 1 << (n - 1)
    x = spacing.indicator(n, support)
    offset = float(x[0] ** 2 + x[t] ** 2)
    # A one-coordinate antisymmetric compression has an artificial null
    # singular value. Restore the full matrix before applying any zero policy.
    full = np.zeros((t, t), dtype=complex)
    for index in support:
        if index not in (0, t):
            re, im = spacing.unit_matrix(n, index)
            full += re + 1j * im
    tolerance = spacing.MERGE * max(1.0, exact_levels[-1])
    if any(0 < abs(level - integer) <= 2 * tolerance for level in exact_levels for integer in integer_levels):
        raise ValueError("an exact root is too close to an integer exclusion boundary")
    compressed = distinct(list(map(float, spacing.pair_levels(full) + offset)), tolerance)
    legacy = spacing.pair_levels(spacing.compressed(n, x))
    legacy_with_norm = spacing.ratio(np.append(legacy + offset, float(len(support))))
    policies = {}
    for zero, norm, other in itertools.product((False, True), repeat=3):
        excluded = {
            level
            for level in integer_levels
            if (level == 0 and not zero)
            or (level == len(support) and not norm)
            or (level not in (0, len(support)) and not other)
        }
        key = f"zero={int(zero)},norm={int(norm)},other={int(other)}"
        ratios = []
        for levels in (exact_levels, compressed):
            selected = [level for level in levels if all(abs(level - target) > tolerance for target in excluded)]
            value = moments.ratio_mean(selected)
            ratios.append(None if value is None else round(value, 12))
        policies[key] = ratios
    return {
        "support": support,
        "dimension": 1 << n,
        "policies": policies,
        "legacy_with_norm": round(legacy_with_norm, 12),
        "exact_level_count": len(exact_levels),
        "compressed_level_count": len(compressed),
        "largest_matched_root_error": (
            max(abs(a - b) for a, b in zip(exact_levels, compressed, strict=True))
            if len(exact_levels) == len(compressed)
            else None
        ),
    }


def folded_matrix(n: int, x: np.ndarray) -> np.ndarray:
    t, h = 1 << (n - 1), 1 << (n - 2)
    blocks = [(r[1:] + 1j * i[1:]) / math.sqrt(2) for r, i in (spacing.sector_basis(n, s) for s in (1, -1))]
    last = np.eye(t - 1, dtype=complex)[:, h - 1 : h]
    basis = np.column_stack([*blocks, last])
    return np.asarray(basis.conj().T @ spacing.compressed(n, x) @ basis.conj())


def split_matrix(n: int, index: int) -> np.ndarray:
    m = 2 * n
    pool = np.setdiff1d(np.arange(1 << n), spacing.half_units(n, 1))
    chosen = spacing.generator(spacing.FAMILIES["split"], n, index).choice(pool, m, replace=False)
    return folded_matrix(n, spacing.indicator(n, tuple(map(int, chosen))))


def half_unit_check(n: int) -> int:
    h = 1 << (n - 2)
    real, imaginary = spacing.unit_matrix(n, h)
    real_shifted, imaginary_shifted = spacing.unit_matrix(n, 3 * h)
    if imaginary.any() or real_shifted.any() or not np.array_equal(real[1:, 1:], imaginary_shifted[1:, 1:]):
        raise ValueError(f"half-unit coupling failed at level {n}")
    if not np.array_equal(real.T @ real, np.eye(2 * h, dtype=np.int64)):
        raise ValueError(f"half-unit block is not a signed permutation at level {n}")
    positive, negative = (spacing.sector_basis(n, sector) for sector in (1, -1))
    between, imag_between = spacing.form(positive, (real, imaginary), negative)
    if between.any() or not np.array_equal(imag_between, 2 * np.eye(h - 1, dtype=np.int64)):
        raise ValueError(f"half-unit sector coupling is not 2i times the identity at level {n}")
    return 1 << n


def card(matrix: np.ndarray) -> float:
    return spacing.ratio(spacing.pair_levels(matrix))


def supply_border(leaves: np.ndarray, donor: np.ndarray) -> np.ndarray:
    out = leaves.copy()
    out[:-1, -1] = donor[:-1, -1]
    out[-1, :-1] = donor[-1, :-1]
    return out


def border_item(item: tuple[int, int, int]) -> dict[str, float | int]:
    n, index, count = item
    m, size = 2 * n, 1 << n
    half = (size >> 2) - 1
    own = split_matrix(n, index)
    next_one = split_matrix(n, (index + 1) % count)
    next_two = split_matrix(n, (index + 2) % count)
    independent = next_one.copy()
    independent[half:-1, half:-1] = next_two[half:-1, half:-1]
    independent = supply_border(independent, own)
    rng = spacing.generator(spacing.FAMILIES["diii"], n, index)
    diii = spacing.antisymmetric(rng, len(own))
    diii_leaves = own.copy()
    for sector in (slice(0, half), slice(half, -1)):
        block = diii[sector, sector]
        diii_leaves[sector, sector] = block * (np.linalg.norm(own[sector, sector]) / np.linalg.norm(block))

    rng = spacing.generator(spacing.FAMILIES["unit_on"], n, index)
    support = tuple(map(int, rng.choice(size, m, replace=False)))
    add, overwrite = (spacing.indicator(n, support) for _ in range(2))
    for depth in range(1, 5):
        units = spacing.half_units(n, depth)
        perturbation = rng.standard_normal(len(units)) * math.sqrt(m / len(units))
        add[units] += perturbation
        overwrite[units] = perturbation
    dense = spacing.generator(spacing.FAMILIES["gauss"], n, index).standard_normal(size)
    return {
        "level": n,
        "split": card(own),
        "border_shuffled": card(supply_border(own, next_one)),
        "folds_paired": card(supply_border(next_one, own)),
        "folds_independent": card(independent),
        "diii_leaves": card(diii_leaves),
        "diii": card(diii),
        "dense": card(spacing.compressed(n, dense)),
        "add": card(spacing.compressed(n, add)),
        "overwrite": card(spacing.compressed(n, overwrite)),
    }


def paired(rows: list[dict[str, Any]], first: str, second: str) -> dict[str, float]:
    changes = [float(row[second] - row[first]) for row in rows]
    return {"mean": round(mean(changes), 10), "standard_error": round(stdev(changes) / math.sqrt(len(changes)), 10)}


def check_alignment(rows: list[dict[str, Any]], expected: list[int | None], *, cohort: str, denominator: int) -> None:
    for index, (row, target) in enumerate(zip(rows, expected, strict=True)):
        value = row["policies"]["zero=1,norm=1,other=1"][0] if cohort == "moment" else row["legacy_with_norm"]
        if (None if value is None else round(value * denominator)) != target:
            raise ValueError(f"{cohort} cohort differs from the pinned ratio at support index {index}")


def report(limit: int) -> dict[str, Any]:
    source = pinned(ROOT, MOMENT)["value"]
    later = pinned(ROOT, SPACING)["value"]
    moment_rows = [row for row in source if row["n"] == 8]
    old = [tuple(row["support"]) for row in moment_rows]
    new = [spacing.unit_support(8, i) for i in range(len(later["unit"]))]
    cohorts = {}
    for key, supports, targets, denominator in (
        ("moment", old, [row["r_nano"] for row in moment_rows], 1_000_000_000),
        ("spacing", new, later["unit_with_norm"], 100_000),
    ):
        rows = ordered_map(policy_item, [(8, support) for support in supports[: limit or None]], min_items=2)
        check_alignment(rows, targets[: limit or None], cohort=key, denominator=denominator)
        cohorts[key] = rows
    controls = {}
    for level, count in spacing.SAMPLES.items():
        count = min(count, limit) if limit else count
        rows = ordered_map(border_item, [(level, index, count) for index in range(count)])
        controls[level] = {
            "samples": count,
            "contrasts": {
                "border": paired(rows, "split", "border_shuffled"),
                "two_controls": paired(rows, "border_shuffled", "folds_paired"),
                "fold_dependence": paired(rows, "folds_paired", "folds_independent"),
                "leaves": paired(rows, "split", "diii_leaves"),
                "dense_against_diii": paired(rows, "diii", "dense"),
                "add_against_overwrite": paired(rows, "overwrite", "add"),
            },
        }
    return {
        "schema": "cd-gram-spacing-controls-v1",
        "policy_cohorts": cohorts,
        "border_controls": controls,
        "exact_half_unit_dimensions": [half_unit_check(level) for level in range(4, 9)],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limit", type=int, default=0, help="first N samples per cohort, or zero for the full record")
    parser.add_argument("--check", type=Path)
    args = parser.parse_args()
    if args.limit < 0 or 0 < args.limit < 3:
        parser.error("limit must be zero or at least three")
    text = json.dumps(report(args.limit), indent=2, sort_keys=True, allow_nan=False) + "\n"
    if args.check:
        if args.check.read_text(encoding="utf-8") != text:
            raise SystemExit("spacing controls differ from the retained record")
    else:
        print(text, end="")


if __name__ == "__main__":
    main()
