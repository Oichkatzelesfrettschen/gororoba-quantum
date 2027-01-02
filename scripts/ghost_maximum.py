"""Whether the search of scripts/ghost_residual.py stops short of the likelihood maximum of its combination.

That search moves one parameter at a time. This script moves all of them at once by Fisher scoring on the multinomial
likelihood, with damping and the same boxes, from the retained fit and from starts spread over the boxes. Agreement of
the ends says that the distance left is the model's and not the search's; a spread of one parameter between ends of
equal likelihood says that the counts do not identify it.

Usage:
    "$PYTHON" scripts/ghost_maximum.py --out docs/evidence/ghost-error-residual/maximum.json
    "$PYTHON" scripts/ghost_maximum.py --check docs/evidence/ghost-error-residual/maximum.json
    "$PYTHON" scripts/ghost_maximum.py --self-test
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]

import ghost_residual  # noqa: E402

SOURCE = ROOT / "docs/evidence/ghost-error-residual/result.json"
STARTS = 6
STEP = 0.02
GAIN = 0.01
ROUNDS = 40
TRIES = 8
LIKELIHOOD_SLACK = 1e-4
GOLDEN = (math.sqrt(5) - 1) / 2
SHARED = {("c",), ("r",), ("kappa",), ("m",)}
Free = list[tuple[Any, tuple[int, ...]]]

require = ghost_residual.require


def coordinate(name: Any, value: float) -> float:
    """Factors move by their logarithm; kappa and m move in the linear units of the search."""
    unit = ghost_residual.KINDS[name[0]][2]
    return math.log(value) if unit is None else value / unit


def value_of(name: Any, x: float) -> float:
    low, high, unit = ghost_residual.KINDS[name[0]]
    return min(max(math.exp(x) if unit is None else x * unit, low), high)


def box(name: Any) -> tuple[float, float]:
    low, high, _ = ghost_residual.KINDS[name[0]]
    return coordinate(name, low), coordinate(name, high)


def free_parameters(model: Any, params: list[Any], rungs: list[str]) -> Free:
    """Each parameter that enters a law, with the replicas that share it: the run, or one group for a local factor."""
    out: Free = []
    for name in sorted(ghost_residual.entering(model, params, rungs), key=str):
        if name in SHARED:
            out.append((name, tuple(range(len(params)))))
            continue
        for group in ghost_residual.groups_of(model.replicas):
            held = tuple(k for k in group if name in params[k])
            if any(ghost_residual.calibrated_rate(model.replicas[k], name) for k in held):
                out.append((name, held))
    return out


def placed(params: list[Any], free: Free, x: np.ndarray) -> list[Any]:
    out = [dict(p) for p in params]
    for (name, held), place in zip(free, x, strict=True):
        for k in held:
            out[k][name] = value_of(name, float(place))
    return out


def likelihood(model: Any, laws: list[np.ndarray]) -> float:
    pairs = zip(model.replicas, laws, strict=True)
    return float(sum(ghost_residual.log_likelihood(replica["fit"], law) for replica, law in pairs))


def laws_at(model: Any, params: list[Any]) -> list[np.ndarray]:
    return list(model.laws([(k, p, False) for k, p in enumerate(params)]))


def climb(model: Any, params: list[Any], rungs: list[str]) -> tuple[list[Any], float]:
    """Parameters and log-likelihood where a joint step gains less than GAIN."""
    free = free_parameters(model, params, rungs)
    low, high = (np.array([box(name)[side] for name, _ in free]) for side in (0, 1))
    x = np.array([coordinate(name, params[held[0]][name]) for name, held in free])
    laws = laws_at(model, placed(params, free, x))
    best, damping = likelihood(model, laws), 1e-2
    for _ in range(ROUNDS):
        steps = np.where(x + STEP <= high, STEP, -STEP)
        requests, places = [], []
        for j, (_, held) in enumerate(free):
            moved = x.copy()
            moved[j] += steps[j]
            at = placed(params, free, moved)
            requests += [(k, at[k], False) for k in held]
            places += [(j, k) for k in held]
        slopes: list[dict[int, np.ndarray]] = [{} for _ in params]
        for (j, k), law in zip(places, model.laws(requests), strict=True):
            slopes[k][j] = (law - laws[k]) / steps[j]
        information, gradient = np.zeros((len(x), len(x))), np.zeros(len(x))
        for replica, law, slope in zip(model.replicas, laws, slopes, strict=True):
            if not slope:
                continue
            p, held_by = np.maximum(law, 1e-12), np.array(list(slope))
            rows = np.array(list(slope.values()))
            gradient[held_by] += rows @ (replica["fit"] / p)
            information[np.ix_(held_by, held_by)] += replica["fit"].sum() * (rows / p) @ rows.T
        # A parameter at a bound that the slope pushes outward stays there.
        outward = ((x <= low + 1e-9) & (gradient < 0)) | ((x >= high - 1e-9) & (gradient > 0))
        index = np.flatnonzero(~outward & (np.diag(information) > 1e-9))
        gain = 0.0
        for _ in range(TRIES):
            block = information[np.ix_(index, index)]
            damped = block + damping * np.diag(np.diag(block))
            step = np.linalg.lstsq(damped, gradient[index], rcond=1e-12)[0]
            moved = x.copy()
            moved[index] = np.clip(x[index] + np.clip(step, -1, 1), low[index], high[index])
            tried = laws_at(model, placed(params, free, moved))
            reached = likelihood(model, tried)
            if reached > best:
                gain, x, laws, best, damping = reached - best, moved, tried, reached, max(damping / 5, 1e-6)
                break
            damping *= 6
        model.cache.clear()
        if gain < GAIN:
            break
    return placed(params, free, x), best


def spread_start(model: Any, params: list[Any], rungs: list[str], start: int) -> list[Any]:
    """Start 0 is params; the others place each free parameter in the middle 70 percent of its box, without a seed."""
    if start == 0:
        return params
    free = free_parameters(model, params, rungs)
    places = []
    for j, (name, _) in enumerate(free):
        low, high = box(name)
        places.append(low + (high - low) * (0.15 + 0.7 * math.fmod((j + 1) * start * GOLDEN, 1.0)))
    return placed(params, free, np.array(places))


def score(model: Any, params: list[Any]) -> dict[str, float]:
    return {
        "log_likelihood": likelihood(model, laws_at(model, params)),
        "fit": float(np.mean(ghost_residual.fit_distances(model, params))),
        "held": float(np.mean(ghost_residual.held_distances(model, params))),
        "p95": float(ghost_residual.null_distances(model, params)["p95"]),
    }


def combinations() -> dict[str, tuple[list[str], list[Any]]]:
    runs = json.loads(SOURCE.read_text(encoding="utf-8"))["runs"]
    rows = {name: run["rungs"]["5"] for name, run in runs.items()}
    return {name: (row["rungs"], [ghost_residual.decode(p) for p in row["params"]]) for name, row in rows.items()}


def run(path: Path) -> None:
    out: dict[str, Any] = {}
    models = ghost_residual.load_models()
    for name, (rungs, params) in combinations().items():
        model = models[name]
        out[name] = {"rungs": rungs, "search": score(model, params), "ends": []}
        print(f"{name} search {out[name]['search']}", flush=True)
        for start in range(STARTS):
            found, _ = climb(model, spread_start(model, params, rungs, start), rungs)
            row = {**score(model, found), "params": [ghost_residual.encode(p) for p in found]}
            out[name]["ends"].append(row)
            print(f"  start {start}: {row['log_likelihood']:.1f} held {row['held']:.4f}", flush=True)
    path.write_text(json.dumps(out) + "\n", encoding="utf-8")


def compare(found: dict[str, float], kept: dict[str, float], what: str) -> None:
    """Distances within 1e-9; the log-likelihood, a sum near 1e4 to 1e5, within LIKELIHOOD_SLACK."""
    require(found.keys() == kept.keys(), f"{what}: keys differ")
    for key, value in found.items():
        slack = LIKELIHOOD_SLACK if key == "log_likelihood" else 1e-9
        require(abs(value - kept[key]) <= slack, f"{what} {key}: {value} differs from the retained {kept[key]}")


def check(path: Path) -> None:
    retained = json.loads(path.read_text(encoding="utf-8"))
    models, fits = ghost_residual.load_models(), combinations()
    require(list(retained) == list(fits), "the runs differ")
    for name, (rungs, params) in fits.items():
        model, kept = models[name], retained[name]
        require(kept["rungs"] == rungs and len(kept["ends"]) == STARTS, f"{name}: rungs or starts differ")
        compare(score(model, params), kept["search"], f"{name} search")
        for start, end in enumerate(kept["ends"]):
            found = [ghost_residual.decode(p) for p in end["params"]]
            ghost_residual.require_parameters(model, found, rungs, f"{name} end {start}")
            scores = {key: value for key, value in end.items() if key != "params"}
            compare(score(model, found), scores, f"{name} end {start}")
        tops = [end["log_likelihood"] for end in kept["ends"]]
        require(max(tops) >= kept["search"]["log_likelihood"], f"{name}: every end lies below the search")
        held = [end["held"] for end in kept["ends"]]
        gain = max(tops) - kept["search"]["log_likelihood"]
        print(f"{name}: gain over the search {gain:.1f}, ends within {max(tops) - min(tops):.1f}, held {min(held):.4f}")


def self_test() -> None:
    for name in (("c",), ("kappa",), ("m",), ("cz", 1, 2)):
        low, high, _ = ghost_residual.KINDS[name[0]]
        middle = (low + high) / 3
        require(math.isclose(value_of(name, coordinate(name, middle)), middle), f"{name} does not return")
        require(value_of(name, box(name)[1] + 1) == high, f"{name} leaves its box")
    counts = np.array([700.0, 300.0])

    class Coin:
        replicas = [{"fit": counts, "couplers": [], "measured_qubits": [], "positions": [1], "qubits": []}]
        cache: dict[Any, Any] = {}

        def laws(self, requests: list[Any]) -> list[np.ndarray]:
            shares = [p[("kappa",)] / 8 for _, p, _ in requests]
            return [np.array([1e-9 + share, 1 + 1e-9 - share]) for share in shares]

    for start in (0.5, 4.0, 7.9):
        found, _ = climb(Coin(), [{("kappa",): start}], ["1b"])
        require(abs(found[0][("kappa",)] - 5.6) < 0.01, f"from {start} the climb ends at {found[0]}")
    kept = {"log_likelihood": -44924.6, "held": 0.0238}
    compare({"log_likelihood": -44924.6 + 1e-6, "held": 0.0238}, kept, "self-test")
    for changed in ({"log_likelihood": -44924.5}, {"held": 0.0238 + 1e-8}):
        try:
            compare({**kept, **changed}, kept, "self-test")
        except SystemExit:
            continue
        raise SystemExit(f"self-test: {changed} passes")
    print("ghost_maximum self-test: pass")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    mode.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if args.self_test:
        self_test()
    elif args.check:
        check(args.check)
    else:
        run(args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
