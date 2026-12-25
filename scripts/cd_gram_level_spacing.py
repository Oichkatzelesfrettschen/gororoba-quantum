"""Record of the folded spectrum of A = L_x^T L_x and of the level-spacing ratio it produces.

Claim. docs/evidence/cd-gram-level-spacing/predictions.md states X1 to X3, C1 and S1 to S8 with their falsifiers,
committed before the ANU draw of the seed and before this producer. L_x without its coefficients at 0 and
t = 2^(n-1) is v -> M conj(v) for a complex antisymmetric M, L_t the imaginary unit. On the complement of e_0, M is the
direct sum of the matrices of two folded operands of level n - 1 and one border row whenever x has no half unit
2^(n-2) or 3 * 2^(n-2). X checks that identity on every basis unit, C counts the commutant of the letters of drawn
supports, and S reads the ratio on operands, on operands with half units removed or added, and on random matrices of
the same shape.

Arithmetic. Exact: X (integer matrices) and C (signs). Float: singular values (LAPACK), one ratio per sample rounded to
1e-5 before it is written; every mean, error and verdict is computed from the rounded integers.
Independent items map through parallel.ordered_map; results do not depend on the worker count.

    "$PYTHON" -B -W error scripts/cd_gram_level_spacing.py --out PATH
    "$PYTHON" -B -W error scripts/cd_gram_level_spacing.py --check PATH
    "$PYTHON" -B -W error scripts/cd_gram_level_spacing.py --self-test
"""

from __future__ import annotations

import argparse
import functools
import hashlib
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
sys.path.insert(0, str(ROOT / "scripts"))

import cd_gram_fixed_space as fixed_space  # noqa: E402
import cd_gram_moment_levels as moment_levels  # noqa: E402

import cd_core  # noqa: E402
import parallel  # noqa: E402

DRAW = "docs/evidence/anu_qrng/draw-2026-12-25T193050Z.json"
SEED = 48887
"""Value 0 of DRAW; every generator is a spawned child of it."""
SOURCES = (
    "gororoba_quantum/cd_core.py",
    "gororoba_quantum/parallel.py",
    "scripts/cd_gram_chebyshev_moments.py",
    "scripts/cd_gram_moment_levels.py",
    "scripts/cd_gram_fixed_space.py",
    "scripts/cd_gram_level_spacing.py",
    DRAW,
)
EXACT_LEVELS = (4, 5, 6, 7, 8)
SAMPLES = {8: 600, 9: 400, 10: 200}
COMMUTANT_SAMPLES = {8: 200, 9: 100, 10: 40}
NESTED = 10
FAMILIES = {"unit": 0, "split": 1, "gauss": 2, "unit_on": 3, "diii": 4, "three_row": 5}
"""The family number of each spawn key; depth d of the nested matrix has number NESTED + d."""
PUBLISHED = {"orthogonal": 53070, "unitary": 59960, "symplectic": 67440}
"""Atas, Bogomolny, Giraud and Roux, Phys. Rev. Lett. 110, 084101 (2013), Table I, in units of 1e-5."""
UNIT = 100_000
MERGE = 1e-9

IntPair = tuple[np.ndarray, np.ndarray]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


@functools.cache
def sign_table(n: int) -> np.ndarray:
    """cd_sign(2^n, a, b) in row a and column b."""
    table = np.ones((1, 1), dtype=np.int64)
    for _ in range(n):
        table = moment_levels.doubled(table)
    return table


def unit_matrix(n: int, p: int) -> IntPair:
    """Real and imaginary part of M for x = e_p, p not in {0, t}: L_p e_u = Re + J Im on the first half."""
    t = 1 << (n - 1)
    table, u = sign_table(n), np.arange(t)
    re, im = np.zeros((t, t), np.int64), np.zeros((t, t), np.int64)
    if p < t:
        re[p ^ u, u] = table[p, u]
    else:
        w = (p ^ u) - t
        im[w, u] = table[p, u] * table[t, w]
    return re, im


