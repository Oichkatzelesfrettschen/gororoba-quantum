"""Compare repeated batched likelihood scores with the scalar calibration on registered nights."""

import argparse
import json
import platform
import statistics
import time
from pathlib import Path

import gls
import numpy as np
import score_cache


def benchmark(cache):
    samples = list(score_cache.read_cache(cache))
    reference = gls.parallel.ordered_map(gls.solve_night, samples)
    expected = np.full((3, len(samples), len(gls.EAST)), np.nan)
    for i, pair in enumerate(reference):
        if pair is not None:
            expected[:, i] = [pair[1][name] for name in ("diagonal", "block", "full")]
    active = np.isfinite(expected[0]).any(1)
    center = len(gls.EAST) // 2
    test = np.flatnonzero(gls.EAST > 10).tolist()

    def peaks(values):
        return [
            (np.argsort(v[active, center]).tolist(), gls.reference_noise.bounds(v[active], center, test)["known_ge"])
            for v in values
        ]

    oracle = peaks(expected)
    times = []
    for _ in range(20):
        start = time.perf_counter()
        actual = gls.lr.batch_scores(samples)
        times.append(time.perf_counter() - start)
        np.testing.assert_allclose(actual, expected, rtol=0, atol=1e-10, equal_nan=True)
        if peaks(actual) != oracle:
            raise ValueError("changed order or control rank")
    return dict(
        python=platform.python_version(),
        numpy=np.__version__,
        total=len(samples),
        retained=int(active.sum()),
        elapsed_seconds=times,
        median_seconds=statistics.median(times),
        max_error=float(np.nanmax(abs(expected - actual))),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("cache", type=Path)
    print(json.dumps(benchmark(parser.parse_args().cache), indent=2, allow_nan=False))
