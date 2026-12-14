"""Exact selector reversal contrasts on separately acquired phase partners."""

from typing import Any

import numpy as np
from qiskit import QuantumCircuit

import gram_archive
import gram_contrast
import pathion_gram_moment_tower as tower
from gram_decoder import WALSH, decode, require


def partners(blocks: list[tower.Block]) -> list[tuple[str, str, bool]]:
    """Normalize by the first diagonal entry and pair opposite off-diagonal signs."""
    table = {}
    for block in blocks:
        a, b, c, d = tower.block_matrix(block).ravel()
        require(a in (-1, 1) and d in (-1, 1) and b in tower.PHASES and c in (b, -b), "phase domain")
        key = (b / a, c / a, d / a)
        require(key not in table, "duplicate pattern")
        table[key] = block.name + "_p2"
    require(len(table) == len(set(table.values())) == 16, "phase cube")
    return [(table[b, c, d], table[-b, -c, d], bool(d == b * c)) for b, c, d in table if b in (1, 1j)]


def compare(x: np.ndarray, y: np.ndarray, width: int, aligned: bool) -> list[int]:
    """Count nonpositive signed votes at equal cost using each word once per arm."""
    require(type(aligned) is bool and x.size <= np.iinfo(np.int64).max // 2, "vote bounds")
    require(x.shape == y.shape and x.ndim == 2 and x.size > 0, "pair shape")
    require(
        type(width) is int and 0 < width <= x.shape[1] <= 2**31 and width % 2 == 0 and x.shape[1] % width == 0,
        "batch width",
    )
    weights = np.array([(s - h) // 2 for s, h in zip(WALSH[12], WALSH[15], strict=True)], dtype=np.int64)
    votes = []
    for words in (x, y):
        require(words.dtype.kind in "ui" and int(words.min()) >= 0 and int(words.max()) < 16, "word domain")
        votes.append(weights[words].reshape(len(x), -1, width // 2).sum(axis=2))
    single = np.concatenate([v.reshape(len(x), -1, 2).sum(axis=2) for v in votes], axis=1)
    paired = votes[0] + votes[1]
    require(single.shape == paired.shape and np.array_equal(single.sum(axis=1), paired.sum(axis=1)), "vote mass")
    sign = 1 if aligned else -1
    # Over all cyclic shifts of one half-batch stream, every cross-pair occurs once.
    cross = sum(
        int(np.searchsorted(np.sort(sign * right), -sign * left, side="right").sum())
        for left, right in zip(*votes, strict=True)
    )
    return [single.size, int((sign * single <= 0).sum()), int((sign * paired <= 0).sum()), cross]


def summarize(a: gram_archive.Archive, excluded: list[int]) -> dict[str, Any]:
    """Retain the even and odd components of each pooled common count."""
    require(all(type(i) is int for i in excluded), "index type")
    keep = [j for j in range(len(a.layouts)) if j not in excluded]
    require(bool(keep) and len(keep) + len(excluded) == len(a.layouts), "selection")
    rows: list[dict[str, Any]] = []
    weights = np.array([(p + q) // 2 for p, q in zip(WALSH[5], WALSH[9], strict=True)], dtype=np.int64)
    blocks = tower.basis_blocks()
    matrices = {block.name + "_p2": tower.block_matrix(block) for block in blocks}
    for plus, minus, aligned in partners(blocks):
        diagonal, off, _, last = matrices[plus].ravel()
        x, y = a.samples[plus][keep], a.samples[minus][keep]
        require(x.shape == y.shape == (len(keep), a.shots), "exposure")
        cx, cy = gram_contrast.parity(x)[0], gram_contrast.parity(y)[0]
        site_counts = [weights[v].sum(axis=1).tolist() for v in (x, y)]
        require([sum(v) for v in site_counts] == [cx, cy], "site pooling")
        for words in (x, y):
            h = np.bincount(words.ravel(), minlength=16).tolist()
            original, agreement, vote = decode(h).scores
            reverse = decode([h[j ^ 12] for j in range(16)])
            require(reverse.scores == (2 * agreement - original, agreement, vote), "reversal")
        rows.append(
            dict(
                plus=plus,
                imaginary=bool(off.imag),
                diagonal=int((last / diagonal).real),
                minus=minus,
                aligned=aligned,
                common=[cx, cy],
                common_by_orientation_and_site=site_counts,
                even=cx + cy,
                odd=cx - cy,
                batches={str(k): compare(x, y, k, aligned) for k in (32, 64)},
            )
        )
    energy = {}
    for label in (True, False):
        group = [r for r in rows if r["aligned"] == label]
        require(len(group) == 4, "class balance")
        energy["aligned" if label else "misaligned"] = [sum(r[k] ** 2 for r in group) for k in ("even", "odd")]
    totals = {key: [sum(v) for v in zip(*(r["batches"][key] for r in rows), strict=True)] for key in ("32", "64")}
    return dict(job=a.job, backend=a.backend, sites=keep, shots=a.shots, rows=rows, energy=energy, batches=totals)


def witness(block: tower.Block) -> tuple[str, str, int]:
    """Return unsigned selector-2 and data Pauli axes and the predicted product sign."""
    a, b, c, d = tower.block_matrix(block).ravel()
    require(a in (-1, 1) and d in (-1, 1), "diagonal signs")
    upper, lower = a * b, d * c
    require(upper in tower.PHASES and lower in (upper, -upper), "non-Pauli block")
    axis = "X" if upper == lower else "Y"
    coefficient = upper if axis == "X" else 1j * upper
    return ("Z", axis, int(coefficient.real)) if coefficient.real else ("Y", axis, -int(coefficient.imag))


def witness_circuit(block: tower.Block) -> QuantumCircuit:
    """Measure the phase-sensitive product on the existing four-wire moment circuit."""
    circuit = tower.moment_circuit(block, 2).remove_final_measurements(inplace=False)
    selector, data, _ = witness(block)
    for axis, wire in ((selector, tower.SELECTOR_B), (data, tower.DATA)):
        if axis == "Y":
            circuit.sdg(wire)
        if axis != "Z":
            circuit.h(wire)
    circuit.measure_all()
    return circuit
