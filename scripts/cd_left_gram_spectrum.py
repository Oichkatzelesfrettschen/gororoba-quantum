"""Gram spectrum of Cayley-Dickson left multiplication: two-blade nullities and the free limit.

For the 2^n-dimensional algebra A_n (cd_core.cd_sign), L_i is left multiplication by e_i, L_a = sum a_i L_i and
M_a = L_a^T L_a. PREDICTIONS.md beside the record states each claim and its falsifier; this script tests them.

1. Two-blade spectra. P = L_i^T L_j pairs k with k ^ i ^ j, so M_a for a = (e_i +- e_j)/sqrt 2 has spectrum
   {0^r, 1^(d-2r), 2^r}, r the number of pairs on which P is a reflection; r = abs(S+(i, j))/2, and the nullities sum
   to S(d)/2 over the pairs. Checked structurally through d = 256 and by eigenvalues through d = 32.
2. Normality. L_a = a_0 I + A with A antisymmetric, so every eigenvalue of M_a has even multiplicity.
3. Exact third moment. E tr M_a^3 over the unit sphere is the Gaussian sixth moment divided by d (d + 2)(d + 4); the
   Gaussian moment is the sum over the 15 pairings of six positions of a signed trace, enumerated exactly. The same
   enumerator on the untwisted group algebra of (Z/2)^n must return 15 d^2/((d + 2)(d + 4)).
4. Sampled spectra of M_a at d = 16 to 1024 and of the group-algebra control: moments, the largest eigenvalue and the
   Kolmogorov distance to Marchenko-Pastur of ratio 1 and to the control's exact law.
"""

from __future__ import annotations

import argparse
import itertools
import json
import math
import os
import sys
from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Any

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_name, "1")

import numpy as np  # noqa: E402
from scipy.special import betainc  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
sys.path.insert(0, str(ROOT / "scripts"))
from cd_associator_defect_census import sign_array  # noqa: E402

import parallel  # noqa: E402
from cd_core import cd_sign  # noqa: E402

# ANU QRNG value at index 25 of docs/evidence/anu_qrng/draw-2026-11-30T214535Z.json, allocated in
# docs/evidence/qrng_seeds/allocations.json.
SEED = 34530
RECORD = ROOT / "docs" / "evidence" / "cd-left-gram-spectrum" / "record.json"
BLADE_DIMS = (8, 16, 32, 64, 128, 256)
EIGEN_BLADE_MAX = 32
EXACT_DIMS = (1, 2, 4, 8, 16, 32, 64, 128, 256)
FOURTH_DIMS = (1, 2, 4, 8, 16, 32, 64)
SAMPLE_DIMS = (16, 32, 64, 128, 256, 512, 1024)
SAMPLES = {16: 256, 32: 256, 64: 256, 128: 256, 256: 256, 512: 128, 1024: 64}
EDGE_SAMPLES = {2048: 16, 4096: 8}
# The core gate recomputes the parts at or below these dimensions, each part with its own limit, and compares them with
# the record; --replay-full recomputes everything (about 19 minutes on a loaded 32-thread host).
GATE = {
    "two_blade": 64,
    "third": 128,
    "third_control": 32,
    "fourth": 16,
    "fourth_control": 16,
    "sampled": 128,
    "sign_map": 128,
}
SIGN_DIMS = (2, 4, 8, 16, 32, 64, 128, 256, 512, 1024, 2048, 4096)
FULL_SIGN_MAX = 256
SIGN_SAMPLES = 65536
Z_LIMIT = 4.0
TOL = 1e-9


def pairings(order: int) -> tuple[tuple[int, ...], ...]:
    """The pairings of 2 * order positions, each labeled by first occurrence (0, then 1, ...)."""
    labels = list(range(order))
    return tuple(
        pairing
        for pairing in itertools.product(labels, repeat=2 * order)
        if all(pairing.count(v) == 2 for v in labels) and list(dict.fromkeys(pairing)) == labels
    )


PAIRINGS = {3: pairings(3), 4: pairings(4)}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


