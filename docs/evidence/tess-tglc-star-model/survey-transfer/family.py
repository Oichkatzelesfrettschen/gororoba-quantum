"""Enumerate block-dependent searches and budget independent whole-search trials."""

import json
import math
from datetime import date
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
from scipy.special import betaincinv

ROOT = Path(__file__).resolve().parents[1] / "sky-anchors"


def groups():
    keys = json.loads((ROOT / "visits.json").read_text())["visits"]
    lookup = {}
    for line in (ROOT / "inputs.sha256").read_text().splitlines():
        if line.endswith("_diffimgpsf.fits"):
            _, key, field, band, ccd, _, quad, _ = line.split()[1].split("_")
            if key in lookup or band != "zr":
                raise ValueError("ambiguous exposure")
            lookup[key] = (field, ccd, quad)
    if sorted(lookup) != keys:
        raise ValueError("exposure mismatch")
    days = {}
    for key in keys:
        day = date.fromisoformat(key[:8])
        if days.setdefault(day, lookup[key]) != lookup[key]:
            raise ValueError("mixed night")
    if len(days) != 9:
        raise ValueError("night mismatch")
    return dict(
        night=list(days),
        week=[(d - min(days)).days // 7 for d in days],
        channel=list(days.values()),
        pooled=[0] * len(days),
    )


def packed(x):
    n, m = x.shape
    width = 1 << n
    size = 1 << (m - 1).bit_length()
    state = np.zeros((size, width), complex)
    norm = np.linalg.norm(x)
    if not np.isfinite(norm) or norm <= 0:
        raise ValueError("invalid coefficients")
    state[:m, 1 << np.arange(n - 1, -1, -1)] = x.T / norm
    qc = QuantumCircuit(n + (m - 1).bit_length())
    qc.set_statevector(state.ravel())
    qc.h(range(n))
    qc.save_statevector()
    sim = AerSimulator(
        method="statevector",
        device="CPU",
        precision="double",
        max_parallel_threads=2,
        max_parallel_experiments=1,
        max_parallel_shots=1,
    )
    r = sim.run(qc, shots=1).result()
    if not r.success:
        raise ValueError("statevector failure")
    return np.asarray(r.get_statevector()).reshape(size, width)[:m].T * (norm * math.sqrt(width))


def measure(blocks, center, labels):
    idx = [list(dict.fromkeys(labels)).index(t) for t in labels]
    x = np.zeros((max(idx) + 1, blocks.shape[1]))
    np.add.at(x, idx, blocks)
    n = len(x)
    signs = 1.0 - 2.0 * ((np.arange(1 << n)[:, None] >> np.arange(n - 1, -1, -1)) & 1)
    scores = signs @ x
    np.testing.assert_allclose(scores[0], blocks.sum(0), rtol=0, atol=1e-12)
    np.testing.assert_allclose(scores.var(axis=0), (x * x).sum(0), rtol=0, atol=1e-12)
    alternate = packed(x)
    np.testing.assert_allclose(alternate, scores, rtol=0, atol=1e-12)
    if n > 1 and np.max(abs(signs[:, ::-1] @ x - scores)) < 0.1:
        raise ValueError("weak order test")

    def count(values):
        return [int((v >= v[0]).sum()) for v in (values[:, center], values.max(axis=1))]

    fixed, free = count(scores)
    if count(alternate.real) != [fixed, free]:
        raise ValueError("rank drift")
    return dict(
        group=idx,
        assignments=len(signs),
        fixed=fixed,
        free=free,
        variance=float(x[:, center] @ x[:, center]),
        maximum_error=float(abs(alternate - scores).max()),
    )


def upper(n, flags):
    if not 0 <= flags <= n:
        raise ValueError("invalid trial count")
    return 1.0 if n == flags else float(betaincinv(flags + 1, n - flags, 0.95))


def required(flags, target):
    if not 0 < target < 1 or not isinstance(flags, int) or flags < 0:
        raise ValueError("invalid trial budget")
    lo = flags
    hi = max(1, 2 * lo)
    while upper(hi, flags) > target:
        hi *= 2
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if upper(mid, flags) > target:
            lo = mid
        else:
            hi = mid
    if not upper(hi, flags) <= target < upper(hi - 1, flags):
        raise ValueError("trial boundary")
    return hi


def run():
    raw = json.loads((ROOT / "night_blocks.json").read_text())
    blocks = np.array(raw["blocks"])
    center = raw["center"]
    if blocks.shape != (9, 273) or not 0 <= center < 273 or not np.isfinite(blocks).all():
        raise ValueError("invalid night support")
    stats = {name: measure(blocks, center, labels) for name, labels in groups().items()}
    if required(0, 0.01) != math.ceil(math.log(0.05) / math.log1p(-0.01)):
        raise ValueError("zero-event mismatch")
    return dict(
        stats=stats,
        zero_upper={str(n): upper(n, 0) for n in (0, 64, 298, 299)},
        minimum_trials={str(m): [required(f, 0.01 / m) for f in range(3)] for m in (1, 16, 100)},
    )


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, allow_nan=False))
