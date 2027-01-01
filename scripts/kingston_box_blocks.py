"""Exact order enumeration and conditional planning for the signed Kingston contrast. Offline only."""

import argparse
import itertools
import json
import math
from datetime import datetime
from typing import Any

import kingston_focus_box as focus
import numpy as np
from scipy.special import roots_genlaguerre
from scipy.stats import binom, norm, t

box = focus.box
FILE = box.CASE.with_name("kingston-blocks.json")
RAW = box.ROOT / "results/live/2026-12-30T021736.623400Z/raw/dcq6jkqqamls73fnjm30/"
META = "91616aeba6560093cdc6154d57a42054c7afa5cd11c38575932437486c744df4"
METRICS = "f178c7418b05a50828231d7300b9721403de392d2870f9e6fc39e44d0941be8a"
ALPHA = 0.001
PAIRS = tuple(itertools.product(focus.MAPS, (1, -1)))
ORDERS = tuple(itertools.product(itertools.permutations(PAIRS), (False, True)))


def archive() -> dict[str, Any]:
    data = []
    for name, pin in (("result_metadata", META), ("job_metrics", METRICS)):
        raw = (RAW / f"{name}.json").read_bytes()
        if box.digest(raw) != pin:
            raise ValueError("timing receipt changed")
        data.append(json.loads(raw))
    meta, metrics = data
    (chunk,) = meta["executor"]["chunk_timing"]
    ids = sorted(p["idx_item"] for p in chunk["parts"])
    if ids != list(range(138)):
        raise ValueError("unexpected historical chunk")
    duration = round(
        (datetime.fromisoformat(chunk["stop"]) - datetime.fromisoformat(chunk["start"])).total_seconds() * 1e9
    )
    return {
        "pubs": len(ids),
        "chunk_ns": duration,
        "residual_ns": duration - metrics["circuits_execution_time_ns"],
        "shots": meta["shots"],
        "rep_delay": meta["options"]["execution"]["rep_delay"],
        "order_verified": False,
    }


def block(code: int, parity: int) -> list[tuple[str, int, str, int, int]]:
    """One of 24 pair orders times two independent orientations. No random draw here."""
    if type(code) is not int or not 0 <= code < 48 or parity not in (0, 1):
        raise ValueError("invalid design index")
    order, flip = ORDERS[code]
    waits = (310, 0) if flip else (0, 310)
    return [("plant", w, k, s, q) for k in ("Y", "X") for q, s in order for w in waits] + [
        (label, w, k, s, q)
        for label, w, k in (("null", 310 * parity, "Y"), ("center", 0, "X"), ("shift", 0, "X"))
        for q, s in order
    ]


def check_windows(expected: list[str], windows: list[tuple[str, int, int]], guard_ns: int) -> None:
    """Necessary timing condition only. Identities bind block, row, shots and ISA upstream."""
    if type(guard_ns) is not int or guard_ns < 0 or not expected or len(set(expected)) != len(expected):
        raise ValueError("invalid plan")
    if [key for key, _, _ in windows] != expected:
        raise ValueError("missing, repeated or reordered item")
    previous = None
    for _, start, stop in windows:
        if type(start) is not int or type(stop) is not int or not 0 <= start < stop:
            raise ValueError("invalid timing")
        if previous is not None and start - previous < guard_ns:
            raise ValueError("overlap or insufficient separation")
        previous = stop


def sign_probability(positive: int, negative: int) -> float:
    n = positive + negative
    return min(1.0, 2 * sum(math.comb(n, j) for j in range(min(positive, negative) + 1)) / 2**n)


