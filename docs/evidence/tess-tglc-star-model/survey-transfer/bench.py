"""Compare complete CPU evaluations on identical night coefficients."""

import json
import time

import family
import numpy as np
import signs


def separate(x):
    norms = np.linalg.norm(x, axis=0)
    return signs.evaluate(signs.simulator(2), [signs.circuit(col) for col in (x / norms).T]) * norms


def dense(x):
    return (1.0 - 2.0 * ((np.arange(512)[:, None] >> np.arange(8, -1, -1)) & 1)) @ x


def run():
    blocks = np.asarray(json.loads((family.ROOT / "night_blocks.json").read_text())["blocks"])
    truth = dense(blocks)
    methods = (separate, family.packed, dense)
    elapsed = {f.__name__: [] for f in methods}
    for cycle in range(7):
        for f in methods[:: (-1) ** cycle]:
            start = time.perf_counter_ns()
            actual = f(blocks)
            duration = time.perf_counter_ns() - start
            np.testing.assert_allclose(actual, truth, rtol=0, atol=1e-12)
            if cycle:
                elapsed[f.__name__].append(duration / 1e6)
    return dict(ms=elapsed, median_ms={k: float(np.median(t)) for k, t in elapsed.items()})


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, allow_nan=False))
