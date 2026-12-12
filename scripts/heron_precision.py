"""Finite-job sensitivity from ordered historical outcomes under a declared bootstrap model."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import beta

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gororoba_quantum"))

import heron_offset_crossover as replay  # noqa: E402

import heron_crossover as hc  # noqa: E402
import parallel  # noqa: E402
import qrng_seeds  # noqa: E402

DRAW = "docs/evidence/anu_qrng/draw-2026-12-12T172613Z.json"
TRIALS = 1024
BLOCKS = 32
SHOTS = 512


def entropy() -> list[int]:
    record = qrng_seeds.read_record(DRAW)
    values = record["values"]
    raw = json.loads(record["raw"])["data"]
    if record["type"] != "uint16" or len(values) != 64 or any(type(x) is not int for x in [*values, *raw]):
        raise ValueError("invalid crossover draw")
    return list(values)


def rejects(scores: list[int]) -> bool:
    extreme, total = hc.frame_tail(scores)
    return 20 * extreme <= total


def trial_scores(bits: np.ndarray, tiles: int, rng: np.random.Generator) -> np.ndarray:
    """Resample whole batches. Preserve simultaneous tile covariance within each historical arm."""
    if bits.dtype != np.bool_ or bits.shape != (4, 8, SHOTS * BLOCKS) or tiles not in (6, 12):
        raise ValueError("expected paired groups on eight historical tiles")
    rates = bits.reshape(4, 8, BLOCKS, SHOTS).mean(axis=-1)
    centered = rates - rates.mean(axis=-1, keepdims=True)
    # Give each six-tile panel its own sample of placements and batches.
    shape = (TRIALS, tiles // 6, 4, BLOCKS)
    groups = rng.integers(BLOCKS, size=shape)
    positions = rng.permuted(np.broadcast_to(np.arange(8), (*shape[:2], 8)), axis=2)[:, :, :6]
    sampled = centered[np.arange(4)[None, None, :, None, None], positions[:, :, None, None, :], groups[..., None]]
    panel = sampled.mean(axis=(1, 4))
    error = panel[:, 0] - panel[:, 1] - panel[:, 2] + panel[:, 3]
    stress = np.linspace(-0.005, 0.005, BLOCKS) + np.tile([0.005, -0.005], BLOCKS // 2)
    swaps = 2 * rng.integers(2, size=(TRIALS, BLOCKS)) - 1
    residual = (error + stress) * swaps
    return np.rint((residual[None, :, :] + np.array([0, -0.015, 0.015])[:, None, None]) * tiles * SHOTS).astype(
        np.int64
    )


def main() -> None:
    words = entropy()
    rng = np.random.default_rng(words[:16])
    order = np.random.default_rng(words[16:32]).permuted(np.tile(np.arange(10), (6, 1)), axis=1)
    swaps = np.unpackbits(np.asarray(words[48:], dtype=">u2").view(np.uint8), bitorder="big")[:30].astype(bool)
    cells = hc.concurrent_cells(order, swaps)
    exposure = np.full_like(cells, SHOTS)
    scores = hc.concurrent_scores(cells, (cells % 4 == 3).astype(int), exposure, SHOTS)
    if not np.all(scores == [8, 2]):
        raise ValueError("concurrent signal recovery failed")
    print(json.dumps({"concurrent_rows": len(cells) * 4, "tile_counts_per_added_T_plus": scores[0].tolist()}))
    bits = np.concatenate([entry[1] for entry in replay.history()])
    for tiles in (6, 12):
        scores = trial_scores(bits, tiles, rng)
        decisions = parallel.ordered_map(rejects, scores.reshape(-1, BLOCKS).tolist())
        counts = np.asarray(decisions).reshape(3, TRIALS).sum(axis=1)
        lower = [float(beta.ppf(0.05 / 4, n, TRIALS - n + 1)) if n else 0.0 for n in counts[1:]]
        if min(lower) < 0.8 or counts[0] > 0.05 * TRIALS:
            raise ValueError("historical sensitivity misses the declared model thresholds")
        print(
            json.dumps(
                {
                    "tiles": tiles,
                    "trials": TRIALS,
                    "null_minus_plus": counts.tolist(),
                    "lower_power": lower,
                    "power_pass": min(lower) >= 0.8,
                }
            ),
            flush=True,
        )


if __name__ == "__main__":
    main()
