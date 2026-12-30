"""Offline cross-check of all 512 signed sums on 16 deterministic real vectors."""

import json
import resource
import time
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator

from tess.detector_controls import sign_maxima


def circuit(col):
    qc = QuantumCircuit(9)
    v = np.zeros(512, complex)
    v[1 << np.arange(8, -1, -1)] = col
    qc.set_statevector(v)
    qc.h(range(9))
    qc.save_statevector()
    return qc


def simulator(k):
    return AerSimulator(
        method="statevector",
        device="CPU",
        precision="double",
        max_parallel_threads=k,
        max_parallel_experiments=k,
        max_parallel_shots=1,
    )


def evaluate(sim, items):
    result = sim.run(items, shots=1).result()
    if not result.success:
        raise RuntimeError("Aer run failed")
    return np.column_stack([np.asarray(result.get_statevector(j)) for j in range(len(items))]) * np.sqrt(512)


def sky_check(sim, signs):
    data = json.loads(Path("night_blocks.json").read_text())
    x = np.asarray(data["blocks"])
    index = data["center"]
    norms = np.linalg.norm(x, axis=0)
    if x.shape != (9, 273) or not 0 <= index < x.shape[1] or not np.all(np.isfinite(norms) & (norms > 0)):
        raise ValueError("invalid night blocks")
    expected = signs @ x
    observed = evaluate(sim, [circuit(col) for col in (x / norms).T]) * norms
    np.testing.assert_allclose(observed, expected, rtol=0, atol=1e-12)

    def ranks(scores):
        return [int((v >= v[0]).sum()) for v in (scores[:, index], scores.max(axis=1))]

    np.testing.assert_allclose(sign_maxima(x), observed.real.max(axis=1), atol=1e-12, rtol=0)
    if ranks(observed.real) != ranks(expected):
        raise ValueError("unstable ranks")
    return dict(count=observed.size, error=float(abs(observed - expected).max()), ranks=ranks(observed.real))


def run():
    x = np.sin(np.arange(1, 145).reshape(9, 16) * 0.43)
    x /= np.linalg.norm(x, axis=0)
    signs = 1.0 - 2.0 * ((np.arange(512)[:, None] >> np.arange(8, -1, -1)) & 1)
    truth = signs @ x
    np.testing.assert_allclose(sign_maxima(x), truth.max(1), atol=1e-12, rtol=0)
    jobs = [circuit(col) for col in x.T]
    one, two = simulator(1), simulator(2)
    methods = {
        "serial": lambda: np.column_stack([evaluate(one, [c]) for c in jobs]),
        "batch1": lambda: evaluate(one, jobs),
        "batch2": lambda: evaluate(two, jobs),
        "numpy": lambda: signs @ x,
    }
    timing = {k: [] for k in methods}
    errors = {}
    for i in range(6):
        for name in list(methods)[:: (-1) ** i]:
            start = time.perf_counter_ns()
            data = methods[name]()
            elapsed = (time.perf_counter_ns() - start) / 1e6
            if i:
                timing[name].append(elapsed)
            if not np.isfinite(data).all():
                raise ValueError("nonfinite transform")
            errors[name] = max(errors.get(name, 0), float(abs(data - truth).max()))
            if errors[name] > 1e-12:
                raise ValueError(name)
    mutant = float(abs(signs[:, ::-1] @ x - truth).max())
    if mutant < 0.1:
        raise ValueError("weak orientation test")
    print(
        json.dumps(
            dict(
                sky=sky_check(two, signs),
                ms=timing,
                median_ms={k: float(np.median(v)) for k, v in timing.items()},
                error=errors,
                mutant=mutant,
                max_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            ),
            indent=2,
            allow_nan=False,
        )
    )


if __name__ == "__main__":
    run()