def fold_unit(n: int, p: int, sector: int) -> tuple[int, int]:
    """The index and sign of e_p in y+ = (a1 - b2, a2 + b1) (sector 1) or y- = (a1 + b2, b1 - a2) (sector -1)."""
    t = 1 << (n - 1)
    h = t >> 1
    if p < t:
        return p, 1 if p < h else sector
    q = p - t
    return q ^ h, 1 if q < h else -sector


def fold(n: int, x: np.ndarray, sector: int) -> np.ndarray:
    y = np.zeros(len(x) >> 1, dtype=x.dtype)
    for p in np.flatnonzero(x):
        q, sign = fold_unit(n, int(p), sector)
        y[q] += sign * x[p]
    return y


def sector_basis(n: int, sector: int) -> IntPair:
    """The columns f(u) = e_u - i sector L_h e_u, 1 <= u < h, of level n - 1: eigenvectors of L_h."""
    t = 1 << (n - 1)
    h = t >> 1
    u = np.arange(1, h)
    re, im = np.zeros((t, h - 1), np.int64), np.zeros((t, h - 1), np.int64)
    re[u, u - 1] = 1
    im[h ^ u, u - 1] = -sector * sign_table(n - 1)[h, u]
    return re, im


def form(left: IntPair, matrix: IntPair, right: IntPair) -> IntPair:
    """left^H M conj(right)."""
    (xr, xi), (mr, mi), (yr, yi) = left, matrix, right
    zr, zi = mr @ yr + mi @ yi, mi @ yr - mr @ yi
    return xr.T @ zr + xi.T @ zi, xr.T @ zi - xi.T @ zr


def exact_item(item: tuple[int, int, int]) -> dict[str, bool]:
    """X1 to X3 on one unit p; mutant 1 folds with the sector sign reversed."""
    n, p, mutant = item
    size = 1 << n
    t, h = size >> 1, size >> 2
    table, b = sign_table(n), np.arange(size)
    left, top = np.zeros((size, size), np.int64), np.zeros((size, size), np.int64)
    left[p ^ b, b] = table[p, b]
    top[t ^ b, b] = table[t, b]
    matrix = unit_matrix(n, p)
    re, im = matrix
    image = np.concatenate([re, np.zeros((t, t), np.int64)]) + top[:, :t] @ im
    antilinear = (
        not (top @ left + left @ top).any()
        and np.array_equal(left[:, :t], image)
        and not (re + re.T).any()
        and not (im + im.T).any()
    )
    bases = {s: sector_basis(n, s) for s in (1, -1)}
    diagonal = {s: form(bases[s], matrix, bases[s]) for s in (1, -1)}
    if p in (h, t + h):
        return {"antilinear": antilinear, "half_unit": not any(part.any() for d in diagonal.values() for part in d)}
    folded = not any(part.any() for s in (1, -1) for part in form(bases[s], matrix, bases[-s]))
    for s in (1, -1):
        q, sign = fold_unit(n, p, -s if mutant else s)
        for part, lower in zip(diagonal[s], unit_matrix(n - 1, q), strict=True):
            folded = folded and np.array_equal(part, 2 * sign * lower[1:, 1:])
    return {"antilinear": antilinear, "folded": folded}


def exact_summary(n: int, rows: list[dict[str, bool]]) -> dict[str, Any]:
    out: dict[str, Any] = {"n": n, "units": len(rows)}
    for key in ("antilinear", "folded", "half_unit"):
        held = [row[key] for row in rows if key in row]
        out[key] = {"checked": len(held), "held": sum(held)}
    return out