@cache
def table_for(dim: int, twisted: bool = True) -> np.ndarray:
    """table[p, q] = cd_sign(dim, p, q); sign_map() checks the map against cd_core. The untwisted table is all +1."""
    if not twisted:
        return np.ones((dim, dim), dtype=np.int8)
    idx = np.arange(dim)
    return sign_array(dim, idx[:, None], idx[None, :]).astype(np.int8)


def sign_map_item(dim: int) -> dict[str, Any]:
    """Compare sign_array with cd_core.cd_sign: every entry through FULL_SIGN_MAX, SIGN_SAMPLES seeded entries above."""
    table = table_for(dim)
    if dim <= FULL_SIGN_MAX:
        entries = [(p, q) for p in range(dim) for q in range(dim)]
    else:
        rng = np.random.default_rng(np.random.SeedSequence(SEED, spawn_key=(1000 + dim,)))
        entries = [(int(p), int(q)) for p, q in rng.integers(0, dim, size=(SIGN_SAMPLES, 2))]
    for p, q in entries:
        require(int(table[p, q]) == cd_sign(dim, p, q), f"sign_array differs from cd_sign at {dim}, {p}, {q}")
    return {"dim": dim, "entries_checked": len(entries), "exhaustive": dim <= FULL_SIGN_MAX}


def left_matrix(table: np.ndarray, a: np.ndarray) -> np.ndarray:
    """L_a[m, q] = a_(m^q) table[m^q, q]."""
    dim = table.shape[0]
    m = np.arange(dim)[:, None]
    q = np.arange(dim)[None, :]
    return a[m ^ q] * table[m ^ q, q]


@cache
def basis_left_matrices(dim: int) -> tuple[np.ndarray, ...]:
    eye = np.eye(dim)
    table = table_for(dim)
    return tuple(left_matrix(table, eye[i]) for i in range(dim))


def oracle_item(item: tuple[int, tuple[int, ...], bool, int]) -> float:
    """Sum of tr over the dense words of one pairing whose first label is fixed; the transposes sit at the even
    positions when transposed is set, and nowhere otherwise."""
    dim, pairing, transposed, first = item
    left = basis_left_matrices(dim)
    total = 0.0
    for rest in itertools.product(range(dim), repeat=max(pairing)):
        labels = (first, *rest)
        word = np.eye(dim)
        for pos, label in enumerate(pairing):
            mat = left[labels[label]]
            word = word @ (mat.T if transposed and pos % 2 == 0 else mat)
        total += float(np.trace(word))
    return total


def dense_oracle(dim: int, transposed: bool) -> int:
    """The Gaussian sixth moment sum over the 15 pairings by dense matrix words, an oracle for exact_moments."""
    items = [(dim, pairing, transposed, first) for pairing in PAIRINGS[3] for first in range(dim)]
    return round(sum(parallel.ordered_map(oracle_item, items)))


def unit(rng: np.random.Generator, dim: int) -> np.ndarray:
    x = rng.standard_normal(dim)
    return x / np.linalg.norm(x)


def sector_size(table: np.ndarray, i: int, j: int) -> int:
    """abs(S+(i, j)): indices k at which the diagonal sign of (L_i L_j)^2 is +1."""
    k = np.arange(table.shape[0])
    s = table[j, k].astype(np.int64) * table[i, j ^ k]
    return int(np.count_nonzero(s * s[k ^ i ^ j] == 1))


def reflection_pairs(table: np.ndarray, i: int, j: int) -> int:
    """Pairs {k, k ^ i ^ j} on which P = L_i^T L_j is a reflection (x y = +1); L_i^T e_y = table[i, i ^ y] e_(i ^ y)."""
    k = np.arange(table.shape[0])
    sigma = table[j, k].astype(np.int64) * table[i, i ^ j ^ k]
    return int(np.count_nonzero(sigma * sigma[k ^ i ^ j] == 1)) // 2


