"""Replay exact rational stabilizer mixtures, contact orders and a Gaussian-rational projector trace."""

from __future__ import annotations

import argparse
import itertools
import json
import sys
from pathlib import Path
from typing import Any

import sympy as sp

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

from boolean_anf import anf_coefficients  # noqa: E402
from cd_core import cd_sign  # noqa: E402
from parallel import ordered_map  # noqa: E402

RECORD = ROOT / "docs/evidence/annihilator-geometry/kernel-probes.json"
REPRESENTATIVES = {
    "nullity-4-a": {1: 1, 26: 1},
    "nullity-4-b": {2: 1, 27: 1},
    "W8": {1: 1, 10: 1},
    "E8-bar": {1: 1, 18: 1, 8: 1, 27: 1},
    "V": {1: 1, 24: 1},
    "VB": {1: 1, 18: 1},
    "B9": {1: 1, 10: 1, 20: 1, 31: 1},
    "N-minus": {1: 1, 10: 1, 18: 1, 25: -1},
    "N-plus": {1: 1, 10: 1, 18: -1, 25: 1},
}


def require(ok: bool, message: str) -> None:
    if not ok:
        raise ValueError(message)


def left(terms: dict[int, Any]) -> sp.Matrix:
    return sp.Matrix(
        32, 32, lambda row, col: terms.get(int(row) ^ int(col), 0) * cd_sign(32, int(row) ^ int(col), int(col))
    )


def projector(matrix: sp.Matrix) -> sp.Matrix:
    columns = matrix.nullspace()
    if not columns:
        return sp.zeros(matrix.cols)
    kernel = sp.Matrix.hstack(*columns)
    return kernel * (kernel.H * kernel).inv() * kernel.H


def stabilizer_frame(block: sp.Matrix, target: sp.Matrix) -> tuple[list[sp.Matrix], sp.Rational]:
    """Find a positive, equal-weight frame, preferring an orthogonal basis in the local affine chart."""
    rank = int(target.trace())
    lines = []
    for coordinates in itertools.product((-1, 0, 1), repeat=block.cols):
        support = [x for x in coordinates if x]
        if len(support) not in (1, 2, 4) or support[0] != 1:
            continue
        vector = sp.Matrix(coordinates)
        if block * vector == sp.zeros(block.rows, 1):
            lines.append(vector)
    for group in itertools.combinations(lines, rank):
        if all(a.dot(b) == 0 for a, b in itertools.combinations(group, 2)):
            return list(group), sp.S.One
    require(bool(lines), "the kernel lacks a signed affine state")
    return lines, sp.Rational(rank, len(lines))


def pauli_summary(P: sp.Matrix) -> dict[str, Any]:
    # A Pauli with flip mask x touches entries P[j,j^x]. The Walsh transform supplies all Z masks.
    support = stabilizers = 0
    norm = 0
    rank = P.trace()
    for x in range(32):
        row = [P[j, j ^ x] for j in range(32)]
        for bit in (1, 2, 4, 8, 16):
            for j in range(32):
                if not j & bit:
                    a, b = row[j], row[j ^ bit]
                    row[j], row[j ^ bit] = a + b, a - b
        support += sum(1 for v in row if v != 0)
        stabilizers += sum(1 for v in row if abs(v) == rank)
        norm += sum(abs(v) for v in row)
    return {"support": support, "signed_stabilizers": stabilizers, "projector_l1": str(norm / 32)}


def mixture(name: str) -> dict[str, Any]:
    terms = REPRESENTATIVES[name]
    first = next(iter(terms))
    offsets = sorted(i ^ first for i in terms)
    require(len(offsets) in (2, 4) and all(a ^ b in offsets for a in offsets for b in offsets), "affine support")
    operator = left(terms)
    P = projector(operator)
    rank = int(P.trace())
    rebuilt = sp.zeros(32)
    frames = []
    for k in range(32):
        labels = [k ^ v for v in offsets]
        if k != min(labels):
            continue
        local = P.extract(labels, labels)
        if local.is_zero_matrix:
            continue
        block = operator.extract([j ^ first for j in labels], labels)
        vectors, scale = stabilizer_frame(block, local)
        weighted = sum((v * v.T / v.dot(v) for v in vectors), sp.zeros(len(labels))) * scale
        require(weighted == local, f"{name} frame fails on {labels}")
        for a, i in enumerate(labels):
            for b, j in enumerate(labels):
                rebuilt[i, j] = weighted[a, b]
        frames.append(
            {
                "labels": labels,
                "vectors": [list(map(int, v)) for v in vectors],
                "probability_per_normalized_state": str(scale / rank),
            }
        )
    require(rebuilt == P and P * P == P and operator * P == sp.zeros(32), f"{name} full projector")
    return {
        "name": name,
        "terms": sorted(terms.items()),
        "rank": rank,
        "pauli": pauli_summary(P),
        "diagonal_values": sorted({str(P[i, i]) for i in range(32)}),
        "frames": frames,
    }


