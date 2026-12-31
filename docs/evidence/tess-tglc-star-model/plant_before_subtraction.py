"""How much of a planted source does the star model take, and does that change the choice between the bin error rules?

The predictions are those of PREDICTIONS-plant-before-subtraction.md. A source of constant flux moves along each of the
84 offset tracks of the far field of sector 59. It enters the bin frames before the star model is fitted; the star
model, its mask and the ePSF grid are then made again from the planted frames. The published plant enters after the
subtraction. Four tracks 16 rows or more apart share a cube, so no 11 pixel patch holds two sources. No random draw
enters.

  plant FOLDER NPZ             per-bin amplitude and variance of the offset tracks: bare, planted before the star
                               model at each flux, and planted after it
  verdict NPZ [--out JSON | --check JSON]
  --self-test
"""

from __future__ import annotations

import copy
import json
import sys
from functools import partial
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2] / "gororoba_quantum"))

import after_gap_frame_halves as fh  # noqa: E402
import bin_error_scaling as bs  # noqa: E402
import gls_forced_recovery as gfr  # noqa: E402
import strap_or_scatter as so  # noqa: E402

import parallel  # noqa: E402

SECTOR = 59
FLUXES = (0.91, 9.1)
RULES = ("none", "drop", "scaled")
SIDE, GROUPS = 42, 21
RETAINED = HERE / "strap-or-scatter" / "remedies-far1.npz"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def group(number: int) -> list[int]:
    """Offset tracks (0 to 83) that share the cube of this number."""
    return [side * SIDE + number + step for side in (0, 1) for step in (0, GROUPS)]


def amplitudes(path: np.ndarray, a: np.ndarray, t: np.ndarray, grid: np.ndarray) -> np.ndarray:
    return np.stack(gfr.gls_track_amplitudes(a, t, path, grid, t_max_days=gfr.T_MAX), axis=-1)


def after(path: np.ndarray, a: np.ndarray, t: np.ndarray, grid: np.ndarray) -> np.ndarray:
    return amplitudes(path, so.with_source(a, path, grid, FLUXES[0]), t, grid)


def plant(folder: Path, target: Path) -> None:
    import tno2_forced_recovery as tf

    require(not target.exists(), f"{target} exists")
    src = tf.source(folder, SECTOR)
    require(src is not None, "the square leaves the science pixels")
    times, pos = tf.ephemeris(folder / str(SECTOR) / "ephem.json")
    t = np.asarray(src.time)
    xy = np.asarray(src.wcs.all_world2pix(np.stack([np.interp(t, times, c) for c in pos.T], 1), 0))
    paths = [xy + o * so.normal(xy) for o in so.OFFSETS]
    a, grid = gfr.residual(src)
    bare = np.stack(parallel.ordered_map(partial(amplitudes, a=a, t=t, grid=grid), paths, min_items=1))
    later = np.stack(parallel.ordered_map(partial(after, a=a, t=t, grid=grid), paths, min_items=1))
    before = np.full((len(FLUXES), *bare.shape), np.nan)
    for f, flux in enumerate(FLUXES):
        for number in range(GROUPS):
            tracks = group(number)
            frames = np.asarray(src.flux, float)
            for k in tracks:
                frames = so.with_source(frames, paths[k], grid, flux)
            made = copy.copy(src)
            made.flux = frames.astype(np.asarray(src.flux).dtype)
            cube, its_grid = gfr.residual(made)
            fits = parallel.ordered_map(
                partial(amplitudes, a=cube, t=t, grid=its_grid), [paths[k] for k in tracks], min_items=1
            )
            before[f, tracks] = np.stack(fits)
            print(flux, number, flush=True)
    np.savez_compressed(target, allow_pickle=False, bare=bare, before=before, after=later, time=t)


def factors(bare: np.ndarray, time: np.ndarray, rule: str) -> tuple[np.ndarray, np.ndarray]:
    """Per track and bin the factor on the variance, and the bins kept. A side takes the ratios of the other side."""
    keep = bs.after_gaps(time) if rule == "drop" else np.ones(len(time), bool)
    out = np.ones(bare.shape[:2])
    if rule == "scaled":
        sides = (slice(0, SIDE), slice(SIDE, 2 * SIDE))
        for own, other in (sides, sides[::-1]):
            out[own] = np.nan_to_num(so.error_ratios(bare[other]), nan=1.0) ** 2
    return out, keep


def scored(table: np.ndarray, bare: np.ndarray, time: np.ndarray, rule: str) -> tuple[np.ndarray, np.ndarray]:
    factor, keep = factors(bare, time, rule)
    snr, flux = so.score(table[..., 0], table[..., 1] * factor, keep)
    return np.asarray(snr), np.asarray(flux)


def contrast(planted: np.ndarray, bare: np.ndarray, tracks: np.ndarray) -> float:
    """The S/N that the source adds, over the offset scatter of the S/N without it."""
    return float(np.median(planted[tracks] - bare[tracks]) / so.spread(bare[tracks]))