def blade_item(dim: int) -> dict[str, Any]:
    """Two-blade nullities at one dimension; eigenvalues of M_a for both signs through EIGEN_BLADE_MAX."""
    table = table_for(dim)
    histogram: dict[int, int] = {}
    total = 0
    basis = np.eye(dim)
    for i in range(1, dim):
        for j in range(i + 1, dim):
            r = reflection_pairs(table, i, j)
            require(2 * r == sector_size(table, i, j), f"r != abs(S+)/2 at {dim}, ({i}, {j})")
            histogram[r] = histogram.get(r, 0) + 1
            total += r
            if dim <= EIGEN_BLADE_MAX:
                expected = np.sort(np.concatenate([np.zeros(r), np.ones(dim - 2 * r), 2 * np.ones(r)]))
                for s in (1.0, -1.0):
                    a = (basis[i] + s * basis[j]) / math.sqrt(2)
                    left = left_matrix(table, a)
                    got = np.linalg.eigvalsh(left.T @ left)
                    require(
                        float(np.max(np.abs(got - expected))) < TOL, f"two-blade spectrum at {dim}, ({i}, {j}, {s})"
                    )
    closed = (dim - 2) * (dim - 4) * (dim - 8) // 8 if dim >= 8 else 0
    require(total == closed, f"two-blade nullities sum to {total}, not S(d)/2 = {closed}, at {dim}")
    return {"dim": dim, "nullity_sum": total, "nullity_histogram": {str(k): v for k, v in sorted(histogram.items())}}


def pairing_item(item: tuple[int, bool, int, int, int]) -> int:
    """Signed trace of L_(i1)^T L_(i2) ... L_(i(2k-1))^T L_(i(2k)) summed over the free indices of one pairing, with
    the first free index fixed to u and the others and the trace index vectorized."""
    dim, twisted, order, pairing_index, u = item
    table = table_for(dim, twisted)
    pairing = PAIRINGS[order][pairing_index]
    span = np.arange(dim, dtype=np.int16)
    shape = (dim,) * order

    def axis(position: int) -> np.ndarray:
        return span.reshape(tuple(dim if a == position else 1 for a in range(order)))

    variables: tuple[Any, ...] = (np.int16(u), *(axis(v - 1) for v in range(1, order)))
    start = np.broadcast_to(axis(order - 1), shape)
    cur = start.copy()
    sign = np.ones(shape, dtype=np.int8)
    for position in range(2 * order - 1, -1, -1):
        index = variables[pairing[position]]
        # Even positions hold L^T: L_i^T e_y = table[i, i ^ y] e_(i ^ y); odd ones L_i e_y = table[i, y] e_(i ^ y).
        sign *= table[index, index ^ cur] if position % 2 == 0 else table[index, cur]
        cur = index ^ cur
    require(bool(np.array_equal(cur, start)), "a pairing moved the index")
    return int(sign.sum(dtype=np.int64))


def rising(dim: int, order: int) -> int:
    """d (d + 2) ... (d + 2 order - 2), the Gaussian moment of abs(g)^(2 order)."""
    return math.prod(dim + 2 * m for m in range(order))