def contacts() -> list[dict[str, Any]]:
    epsilon = sp.Symbol("e", real=True)
    result = []
    for name, terms, signs, weight, coset, v in (
        ("W8 to N-minus", (1, 10, 18, 25), (1, 1, 1, -1), 1 - epsilon, 0, (0, -1, 1, 0)),
        ("E8-bar to VB", (1, 18, 8, 27), (1, 1, 1, 1), epsilon, 4, (0, 0, 1, 1)),
    ):
        a, c, d, f = terms
        cols = [coset ^ shift for shift in (0, a ^ c, a ^ d, a ^ f)]
        full = left(dict(zip(terms, (s * w for s, w in zip(signs, (1, 1, weight, weight), strict=True)), strict=True)))
        pencil = full.extract([x ^ a for x in cols], cols)
        base, slope = pencil.subs(epsilon, 0), pencil.diff(epsilon)
        initial = sp.Matrix(v)
        require(base * initial == sp.zeros(4, 1), "boundary kernel")
        correction = -base.pinv() * slope * initial
        alpha = 2 * (1 + weight)
        probs = []
        for state in (initial, initial + epsilon * correction):
            out = pencil * state
            probs.append(sp.factor(out.dot(out) / (state.dot(state) * alpha**2)))
        result.append(
            {
                "arc": name,
                "coset": coset,
                "boundary_vector": list(v),
                "first_order_vector": list(map(str, correction)),
                "static": str(probs[0]),
                "corrected": str(probs[1]),
                "corrected_over_static": str(sp.factor(probs[1] / probs[0])),
            }
        )
    return result


def w8_axes() -> list[dict[str, Any]]:
    paulis = {
        "I": sp.eye(2),
        "X": sp.Matrix([[0, 1], [1, 0]]),
        "Z": sp.diag(1, -1),
        "Y": sp.Matrix([[0, -sp.I], [sp.I, 0]]),
    }
    y = left(REPRESENTATIVES["W8"])
    kernel = projector(y)
    axes: list[sp.Matrix] = []
    records = []
    for a, b, word, sign in ((1, 18, "YIIXY", 1), (1, 24, "YZIYI", 1), (2, 24, "YZIZY", -1)):
        axis = sign * sp.kronecker_product(*(paulis[c] for c in word)) * kernel
        require(axis**2 == kernel, "restricted Pauli square")
        require(all(axis * other + other * axis == sp.zeros(32) for other in axes), "restricted anticommutation")
        for s in (-1, 1):
            direction = left({a: 1, b: s})
            target = (kernel + s * axis) / 2
            require(target.trace() == 4 and projector(y + direction) == target, "rank-four eigenspace")
            require(direction * target == sp.zeros(32), "direction annihilates its plane")
        axes.append(axis)
        records.append({"terms": [a, b], "positive_direction_pauli": word, "sign": sign})
    return records


def sign_degrees(bits: int) -> dict[str, Any]:
    dim = 1 << bits
    rows = [[int(cd_sign(dim, p, q) < 0) for q in range(dim)] for p in range(dim)]
    degrees = [max((m.bit_count() for m in anf_coefficients(row)), default=0) for row in rows[1:]]
    joint = anf_coefficients(list(itertools.chain.from_iterable(rows)))
    return {"bits": bits, "fixed_imaginary_row_degrees": degrees, "joint_degree": max(m.bit_count() for m in joint)}


def complex_kernel(pair: tuple[int, int]) -> sp.Matrix:
    a, b = pair
    return projector(left({a: 1, b: sp.I}))


def certificate() -> dict[str, Any]:
    rows = ordered_map(mixture, list(REPRESENTATIVES), min_items=1)
    projectors = ordered_map(complex_kernel, [(1, 26), (3, 26), (1, 3)], min_items=1)
    p, q, r = projectors
    direct, reverse = (p * q * r).trace(), (p * r * q).trace()
    require(reverse == sp.conjugate(direct) and direct == (5 + 5 * sp.I) / 2, "ordered trace")
    return {
        "schema": "a5-kernel-probes-v1",
        "representatives": rows,
        "contact_probabilities": contacts(),
        "w8_axes": w8_axes(),
        "sign_degrees": ordered_map(sign_degrees, list(range(1, 7))),
        "complex_triple": {
            "terms": [[1, 26], [3, 26], [1, 3]],
            "ranks": [int(m.trace()) for m in projectors],
            "trace": str(direct),
            "reversed": str(reverse),
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--write", action="store_true")
    args = parser.parse_args()
    data = (json.dumps(certificate(), indent=2) + "\n").encode()
    if args.check:
        require(RECORD.read_bytes() == data, "kernel probe record differs from exact replay")
    else:
        RECORD.parent.mkdir(parents=True, exist_ok=True)
        RECORD.write_bytes(data)


if __name__ == "__main__":
    main()
