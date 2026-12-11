"""Lowest tangent Hessian eigenvalue of the quartic alternativity moment at d = 128 and 256, and two doubling lifts.

Successor to cd_alternativity_moment_max.py, whose record.json stops at d = 64. For R(a) = tr M_a^2 / |a|^4 on the
unit sphere of A_n (cd_core.cd_sign), PREDICTIONS.md beside the record states the law that the lowest eigenvalue of
the tangent Hessian at a maximizer is -4 (R - 8), with R = 8 + (4^(n-1) - 16)/3 the top-dimensional zero-divisor
value: -64, -320 and -1344 at d = 16, 32 and 64 in the retained record, and -5440 at d = 128 and -21824 at d = 256 by
the law. This script replays L-BFGS maximizers from Gaussian starts and checks the law and the tangent nullity. The
functions of cd_alternativity_moment_max do the arithmetic.

The doubling lifts are exploratory and untested as a claim: the maximizer a at level d goes to ((a, 0) + e_d (a, 0))
/ sqrt 2 and to (a, e_1 a) / sqrt 2 at level 2d, and the record keeps R(q) / R(a) and the tangent gradient norm.

    "$PYTHON" -B -W error scripts/cd_alternativity_hessian_law.py --out PATH
    "$PYTHON" -B -W error scripts/cd_alternativity_hessian_law.py --check PATH
    "$PYTHON" -B -W error scripts/cd_alternativity_hessian_law.py --self-test
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
from pathlib import Path
from typing import Any

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_name, "1")

import numpy as np  # noqa: E402
from scipy.optimize import minimize  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
sys.path.insert(0, str(ROOT / "scripts"))

import cd_alternativity_moment_max as moment  # noqa: E402
from cd_left_gram_spectrum import left_matrix, table_for  # noqa: E402

import parallel  # noqa: E402

# ANU QRNG draw-2026-11-28T081947Z, index 300 (docs/evidence/qrng_seeds/allocations.json).
SEED = 59982
HESSIAN_DIMS = {128: 64, 256: 16}
LIFT_DIMS = (16, 32, 64)
LIFTS_PER_DIM = 3
REACH_TOL = 1e-6
LAW_TOL = 1e-6
NULL_TOL = 1e-6
LIFT_TOL = 1e-6
# Keys whose values vary with the maximizer inside its 11-dimensional family or with the platform. The replay compares
# their shape (type, keys, list length) and skips their numbers.
FAMILY_KEYS = frozenset({"observed", "platform"})
LIFT_CRITICAL_TOL = 1e-4


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(f"cd_alternativity_hessian_law: {message}")


def law(dim: int) -> float:
    """-4 (R - 8) at the zero-divisor value R = bound(dim)."""
    return -4.0 * (float(moment.bound(dim)) - 8.0)


def polish(dim: int, start: np.ndarray) -> tuple[float, np.ndarray]:
    table = table_for(dim).astype(np.float64)

    def objective(x: np.ndarray) -> tuple[float, np.ndarray]:
        value, grad = moment.value_and_gradient(x, table)
        return -value, -grad

    result = minimize(
        objective, start, jac=True, method="L-BFGS-B", options={"maxiter": 20000, "gtol": 1e-13, "ftol": 1e-16}
    )
    point = result.x / np.linalg.norm(result.x)
    return -float(result.fun), point


def tangent_gradient_norm(point: np.ndarray, table: np.ndarray) -> float:
    _, grad = moment.value_and_gradient(point, table)
    return float(np.linalg.norm(grad - (grad @ point) * point))


def draw(dim: int, count: int) -> list[np.ndarray]:
    rng = np.random.default_rng(np.random.SeedSequence(SEED, spawn_key=(2000 + dim,)))
    return [rng.standard_normal(dim) for _ in range(count)]


def hessian_item(item: tuple[int, np.ndarray]) -> dict[str, Any]:
    """One Gaussian start: the end value and, when it reaches the bound, the tangent Hessian extremes and nullity."""
    dim, start = item
    value, point = polish(dim, start)
    target = float(moment.bound(dim))
    row: dict[str, Any] = {"value": value, "reached": abs(value - target) <= REACH_TOL}
    if row["reached"]:
        eigen = moment.tangent_hessian(point, table_for(dim).astype(np.float64))
        row.update(
            lowest=float(eigen[0]),
            top=float(eigen[-1]),
            null=int(np.sum(np.abs(eigen) <= NULL_TOL * target)),
        )
    return row


def hessian_row(dim: int) -> dict[str, Any]:
    count = HESSIAN_DIMS[dim]
    rows = parallel.ordered_map(hessian_item, [(dim, s) for s in draw(dim, count)], min_items=1)
    hits = [r for r in rows if r["reached"]]
    target = float(moment.bound(dim))
    predicted = law(dim)
    observed = {
        "max_excess": max(r["value"] for r in rows) - target,
        "max_law_deviation": max(abs(r["lowest"] - predicted) for r in hits),
        "top_max": max(r["top"] for r in hits),
    }
    return {
        "dim": dim,
        "bound": str(moment.bound(dim)),
        "starts": count,
        "reach_bound": len(hits),
        "excess_within_cap": observed["max_excess"] <= moment.CONTROL_TOL,
        "predicted_lowest": predicted,
        "lowest_min": min(r["lowest"] for r in hits),
        "lowest_max": max(r["lowest"] for r in hits),
        "law_within_tol": observed["max_law_deviation"] <= LAW_TOL * abs(predicted),
        "null_counts": {str(k): sum(r["null"] == k for r in hits) for k in sorted({r["null"] for r in hits})},
        "top_within_tol": observed["top_max"] <= 1e-6 * target,
        "observed": observed,
    }


def lift_item(item: tuple[int, np.ndarray]) -> dict[str, Any]:
    """Two lifts of one maximizer from level d to 2d; the numeric observations vary within the maximizer family."""
    dim, start = item
    value, point = polish(dim, start)
    big = table_for(2 * dim).astype(np.float64)
    small = table_for(dim).astype(np.float64)
    pad = np.concatenate([point, np.zeros(dim)])
    unit = np.zeros(2 * dim)
    unit[dim] = 1.0
    first = (pad + left_matrix(big, unit) @ pad) / math.sqrt(2.0)
    one = np.zeros(dim)
    one[1] = 1.0
    second = np.concatenate([point, left_matrix(small, one) @ point]) / math.sqrt(2.0)
    out: dict[str, Any] = {"dim": dim, "reached": abs(value - float(moment.bound(dim))) <= REACH_TOL}
    observed: dict[str, float] = {}
    for name, vector in (("e_d", first), ("e_1", second)):
        lifted, _ = moment.value_and_gradient(vector, big)
        observed[f"{name}_ratio"] = lifted / value
        observed[f"{name}_gradient"] = tangent_gradient_norm(vector, big)
    out["doubles_R"] = abs(observed["e_d_ratio"] - 2.0) <= LIFT_TOL
    out["e_d_critical"] = observed["e_d_gradient"] <= LIFT_CRITICAL_TOL
    out["e_1_critical"] = observed["e_1_gradient"] <= LIFT_CRITICAL_TOL
    out["observed"] = observed
    return out


def lift_row(dim: int) -> dict[str, Any]:
    starts = draw(dim, LIFTS_PER_DIM)
    rows = parallel.ordered_map(lift_item, [(dim, s) for s in starts], min_items=1)
    return {
        "dim": dim,
        "maximizers": len(rows),
        "reached": sum(r["reached"] for r in rows),
        "e_d_doubles_R": sum(r["doubles_R"] for r in rows),
        "e_d_critical": sum(r["e_d_critical"] for r in rows),
        "e_1_critical": sum(r["e_1_critical"] for r in rows),
        "observed": [r["observed"] for r in rows],
    }


def verdicts(record: dict[str, Any]) -> dict[str, Any]:
    rows = record["hessian"]
    return {
        "H1_reach": bool(rows) and all(r["reach_bound"] == r["starts"] and r["excess_within_cap"] for r in rows),
        "H2_law": bool(rows) and all(r["law_within_tol"] for r in rows),
        "H3_nullity": bool(rows) and all(r["null_counts"] == {"11": r["reach_bound"]} for r in rows),
        "H4_second_order": bool(rows) and all(r["top_within_tol"] for r in rows),
    }


def platform_record() -> dict[str, str]:
    """The platform the record was computed on: CPU model, numpy dispatch targets and OpenBLAS core."""
    cpu = ""
    try:
        for line in Path("/proc/cpuinfo").read_text(encoding="utf-8").splitlines():
            if line.startswith("model name"):
                cpu = line.split(":", 1)[1].strip()
                break
    except OSError:
        cpu = "unreadable"
    config: Any = np.__config__.CONFIG
    simd = ",".join(config.get("SIMD Extensions", {}).get("found", []))
    cores = ""
    try:
        import threadpoolctl

        cores = ",".join(
            sorted(
                {
                    str(i.get("architecture", ""))
                    for i in threadpoolctl.threadpool_info()
                    if i["internal_api"] == "openblas"
                }
            )
        )
    except ImportError:
        cores = "threadpoolctl missing"
    return {"cpu_model": cpu, "numpy": np.__version__, "numpy_simd_found": simd, "openblas_cores": cores}


def build() -> dict[str, Any]:
    record: dict[str, Any] = {
        "schema": "cd-alternativity-hessian-law/1",
        "seed": SEED,
        "platform": platform_record(),
        "hessian": [hessian_row(d) for d in HESSIAN_DIMS],
        "lifts": [lift_row(d) for d in LIFT_DIMS],
    }
    record["verdicts"] = verdicts(record)
    return record


def serialize(record: dict[str, Any]) -> str:
    return json.dumps(moment.rounded(record), indent=1, sort_keys=True) + "\n"


def compare(new: Any, old: Any, path: str = "") -> None:
    """Floats within 1e-6 of max(1, abs(old)); integers, flags and strings exactly; FAMILY_KEYS by shape only."""
    if isinstance(new, dict):
        require(isinstance(old, dict) and new.keys() == old.keys(), f"keys differ at {path}")
        for key in new:
            if key in FAMILY_KEYS:
                same_shape(new[key], old[key], f"{path}.{key}")
            else:
                compare(new[key], old[key], f"{path}.{key}")
    elif isinstance(new, list):
        require(isinstance(old, list) and len(new) == len(old), f"length differs at {path}")
        for i, (x, y) in enumerate(zip(new, old, strict=True)):
            compare(x, y, f"{path}[{i}]")
    elif isinstance(new, float) and isinstance(old, (int, float)) and not isinstance(old, bool):
        require(abs(new - old) <= 1e-6 * max(1.0, abs(old)), f"value differs at {path}: {new} vs {old}")
    else:
        require(new == old and type(new) is type(old), f"value differs at {path}: {new!r} vs {old!r}")


def same_shape(new: Any, old: Any, path: str) -> None:
    """Keys, list lengths and scalar kinds agree; the numbers and strings are skipped."""
    if isinstance(new, dict):
        require(isinstance(old, dict) and new.keys() == old.keys(), f"keys differ at {path}")
        for key in new:
            same_shape(new[key], old[key], f"{path}.{key}")
    elif isinstance(new, list):
        require(isinstance(old, list) and len(new) == len(old), f"length differs at {path}")
        for i, (x, y) in enumerate(zip(new, old, strict=True)):
            same_shape(x, y, f"{path}[{i}]")
    else:
        kinds = (str, bool, int, float)
        kind = next((k for k in kinds if isinstance(new, k)), None)
        if kind is None:
            raise SystemExit(f"cd_alternativity_hessian_law: unexpected value at {path}")
        require(isinstance(old, kind) or (kind is int and isinstance(old, float)), f"kind differs at {path}")


def self_test() -> None:
    require(law(16) == -64.0 and law(32) == -320.0 and law(64) == -1344.0, "law at the retained levels")
    require(law(128) == -5440.0 and law(256) == -21824.0, "law at the new levels")
    for dim in (16, 32, 64):
        row = hessian_item((dim, draw(dim, 1)[0]))
        require(row["reached"] and abs(row["lowest"] - law(dim)) <= 1e-6 * abs(law(dim)), f"control at {dim}")
        require(row["null"] == 11, f"control nullity at {dim}")
    start = draw(16, 1)[0]
    require(
        abs(moment.value_and_gradient(start, table_for(16).astype(np.float64))[0] - 24.0) > 1e-3, "an unpolished start"
    )
    row = {
        "dim": 128,
        "bound": "1368",
        "starts": 2,
        "reach_bound": 2,
        "excess_within_cap": True,
        "predicted_lowest": -5440.0,
        "law_within_tol": True,
        "null_counts": {"11": 2},
        "top_within_tol": True,
        "observed": {"max_excess": 0.0, "max_law_deviation": 2e-11, "top_max": 1e-5},
    }
    base = {
        "hessian": [row],
        "lifts": [{"dim": 16, "observed": [{"e_d_gradient": 1e-9}]}],
        "platform": {"cpu_model": "a"},
    }
    require(all(verdicts(base).values()), "a passing record")
    require(not all(verdicts({"hessian": []}).values()), "an empty record passed")
    cases: list[tuple[str, Any]] = [
        ("reach_bound", 1),
        ("excess_within_cap", False),
        ("law_within_tol", False),
        ("null_counts", {"10": 2}),
        ("top_within_tol", False),
    ]
    for key, bad in cases:
        mutated = {"hessian": [{**row, key: bad}]}
        require(not all(verdicts(mutated).values()), f"a mutated {key} passed")
    compare(base, base)
    noisy = {
        **base,
        "hessian": [{**row, "observed": {"max_excess": 1e-13, "max_law_deviation": 9e-11, "top_max": 2e-5}}],
    }
    noisy["platform"] = {"cpu_model": "b"}
    compare(noisy, base)
    for label, bad in (
        ("a flipped flag", {**base, "hessian": [{**row, "law_within_tol": False}]}),
        ("a nulled observation", {**base, "hessian": [{**row, "observed": None}]}),
        ("a missing observation key", {**base, "hessian": [{**row, "observed": {"max_excess": 0.0}}]}),
        ("a drifted law bound", {**base, "hessian": [{**row, "predicted_lowest": -5439.0}]}),
    ):
        try:
            compare(bad, base)
        except SystemExit:
            continue
        raise SystemExit(f"cd_alternativity_hessian_law: {label} replayed")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path, help="write the record")
    mode.add_argument("--check", type=Path, help="recompute everything and compare")
    mode.add_argument("--self-test", action="store_true", help="law, controls at 16 to 64, mutated verdicts")
    args = parser.parse_args()
    self_test()
    if args.self_test:
        print("self-test passed")
        return
    record = json.loads(serialize(build()))
    require(all(record["verdicts"].values()), f"a verdict failed: {record['verdicts']}")
    if args.out:
        args.out.write_text(serialize(record), encoding="utf-8")
        print(f"wrote {args.out}")
        return
    stored = json.loads(args.check.read_text(encoding="utf-8"))
    require(verdicts(stored) == stored["verdicts"], "the stored verdicts differ from the stored values")
    compare(record, stored)
    print(f"{args.check} replays")


if __name__ == "__main__":
    main()
