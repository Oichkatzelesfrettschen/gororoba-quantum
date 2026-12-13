"""Paired disjoint decisions and selector-conditioned parity contrasts."""

from __future__ import annotations

import math
from fractions import Fraction
from typing import Any

import numpy as np
from qiskit import QuantumCircuit

import gram_archive
import gram_controls
import pathion_gram_moment_tower as tower
from gram_decoder import RULES, WALSH, decode, require


def parity(words: np.ndarray) -> list[int]:
    """Split data-selector parity into equal-selector and opposite-selector sums."""
    require(words.size > 0 and words.dtype.kind in "iu" and bool(np.all(words < 16)) and int(words.min()) >= 0, "words")
    w = decode(np.bincount(words.ravel().astype(np.int64), minlength=16).tolist()).spectrum
    return [(w[5] + w[9]) // 2, (w[5] - w[9]) // 2]


def sectors(words: np.ndarray) -> dict[str, Any]:
    """Return counts indexed by negative mask signs 5, 9, 3 and verify the eight-bin reduction."""
    common, difference = parity(words)
    signs = np.array(
        [4 * ((x & 5).bit_count() % 2) + 2 * ((x & 9).bit_count() % 2) + (x & 3).bit_count() % 2 for x in range(16)]
    )
    bins = np.bincount(signs[words.ravel()], minlength=8).tolist()
    a, b, c, d, e, f, g, h = bins
    equal = a + b + g + h
    opposite = c + d + e + f
    expected = [
        a + b - g - h,
        c + d - e - f,
        equal - 3 * opposite,
        b + h - d - f,
        equal - opposite,
        a - b - c + d - e + f + g - h,
    ]
    dec = decode(np.bincount(words.ravel().astype(np.int64), minlength=16).tolist())
    actual = [common, difference, *dec.scores[1:], dec.spectrum[12], dec.spectrum[15]]
    require(expected == actual, "sector mismatch")
    return dict(counts=bins, scores=actual)


def consensus(agreement: np.ndarray, vote: np.ndarray) -> np.ndarray:
    """Return the shared strict sign or zero when either rule ties or the signs differ."""
    require(agreement.shape == vote.shape and agreement.dtype.kind == "i" and vote.dtype.kind == "i", "paired scores")
    return np.where((agreement > 0) & (vote > 0), 1, np.where((agreement < 0) & (vote < 0), -1, 0))


def batches(words: np.ndarray, labels: list[bool], width: int) -> dict[str, Any]:
    """Axes are pattern, placement, shot. Failure masks encode original, agreement, vote as bits 0,1,2."""
    require(
        words.ndim == 3 and words.size > 0 and words.shape[0] == len(labels) and all(type(v) is bool for v in labels),
        "axes",
    )
    require(type(width) is int and width > 0 and words.shape[-1] % width == 0, "width")
    require(words.dtype.kind in "iu" and int(words.min()) >= 0 and int(words.max()) < 16, "words")
    x = words.astype(np.int64).reshape(*words.shape[:2], -1, width)
    s = np.asarray(WALSH[12])[x]
    h = np.asarray(WALSH[15])[x]
    scores = np.stack([8 * (x < 4).sum(-1) - 3 * width, 2 * s.sum(-1) - width, (s - h).sum(-1) // 2], axis=-1)
    signs = np.where(labels, 1, -1)[:, None, None]
    selected = consensus(scores[..., 1], scores[..., 2]) * signs
    scores *= signs[..., None]
    loss = scores <= 0
    masks = loss @ np.array([1, 2, 4])
    paired = np.bincount(masks.ravel(), minlength=8).tolist()
    wrong = int((selected < 0).sum())
    deferred = int((selected == 0).sum())
    strict_wrong = (scores[..., 1] < 0) & (scores[..., 2] < 0)
    strict_right = (scores[..., 1] > 0) & (scores[..., 2] > 0)
    require(
        wrong + deferred == sum(paired[2:])
        and np.array_equal(selected < 0, strict_wrong)
        and np.array_equal(selected > 0, strict_right),
        "consensus partition",
    )
    return dict(
        total=masks.size,
        consensus=dict(wrong=wrong, deferred=deferred),
        paired=paired,
        first=np.bincount(masks[:, :, 0].ravel(), minlength=8).tolist(),
        by_class={
            name: dict(
                failures=loss[np.asarray(labels) == value].sum((0, 1, 2)).tolist(),
                ties=(scores[np.asarray(labels) == value] == 0).sum((0, 1, 2)).tolist(),
            )
            for name, value in (("aligned", True), ("misaligned", False))
        },
        ties=(scores == 0).sum((0, 1, 2)).tolist(),
        by_site=loss.sum((0, 2)).tolist(),
        failures=loss.sum((0, 1, 2)).tolist(),
    )


def contrast(a: gram_archive.Archive, excluded: list[int], widths: list[int]) -> dict[str, Any]:
    checked = gram_archive.analyze(a, excluded, [512], False)
    require(not a.transfer or checked["original_status"] in ("pass", "fail"), "void transfer")
    keep = [i for i in range(len(a.layouts)) if i not in excluded]
    require(0 in keep and bool(widths) and len(set(widths)) == len(widths), "selection")
    blocks = tower.basis_blocks()
    keys = [b.name + "_p2" for b in blocks]
    labels = [tower.aligned(b) for b in blocks]
    require(len(set(keys)) == len(keys) == 16 and sum(labels) == 8, "pattern cohort")
    cube = np.stack([a.samples[k][keep] for k in keys])
    ref = a.isolated.removesuffix("_isolated")
    require(ref in keys and not labels[keys.index(ref)] and a.isolated != ref, "isolated reference")
    packed = parity(a.samples[ref][0])
    isolated = parity(a.samples[a.isolated][0])
    sensitivity = {}
    for n in widths:
        require(type(n) is int and n > 0 and a.shots % n == 0, "width")
        # Each column of the width-by-batch array contributes one complete strided batch.
        interleaved = cube.reshape(*cube.shape[:2], n, -1).swapaxes(-1, -2).reshape(cube.shape)
        sensitivity[str(n)] = dict(
            interleaved=batches(interleaved, labels, n)["failures"],
            excluded=batches(np.stack([a.samples[k][excluded] for k in keys]), labels, n)["failures"]
            if excluded
            else [],
        )
    patterns = {}
    for key, aligned, grid in zip(keys, labels, cube, strict=True):
        common, difference = parity(grid)
        equal = int(np.count_nonzero((grid >> 2 == 0) | (grid >> 2 == 3)))
        opposite = grid.size - equal
        patterns[key] = dict(
            sectors=sectors(grid),
            equal=equal,
            opposite=opposite,
            conditional_dominance=abs(common) * opposite > abs(difference) * equal if equal and opposite else None,
            aligned=aligned,
            common=common,
            difference=difference,
            sites=[parity(row) for row in grid],
        )
    return dict(
        job=a.job,
        sensitivity=sensitivity,
        backend=a.backend,
        shots=a.shots,
        sites=keep,
        layouts=[a.layouts[i] for i in keep],
        excluded=excluded,
        transfer=a.transfer,
        patterns=patterns,
        isolated=dict(pattern=ref, layout=a.layouts[0], packed=packed, alone=isolated),
        widths={str(n): batches(cube, labels, n) for n in widths},
    )


def phase_residuals(zero: int, plus: int, opposite: int, minus: int) -> tuple[int, int]:
    """Equal exposures, in phase order 0, pi/4, pi/2, -pi/4."""
    require(all(type(v) is int for v in (zero, plus, opposite, minus)), "signed counts")
    return plus - minus, plus + minus - zero - opposite


def panel(replicas: int, probes: tuple[int, ...] = ()) -> dict[str, QuantumCircuit]:
    """Build logical experiments with fixed register offsets for matched isolation."""
    require(
        type(replicas) is int
        and 2 <= replicas <= 39
        and len(probes) != 1
        and all(type(i) is int and 0 <= i < replicas for i in probes)
        and len(set(probes)) == len(probes),
        "panel",
    )
    arms = {}
    sites = tuple(range(replicas))

    def place(name: str, circuit: QuantumCircuit, active: tuple[int, ...]) -> None:
        require(name not in arms, "duplicate arm")
        qc = QuantumCircuit(4 * replicas, 4 * replicas, name=name)
        for i in active:
            wires = list(range(4 * i, 4 * i + 4))
            qc.compose(circuit, wires, wires, inplace=True)
        arms[name] = qc

    for member in tower.pathion_gram_transfer_group().members:
        place(member.name, member.circuit, sites)
        if member.name.endswith("_p2"):
            for i in probes:
                place(f"{member.name}_alone_{i}", member.circuit, (i,))
    if not probes:
        return arms
    anchor = tower.basis_blocks()[0]
    require(not tower.aligned(anchor), "phase anchor")
    for tag, multiple in (("plus", 1), ("opposite", 2), ("minus", -1)):
        place("phase_" + tag, gram_controls.phase_circuit(anchor, multiple * math.pi / 4), sites)
    return arms


def summary(jobs: list[dict[str, Any]]) -> dict[str, Any]:
    require(bool(jobs) and len({j["job"] for j in jobs}) == len(jobs), "acquisitions")
    widths = jobs[0]["widths"]
    require(bool(widths) and all(j["widths"].keys() == widths.keys() for j in jobs), "width set")
    wins = []
    for width in widths:
        counts = [j["widths"][width]["failures"] for j in jobs]
        if all(max(row[1:]) < row[0] for row in counts):
            wins.append(int(width))
    return dict(rules=RULES, strict_widths=sorted(wins), recurrence=recurrence(jobs), jobs=jobs)


def project(low: tuple[int, int], high: tuple[int, int], measured: tuple[int, int]) -> tuple[Fraction, int, int]:
    """Project equal-shot (W12, W15) onto the measured endpoint line, retaining the signed area and squared span."""
    require(
        all(len(p) == 2 for p in (low, high, measured))
        and all(type(v) is int for p in (low, high, measured) for v in p),
        "integer counts",
    )
    dx, dy = high[0] - low[0], high[1] - low[1]
    require(dx > 0 and dy < 0, "endpoint orientation")
    u, v = measured[0] - low[0], measured[1] - low[1]
    span = dx * dx + dy * dy
    return Fraction(u * dx + v * dy, span), dx * v - dy * u, span


def recurrence(jobs: list[dict[str, Any]]) -> dict[str, Any]:
    """Compare pooled signs and individual placements to the first archive in manifest order."""
    reference = {k: v["common"] for k, v in jobs[0]["patterns"].items() if v["aligned"]}
    require(len(reference) == 8 and all(reference.values()), "aligned reference")
    rows = []
    for j in jobs:
        targets = {k: v for k, v in j["patterns"].items() if v["aligned"]}
        require(reference.keys() == targets.keys(), "pattern names")
        rows.append(
            dict(
                job=j["job"],
                equal_sign=sum(v["common"] * reference[k] > 0 for k, v in targets.items()),
                positive=sum(v["common"] > 0 for v in targets.values()),
                common_dominant=sum(abs(v["common"]) > abs(v["difference"]) for v in targets.values()),
                site_agreement=sum(c * reference[k] > 0 for k, v in targets.items() for c, _ in v["sites"]),
                site_total=sum(len(v["sites"]) for v in targets.values()),
            )
        )
    return dict(reference=jobs[0]["job"], rows=rows)
