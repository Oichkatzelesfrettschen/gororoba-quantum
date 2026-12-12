"""Newest-unit lifts, deterministic stationary searches and N-cone kernel compression."""

import argparse
import itertools
import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

import a5_twist_invariants as twist
import cd_alternativity_moment_max as moment
import numpy as np
import sympy as sp
from scipy.optimize import minimize

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "docs/evidence/a5-kernel-bundles"))
import kernel_frames as frames  # noqa: E402
import transition_atlas as atlas  # noqa: E402

sys.path.insert(0, str(ROOT / "gororoba_quantum"))
import parallel  # noqa: E402


def require(ok: bool, label: str) -> None:
    if not ok:
        raise ValueError(label)


def objective(y: np.ndarray, table: np.ndarray) -> tuple[float, np.ndarray]:
    radius = np.linalg.norm(y)
    x = y / radius
    f, g = moment.value_and_gradient(x, table)
    left = moment.left_matrix(table, x)
    delta = moment.left_matrix(table, g)
    dg = 4 * moment.gather(delta @ (left.T @ left) + left @ (delta.T @ left + left.T @ delta), table) - 4 * f * g
    return float(g @ g), 2 * (dg - x * (dg @ x)) / radius


def search(s: int) -> dict[str, Any]:
    table = moment.table_for(16).astype(float)
    initial = np.sin((s + 1) * np.arange(1, 17))
    result = minimize(
        objective,
        initial,
        args=(table,),
        jac=True,
        method="L-BFGS-B",
        options={"maxiter": 1000, "gtol": 1e-14, "ftol": 1e-20},
    )
    x = result.x / np.linalg.norm(result.x)
    f, g = moment.value_and_gradient(x, table)
    eigen = moment.tangent_hessian(x, table)
    return {
        "start": s,
        "R": f,
        "residual": float(np.linalg.norm(g)),
        "extrema": [float(eigen[0]), float(eigen[-1])],
        "success": bool(result.success),
    }


def lift(x: np.ndarray) -> np.ndarray:
    d = len(x)
    i = d // 2
    return np.concatenate([x, [int(x[i ^ j]) * twist.cd_core.cd_sign(d, i, i ^ j) for j in range(d)]])


def evaluate(x: np.ndarray, v: np.ndarray) -> dict[str, Any]:
    # At most eight signed units per vector, dimension at most 128. Each Gram entry
    # has magnitude at most eight, so all quartic sums and contractions fit int64.
    require(len(x) <= 128 and x.shape == v.shape and int(x @ v) == 0, "tangent")
    for point in (x, v):
        require(
            point.dtype == np.int64 and 0 < int(point @ point) <= 8 and bool(np.all(np.abs(point) <= 1)), "coordinates"
        )
    table = moment.table_for(len(x)).astype(np.int64)
    left = moment.left_matrix(table, x)
    delta = moment.left_matrix(table, v)
    gram = left.T @ left
    cross = left.T @ delta + delta.T @ left
    f = int(np.sum(gram * gram))
    u = int(x @ x)
    gradient = u * moment.gather(left @ gram, table) - f * x
    quadratic = int(np.sum(cross * cross + 2 * gram * (delta.T @ delta)))
    return {
        "R": str(Fraction(f, u * u)),
        "gradient": int(np.abs(gradient).max()),
        "curvature": u * quadratic - 2 * f * int(v @ v),
    }


