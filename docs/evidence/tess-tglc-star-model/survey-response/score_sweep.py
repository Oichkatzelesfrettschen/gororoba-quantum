"""Time exact full GLS replays in fresh Python processes under an explicit CPU cap."""

import argparse
import json
import os
import platform
import statistics
import subprocess
import sys
import time
from importlib.metadata import version
from pathlib import Path

import gls

HERE = Path(__file__).resolve().parent
THREADS = ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS")


def layouts(cap: int) -> list[tuple[int, int]]:
    """Spawned workers use one native thread. Only serial runs vary the native limit."""
    if cap < 1:
        raise ValueError("positive CPU limit required")
    sizes = sorted({n for n in (1, 2, 4, 8, cap) if n <= cap})
    return [(n, 1) for n in sizes] + [(1, n) for n in sizes if n > 1]


def accounting() -> dict[str, float]:
    """Cumulative reaped child costs. OS support and block accounting vary."""
    try:
        import resource
    except ImportError:
        return {}
    counters = resource.getrusage(resource.RUSAGE_CHILDREN)
    return dict(
        user_s=counters.ru_utime,
        system_s=counters.ru_stime,
        voluntary=counters.ru_nvcsw,
        involuntary=counters.ru_nivcsw,
        major_faults=counters.ru_majflt,
        minor_faults=counters.ru_minflt,
        block_inputs=counters.ru_inblock,
        block_outputs=counters.ru_oublock,
    )


def pressure() -> dict[str, float]:
    """System-wide Linux stall counters in seconds. Peers contribute to them."""
    result = {}
    for kind in ("cpu", "io", "memory"):
        try:
            path = Path("/proc/pressure") / kind
            line = path.read_text().splitlines()[0]
            result[kind + "_some_s"] = int(line.split("total=")[1]) / 1e6
        except (OSError, ValueError, IndexError) as _error:
            continue
    return result


def compare(cache: Path, cap: int, repeats: int) -> dict:
    if repeats < 3:
        raise ValueError("at least three rounds required")
    budget = min(cap, gls.parallel.workers())
    cases = layouts(budget)
    samples: dict[tuple[int, int], list[float]] = {key: [] for key in cases}
    trace = []
    for i in range(repeats):
        for workers, native in cases if i % 2 == 0 else cases[::-1]:
            env = {**os.environ, **dict.fromkeys(THREADS, str(native)), "GOROROBA_WORKERS": str(workers)}
            before = accounting() | pressure()
            start = time.perf_counter()
            subprocess.run(
                [sys.executable, str(HERE / "score_cache.py"), "--", str(cache.resolve())],
                check=True,
                env=env,
                timeout=60,
            )
            elapsed = time.perf_counter() - start
            after = accounting() | pressure()
            samples[workers, native].append(elapsed)
            delta = {k: after[k] - v for k, v in before.items() if k in after and after[k] >= v}
            trace.append(dict(round=i, workers=workers, native_limit=native, seconds=elapsed, counters=delta))
    rows: list[dict] = [
        dict(workers=w, native_limit=t, seconds=times, median=statistics.median(times))
        for (w, t), times in samples.items()
    ]
    return dict(
        cpu_limit=budget,
        architecture=platform.machine(),
        system=platform.system(),
        python=platform.python_version(),
        numpy=version("numpy"),
        registration=json.loads((HERE / "score-cache.json").read_text()),
        scope="fresh interpreter, cache read, full GLS, exact JSON comparison, process exit",
        trace=trace,
        runs=sorted(rows, key=lambda row: row["median"]),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache", type=Path)
    parser.add_argument("--cores", required=True, type=int)
    parser.add_argument("--rounds", default=3, type=int)
    args = parser.parse_args()
    print(json.dumps(compare(args.cache, args.cores, args.rounds), indent=2, allow_nan=False))
