"""Bounded checks of the consecutive-circuit persistence record on built inputs."""

from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path
from types import ModuleType

import numpy as np
from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister

RECORD = Path(__file__).resolve().parents[2] / "docs/evidence/hardware-residuals/ibm-lifetime"


def _load(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(f"repeated_ones_{name}", RECORD / f"{name}.py")
    if spec is None or spec.loader is None:
        raise ImportError(name)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


inventory = _load("inventory")
analyze = _load("analyze")


def _slope(x: np.ndarray, z: np.ndarray) -> float:
    cells: dict[tuple[str, int, int], np.ndarray] = {}
    analyze.accumulate(cells, ("P", 0, 31), x, z, 0, 2000.0)
    return float(analyze.slope(cells[("P", 0, 31)])["slope"])


class RepeatedOnesTest(unittest.TestCase):
    def test_classify_separates_ground_prepared_and_driven_reads(self) -> None:
        q, c = QuantumRegister(4), ClassicalRegister(6, "c")
        circuit = QuantumCircuit(q, c)
        circuit.measure(0, 0)  # prep0
        circuit.measure(1, 1)  # remeasure
        circuit.measure(1, 2)
        circuit.x(2)  # x_remeasure: no ground read
        circuit.measure(2, 3)
        circuit.measure(3, 4)  # x_history
        circuit.x(3)
        first, final = inventory.classify(circuit)
        self.assertEqual(sorted(first), [0, 1, 3])
        self.assertEqual({q: v[2] for q, v in final.items()}, {0: "g", 1: "g", 2: "p"})
        self.assertTrue(inventory.layered(circuit))

    def test_planted_persistence_returns_and_shuffled_order_does_not(self) -> None:
        n = 200_000
        u = analyze.uniform("planted", 3 * n).reshape(3, n)
        x = (u[0] < 0.5).astype(np.uint8)
        z = ((x.astype(bool) & (u[1] < 0.4)) | (u[2] < 0.02)).astype(np.uint8)
        self.assertLess(abs(_slope(x, z) - 0.4 * 0.98), 0.01)
        self.assertLess(abs(_slope(x, z[analyze.shuffled(n, "order")])), 0.01)

    def test_planted_drift_is_not_read_as_persistence(self) -> None:
        n = 200_000
        u = analyze.uniform("drift", 2 * n).reshape(2, n)
        rate = 0.3 * (1 + 0.8 * np.sin(2 * np.pi * 3 * np.arange(n) / n))
        x = (u[0] < rate).astype(np.uint8)
        z = (u[1] < rate).astype(np.uint8)
        unshifted = float((x * (z - z.mean())).sum() / (x * (1 - x.mean())).sum())
        self.assertGreater(unshifted, 0.05)
        self.assertLess(abs(_slope(x, z)), 0.01)

    def test_each_replicate_recomputes_the_predecessor_mean(self) -> None:
        # Each case repeats every predecessor in its successor; the ones differ in number between the blocks.
        n, blocks = 1024, analyze.BLOCKS
        size = n // blocks
        x = np.zeros(n, dtype=np.uint8)
        for block in range(blocks):
            x[block * size + 3] = 1
            if block >= blocks // 2:
                x[block * size + 19] = 1
        cells: dict[tuple[str, int, int], np.ndarray] = {}
        analyze.accumulate(cells, ("P", 0, 31), x, x, 0, 2000.0)
        base = sum(x * np.roll(x, -m) for m in analyze.offsets(2000.0, 0)) / 4.0
        direct = []
        for block in range(blocks):
            keep = np.arange(n) // size != block
            left = x[keep].astype(float)
            direct.append(float((x - base)[keep].sum() / (left * (1 - left.mean())).sum()))
        np.testing.assert_allclose(analyze.replicates(cells["P", 0, 31]), direct, rtol=1e-12)
        self.assertGreater(analyze.slope(cells["P", 0, 31])["se"], 0.002)

    def test_each_naive_replicate_recomputes_both_means(self) -> None:
        n, blocks = 1000, analyze.BLOCKS  # blocks of unequal size
        rng = np.random.default_rng(8332)  # index 0 of docs/evidence/anu_qrng/draw-2026-12-27T032845Z.json
        rate = 0.2 + 0.3 * np.arange(n) / n
        x = (rng.random(n) < rate).astype(np.uint8)
        z = (rng.random(n) < rate).astype(np.uint8)
        cells: dict[tuple[str, int], np.ndarray] = {}
        analyze.accumulate_naive(cells, ("G", 31), x, z)
        edges = [(b * n) // blocks for b in range(blocks + 1)]
        direct = []
        for low, high in zip(edges, edges[1:], strict=False):
            left, right = (np.delete(c, np.arange(low, high)).astype(float) for c in (x, z))
            direct.append(np.mean(left * right) - left.mean() * right.mean())
            direct[-1] /= left.mean() * (1 - left.mean())
        np.testing.assert_allclose(analyze.replicates(cells["G", 31]), direct, rtol=1e-10)

    def test_wrap_disagreement_fails_its_control(self) -> None:
        classes = {name: {"slope": 0.0, "se": 0.001} for name in ("S@1ms", "HG@31", "HP@31", "XG@31", "XP@31")}
        classes |= {name: {"slope": 0.2, "se": 0.001} for name in ("G@31", "P@31", "PW@31")}
        classes["GW@31"] = {"slope": 0.1, "se": 0.001}
        out = analyze.controls(classes)
        self.assertTrue(out["wrap_agrees_P"])
        self.assertFalse(out["wrap_agrees_G"])
