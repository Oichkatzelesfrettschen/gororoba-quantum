"""Kernel dimensions read by a vote per label, and the alignment sets of basis pairs (exploratory).

The ideal law of an operand's circuit gives each value x of the five data bits one selector value f(x). The kernel
dimension counts those values, so a majority vote of the selector for each x reads it without the ideal signs.
``jobs`` votes over every collected job of the kernel maps, ``echo_frames_job`` over the job of 2026-12-26. ``pairs``
decides, for every pair e_i, e_j of A_4 to A_8, whether the alignment set on the n - 1 bits is an affine image of the
initial segment {x < N}. The sign of the second unit cancels. The record holds integers; the wire correlation
alone passes through floats before it is rounded.

Usage: "$PYTHON" docs/evidence/a5-kernel-sign-decode/sign_decode.py [--out FILE | --check FILE | --self-test]
"""

from __future__ import annotations

import argparse
import collections
import functools
import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
import cd_core  # noqa: E402

Array = np.ndarray[Any, np.dtype[Any]]
LABELS = 32
LEVELS = (4, 5, 6, 7, 8)
# The jobs collected before this script. A later job is fresh evidence and joins none of these counts.
RUNS = (
    "2026-11-06T183538.809814Z",
    "2026-11-28T053047.595383Z",
    "2026-11-29T184307.452373Z",
    "2026-11-29T184443.771480Z",
    "2026-11-29T184621.210235Z",
    "2026-11-30T013833.990255Z",
    "2026-11-30T014017.250890Z",
    "2026-11-30T014308.566921Z",
    "2026-11-30T190654.033086Z",
    "2026-11-30T190902.960695Z",
    "2026-11-30T191025.779596Z",
    "2026-11-30T191214.401663Z",
    "2026-11-30T191420.408613Z",
    "2026-11-30T191603.857846Z",
)
KINGSTON = ROOT / "results/live/2026-12-26T055754.280399Z"


def votes(plus: Array, minus: Array) -> tuple[Array, Array]:
    """Selector 0 beats selector 1, for each label, in the plus and in the minus arm."""
    return plus[:LABELS] > plus[LABELS:], minus[:LABELS] > minus[LABELS:]


def quarters(plus: Array, minus: Array) -> int:
    """Twice the kernel dimension, 32 times the difference of the two shares of selector 0."""
    return int(plus.sum()) - int(minus.sum())


def jobs() -> list[dict[str, Any]]:
    out = []
    for run in RUNS:
        path = ROOT / "results/live" / run / "collect.json"
        record = json.loads((path.parent / "record.json").read_text(encoding="utf-8"))
        group = record["groups"][0]
        measured = json.loads(path.read_text(encoding="utf-8"))[1]["measured"]
        ideal = {m["name"]: np.array([float(v) for v in m["ideal"]]) for m in group["members"]}
        for name in sorted(n.removesuffix("_plus") for n in measured if n.endswith("_plus")):
            arms = [f"{name}_plus", f"{name}_minus"]
            if arms[1] not in measured or ideal[arms[0]].size != 2 * LABELS:
                continue
            exact = votes(ideal[arms[0]], ideal[arms[1]])
            found = [np.atleast_2d(np.array(measured[a], dtype=float)) for a in arms]
            pooled = votes(found[0].mean(0), found[1].mean(0))
            each = [quarters(*votes(p, m)) for p, m in zip(*found, strict=True)]
            twice = quarters(*exact)
            out.append(
                {
                    "run": path.parent.name,
                    "backend": group["backend"],
                    "operand": name.split("_", 1)[1],
                    "twice_exact": twice,
                    "twice_pooled": quarters(*pooled),
                    "wrong_votes_of_64": int(sum((p != e).sum() for p, e in zip(pooled, exact, strict=True))),
                    "placements_exact": sum(e == twice for e in each),
                    "placements": len(each),
                }
            )
    return out


def forms() -> dict[str, list[str]]:
    """The two sets of circuits of the job: four fixed copies and eight random frames."""
    return {"fixed": [f"c{n}" for n in range(4)], "frames": [f"f{n}" for n in range(8)]}