def control_moment(dim: int, order: int) -> Fraction:
    """(2k - 1)!! d^(k - 1) / ((d + 2) ... (d + 2k - 2)): the moments of d u^2, u a sphere coordinate."""
    return Fraction(math.prod(range(1, 2 * order, 2)) * dim ** (order - 1), rising(dim, order) // dim)


def exact_moments(dims: tuple[int, ...], twisted: bool, order: int) -> list[dict[str, Any]]:
    """Exact m_k(d) = E tr M_a^k / d over the unit sphere, from the pairings of 2k positions."""
    count = len(PAIRINGS[order])
    items = [(dim, twisted, order, p, u) for dim in dims for p in range(count) for u in range(dim)]
    traces = parallel.ordered_map(pairing_item, items)
    rows = []
    for dim in dims:
        gaussian = sum(t for item, t in zip(items, traces, strict=True) if item[0] == dim)
        moment = Fraction(gaussian, dim * rising(dim, order))
        if not twisted:
            require(moment == control_moment(dim, order), f"control m_{order} at {dim}: {moment}")
        elif dim <= 8:
            require(moment == 1, f"Clifford regime m_{order} at {dim}: {moment}")
        row: dict[str, Any] = {
            "dim": dim,
            "gaussian_moment": gaussian,
            "moment": str(moment),
            "moment_float": float(moment),
        }
        if twisted and order == 4:
            part = sum(
                t
                for item, t in zip(items, traces, strict=True)
                if item[0] == dim and crossing(PAIRINGS[order][item[3]])
            )
            row["crossing_part"] = str(Fraction(part, dim * rising(dim, order)))
            row["noncrossing_part"] = str(moment - Fraction(part, dim * rising(dim, order)))
        rows.append(row)
    return rows


def closed_m3(dim: int) -> Fraction:
    """Stage two: G(d) = 5 d^4 - 54 d^3 + 288 d^2 - 480 d + 256 over d^2 (d + 2)(d + 4)."""
    return Fraction(5 * dim**4 - 54 * dim**3 + 288 * dim**2 - 480 * dim + 256, dim * dim * (dim + 2) * (dim + 4))


def free_cumulant(order: int, dim: int) -> Fraction:
    """Hypothesis H4 for order >= 2: prod (d - 2^j), j = 1..k+1, over d^2 (d + 2) ... (d + 2k - 2); r_1 = 1."""
    if order == 1:
        return Fraction(1)
    top = math.prod(dim - 2**j for j in range(1, order + 2))
    return Fraction(top, dim * dim * math.prod(dim + 2 * m for m in range(1, order)))


def h4_m4(dim: int) -> Fraction:
    """m_4 = r_4 + 4 r_1 r_3 + 2 r_2^2 + 6 r_1^2 r_2 + r_1^4 over the non-crossing partitions of four points."""
    r2, r3, r4 = (free_cumulant(k, dim) for k in (2, 3, 4))
    return r4 + 4 * r3 + 2 * r2 * r2 + 6 * r2 + 1


def mp_cdf(x: np.ndarray) -> np.ndarray:
    """Marchenko-Pastur of ratio 1: F(x) = (2/pi)(theta + sin theta cos theta), theta = arcsin(sqrt(x)/2)."""
    theta = np.arcsin(np.sqrt(np.clip(x, 0.0, 4.0)) / 2.0)
    return (2.0 / np.pi) * (theta + np.sin(theta) * np.cos(theta))


def control_cdf(x: np.ndarray, dim: int) -> np.ndarray:
    """The control's exact law: lambda = d u^2, u a coordinate of the uniform sphere, u^2 ~ Beta(1/2, (d - 1)/2)."""
    return np.asarray(betainc(0.5, (dim - 1) / 2.0, np.clip(x / dim, 0.0, 1.0)))


def kolmogorov(values: np.ndarray, cdf: np.ndarray) -> float:
    return kolmogorov_at(values, cdf)[0]


def kolmogorov_at(values: np.ndarray, cdf: np.ndarray) -> tuple[float, float]:
    """The Kolmogorov distance of sorted values from a cdf evaluated at them, and the value where it occurs."""
    n = values.size
    upper = np.arange(1, n + 1) / n - cdf
    lower = cdf - np.arange(n) / n
    i, j = int(upper.argmax()), int(lower.argmax())
    return (float(upper[i]), float(values[i])) if upper[i] >= lower[j] else (float(lower[j]), float(values[j]))


def spectrum_item(item: tuple[int, bool, np.random.SeedSequence]) -> np.ndarray:
    dim, twisted, seq = item
    left = left_matrix(table_for(dim, twisted), unit(np.random.default_rng(seq), dim))
    return np.linalg.eigvalsh(left.T @ left)


def moment_stats(values: np.ndarray) -> dict[str, float]:
    return {"mean": float(values.mean()), "se": float(values.std(ddof=1) / math.sqrt(values.size))}


def crossing(pairing: tuple[int, ...]) -> bool:
    """True when two pairs interleave: positions a < c < b < d with (a, b) and (c, d) paired."""
    spans = [tuple(i for i, v in enumerate(pairing) if v == label) for label in range(max(pairing) + 1)]
    return any(a < c < b < d for a, b in spans for c, d in spans)


def sampled(
    root: np.random.SeedSequence, exact_cd: dict[int, Fraction], exact4: dict[int, Fraction], limit: int | None
) -> list[dict[str, Any]]:
    """Spectra of M_a and of the control at each dimension, every sample on its own seed; the seeds are spawned for
    every dimension, so a gate run below limit draws the same samples as the full run."""
    every = [(dim, twisted) for dim in SAMPLE_DIMS for twisted in (True, False)]
    branches = dict(zip(every, root.spawn(len(every)), strict=True))
    keys = [key for key in every if limit is None or key[0] <= limit]
    items = [(dim, twisted, seq) for dim, twisted in keys for seq in branches[(dim, twisted)].spawn(SAMPLES[dim])]
    spectra = parallel.ordered_map(spectrum_item, items)
    rows = []
    for dim, twisted in keys:
        lam = np.array([s for (d, t, _), s in zip(items, spectra, strict=True) if d == dim and t == twisted])
        per = {k: (lam**k).mean(axis=1) for k in (2, 3, 4)}
        gaps = np.abs(lam[:, 0::2] - lam[:, 1::2]).max()
        quads = np.abs(lam[:, 0::4] - lam[:, 3::4]).max()
        row: dict[str, Any] = {
            "dim": dim,
            "algebra": "cayley-dickson" if twisted else "untwisted group algebra",
            "samples": SAMPLES[dim],
            "m2": moment_stats(per[2]),
            "m3": moment_stats(per[3]),
            "m4": moment_stats(per[4]),
            "lambda_max": moment_stats(lam.max(axis=1)),
            "lambda_min": moment_stats(lam.min(axis=1)),
            "max_pair_gap": float(gaps),
        }
        pooled = np.sort(lam.ravel())
        row["ks_marchenko_pastur"], row["ks_marchenko_pastur_at"] = kolmogorov_at(pooled, mp_cdf(pooled))
        row["ks_control_law"] = kolmogorov(pooled, control_cdf(pooled, dim))
        if twisted:
            require(float(gaps) < TOL, f"an eigenvalue of odd multiplicity at {dim}: gap {gaps}")
            row["max_quad_gap"] = float(quads)
            exact2 = 1 + Fraction((dim - 2) * (dim - 4) * (dim - 8), dim * dim * (dim + 2))
            z2 = (per[2].mean() - float(exact2)) / row["m2"]["se"]
            require(abs(z2) <= Z_LIMIT, f"m_2 at {dim}: z {z2}")
            row["z_m2"] = z2
            if dim in exact_cd:
                row["z_m3_exact"] = (per[3].mean() - float(exact_cd[dim])) / row["m3"]["se"]
            row["z_m3_closed_form"] = (per[3].mean() - float(closed_m3(dim))) / row["m3"]["se"]
            row["z_m4_h4"] = (per[4].mean() - float(h4_m4(dim))) / row["m4"]["se"]
            if dim in exact4:
                row["z_m4_exact"] = (per[4].mean() - float(exact4[dim])) / row["m4"]["se"]
            if dim == 16:
                # BCDI Corollary 7.3: at d = 16 the spectrum is symmetric about 1, so every odd central moment is 0.
                odd = float(np.abs(((lam - 1.0) ** 3).sum(axis=1)).max())
                require(odd < TOL, f"odd central moment {odd} at d = 16")
                row["max_abs_odd_central_moment"] = odd
        else:
            exact = {
                2: Fraction(3 * dim, dim + 2),
                3: Fraction(15 * dim**2, (dim + 2) * (dim + 4)),
                4: Fraction(105 * dim**3, (dim + 2) * (dim + 4) * (dim + 6)),
            }
            for k, value in exact.items():
                z = (per[k].mean() - float(value)) / row[f"m{k}"]["se"]
                require(abs(z) <= Z_LIMIT, f"control m_{k} at {dim}: z {z}")
                row[f"z_m{k}"] = z
        rows.append(row)
    return rows


EDGE_KEYS = ("lambda_max", "above_4", "top_block_spread", "gap_below_top_block", "m4")


def edge_item(item: tuple[int, np.random.SeedSequence]) -> dict[str, float]:
    """The top of one spectrum: lambda_max, the eigenvalues above the Marchenko-Pastur edge 4, the spread of the top
    block of four (BCDI Proposition 3.20: every eigenspace has dimension a multiple of 4), the gap from that block to
    the next eigenvalue, and the fourth moment."""
    dim, seq = item
    lam = spectrum_item((dim, True, seq))[::-1]
    return {
        "lambda_max": float(lam[0]),
        "above_4": float(np.count_nonzero(lam > 4.0)),
        "top_block_spread": float(lam[0] - lam[3]),
        "gap_below_top_block": float(lam[0] - lam[4]),
        "m4": float((lam**4).mean()),
    }


def edge(root: np.random.SeedSequence) -> list[dict[str, Any]]:
    """Stage four: the top of the spectrum at d = 2048 and 4096, each sample on its own seed."""
    items = [
        (dim, seq)
        for dim, branch in zip(EDGE_SAMPLES, root.spawn(len(EDGE_SAMPLES)), strict=True)
        for seq in branch.spawn(EDGE_SAMPLES[dim])
    ]
    tops = parallel.ordered_map(edge_item, items, min_items=1)
    rows = []
    for dim in EDGE_SAMPLES:
        mine = [top for (d, _), top in zip(items, tops, strict=True) if d == dim]
        row: dict[str, Any] = {"dim": dim, "samples": EDGE_SAMPLES[dim]}
        for key in EDGE_KEYS:
            row[key] = moment_stats(np.array([top[key] for top in mine]))
        rows.append(row)
    return rows


def verdicts(record: dict[str, Any]) -> dict[str, Any]:
    """The predictions of PREDICTIONS.md read against the record; a failed prediction is a finding, not an error."""
    exact = {row["dim"]: Fraction(row["moment"]) for row in record["third_moment_exact"]}
    fourth = {row["dim"]: Fraction(row["moment"]) for row in record["fourth_moment_exact"]}
    cd = {row["dim"]: row for row in record["sampled"] if row["algebra"] == "cayley-dickson"}
    ctl = {row["dim"]: row for row in record["sampled"] if row["algebra"] != "cayley-dickson"}
    increasing = [exact[d] for d in sorted(exact) if d >= 8]
    top = cd[max(cd)]
    return {
        "T4_m3_16_is_15_8": exact.get(16) == Fraction(15, 8),
        "T4_symmetric_at_16": cd[16]["max_abs_odd_central_moment"] < TOL,
        "F1_increasing_below_5": all(x < y for x, y in itertools.pairwise(increasing))
        and all(x < 5 for x in increasing),
        "F1_exact_matches_sample": all(abs(cd[d]["z_m3_exact"]) <= Z_LIMIT for d in cd if "z_m3_exact" in cd[d]),
        "F2_m3_1024": 4.7 <= top["m3"]["mean"] <= 5.1,
        "F2_m4_1024": 12.8 <= top["m4"]["mean"] <= 14.2,
        "F2_lambda_max_1024": 3.8 <= top["lambda_max"]["mean"] <= 4.2,
        "F2_ks_1024": top["ks_marchenko_pastur"] < 0.02,
        "F3_control_far_from_mp": ctl[max(ctl)]["ks_marchenko_pastur"] > 0.1,
        "F3_control_near_its_law": ctl[max(ctl)]["ks_control_law"] < 0.02,
        "stage2_m3_256": exact.get(256) == Fraction(5361359, 1144832),
        "stage2_closed_form_every_enumerated_d": all(exact[d] == closed_m3(d) for d in exact),
        "stage3_h4_every_enumerated_d": all(fourth[d] == h4_m4(d) for d in fourth),
        "stage3_h4_sampled": all(abs(cd[d]["z_m4_h4"]) <= Z_LIMIT for d in cd),
        "stage4_e1_rises_past_1024": record["edge"][0]["lambda_max"]["mean"] > cd[1024]["lambda_max"]["mean"],
        "stage4_e1_rises_to_4096": record["edge"][1]["lambda_max"]["mean"] > record["edge"][0]["lambda_max"]["mean"],
        "stage5_r2_sign_map": [row["dim"] for row in record["sign_map"]] == list(SIGN_DIMS),
        "stage5_r3_fourfold": all(cd[d]["max_quad_gap"] < TOL for d in cd),
        "stage5_e2_m4_edge": all(13.3 < row["m4"]["mean"] < 14.5 for row in record["edge"]),
        "stage5_e3_crossing_falls": all(
            abs(Fraction(x["crossing_part"])) > abs(Fraction(y["crossing_part"]))
            for x, y in itertools.pairwise([row for row in record["fourth_moment_exact"] if row["dim"] >= 16])
        ),
        "stage5_e4_isolated_top_block": all(
            row["gap_below_top_block"]["mean"] > 0.05 and row["top_block_spread"]["mean"] < TOL
            for row in record["edge"]
        ),
    }


def build(full: bool = True) -> dict[str, Any]:
    """The whole record, or with full False the parts at or below GATE, which the core gate compares."""

    def upto(dims: tuple[int, ...], key: str) -> tuple[int, ...]:
        return dims if full else tuple(d for d in dims if d <= GATE[key])

    blades = parallel.ordered_map(blade_item, list(upto(BLADE_DIMS, "two_blade")), min_items=1)
    blade16 = next(row for row in blades if row["dim"] == 16)
    require(blade16["nullity_histogram"] == {"0": 63, "4": 42}, f"sedenion two-blades: {blade16['nullity_histogram']}")
    require(reflection_pairs(table_for(32), 1, 10) == 8, "null(e_1 + e_10) != 8 at d = 32")
    exact = exact_moments(upto(EXACT_DIMS, "third"), twisted=True, order=3)
    record: dict[str, Any] = {
        "seed": SEED,
        "two_blade": blades,
        "third_moment_exact": exact,
        "third_moment_control": exact_moments(
            upto(tuple(d for d in EXACT_DIMS if d <= 64), "third_control"), twisted=False, order=3
        ),
        "fourth_moment_exact": exact_moments(upto(FOURTH_DIMS, "fourth"), twisted=True, order=4),
        "fourth_moment_control": exact_moments(
            upto(tuple(d for d in FOURTH_DIMS if d <= 32), "fourth_control"), twisted=False, order=4
        ),
    }
    exact_cd = {row["dim"]: Fraction(row["moment"]) for row in exact}
    exact4 = {row["dim"]: Fraction(row["moment"]) for row in record["fourth_moment_exact"]}
    record["sampled"] = sampled(np.random.SeedSequence(SEED), exact_cd, exact4, None if full else GATE["sampled"])
    record["sign_map"] = parallel.ordered_map(sign_map_item, list(upto(SIGN_DIMS, "sign_map")), min_items=1)
    if full:
        # The child after the 2 * len(SAMPLE_DIMS) branches that sampled() spawns from the same seed.
        record["edge"] = edge(np.random.SeedSequence(SEED, spawn_key=(2 * len(SAMPLE_DIMS),)))
        record["verdicts"] = verdicts(record)
    return record


def gate_view(record: dict[str, Any]) -> dict[str, Any]:
    """The parts of a full record that build(full=False) recomputes."""
    limits = {
        "two_blade": GATE["two_blade"],
        "third_moment_exact": GATE["third"],
        "third_moment_control": GATE["third_control"],
        "fourth_moment_exact": GATE["fourth"],
        "fourth_moment_control": GATE["fourth_control"],
        "sampled": GATE["sampled"],
        "sign_map": GATE["sign_map"],
    }
    view: dict[str, Any] = {"seed": record["seed"]}
    for key, limit in limits.items():
        view[key] = [row for row in record[key] if row["dim"] <= limit]
    # A sampled row carries its z against an exact moment only where that moment is enumerated, and the gate
    # enumerates fewer dimensions than the full run.
    for z_key, limit in (("z_m3_exact", GATE["third"]), ("z_m4_exact", GATE["fourth"])):
        view["sampled"] = [
            {k: v for k, v in row.items() if k != z_key or row["dim"] <= limit} for row in view["sampled"]
        ]
    return view


def self_test() -> None:
    require(len(PAIRINGS[3]) == 15 and len(PAIRINGS[4]) == 105, "pairings of six and eight positions")
    require(sum(not crossing(p) for p in PAIRINGS[4]) == 14, "noncrossing pairings of eight positions")
    require(sign_map_item(32)["entries_checked"] == 1024, "sign map at 32")
    table = table_for(16)
    require(reflection_pairs(table, 1, 10) == 4 and sector_size(table, 1, 10) == 8, "assessor (1, 10) at 16")
    bad = table.copy()
    bad[10, 3] = -bad[10, 3]
    require(reflection_pairs(bad, 1, 10) != 4 or sector_size(bad, 1, 10) != 8, "a flipped sign went undetected")
    for dim in (2, 4, 8):
        rows = exact_moments((dim,), twisted=True, order=3)
        require(Fraction(rows[0]["moment"]) == 1, f"Clifford m_3 at {dim}")
    require(exact_moments((16,), twisted=False, order=3)[0]["moment"] == str(control_moment(16, 3)), "control m_3")
    require(h4_m4(16) == Fraction(841, 288) and closed_m3(16) == Fraction(15, 8), "stage predictions at 16")
    require(abs(float(mp_cdf(np.array([4.0]))[0]) - 1.0) < 1e-15, "Marchenko-Pastur cdf at the edge")


def rounded(value: Any) -> Any:
    if isinstance(value, float):
        return float(f"{value:.9g}")
    if isinstance(value, dict):
        return {k: rounded(v) for k, v in value.items()}
    if isinstance(value, list):
        return [rounded(v) for v in value]
    return value


def dump(record: dict[str, Any]) -> str:
    return json.dumps(rounded(record), indent=1, sort_keys=True) + "\n"


def compare(new: Any, old: Any, path: str = "") -> None:
    if isinstance(new, dict):
        require(isinstance(old, dict) and new.keys() == old.keys(), f"keys differ at {path}")
        for key in new:
            compare(new[key], old[key], f"{path}.{key}")
    elif isinstance(new, list):
        require(isinstance(old, list) and len(new) == len(old), f"length differs at {path}")
        for i, (x, y) in enumerate(zip(new, old, strict=True)):
            compare(x, y, f"{path}[{i}]")
    elif isinstance(new, bool) or isinstance(old, bool):
        require(type(new) is type(old) and new == old, f"value differs at {path}: {new!r} vs {old!r}")
    elif isinstance(new, float) and isinstance(old, (int, float)):
        require(abs(new - old) <= 1e-6 * max(1.0, abs(old)), f"value differs at {path}: {new} vs {old}")
    else:
        require(new == old, f"value differs at {path}: {new!r} vs {old!r}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path, help="write the record")
    mode.add_argument("--check", type=Path, nargs="?", const=RECORD, help="recompute the gate parts and compare")
    mode.add_argument("--replay-full", type=Path, nargs="?", const=RECORD, help="recompute everything and compare")
    mode.add_argument("--self-test", action="store_true", help="pairings, a known assessor and a known-bad table")
    mode.add_argument("--stage-one", type=int, metavar="DIM", help="print exact m_3 through DIM and write nothing")
    args = parser.parse_args(argv)
    self_test()
    if args.self_test:
        print("self-test passed")
        return 0
    if args.stage_one:
        for row in exact_moments(tuple(d for d in EXACT_DIMS if d <= args.stage_one), twisted=True, order=3):
            print(row["dim"], row["gaussian_moment"], row["moment"], row["moment_float"])
        return 0
    if args.check:
        stored = json.loads(args.check.read_text(encoding="utf-8"))
        require(verdicts(stored) == stored["verdicts"], "the stored verdicts differ from the stored values")
        compare(json.loads(dump(build(full=False))), gate_view(stored))
        print(f"{args.check} replays at or below the gate dimensions")
        return 0
    record = json.loads(dump(build()))
    if args.out:
        args.out.write_text(dump(record), encoding="utf-8")
        print(f"wrote {args.out}")
        return 0
    compare(record, json.loads(args.replay_full.read_text(encoding="utf-8")))
    print(f"{args.replay_full} replays in full")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
