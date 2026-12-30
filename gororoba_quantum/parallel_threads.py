"""Thread maps under the process budget of parallel.py.

parallel.py keeps its bytes, since evidence ledgers and a frozen simulator case bind them, so the thread map lives
here and takes its bound from parallel.workers(). It serves a function that releases the GIL and writes into arrays
the caller shares, which parallel.ordered_map's process pool would copy.

Usage: python3 gororoba_quantum/parallel_threads.py --self-test
"""

from __future__ import annotations

import argparse
import threading
import time
from collections.abc import Callable, Sequence
from concurrent.futures import ThreadPoolExecutor
from typing import Any

import parallel


def ordered_thread_map(function: Callable[[Any], Any], items: Sequence[Any], count: int | None = None) -> list[Any]:
    """[function(item) for item in items] on at most min(count, parallel.workers()) threads, in item order.

    The first exception propagates once every started call has ended.
    """
    budget = parallel.workers()
    threads = min(budget if count is None else count, budget, len(items))
    if threads <= 1:
        return [function(item) for item in items]
    with ThreadPoolExecutor(max_workers=threads) as pool:
        return list(pool.map(function, items))


def _square(item: int) -> int:
    return item * item


def _thread_ident(_item: int) -> int:
    time.sleep(0.001)
    return threading.get_ident()


def self_test() -> str:
    items = list(range(257))
    if ordered_thread_map(_square, items) != [_square(item) for item in items]:
        raise SystemExit("parallel_threads: the thread map differs from the serial loop")
    bound = min(2, parallel.workers())
    idents = set(ordered_thread_map(_thread_ident, items, 2))
    if len(idents) > bound:
        raise SystemExit(f"parallel_threads: {len(idents)} threads ran against a bound of {bound}")
    if ordered_thread_map(_square, items, 1) != [_square(item) for item in items]:
        raise SystemExit("parallel_threads: the serial route differs from the loop")
    return f"parallel_threads: order kept; at most {bound} threads ran under a request of 2"


def main() -> int:
    parser = argparse.ArgumentParser(prog="parallel_threads.py")
    parser.add_argument("--self-test", action="store_true")
    if not parser.parse_args().self_test:
        parser.error("--self-test is the only action")
    print(self_test())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