def echo_frames_job() -> dict[str, Any]:
    """The vote on the job of 2026-12-26 for every placement, and the correlation of wires on different placements.

    The last character of a shot is the selector. Ratios are rounded to hundredths and stored as integers.
    """
    members = json.loads((KINGSTON / "record.json").read_text(encoding="utf-8"))["groups"][0]["members"]
    ideal = {m["name"]: np.array([float(p) for p in m["ideal"]]) for m in members if m["name"].startswith("e1pie26")}
    counts: dict[str, Array] = {}
    products, circuits = np.zeros((30, 30)), 0
    for path in sorted(KINGSTON.glob("raw/*/pub_*.json")):
        name = members[int(path.stem.removeprefix("pub_"))]["name"]
        if name not in ideal:
            continue
        registers = json.loads(path.read_text(encoding="utf-8"))["registers"]
        shots = np.array([[int(s, 2) for s in registers[f"g0_r{r}_c"]["bitstrings"]] for r in range(5)])
        counts[name] = np.array([np.bincount(row, minlength=2 * LABELS) for row in shots])
        wires = np.concatenate([[row >> w & 1 for w in range(6)] for row in shots]).astype(float)
        products += np.corrcoef(wires)
        circuits += 1
    cells = []
    for form, copies in forms().items():
        for echo in ("off", "on"):
            for placement in range(5):
                wrong, zeros, spread = 0, {}, Fraction(0)
                for arm in ("cplx-minus", "cplx-plus", "real-minus", "real-plus"):
                    names = [f"e1pie26-{arm}-{echo}-{c}" for c in copies]
                    found = sum(counts[n][placement] for n in names)
                    zero, one = found[0::2], found[1::2]
                    exact = ideal[names[0]][0::2] > ideal[names[0]][1::2]
                    right, total = np.where(exact, zero, one), zero + one
                    share = Fraction(int(right.sum()), int(total.sum()))
                    spread += sum(
                        ((g - share * t) ** 2 / t for g, t in zip(right.tolist(), total.tolist(), strict=True)),
                        Fraction(0),
                    ) / (share * (1 - share))
                    wrong += int(((zero > one) != exact).sum())
                    zeros[arm] = int((zero > one).sum())
                c, r = zeros["cplx-plus"] - zeros["cplx-minus"], zeros["real-plus"] - zeros["real-minus"]
                cells.append(
                    {
                        "form": form,
                        "echo": echo,
                        "placement": placement,
                        "dimension_hundredths": round(800 + Fraction(800 * (c - r), c + r)),
                        "wrong_votes_of_128": wrong,
                        "label_chi_square_per_degree_hundredths": round(100 * spread / (4 * (LABELS - 1))),
                    }
                )
    apart = [(a, b) for a in range(30) for b in range(a + 1, 30) if a // 6 != b // 6]
    mean = np.array([products[a, b] / circuits for a, b in apart])
    shots_total = circuits * int(counts[next(iter(counts))][0].sum())
    return {
        "run": KINGSTON.name,
        "exact_dimension": 12,
        "cells": cells,
        "wire_pairs_on_different_placements": len(apart),
        "wire_correlation_chi_square_per_degree_hundredths": round(100 * float((mean**2).mean()) * shots_total),
    }


@functools.cache
def half_spaces(bits: int) -> Array:
    """Row u holds the parity of u AND x for every x of F_2^bits."""
    return np.array([[(u & x).bit_count() & 1 for x in range(1 << bits)] for u in range(1 << bits)])


@functools.cache
def segment_image(key: bytes, bits: int) -> bool:
    """Whether the set with this indicator is an affine image of the initial segment of its size.

    A segment of at most half the space lies in a half-space, a larger one contains one, and the rest is a segment of
    the half-space. An affine map between two subsets of a half-space extends to it, so any fitting half-space decides.
    """
    values = np.frombuffer(key, np.uint8).astype(np.int64)
    size, half = int(values.sum()), len(values) // 2
    if size in (0, 1, len(values) - 1, len(values)):
        return True
    planes = half_spaces(bits)
    odd = planes @ values
    for u in range(1, len(values)):
        for side, inside in ((1, int(odd[u])), (0, size - int(odd[u]))):
            if inside not in (size, half):
                continue
            points = np.flatnonzero(planes[u] == (side if inside == size else 1 - side))
            pivot = u.bit_length() - 1
            rest = np.zeros(half, np.uint8)
            rest[(points & ((1 << pivot) - 1)) | (points >> (pivot + 1) << pivot)] = values[points]
            return segment_image(rest.tobytes(), bits - 1)
    return False


def degree(indicator: Array) -> int:
    """Algebraic degree over F_2, -1 for the zero function."""
    form = indicator.astype(np.int64).copy()
    for bit in range(len(form).bit_length() - 1):
        upper = (np.arange(len(form)) >> bit & 1).astype(bool)
        form[upper] ^= form[~upper]
    return max((x.bit_count() for x in np.flatnonzero(form).tolist()), default=-1)


def sign_table(level: int) -> Array:
    size = 1 << level
    return np.array([[cd_core.cd_sign(size, p, q) for q in range(size)] for p in range(size)])


def pairs(level: int) -> dict[str, Any]:
    size = 1 << level
    table, k = sign_table(level), np.arange(size)
    count: collections.Counter[tuple[int, int]] = collections.Counter()
    other = 0
    for i in range(1, size):
        for j in range(i + 1, size):
            m = i ^ j
            signs = table[j, k] * table[i, k ^ m]
            low = k[(k >> (m.bit_length() - 1) & 1) == 0]
            aligned = signs[low] == signs[low ^ m]
            n = int(aligned.sum())
            count[n, degree(aligned)] += 1
            other += not segment_image(aligned.astype(np.uint8).tobytes(), level - 1)
    return {
        "algebra": f"A_{level}",
        "pairs": sum(count.values()),
        "not_an_affine_image_of_the_segment": other,
        "degree_plus_two_adic_valuation_is_not_bits": sum(
            c for (n, d), c in count.items() if n and d + (n & -n).bit_length() - 1 != level - 1
        ),
        "count_by_dimension_and_degree": [[n, d, c] for (n, d), c in sorted(count.items())],
    }


def self_test() -> None:
    """Calibrate segment_image: affine images of segments pass, and sets of known other type fail."""
    rng = np.random.default_rng(0)
    for bits in (3, 4, 5, 6):
        space = 1 << bits
        for size in range(space + 1):
            columns = rng.integers(0, space, bits)
            while (
                len(
                    {
                        functools.reduce(int.__xor__, (int(c) for i, c in enumerate(columns) if x >> i & 1), 0)
                        for x in range(space)
                    }
                )
                < space
            ):
                columns = rng.integers(0, space, bits)
            shift = int(rng.integers(0, space))
            image = np.zeros(space, np.uint8)
            for x in range(size):
                image[functools.reduce(int.__xor__, (int(c) for i, c in enumerate(columns) if x >> i & 1), shift)] = 1
            if not segment_image(image.tobytes(), bits):
                raise AssertionError(f"an affine image of the segment of size {size} on {bits} bits was refused")
    for bits, points in ((3, (0, 1, 2, 4)), (4, (0, 1, 2, 4)), (4, (0, 1, 2, 4, 8)), (4, (3, 7, 11, 12, 13, 14))):
        other = np.zeros(1 << bits, np.uint8)
        other[list(points)] = 1
        for values in (other, 1 - other):
            if segment_image(values.astype(np.uint8).tobytes(), bits):
                raise AssertionError(f"{points} or its complement on {bits} bits passed as a segment")
    print("segment_image: images of segments pass, four other sets and their complements fail")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--check", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return 0
    record = {
        "schema": "kernel-sign-decode-v1",
        "jobs": jobs(),
        "echo_frames_job": echo_frames_job(),
        "pairs": [pairs(n) for n in LEVELS],
    }
    text = json.dumps(record, indent=1) + "\n"
    if args.check:
        same = args.check.read_text(encoding="utf-8") == text
        print(f"{args.check.name}: {'recomputed' if same else 'differs'}")
        return 0 if same else 1
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