def commutant_count(n: int, support: tuple[int, ...]) -> int:
    """The dimension of {X : l X = X l for every letter l}, by sign propagation.

    X splits into maps e_u -> c(u) e_(u xor d). With l e_u = s(u) e_(u xor g) the condition is
    c(u xor g) = c(u) s(u) s(u xor d): each d and each orbit of the translations gives one dimension when consistent.
    """
    size, table = 1 << n, sign_table(n)
    u = np.arange(size)
    moves: list[tuple[int, np.ndarray]] = []
    for a, i in enumerate(support):
        for j in support[a + 1 :]:
            one, two = (table[q, u] * table[p, p ^ q ^ u] for p, q in ((i, j), (j, i)))
            if (one + two).any():
                moves.append((i ^ j, one))
    basis: list[tuple[int, np.ndarray, int]] = []
    root = u.copy()
    for g, sign in moves:
        rest = g
        for _, _, reduced in basis:
            rest = min(rest, rest ^ reduced)
        if rest:
            basis.append((g, sign, rest))
            root = np.minimum(root, root ^ rest)
    # root is the orbit label only after full reduction by every basis element
    for _ in basis:
        for _, _, reduced in basis:
            root = np.minimum(root, root ^ reduced)
    shifted = u[:, None] ^ u[None, :]
    known = np.flatnonzero(root == u)
    phase = np.zeros((size, size), np.int64)
    phase[:, known] = 1
    for g, sign, _ in basis:
        phase[:, known ^ g] = phase[:, known] * (sign[known] * sign[shifted[:, known]])
        known = np.concatenate([known, known ^ g])
    require(len(set(known.tolist())) == size, "the spanning moves reach every index once")
    broken = np.zeros((size, size), bool)
    for g, sign in moves:
        wrong = phase[:, u ^ g] != phase * (sign * sign[shifted])
        rows, columns = np.nonzero(wrong)
        broken[rows, root[columns]] = True
    return int((~broken[:, np.flatnonzero(root == u)]).sum())


def half_units(n: int, depth: int) -> list[int]:
    """The units of level n that fold onto a half unit after depth - 1 folds; depth 1 gives the half units."""
    level = n - depth + 1
    out = {1 << (level - 2), 3 << (level - 2)}
    for upper in range(level + 1, n + 1):
        t = 1 << (upper - 1)
        out |= {t + (q ^ (t >> 1)) for q in out}
    return sorted(out)


def compressed(n: int, x: np.ndarray) -> np.ndarray:
    """B_n(x): M on the complement of e_0."""
    t = 1 << (n - 1)
    table, u = sign_table(n), np.arange(t)
    out = np.zeros((t, t), complex)
    for p in np.flatnonzero(x):
        if p in (0, t):
            continue
        if p < t:
            out[p ^ u, u] += x[p] * table[p, u]
        else:
            w = (p ^ u) - t
            out[w, u] += 1j * x[p] * table[p, u] * table[t, w]
    return out[1:, 1:]


def pair_levels(matrix: np.ndarray) -> np.ndarray:
    """One squared singular value per pair of an antisymmetric matrix, ascending, without the zero of odd size."""
    values = np.linalg.svd(matrix, compute_uv=False)
    return np.sort(values[: len(values) - len(values) % 2 : 2] ** 2)


def ratio(levels: np.ndarray) -> float:
    """The mean of min / max over adjacent gaps of the distinct levels."""
    levels = np.sort(levels)
    kept = levels[np.concatenate([[True], np.diff(levels) > MERGE * levels[-1]])]
    gaps = np.diff(kept)
    return float((np.minimum(gaps[1:], gaps[:-1]) / np.maximum(gaps[1:], gaps[:-1])).mean())


def scaled(value: float) -> int:
    return round(value * UNIT)


def interlaces(levels: np.ndarray, merged: np.ndarray) -> bool:
    """Cauchy for one border row: merged_i <= levels_i <= merged_(i+1), a zero added to the merged levels."""
    lower = np.sort(np.append(merged, 0.0))
    if len(lower) != len(levels):
        return False
    slack = MERGE * float(max(levels[-1], lower[-1]))
    return bool((levels >= lower - slack).all() and (levels[:-1] <= lower[1:] + slack).all())


def generator(family: int, n: int, index: int) -> np.random.Generator:
    return np.random.default_rng(np.random.SeedSequence(SEED, spawn_key=(family, n, index)))


