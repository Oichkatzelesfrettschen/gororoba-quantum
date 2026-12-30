"""Mean and spread of a quadratic form over sign vectors: two-term operands, and the TESS offset tracks."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from itertools import combinations, product
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
import cd_core  # noqa: E402
from parallel import ordered_map  # noqa: E402

BINS = ROOT / "docs/evidence/tess-tglc-star-model/gls-bins"
FIELDS = ("tno2-19", "tno2-59", "tno2-73", "ed138-39", "ed138-66")
BLOCK = 14
NORM_DIMS = (8, 16, 32, 64, 128)


def signs(dim):
    return np.array([[cd_core.cd_sign(dim, p, q) for q in range(dim)] for p in range(dim)], dtype=np.int64)


def left(table, coefficients):
    """Matrix of x -> a x for a sparse integer operand {index: coefficient}."""
    dim = len(table)
    out = np.zeros((dim, dim), dtype=np.int64)
    k = np.arange(dim)
    for p, c in coefficients.items():
        out[p ^ k, k] += c * table[p]
    return out


def rank(matrix):
    """Exact rank by fraction-free elimination on Python integers."""
    rows = [[int(v) for v in r] for r in matrix]
    done, previous = 0, 1
    for c in range(len(rows)):
        pivot = next((r for r in range(done, len(rows)) if rows[r][c]), None)
        if pivot is None:
            continue
        rows[done], rows[pivot] = rows[pivot], rows[done]
        for r in range(done + 1, len(rows)):
            a, b = rows[done][c], rows[r][c]
            rows[r] = [(a * x - b * y) // previous for x, y in zip(rows[r], rows[done], strict=True)]
        previous = rows[done][c]
        done += 1
    return done


def walsh(dim):
    return np.array([[(-1) ** bin(i & j).count("1") for j in range(dim)] for i in range(dim)], dtype=np.int64)


def two_term_part(item):
    """Counts over both signs of e_i + s e_j for the pairs of one i."""
    dim, i = item
    table, h = signs(dim), walsh(dim)
    checked = failures = blind = nonzero = walsh_differs = 0
    enumerated = None
    if dim <= 16:
        enumerated = 1 - 2 * ((np.arange(2**dim)[:, None] >> np.arange(dim)) & 1)
    for j, s in product(range(i + 1, dim), (1, -1)):
        lmat = left(table, {i: 1, j: s})
        off = lmat.T @ lmat - 2 * np.eye(dim, dtype=np.int64)
        nullity = dim - rank(lmat)
        square = off @ off
        projection = np.array_equal(square, np.diag(np.diag(square))) and set(np.diag(square)) <= {0, 4}
        good = projection and np.trace(off) == 0 and np.trace(square) == 8 * nullity
        if enumerated is not None:
            values = ((enumerated @ lmat.T) ** 2).sum(axis=1)
            good &= bool(values.mean() == 2 * dim and values.var() == 16 * nullity)
        spread = np.var(((h @ lmat.T) ** 2).sum(axis=1))
        checked += 1
        failures += not good
        nonzero += nullity > 0
        walsh_differs += bool(nullity > 0 and spread != 16 * nullity)
        blind += bool(nullity > 0 and spread == 0)
    return checked, int(failures), int(nonzero), walsh_differs, blind


def two_term(dim):
    parts = ordered_map(two_term_part, [(dim, i) for i in range(dim - 1)], min_items=1)
    checked, failures, nonzero, walsh_differs, blind = (sum(column) for column in zip(*parts, strict=True))
    return {
        "operands": checked,
        "failures": failures,
        "enumerated_all_sign_vectors": dim <= 16,
        "with_kernel": nonzero,
        "walsh_variance_differs_from_16N": walsh_differs,
        "walsh_variance_zero": blind,
    }


def random_table(dim):
    """Signs from digest bytes with row and column 0 positive, a table that is no Cayley-Dickson algebra."""
    raw = b"".join(hashlib.sha256(f"{dim}-{i}".encode()).digest() for i in range(dim * dim // 32 + 1))
    table = 1 - 2 * (np.frombuffer(raw, dtype=np.uint8)[: dim * dim] & 1).astype(np.int64).reshape(dim, dim)
    table[0], table[:, 0] = 1, 1
    return table


def norm_failures(item):
    """Walsh vectors h whose map a -> a h is no multiple of an isometry."""
    dim, table = item[0], item[1](item[0])
    k, failures = np.arange(dim), 0
    for h in walsh(dim):
        right = np.zeros((dim, dim), dtype=np.int64)
        for i in range(dim):
            right[i ^ k, i] = table[i] * h
        failures += not np.array_equal(right.T @ right, dim * np.eye(dim, dtype=np.int64))
    return failures


def cz_part(item):
    """Operands e_i + s e_j of one i whose mean or variance over all graph states differs from 2 dim and 16 N."""
    bits, i = item
    dim = 2**bits
    x = (np.arange(dim)[:, None] >> np.arange(bits)) & 1
    edges = np.array([x[:, p] * x[:, q] for p, q in combinations(range(bits), 2)])
    chosen = (np.arange(2 ** len(edges))[:, None] >> np.arange(len(edges))) & 1
    h, table = 1 - 2 * ((chosen @ edges) % 2), signs(dim)
    failures = 0
    for j, s in product(range(i + 1, dim), (1, -1)):
        lmat = left(table, {i: 1, j: s})
        values = ((h @ lmat.T) ** 2).sum(axis=1)
        failures += not (values.mean() == 2 * dim and values.var() == 16 * (dim - rank(lmat)))
    return len(h), 2 * (dim - 1 - i), failures


def cz_phases(bits):
    parts = ordered_map(cz_part, [(bits, i) for i in range(2**bits - 1)], min_items=1)
    return {"graph_states": parts[0][0], "operands": sum(p[1] for p in parts), "failures": sum(p[2] for p in parts)}


def variance_and_nullity(dim, operand):
    lmat = left(signs(dim), operand)
    gram = lmat.T @ lmat
    off = gram - np.diag(np.diag(gram))
    return {"variance": int(2 * (off**2).sum()), "nullity": dim - rank(lmat)}


def four_term():
    table, seen = signs(32), {}
    for support in ((1, 10, 18, 25), (1, 8, 18, 27)):
        for s in product((1, -1), repeat=3):
            lmat = left(table, dict(zip(support, (1, *s), strict=True)))
            gram = lmat.T @ lmat
            off = gram - np.diag(np.diag(gram))
            seen.setdefault(int(2 * (off**2).sum()), set()).add(32 - rank(lmat))
    return {str(v): sorted(n) for v, n in sorted(seen.items())}


def shares(u):
    u = u - np.nanmean(u, axis=0)
    total = np.mean(np.nansum(u, axis=1) ** 2)
    diagonal = np.mean(np.nansum(u**2, axis=1))
    return total, diagonal, 1 - diagonal / total


def within(u, days, limit):
    """Part of the scatter held by pairs of bins at most limit days apart."""
    u = np.nan_to_num(u - np.nanmean(u, axis=0))
    covariance = u.T @ u
    return round(float(covariance[np.abs(days[:, None] - days) <= limit].sum() / covariance.sum()), 2)


def tess(field):
    with np.load(BINS / f"{field}-gls.npz") as data:
        a, v, days = data["amplitudes"][1:85], data["variances"][1:85], data["time"]
    good = np.isfinite(a) & np.isfinite(v) & (v > 0)
    w = np.where(good, 1 / np.where(good, v, 1), 0)
    u = np.where(good, a * w, np.nan) / np.sqrt(w.sum(axis=1))[:, None]
    u = u[:, good.any(axis=0)]
    total, diagonal, share = shares(u)
    left_out = [shares(np.delete(u, slice(k, k + BLOCK), axis=0))[2] for k in range(0, 84, BLOCK)]
    n = len(left_out)
    error = np.sqrt((n - 1) / n * np.sum((np.array(left_out) - np.mean(left_out)) ** 2))
    return {
        "mean_snr": round(float(np.nansum(u, axis=1).mean()), 3),
        "rms_snr_about_the_common_part": round(float(np.sqrt(total)), 3),
        "rms_from_the_diagonal": round(float(np.sqrt(diagonal)), 3),
        "coherent_share": round(float(share), 3),
        "jackknife_error": round(float(error), 3),
        "part_within_days": {str(q): within(u, days[good.any(axis=0)], q) for q in (0.26, 0.5, 1, 2, 5)},
    }


def require(condition, message):
    if not condition:
        raise ValueError(message)


def self_test():
    """White noise of any variance reads near 0; one offset for each track reads near 1."""
    # Digest bytes give independent uniform values without a generator seed.
    raw = b"".join(hashlib.sha256(str(k).encode()).digest() for k in range(84 * 160 // 8))
    white = np.frombuffer(raw, dtype="<u4").reshape(84, 160) / 2**32 - 0.5
    white = white * (1 + 5 * (np.arange(160) % 7 == 0))
    offset = np.linspace(-3, 3, 84)[:, None]
    require(abs(shares(white)[2]) < 0.4, "white noise reads as coherent")
    require(shares(0.1 * white + offset)[2] > 0.95, "one offset for each track is missed")
    table = signs(16)
    table[1, 9] *= -1
    lmat = left(table, {1: 1, 10: 1})
    off = lmat.T @ lmat - 2 * np.eye(16, dtype=np.int64)
    require((np.trace(off @ off), 16 - rank(lmat)) != (32, 4), "a flipped sign of the table passes")
    print("self-test passed")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    norms = ordered_map(norm_failures, [(d, table) for table in (signs, random_table) for d in NORM_DIMS], min_items=1)
    record = {
        "two_term": {str(d): two_term(d) for d in (8, 16, 32, 64)},
        "four_term_nullities_by_variance": four_term(),
        "operands_outside_the_law": {
            "e1+e2+e3+e10 in 16": variance_and_nullity(16, {1: 1, 2: 1, 3: 1, 10: 1}),
            "e1+e10+e20+e31 in 32": variance_and_nullity(32, {1: 1, 10: 1, 20: 1, 31: 1}),
            "e1+2e10 in 16": variance_and_nullity(16, {1: 1, 10: 2}),
        },
        "walsh_vectors_without_the_norm_law": {
            str(d): {"cayley_dickson": plain, "random_table": random}
            for d, plain, random in zip(NORM_DIMS, norms[: len(NORM_DIMS)], norms[len(NORM_DIMS) :], strict=True)
        },
        "cz_phases": {"16": cz_phases(4), "32": cz_phases(5)},
        "tess": {f: tess(f) for f in FIELDS},
    }
    text = json.dumps(record, indent=1) + "\n"
    path = HERE / "result.json"
    if args.check:
        if path.read_text() != text:
            sys.exit("result.json differs from the replay")
        print("result.json reproduced")
    else:
        path.write_text(text)
        print(text)


if __name__ == "__main__":
    main()
