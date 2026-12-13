"""Measure prefix decisions, paired controls and off-model parities on retained registers."""

from __future__ import annotations

import math
from typing import Any

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import UnitaryGate

import pathion_gram_moment_tower as tower
from gram_archive import Archive
from gram_decoder import RULES, WALSH, decode, require


def phase_circuit(block: tower.Block, angle: float) -> QuantumCircuit:
    """Rotate the antidiagonal branch and conjugate the rotation in the second selector."""
    require(math.isfinite(angle), "nonfinite angle")
    w = tower.select_unitary(block)
    qc = QuantumCircuit(4, 4)
    qc.h(tower.DATA)
    qc.cx(tower.DATA, tower.REFERENCE)
    for wire, matrix, rotation in ((tower.SELECTOR_B, w, angle), (tower.SELECTOR_BT, w.conj().T, -angle)):
        qc.h(wire)
        qc.p(rotation, wire)
        qc.append(UnitaryGate(matrix), [tower.DATA, wire])
        qc.h(wire)
    qc.measure(range(4), range(4))
    return qc


def phase_check(block: tower.Block) -> int:
    aligned = tower.aligned(block)
    interior = 0
    for j in range(17):
        angle = math.pi * j / 32
        x = (math.cos(angle) if aligned else math.sin(angle)) ** 2
        actual = tower.law(phase_circuit(block, angle))
        expected = (1 + x * np.array(WALSH[12]) + (1 - x) * np.array(WALSH[15])) / 16
        require(bool(np.max(np.abs(actual - expected)) < 1e-12), "phase law")
        matrix = tower.block_matrix(block).astype(complex)
        matrix[0, 1] *= np.exp(1j * angle)
        matrix[1, 0] *= np.exp(1j * angle)
        require(abs(abs(np.linalg.det(matrix)) ** 2 - 4 * (1 - x)) < 1e-12, "determinant")
        if 0 < j < 16:
            require(bool(np.linalg.matrix_rank(matrix) == 2), "interior rank")
            interior += 1
    return interior


def histogram(words: np.ndarray) -> list[int]:
    return np.bincount(words, minlength=16).tolist()


def summarize(a: Archive, excluded: list[int]) -> dict[str, Any]:
    size = len(a.layouts)
    require(all(type(i) is int and 0 <= i < size for i in excluded), "invalid exclusion")
    require(
        a.isolated == tower.basis_blocks()[0].name + "_p2_isolated" and not tower.aligned(tower.basis_blocks()[0]),
        "wrong reference",
    )
    for key, arr in a.samples.items():
        count = 1 if key == a.isolated else size
        require(
            arr.shape == (count, a.shots) and arr.dtype.kind in "iu" and bool(np.all((arr >= 0) & (arr < 16))),
            "invalid words",
        )
    keep = [i for i in range(len(a.layouts)) if i not in excluded]
    require(len(keep) > 0 and len(keep) + len(excluded) == len(a.layouts) and 512 <= a.shots, "invalid selection")
    failures = {key: [0, 0] for key in RULES}
    misses = []
    classes = {}
    for aligned in (True, False):
        patterns = [b.name + "_p2" for b in tower.basis_blocks() if tower.aligned(b) == aligned]
        spectra = []
        for i in keep:
            total = np.zeros(16, dtype=np.int64)
            for name in patterns:
                words = a.samples[name][i]
                require(len(words) == a.shots and a.shots % 512 == 0, "partial batch")
                for j, batch in enumerate(words.reshape(-1, 512)):
                    result = decode(histogram(batch))
                    for rule, score in zip(RULES, result.scores, strict=True):
                        if (score if aligned else -score) <= 0:
                            misses.append([name, i, j, rule, score])
                result = decode(histogram(words[:512]))
                for rule, score in zip(RULES, result.scores, strict=True):
                    signed = score if aligned else -score
                    failures[rule][0] += int(signed < 0)
                    failures[rule][1] += int(signed == 0)
                total += np.array(decode(histogram(words)).spectrum)
            spectra.append(total.tolist())
        classes["aligned" if aligned else "misaligned"] = {
            "n_per_site": len(patterns) * a.shots,
            "masks": {str(m): [s[m] for s in spectra] for m in (5, 9)},
        }
    ref = a.isolated.removesuffix("_isolated")
    require(0 in keep and ref != a.isolated, "missing eligible reference")
    pair = [decode(histogram(a.samples[name][0])).spectrum for name in (ref, a.isolated)]
    return dict(
        job=a.job,
        backend=a.backend,
        eligible=keep,
        prefix_wrong_tied=failures,
        classes=classes,
        batch_failures=misses,
        reference=ref,
        layout=a.layouts[0],
        shots=a.shots,
        packed_minus_isolated=[x - y for x, y in zip(*pair, strict=True)],
    )


def sign_model(shots: int, switches: int, effect_milli: int) -> dict[str, int]:
    """Bound rejection in parts per billion for a four-probability contrast in thousandths."""
    require(
        type(shots) is int
        and 1 <= shots <= 512
        and type(switches) is int
        and 1 <= switches <= 120
        and type(effect_milli) is int
        and abs(effect_milli) <= 2000,
        "invalid design",
    )
    # Complement negative cells, then count successes below, at and above the tie.
    trials = 8 * shots
    p = 2000 + effect_milli
    q = 4000 - p
    denominator = 4000**trials
    term = q**trials
    lower = 0
    if q:
        for k in range(trials // 2):
            lower += term
            term = term * (trials - k) * p // ((k + 1) * q)
    scale = 10**18
    minus, tie, plus = [v * scale // denominator for v in (lower, term, denominator - lower - term)]
    # Floor each categorical mass. Every omitted path may reject in the upper bound.
    reject = 0
    for n in range(1, switches + 1):
        mass = 0
        tail = 0
        for k in range(n // 2 + 1):
            c = math.comb(n, k)
            tail += c
            if 40 * tail > 2**n:
                break
            mass += c * (plus**k * minus ** (n - k) + minus**k * plus ** (n - k))
        reject += math.comb(switches, n) * tie ** (switches - n) * mass
    total = scale**switches
    missing = total - (minus + tie + plus) ** switches
    unit = 10**9
    return dict(lower_ppb=reject * unit // total, upper_ppb=((reject + missing) * unit + total - 1) // total)