def rows(planted: np.ndarray, bare: np.ndarray, time: np.ndarray, flux: float) -> dict[str, Any]:
    every = np.ones(len(bare), bool)
    held = {rule: (scored(planted, bare, time, rule), scored(bare, bare, time, rule)) for rule in RULES}
    out: dict[str, Any] = {}
    for rule, ((snr, got), (snr0, got0)) in held.items():
        part = (got - got0) / flux
        out[rule] = {
            "recovered_fraction": fh.number(float(np.median(part))),
            "recovered_fraction_error": fh.number(fh.jackknife(lambda k, p=part: float(np.median(p[k])), len(part))),
            "recovered_fraction_10_90": [fh.number(v) for v in np.quantile(part, [0.1, 0.9])],
            "flux": fh.number(float(np.median(got))),
            "flux_scatter": fh.number(float(so.spread(got))),
            "offset_scatter": fh.number(float(so.spread(snr0))),
            "snr_over_scatter": fh.number(contrast(snr, snr0, every)),
        }
    for first, second in (("scaled", "none"), ("scaled", "drop"), ("drop", "none")):

        def ratio(k: np.ndarray, a: str = first, b: str = second) -> float:
            return float(np.log(contrast(held[a][0][0], held[a][1][0], k) / contrast(held[b][0][0], held[b][1][0], k)))

        value, error = ratio(every), fh.jackknife(ratio, len(bare))
        out[f"{first}/{second}"] = {
            "log_ratio": fh.number(value),
            "error": fh.number(error),
            "reading": "wins" if value > 2 * error else "loses" if value < -2 * error else "tie",
        }
    return out


def verdict(path: Path) -> dict[str, Any]:
    with np.load(path, allow_pickle=False) as data:
        bare, before, later, time = (data[k] for k in ("bare", "before", "after", "time"))
    with np.load(RETAINED, allow_pickle=False) as data:
        old = data["tables"][1:85, 0]
    off = max(
        float(np.nanmax(np.abs(new - was) / np.sqrt(old[:, 0, :, 1:])))
        for new, was in ((bare, old[:, 0]), (later, old[:, 1]))
    )
    same = all(
        np.array_equal(np.isfinite(new), np.isfinite(was)) for new, was in ((bare, old[:, 0]), (later, old[:, 1]))
    )
    held = np.isfinite(bare[..., 0]).any(axis=0)
    bare, before, later, time = bare[:, held], before[:, :, held], later[:, held], time[held]
    require(
        all(np.array_equal(np.isfinite(before[f]), np.isfinite(bare)) for f in range(len(FLUXES))),
        "a plant changes which bins have a fit",
    )
    record = {f"before_{flux}": rows(before[f], bare, time, flux) for f, flux in enumerate(FLUXES)}
    record["after_0.91"] = rows(later, bare, time, FLUXES[0])
    faint = record["before_0.91"]
    order = sorted(RULES, key=lambda r: -float(faint[r]["snr_over_scatter"]))
    best = all(faint[f"scaled/{other}"]["reading"] == "wins" for other in ("none", "drop"))
    return {
        "retained_departure_in_errors": fh.number(off),
        "retained_same_bins": same,
        "plants": record,
        "order": order,
        "verdict": "scaled is best" if best else f"undecided, {order[0]} leads",
    }


def self_test() -> None:
    seen = sorted(k for number in range(GROUPS) for k in group(number))
    require(seen == list(range(2 * SIDE)), "the groups do not hold each track once")
    gaps = [abs(so.OFFSETS[i] - so.OFFSETS[j]) for n in range(GROUPS) for i in group(n) for j in group(n) if i < j]
    require(min(gaps) >= 16, f"two sources {min(gaps)} rows apart")
    time = np.r_[np.arange(20) * 0.125, 6 + np.arange(20) * 0.125]
    k, b = np.indices((2 * SIDE, 40), dtype=float)
    wave = np.sin(12.9898 * k + 78.233 * b + 0.37 * k * b)
    size = np.where((b >= 20) & (b < 26), 10.0, 1.0)
    bare = np.stack([wave * size, np.ones_like(wave)], axis=-1)
    planted = bare.copy()
    planted[..., 0] += 0.9 * 2.0
    found = rows(planted, bare, time, 2.0)
    for rule in RULES:
        require(abs(found[rule]["recovered_fraction"] - 0.9) < 1e-6, f"{rule} misses the planted loss")
    require(found["scaled/none"]["log_ratio"] > 0, f"scaling does not help beside loud bins: {found}")
    np.testing.assert_allclose(
        factors(bare, time, "scaled")[0][:, 30:], factors(bare, time, "scaled")[0][:, 30:].clip(1)
    )
    print("self-test passed")


def main() -> None:
    args = sys.argv[1:]
    if args == ["--self-test"]:
        self_test()
    elif args[:1] == ["plant"] and len(args) == 3:
        plant(Path(args[1]), Path(args[2]))
    elif args[:1] == ["verdict"] and len(args) in (2, 4):
        text = json.dumps(verdict(Path(args[1])), indent=1, sort_keys=True) + "\n"
        if args[2:3] == ["--out"]:
            Path(args[3]).write_text(text)
        elif args[2:3] == ["--check"]:
            require(Path(args[3]).read_text() == text, "the record differs")
            print("reproduced")
        else:
            print(text, end="")
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
