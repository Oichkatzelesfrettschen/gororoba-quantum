"""Kernel dimensions read by a vote per label, and the alignment sets of basis pairs (exploratory).

The ideal law of an operand's circuit gives each value x of the five data bits one selector value f(x). The kernel
dimension counts those values, so a majority vote of the selector for each x reads it without the ideal signs.
``jobs`` votes over every collected job of the kernel maps. ``pairs`` compares, for every pair e_i, e_j of A_4 to A_7,
the alignment set on the n - 1 bits with the initial segment {x < N}: algebraic degree, and the sorted absolute values
of the Walsh transform and of the autocorrelation. The sign of the second unit cancels. Every number is an integer.

Usage: "$PYTHON" docs/evidence/a5-kernel-sign-decode/sign_decode.py [--out FILE | --check FILE]
"""

from __future__ import annotations

import argparse
import collections
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
import cd_core  # noqa: E402

Array = np.ndarray[Any, np.dtype[Any]]
LABELS = 32


def votes(plus: Array, minus: Array) -> tuple[Array, Array]:
    """Selector 0 beats selector 1, for each label, in the plus and in the minus arm."""
    return plus[:LABELS] > plus[LABELS:], minus[:LABELS] > minus[LABELS:]


def quarters(plus: Array, minus: Array) -> int:
    """Twice the kernel dimension, 32 times the difference of the two shares of selector 0."""
    return int(plus.sum()) - int(minus.sum())


def jobs() -> list[dict[str, Any]]:
    out = []
    for path in sorted((ROOT / "results/live").glob("*/collect.json")):
        record = json.loads((path.parent / "record.json").read_text(encoding="utf-8"))
        group = record["groups"][0]
        if not str(group.get("group", "")).startswith(("pathion_kernel_map", "pathion_complex_kernel_map")):
            continue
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


def hadamard(values: Array) -> Array:
    out, step = values.copy(), 1
    while step < len(out):
        block = out.reshape(-1, 2 * step)
        low, high = block[:, :step], block[:, step:]
        out, step = np.concatenate([low + high, low - high], axis=1).ravel(), 2 * step
    return out


def spectra(indicator: Array) -> tuple[bytes, bytes]:
    walsh = hadamard(1 - 2 * indicator.astype(np.int64))
    return np.sort(np.abs(walsh)).tobytes(), np.sort(np.abs(hadamard(walsh * walsh))).tobytes()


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
    table, half, k = sign_table(level), size // 2, np.arange(size)
    segment = {n: spectra(np.arange(half) < n) for n in range(half + 1)}
    count: collections.Counter[tuple[int, int]] = collections.Counter()
    differ = 0
    for i in range(1, size):
        for j in range(i + 1, size):
            m = i ^ j
            signs = table[j, k] * table[i, k ^ m]
            low = k[(k >> (m.bit_length() - 1) & 1) == 0]
            aligned = signs[low] == signs[low ^ m]
            n = int(aligned.sum())
            count[n, degree(aligned)] += 1
            differ += spectra(aligned) != segment[n]
    return {
        "algebra": f"A_{level}",
        "pairs": sum(count.values()),
        "spectra_differ_from_the_segment": differ,
        "degree_plus_two_adic_valuation_is_not_bits": sum(
            c for (n, d), c in count.items() if n and d + (n & -n).bit_length() - 1 != level - 1
        ),
        "count_by_dimension_and_degree": [[n, d, c] for (n, d), c in sorted(count.items())],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--check", type=Path)
    args = parser.parse_args()
    record = {"schema": "kernel-sign-decode-v1", "jobs": jobs(), "pairs": [pairs(n) for n in (4, 5, 6, 7)]}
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