def pair(job: tuple[int, tuple[int, ...], tuple[int, ...]]) -> dict[str, Any]:
    d, indices, signs = job
    x = np.zeros(d, dtype=np.int64)
    x[list(indices)] = signs
    axis = np.eye(d, dtype=np.int64)[d // 2 + 2]
    source = evaluate(x, axis)
    image = evaluate(lift(x), lift(axis))
    for point, record in ((x, source), (lift(x), image)):
        record["real_curvature"] = evaluate(point, np.eye(len(point), dtype=np.int64)[0])["curvature"]
        require(record["gradient"] == 0 and record["real_curvature"] < 0 < record["curvature"], "stationary saddle")
    require(Fraction(image["R"]) == 4 * Fraction(source["R"]) - 8, "lift value")
    return {"d": d, "support": indices, "signs": signs, "source": source, "image": image}


def chart(sign: int) -> dict[str, Any]:
    z = frames._nullity_sixteen_z(0, 1, sign)
    matrix = frames._bordered_matrix(z)
    pivots = atlas._find_three_pivots(matrix, 8)

    def projector(pivot: tuple[int, ...]) -> sp.Matrix:
        frame = frames._real_kernel_frame(frames._principal_frame(matrix, pivot)[0])
        return frame * (frame.T * frame).inv() * frame.T

    proj = projector(pivots[0])
    require(all(projector(pivot) == proj for pivot in pivots[1:]), "chart disagreement")
    left = sp.Matrix(frames.left_mult_matrix_exact(32, frames._real_coordinates_from_z(z)))
    require(
        left.rank() == 16 and left * proj == sp.zeros(32) and proj.trace() == 16 and proj[:, 16] == sp.zeros(32, 1),
        "kernel",
    )
    rows: dict[str, dict[str, Any]] = {}
    baseline = []
    for name in ("identity", "double", "rank-one", "cross"):
        q = twist.twist("scalar:2" if name == "double" else "scalar:1", 32)
        if name == "rank-one":
            q[15][15] = Fraction(2)
        if name == "cross":
            q[1][9] = q[9][1] = Fraction(1, 5)
        terms = []
        for i in (1, 2):
            op = sp.Matrix(twist.left_operator(32, i, q).tolist())
            block = proj * op * proj
            if name == "identity":
                baseline.append(block)
            if name == "rank-one":
                require(block == baseline[i - 1], "visible row")
            gram = block.T * block
            s = gram.trace() + (block * block).trace()
            v = (gram * gram).trace() / 16 - (gram.trace() / 16) ** 2
            terms.append((s, v))
        rows[name] = {
            "full": twist.invariant(32, q),
            "compressed_J": str(sum(s + v * v for s, v in terms)),
            "SV": [[str(s), str(v)] for s, v in terms],
        }
    require(Fraction(rows["rank-one"]["full"]["J"]) > 0, "full twist")
    require(rows["cross"]["compressed_J"] != rows["identity"]["compressed_J"], "visible perturbation")
    return {"sign": sign, "pivots": pivots, "twists": rows}


def dense(d: int) -> int:
    table = moment.table_for(d).astype(np.int64)
    one, i = np.eye(d, dtype=np.int64)[[0, d // 2]]
    j = moment.left_matrix(table, i)
    x = np.arange(d, dtype=np.int64) % 5 - 2
    x[[0, d // 2]] = 0
    left = moment.left_matrix(table, x)
    other = moment.left_matrix(table, j @ x)
    correction = np.outer(j @ x, one) + np.outer(x, i)
    require(np.array_equal(other + j @ left, 2 * (correction - correction.T)), "full operator")
    require(np.array_equal(other.T @ other, left.T @ left), "Gram rotation")
    require(not (left @ j + j @ left).any(), "anticommutation")
    doubled = moment.left_matrix(moment.table_for(2 * d).astype(np.int64), lift(x))

    # Each of at most 128 entries in a column has magnitude at most two.
    def fourth(matrix: np.ndarray) -> int:
        return int(np.sum((matrix.T @ matrix) ** 2))

    require(fourth(doubled) == 16 * fourth(left) - 32 * int(x @ x) ** 2, "dense quartic")
    return d


def controls() -> None:
    table = moment.table_for(16).astype(float)
    y = np.sin(np.arange(1, 17))
    v = np.cos(np.arange(1, 17))
    step = 1e-6
    slope = (objective(y + step * v, table)[0] - objective(y - step * v, table)[0]) / (2 * step)
    expected = objective(y, table)[1] @ v
    require(abs(slope) > 1e-5 and bool(np.isclose(slope, expected, rtol=1e-5, atol=1e-6)), "objective derivative")
    e = np.eye(32, dtype=np.int64)
    x = e[1] + e[10]
    wrong = np.concatenate([x, moment.left_matrix(moment.table_for(32).astype(np.int64), e[1]) @ x])
    require(evaluate(wrong, np.eye(64, dtype=np.int64)[0])["gradient"] > 0, "wrong unit")
    rows = json.loads((ROOT / "docs/evidence/cd-lift-frames/search.json").read_text())
    require([r["start"] for r in rows] == list(range(16)), "starts")
    require([r["start"] for r in rows if r["success"] is False] == [5, 12], "flags")
    require(all(type(r["success"]) is bool and 0 <= r["residual"] < 2.5e-14 for r in rows), "residuals")
    require([sum(abs(r["R"] - value) < 1e-6 for r in rows) for value in (16, 24)] == [12, 4], "endpoints")


def build() -> dict[str, Any]:
    controls()
    parallel.ordered_map(dense, [8, 16, 32, 64], min_items=1)
    jobs: list[tuple[int, tuple[int, ...], tuple[int, ...]]] = [(d, (1, 10), (1, 1)) for d in (32, 64)]
    jobs.extend((32, (1, 2, 11, 12), (1, *s)) for s in itertools.product((-1, 1), repeat=3))
    return {
        "pairs": parallel.ordered_map(pair, jobs, min_items=1),
        "charts": parallel.ordered_map(chart, [1, -1], min_items=1),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--out", type=Path)
    modes.add_argument("--check", type=Path)
    modes.add_argument("--search", action="store_true")
    args = parser.parse_args()
    if args.search:
        rows = parallel.ordered_map(search, list(range(16)), min_items=1)
        print(json.dumps(rows, indent=1, allow_nan=False))
        return
    text = json.dumps(build(), indent=1, allow_nan=False) + "\n"
    if args.check:
        require(args.check.read_bytes() == text.encode(), "exact frame or lift mismatch")
    else:
        args.out.write_text(text)


if __name__ == "__main__":
    main()