def complex_normal(rng: np.random.Generator, *shape: int) -> np.ndarray:
    return np.asarray(rng.standard_normal(shape) + 1j * rng.standard_normal(shape)) / math.sqrt(2)


def antisymmetric(rng: np.random.Generator, size: int) -> np.ndarray:
    """Complex antisymmetric Gaussian entries, mean squared row norm 1."""
    upper = np.triu(complex_normal(rng, size, size), 1) / math.sqrt(size - 1)
    return np.asarray(upper - upper.T)


def bordered(rng: np.random.Generator, blocks: list[np.ndarray], rows: int) -> np.ndarray:
    """The direct sum of the blocks joined by independent Gaussian border rows of mean squared norm 1."""
    inner = sum(len(block) for block in blocks)
    out = np.zeros((inner + rows, inner + rows), complex)
    start = 0
    for block in blocks:
        stop = start + len(block)
        out[start:stop, start:stop] = block
        start = stop
    border = complex_normal(rng, inner, rows) / math.sqrt(inner)
    out[:inner, inner:], out[inner:, :inner] = border, -border.T
    return out


def nested(rng: np.random.Generator, size: int, depth: int) -> np.ndarray:
    if depth == 0:
        return antisymmetric(rng, size)
    return bordered(rng, [nested(rng, size // 2, depth - 1) for _ in range(2)], 1)


def unit_support(n: int, index: int) -> tuple[int, ...]:
    """The support of sample index of the unit family."""
    chosen = generator(FAMILIES["unit"], n, index).choice(1 << n, 2 * n, replace=False)
    return tuple(sorted(int(p) for p in chosen))


def indicator(n: int, support: tuple[int, ...]) -> np.ndarray:
    x = np.zeros(1 << n)
    x[list(support)] = 1.0
    return x


def sample_item(item: tuple[int, int]) -> dict[str, int]:
    """Every family of Part S for one sample index, in units of 1e-5, and the interlacing flag of S8."""
    n, index = item
    size, m = 1 << n, 2 * n
    t = size >> 1
    out: dict[str, float] = {}

    x = indicator(n, unit_support(n, index))
    levels = pair_levels(compressed(n, x))
    out["unit"] = ratio(levels)
    out["unit_with_norm"] = ratio(np.append(levels + x[0] ** 2 + x[t] ** 2, float(m)))

    pool = np.setdiff1d(np.arange(size), half_units(n, 1))
    chosen = generator(FAMILIES["split"], n, index).choice(pool, m, replace=False)
    x = indicator(n, tuple(int(p) for p in chosen))
    levels = pair_levels(compressed(n, x))
    sectors = [pair_levels(compressed(n - 1, fold(n, x, s))) for s in (1, -1)]
    merged = np.concatenate(sectors)
    interlaced = int(interlaces(levels, merged))
    out["split"], out["union"] = ratio(levels), ratio(merged)
    out["sector"] = (ratio(sectors[0]) + ratio(sectors[1])) / 2

    x = generator(FAMILIES["gauss"], n, index).standard_normal(size)
    out["gauss"] = ratio(pair_levels(compressed(n, x)))
    x[half_units(n, 1)] = 0.0
    out["gauss_1"] = ratio(pair_levels(compressed(n, x)))
    for depth in range(2, n - 4):
        x[half_units(n, depth)] = 0.0
    out["gauss_all"] = ratio(pair_levels(compressed(n, x)))

    rng = generator(FAMILIES["unit_on"], n, index)
    x = indicator(n, tuple(int(p) for p in rng.choice(size, m, replace=False)))
    for depth in range(1, 5):
        units = half_units(n, depth)
        x[units] = rng.standard_normal(len(units)) * math.sqrt(m / len(units))
    out["unit_on"] = ratio(pair_levels(compressed(n, x)))

    out["diii"] = ratio(pair_levels(antisymmetric(generator(FAMILIES["diii"], n, index), t - 1)))
    rng = generator(FAMILIES["three_row"], n, index)
    blocks = [antisymmetric(rng, t // 2 - 2) for _ in range(2)]
    out["three_row"] = ratio(pair_levels(bordered(rng, blocks, 3)))
    for depth in range(n - 3):
        out[f"nested_{depth}"] = ratio(pair_levels(nested(generator(NESTED + depth, n, index), t - 1, depth)))
    return {key: scaled(value) for key, value in out.items()} | {"interlaced": interlaced}


def run_item(item: tuple[str, Any]) -> Any:
    kind, payload = item
    if kind == "exact":
        return exact_item(payload)
    if kind == "commutant":
        return commutant_count(payload[0], unit_support(*payload))
    return sample_item(payload)


def mean_error(values: list[int]) -> tuple[float, float]:
    """The mean and its standard error, in units of 1e-5."""
    count = len(values)
    mean = sum(values) / count
    return mean, math.sqrt(sum((v - mean) ** 2 for v in values) / (count - 1) / count)


def summary(samples: dict[str, dict[str, list[int]]]) -> dict[str, dict[str, list[float]]]:
    """Mean and standard error of every family per level, in ratio units to seven decimals."""
    out: dict[str, dict[str, list[float]]] = {}
    for n, families in samples.items():
        rows = {k: v for k, v in families.items() if k != "interlaced"}
        rows["gauss_minus_gauss_1"] = [a - b for a, b in zip(rows["gauss"], rows["gauss_1"], strict=True)]
        out[n] = {key: [round(v / UNIT, 7) for v in mean_error(values)] for key, values in rows.items()}
    return out


def sources() -> dict[str, str]:
    return {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest() for path in SOURCES}


def exact_units(n: int) -> list[int]:
    return [p for p in range(1 << n) if p not in (0, 1 << (n - 1))]


def build_result() -> dict[str, Any]:
    require(json.loads((ROOT / DRAW).read_text(encoding="utf-8"))["values"][0] == SEED, "SEED is value 0 of the draw")
    exact = [("exact", (n, p, 0)) for n in EXACT_LEVELS for p in exact_units(n)]
    counts = [("commutant", (n, i)) for n, c in sorted(COMMUTANT_SAMPLES.items(), reverse=True) for i in range(c)]
    samples = [("sample", (n, i)) for n, c in sorted(SAMPLES.items(), reverse=True) for i in range(c)]
    done = dict(zip(items := samples + counts + exact, parallel.ordered_map(run_item, items, 1), strict=True))
    table: dict[str, dict[str, list[int]]] = {}
    for n, c in SAMPLES.items():
        rows = [done["sample", (n, i)] for i in range(c)]
        table[str(n)] = {key: [row[key] for row in rows] for key in rows[0]}
    return {
        "schema": "cd-gram-level-spacing-v1",
        "sources": sources(),
        "seed": {"draw": DRAW, "index": 0, "value": SEED},
        "exact": [exact_summary(n, [done["exact", (n, p, 0)] for p in exact_units(n)]) for n in EXACT_LEVELS],
        "commutant": {str(n): [done["commutant", (n, i)] for i in range(c)] for n, c in COMMUTANT_SAMPLES.items()},
        "samples": table,
        "summary": summary(table),
    }


def verdicts(result: dict[str, Any]) -> dict[str, bool]:
    """Each prediction of predictions.md, read at every level."""
    rows = [
        (int(n), {k: v[0] for k, v in s.items()}, {k: v[1] for k, v in s.items()}) for n, s in result["summary"].items()
    ]
    published = {k: v / UNIT for k, v in PUBLISHED.items()}

    def held(key: str) -> bool:
        return all(e[key]["held"] == e[key]["checked"] > 0 for e in result["exact"])

    def excluded(mean: float, error: float) -> bool:
        return all(abs(mean - value) > 3 * error for value in published.values())

    return {
        "X1": held("antilinear"),
        "X2": held("folded"),
        "X3": held("half_unit"),
        "C1": all(20 * sum(mu == 2 for mu in row) >= 19 * len(row) for row in result["commutant"].values()),
        "S1": all(abs(m["diii"] - published["symplectic"]) <= 0.012 for _, m, _ in rows),
        "S2": all(0.574 <= m["unit"] <= min(0.600, m["diii"] - 0.06) for _, m, _ in rows),
        "S3": all(excluded(m["unit"], e["unit"]) for _, m, e in rows),
        "S4": all(m["gauss_minus_gauss_1"] >= 0.025 for _, m, _ in rows),
        "S5": all(m["unit_on"] >= 0.65 and abs(m["unit_on"] - m["diii"]) <= 0.02 for _, m, _ in rows),
        "S6": all(
            abs(m["unit"] - m[f"nested_{n - 5}"]) <= 0.010
            and abs(m["gauss_all"] - m[f"nested_{n - 5}"]) <= 0.012
            and m["three_row"] >= m["unit"] + 0.03
            for n, m, _ in rows
        ),
        "S7": all(
            0.574 <= m["sector"] <= 0.605 and excluded(m["sector"], e["sector"]) and m["union"] <= 0.45
            for _, m, e in rows
        ),
        "S8": all(all(s["interlaced"]) for s in result["samples"].values()),
    }


def validate(result: dict[str, Any]) -> None:
    """Structure, the seed, the sample counts, ranges, and the derived fields recomputed from the stored samples."""
    require(result["schema"] == "cd-gram-level-spacing-v1", "schema")
    require(result["seed"] == {"draw": DRAW, "index": 0, "value": SEED}, "seed")
    require(result["sources"] == sources(), "sources")
    require([e["n"] for e in result["exact"]] == list(EXACT_LEVELS), "exact levels")
    for entry in result["exact"]:
        size = 1 << entry["n"]
        checked = [entry[k]["checked"] for k in ("antilinear", "folded", "half_unit")]
        require(entry["units"] == size - 2 and checked == [size - 2, size - 4, 2], "every unit is checked")
    require({int(n): len(v) for n, v in result["commutant"].items()} == COMMUTANT_SAMPLES, "commutant counts")
    require(all(mu >= 2 for v in result["commutant"].values() for mu in v), "I and J commute with every letter")
    require([int(n) for n in result["samples"]] == list(SAMPLES), "sample levels")
    names = {"unit", "unit_with_norm", "split", "sector", "union", "gauss", "gauss_1", "gauss_all"}
    names |= {"unit_on", "diii", "three_row", "interlaced"}
    for text, families in result["samples"].items():
        n = int(text)
        require(set(families) == names | {f"nested_{d}" for d in range(n - 3)}, "families")
        require(all(len(v) == SAMPLES[n] for v in families.values()), "sample counts")
        require(
            all(0 < v < UNIT for k, f in families.items() if k != "interlaced" for v in f), "a ratio lies in (0, 1)"
        )
    require(result["summary"] == summary(result["samples"]), "the summary follows from the samples")
    require(result["verdicts"] == verdicts(result), "the verdicts follow from the summary")


def serialize(result: dict[str, Any]) -> str:
    """Compact JSON with one line per list of samples."""
    text = json.dumps(result, indent=1, sort_keys=True, allow_nan=False)
    out: list[str] = []
    inside = False
    for line in text.split("\n"):
        stripped = line.strip()
        if inside:
            out[-1] += stripped if stripped[0] == "]" or out[-1].endswith("[") else " " + stripped
            inside = not stripped.startswith("]")
        else:
            out.append(line)
            inside = line.endswith("[") and stripped != '"exact": ['
    return "\n".join(out) + "\n"


def dense_levels(n: int, x: np.ndarray) -> np.ndarray:
    """The eigenvalues of A from the dense matrix of L_x, built from cd_core.cd_sign."""
    size = 1 << n
    left = np.zeros((size, size))
    for p in np.flatnonzero(x):
        for u in range(size):
            left[int(p) ^ u, u] += x[p] * cd_core.cd_sign(size, int(p), u)
    return np.asarray(np.linalg.eigvalsh(left.T @ left))


def self_test_item(item: tuple[str, int]) -> bool:
    """One independent control; every route it reads is rebuilt from another definition or is a mutant."""
    kind, n = item
    size = 1 << n
    x = np.random.default_rng(np.random.SeedSequence(SEED, spawn_key=(99, n))).standard_normal(size)
    if kind == "signs":
        table = sign_table(n)
        return all(int(table[a, b]) == cd_core.cd_sign(size, a, b) for a in range(size) for b in range(size))
    if kind == "levels":
        low = pair_levels(compressed(n, x)) + x[0] ** 2 + x[size >> 1] ** 2
        both = np.sort(np.repeat(np.append(low, x @ x), 4))
        return bool(np.abs(both - dense_levels(n, x)).max() < 1e-9 * (x @ x) * n)
    if kind == "fold":
        x[half_units(n, 1)] = 0.0
        levels = pair_levels(compressed(n, x))
        good = np.concatenate([pair_levels(compressed(n - 1, fold(n, x, s))) for s in (1, -1)])
        wrong = np.concatenate([pair_levels(compressed(n - 1, x[: size // 2] + s * x[size // 2 :])) for s in (1, -1)])
        return interlaces(levels, good) and not interlaces(levels, wrong)
    if kind == "mutant":
        rows = [exact_item((n, p, 1)) for p in exact_units(n)]
        return not all(row.get("folded", True) for row in rows)
    if kind == "half_units":
        for depth in range(1, n - 3):
            x[half_units(n, depth)] = 0.0
        parts, level = [x], n
        while level > 4:
            if any(part[half_units(level, 1)].any() for part in parts):
                return False
            parts, level = [fold(level, part, s) for part in parts for s in (1, -1)], level - 1
        return all(part.any() for part in parts)
    supports = {
        "commutant_matrix": [(1, 2), (1, 2, 4), (1, 2, 12), (3, 5, 10), (0, 8, 5), (1, 2, 4, 10, 15)],
        "commutant_group": [unit_support(n, i)[: 2 * n - i] for i in range(6)] + [(1, 2, 4), (1, 2, 5, 11)],
    }[kind]
    if kind == "commutant_matrix":
        return all(commutant_count(n, s) == fixed_space.commutant_dimension(n, s) for s in supports)
    return all(commutant_count(n, s) == group_dimension(n, s) for s in supports)


def group_dimension(n: int, support: tuple[int, ...]) -> int:
    """mu of the fixed-space record: 2^(-rho') times the sum of the squared class sizes."""
    route = fixed_space.group_route(n, support)
    return int(route["class_square_sum"]) >> int(route["rho_defect"])


def self_test() -> None:
    items = [("signs", 5), ("signs", 7), ("levels", 5), ("levels", 7), ("fold", 6), ("fold", 8), ("mutant", 4)]
    items += [("mutant", 5), ("half_units", 8), ("half_units", 10), ("commutant_matrix", 4), ("commutant_group", 5)]
    for item, passed in zip(items, parallel.ordered_map(self_test_item, items, 1), strict=True):
        require(passed, f"control {item[0]} at n = {item[1]}")
    even = np.arange(9, dtype=float)
    require(ratio(even) == 1.0, "equal gaps have ratio 1")
    require(abs(ratio(np.array([0.0, 1.0, 1.0, 3.0, 4.0])) - 0.5) < 1e-12, "a repeated level counts once")
    require(not interlaces(even[:4] + 0.5, even[4:7]), "levels below the merged spectrum fail")
    print("self-test passed")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    mode.add_argument("--self-test", action="store_true")
    arguments = parser.parse_args()
    if arguments.self_test:
        self_test()
        return
    result = build_result()
    result["verdicts"] = verdicts(result)
    validate(result)
    text = serialize(result)
    require(json.loads(text) == json.loads(json.dumps(result)), "the compact layout keeps every value")
    if arguments.out is not None:
        arguments.out.write_text(text, encoding="utf-8")
        return
    require(arguments.check.read_text(encoding="utf-8") == text, "the recomputed record differs from the file")
    print("record reproduced")


if __name__ == "__main__":
    main()