def power(b: int, m: int, rho: float, k: float, c: float, signal: float) -> list[float | None]:
    """Gaussian exchangeable block model. k correlates mapping changes, c correlates block contrasts."""
    sigma = math.sqrt(2 * (1 + (m - 1) * rho) * (1 - k) / m)
    se = sigma * math.sqrt((1 + (b - 1) * c) / b)
    inflation = math.sqrt((1 + (b - 1) * c) / (1 - c))
    critical = t.isf(ALPHA / 2, b - 1)
    naive = 2 * t.sf(critical / inflation, b - 1)
    x, weights = roots_genlaguerre(96, (b - 1) / 2 - 1)
    threshold = critical * np.sqrt(2 * x / (b - 1))
    adjusted = weights @ (norm.cdf(signal / se - threshold) + norm.cdf(-signal / se - threshold)) / weights.sum()
    cutoff = max(j for j in range(b // 2 + 1) if sign_probability(j, b - j) <= ALPHA)
    p = norm.cdf(signal / sigma)
    signs = binom.cdf(cutoff, b, p) + binom.sf(b - cutoff - 1, b, p)
    return [round(float(x), 8) for x in (se, naive, adjusted)] + [None if c else round(float(signs), 8)]


def drift(gains: dict[int, float], mode: str) -> dict[str, float]:
    """Evaluate all primary position assignments on noiseless quadratures."""
    out = []
    for code in range(48):
        rows = block(code, 0)[:16]
        if mode == "sorted":
            rows.sort(key=lambda r: (r[2] == "X", (r[4] == 151) == bool(r[1])))
        data = {}
        prev = 0
        for j, (_, w, k, s, q) in enumerate(rows):
            angle = 0.082 * bool(w) if mode == "common" else 0.2 * (j / 15 - 0.5)
            if mode == "carry":
                angle = 0.12 * prev * (1 if q == 151 else 0)
            prev = int(bool(w))
            data[q, w, s, k] = s * gains[q] * (math.cos(angle) if k == "X" else math.sin(angle))
        dy = []
        phase = []
        for q in focus.MAPS:
            z = [complex(*[(data[q, w, 1, k] - data[q, w, -1, k]) / 2 for k in ("X", "Y")]) for w in (0, 310)]
            dy.append((z[1] - z[0]).imag)
            phase.append(math.atan2(z[1].imag, z[1].real) - math.atan2(z[0].imag, z[0].real))
        out.append([dy[0] - dy[1], phase[0] - phase[1]])
    d, a = np.array(out).T
    return {
        "mean_D": round(float(d.mean()), 8),
        "max_abs_D": round(float(abs(d).max()), 8),
        "mean_phase": round(float(a.mean()), 8),
        "veto_survivors": int(((d * a > 0) & (abs(a) > 0.04)).sum()),
    }


def report() -> dict[str, Any]:
    timing = archive()
    rows = focus.replay()["schedule"]
    lookup = {tuple(row[:5]): row for row in rows[:64]}
    gains = {q: (lookup["plant", 0, "X", 1, q][8] - lookup["plant", 0, "X", -1, q][8]) / 2 for q in focus.MAPS}
    grid = []
    stats = []
    for m in (128, 256, 512):
        b = 10240 // m
        pubs = 28 * b
        for div in (16, 8):
            shots = b * (8 * m + 20 * (m // div))
            ns = sum(
                (250000 + lookup[r][6]) * (m if j < 8 else m // div)
                for parity in (0, 1)
                for j, r in enumerate(block(0, parity))
            ) * (b // 2)
            residual = timing["residual_ns"]
            grid.append(
                [
                    b,
                    m,
                    m // div,
                    pubs,
                    shots,
                    round(ns / 1e9 + 2.3, 8),
                    round(ns / 1e9 + 5, 8),
                    round(ns / 1e9 + 5 + 0.001 * pubs, 8),
                    round((ns + residual * pubs / 138) / 1e9, 8),
                    round((25e9 - ns) / pubs, 2),
                ]
            )
        for rho, k, c in (
            (0.0, 0.0, 0.0),
            (0.001, 0.0, 0.0),
            (0.001, 0.5, 0.0),
            (0.001, -0.5, 0.0),
            (0.001, 0.0, 0.02),
            (0.001, 0.0, 0.1),
        ):
            stats.append([b, rho, k, c, *power(b, m, rho, k, c, gains[151] * math.sin(0.082))])
    return {
        "schema": "kingston-blocks-v1",
        "live_ceiling": 0,
        "source": box.CASE_HASH,
        "timing": timing,
        "design_columns": "B m control PUBs shots fixed_s stress_s plus_ms_s variable_s slack_ns_per_pub",
        "grid": grid,
        "stats_columns": "B rho mapping_corr block_corr SE naive_null adjusted_power sign_power",
        "stats": stats,
        "faults": {mode: drift(gains, mode) for mode in ("common", "linear", "carry", "sorted")},
        "orders": focus.binding([block(i, p) for i in range(48) for p in (0, 1)]),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = report()
    if args.check:
        if result != json.loads(FILE.read_bytes()):
            raise ValueError("block audit differs")
        print("Offline block audit verified. Timing unresolved. No acquisition.")
    else:
        print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
