"""Compare numerical pathion endpoints with both exact two-frame loci and adjudicate floating overshoots."""

from __future__ import annotations

import argparse
import json
import math
from collections import Counter
from fractions import Fraction
from itertools import product
from pathlib import Path
from typing import Any

import numpy as np
import quartic_identity as identity
import quartic_maximum as search
from scipy.optimize import minimize

TOLERANCE = 1e-7
DISTANCE_TOLERANCE = 1e-6


def dyadic_direction(endpoint: np.ndarray) -> tuple[list[int], int]:
    """Return exact binary64 coordinates with a common power-of-two denominator."""
    fractions = [float(value).as_integer_ratio() for value in endpoint]
    denominator = max(d for _, d in fractions)
    return [n * (denominator // d) for n, d in fractions], denominator


def adjudicate(endpoint: np.ndarray, measured: float, bound: int = 88) -> dict[str, Any] | None:
    if measured <= bound + TOLERANCE:
        return None
    coordinates, denominator = dyadic_direction(endpoint)
    quotient = search.exact_value(coordinates)
    return {
        "coordinate_numerators": coordinates,
        "coordinate_denominator": denominator,
        "quotient": str(quotient),
        "exceeds_bound": quotient > bound,
    }


def branch_distances(endpoint: np.ndarray) -> dict[str, float]:
    """Minimize chord distance to each signed two-frame family by orthogonal Procrustes."""
    blocks = endpoint.reshape(4, 8)
    u, v, w, y = blocks[:, 1:]
    distances = {}
    for sign, label in ((1, "Q=0"), (-1, "P=0")):
        left, _, right = np.linalg.svd(np.stack((u + sign * y, v - sign * w), axis=1), full_matrices=False)
        first, second = (left @ right).T / 2
        candidate = np.zeros_like(blocks)
        candidate[:, 1:] = np.stack((first, second, -sign * second, sign * first))
        distances[label] = float(np.linalg.norm(blocks - candidate))
    return distances


def endpoint_row(item: tuple[str, int, np.ndarray]) -> dict[str, Any]:
    family, index, initial = item
    result = minimize(
        search.minimize_negative,
        initial,
        method="L-BFGS-B",
        jac=True,
        options={"ftol": 1e-15, "gtol": 1e-9, "maxiter": 400},
    )
    raw = np.asarray(result.x, dtype=np.float64)
    if not np.all(np.isfinite(raw)) or not np.any(raw):
        raise ArithmeticError("nonfinite or zero endpoint")
    left = np.asarray(search.left_mult_matrix(search.DIM, raw.tolist()))
    gram = left.T @ left
    value = float(np.trace(gram @ gram) / np.dot(raw, raw) ** 2)
    search.require(math.isfinite(value), "nonfinite dense quotient")
    # The quotient is scale invariant; normalizing before the exact audit would round the optimizer's binary64
    # vector into a different one, so the audit reads the vector the optimizer returned.
    exact = adjudicate(raw, value)
    x = raw / np.linalg.norm(raw)
    if not math.isfinite(result.fun) or abs(value + result.fun) >= 1e-9:
        raise ArithmeticError(f"dense quotient {value} differs from optimizer {-result.fun}; dyadic check {exact}")
    if exact is not None and exact["exceeds_bound"]:
        raise ArithmeticError(f"exact quotient exceeds 88 on {family} start {index}: {exact}")
    distances = branch_distances(x)
    branch = min(distances, key=lambda label: distances[label])
    if distances["P=0"] == distances["Q=0"]:
        branch = "equidistant"
    gradient = float(np.linalg.norm(search.quartic(x)[1]))
    search.require(
        math.isfinite(gradient) and all(map(math.isfinite, distances.values())), "nonfinite endpoint residual"
    )
    return {
        "family": family,
        "index": index,
        "objective": value,
        "branch": branch,
        "distance": min(distances.values()),
        "distance_by_branch": distances,
        "tangent_gradient": gradient,
        "solver_status": int(result.status),
        "exact_overshoot_check": exact,
    }


def constrained_matrix(v: np.ndarray) -> np.ndarray:
    """Return 64 times the tangent Hessian, extended by zero on the radial direction."""
    v = v.astype(object)
    eye = np.eye(search.DIM, dtype=object)
    left = search.spectrum.left_matrix(search.SIGNS, v)
    gram = left.T @ left
    search.require(np.array_equal(search.signs_contract(left @ gram), 352 * v), "witness gradient")
    columns = []
    for basis in eye:
        change = search.spectrum.left_matrix(search.SIGNS, basis)
        columns.append(4 * search.signs_contract(change @ gram + left @ (change.T @ left + left.T @ change)))
    project = 4 * eye - np.outer(v, v)
    return project @ (np.column_stack(columns) - 1408 * eye) @ project


def mutated_deficits(minor: tuple[int, ...]) -> tuple[str, dict[tuple[int, ...], int], dict[tuple[int, ...], int]]:
    """Both deficit forms with the sign of one four-form minor flipped, as exponent-coefficient pairs.

    python-flint 0.9 polynomials do not pickle, so a worker returns the term dictionaries.
    """
    x = list(identity.RING.gens())
    identity.FORM[minor] *= -1
    try:
        grouped, positive = identity.deficits(x)
    finally:
        identity.FORM[minor] *= -1
    return "".join(map(str, minor)), dict(grouped.to_dict()), dict(positive.to_dict())


def sign_mutations() -> dict[str, list[int]]:
    """Residual sizes of each sign-mutated identity against the true deficit; every one must be nonzero."""
    x = list(identity.RING.gens())
    target = 88 * identity.norm(x) ** 2 - identity.quartic()
    counts = {}
    for key, grouped, positive in search.parallel.ordered_map(mutated_deficits, list(identity.FORM), min_items=1):
        counts[key] = [len(target - 8 * identity.RING.from_dict(terms)) for terms in (grouped, positive)]
        search.require(all(counts[key]), "undetected four-form sign mutation")
    return counts


def controls() -> dict[str, Any]:
    witness = search.WITNESS
    half_sign = np.ones(search.DIM, dtype=np.int64)
    half_sign[16:] = -1
    other = witness * half_sign
    for vector, branch in ((witness, "Q=0"), (other, "P=0")):
        distances = branch_distances(vector.astype(float) / 2)
        search.require(
            distances[branch] < 1e-14 and abs(max(distances.values()) - math.sqrt(2)) < 1e-14, "branch control"
        )
    search.require(
        np.array_equal(constrained_matrix(other), half_sign[:, None] * constrained_matrix(witness) * half_sign),
        "opposite-witness Hessian is not sign conjugate",
    )
    perturb = 2.0**-60
    x = witness.astype(float) / 2
    x[0] = perturb
    check = adjudicate(x, 89.0)
    if check is None or check["exceeds_bound"]:
        raise ArithmeticError("false overshoot")
    # At this witness adding a real scalar t contributes 64 t^2 + 32 t^4 to tr(M^2).
    t = Fraction.from_float(perturb)
    expected = (88 + 64 * t**2 + 32 * t**4) / (1 + t**2) ** 2
    search.require(Fraction(check["quotient"]) == expected < 88, "dyadic perturbation lost")
    positive = adjudicate(witness.astype(float) / 2, 88.0, bound=87)
    search.require(positive is not None and positive["exceeds_bound"], "failed to flag a breached control bound")
    counts = sign_mutations()
    pairings = sum(
        tuple(sorted(i + 1 for i in (*row, *col))) in identity.FORM for row, col in product(identity.PAIRS, repeat=2)
    )
    search.require(pairings == 42, "unexpected signed exterior pair count")
    return {
        "perturbed_witness_exactly_below_88": True,
        "witness_exactly_above_calibration_bound_87": True,
        "opposite_witness_hessians_sign_conjugate": True,
        "sign_flip_residual_counts_grouped_and_positive": counts,
        "ordered_exterior_pairings_per_square_family": pairings,
    }


def summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
    branches = Counter(row["branch"] for row in rows)
    return {
        "count": len(rows),
        "branch_counts": dict(branches),
        "largest_chord_distance": max(row["distance"] for row in rows),
        "largest_tangent_gradient": max(row["tangent_gradient"] for row in rows),
        "objective_range": [min(row["objective"] for row in rows), max(row["objective"] for row in rows)],
        "objective_values_rounded_to_six_decimals": dict(Counter(f"{row['objective']:.6f}" for row in rows)),
        "solver_status_counts": dict(Counter(str(row["solver_status"]) for row in rows)),
        "overshoots": [row for row in rows if row["exact_overshoot_check"] is not None],
    }


def check_receipt(receipt: dict[str, Any], validation: dict[str, Any]) -> None:
    """Check exact controls and numerical tolerances across different numerical-library builds."""
    search.require(receipt["controls"] == validation, "retained exact controls differ")
    search.require(set(receipt["families"]) == {"sphere", "mixed"}, "missing endpoint family")
    for family, summary in receipt["families"].items():
        count = summary["count"]
        search.require(count == search.spectrum.SAMPLES[search.DIM], f"{family}: incomplete sample")
        search.require(set(summary["branch_counts"]) <= {"P=0", "Q=0"}, f"{family}: unclassified endpoint")
        for key in ("branch_counts", "solver_status_counts", "objective_values_rounded_to_six_decimals"):
            counts = summary[key].values()
            search.require(
                all(type(n) is int and n > 0 for n in counts) and sum(counts) == count, f"{family}: bad {key}"
            )
        low, high = summary["objective_range"]
        search.require(88 - TOLERANCE <= low <= high and math.isfinite(high), f"{family}: bad objective range")
        bins = summary["objective_values_rounded_to_six_decimals"]
        search.require(
            min(bins, key=float) == f"{low:.6f}" and max(bins, key=float) == f"{high:.6f}",
            f"{family}: histogram disagrees with objective range",
        )
        search.require(0 <= summary["largest_chord_distance"] < DISTANCE_TOLERANCE, f"{family}: frame distance")
        gradient = summary["largest_tangent_gradient"]
        search.require(0 <= gradient < 1e-5, f"{family}: tangent gradient above the stationary-search tolerance")
        overshoots = summary["overshoots"]
        search.require(bool(overshoots) == (high > 88 + TOLERANCE), f"{family}: bad overshoot audit")
        if overshoots:
            search.require(max(row["objective"] for row in overshoots) == high, f"{family}: missing peak audit")
        for row in overshoots:
            search.require(row["family"] == family and 0 <= row["index"] < count, "bad overshoot start")
            search.require(88 + TOLERANCE < row["objective"] <= high, "bad overshoot objective")
            exact = row["exact_overshoot_check"]
            coordinates = exact["coordinate_numerators"]
            denominator = exact["coordinate_denominator"]
            search.require(
                len(coordinates) == search.DIM and all(type(n) is int for n in coordinates), "dyadic direction"
            )
            search.require(
                type(denominator) is int and denominator > 0 and denominator.bit_count() == 1, "dyadic denominator"
            )
            direction = np.asarray(coordinates, dtype=np.float64) / denominator
            search.require(abs(search.direct_value(direction) - row["objective"]) < 1e-9, "overshoot objective")
            quotient = search.exact_value(coordinates)
            search.require(
                quotient == Fraction(exact["quotient"]) <= 88 and exact["exceeds_bound"] is False, "exact overshoot"
            )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--rows", action="store_true", help="include both distances, gradient and status of each endpoint"
    )
    parser.add_argument(
        "--check", action="store_true", help="replay controls and check the adjacent endpoints.json within tolerance"
    )
    args = parser.parse_args()
    validation = controls()
    spectrum = search.spectrum
    families = [(d, twisted) for d in spectrum.SAMPLE_DIMS for twisted in (True, False)]
    sample_seed = np.random.SeedSequence(spectrum.SEED).spawn(len(families))[families.index((search.DIM, True))]
    starts = [
        spectrum.unit(np.random.default_rng(seed), search.DIM)
        for seed in sample_seed.spawn(spectrum.SAMPLES[search.DIM])
    ]
    inputs = [
        (family, i, x if family == "sphere" else search.mixed(x))
        for family in ("sphere", "mixed")
        for i, x in enumerate(starts)
    ]
    rows = search.parallel.ordered_map(endpoint_row, inputs)
    families_report = {family: summarize([r for r in rows if r["family"] == family]) for family in ("sphere", "mixed")}
    output: dict[str, Any] = {"controls": validation, "families": families_report}
    check_receipt(output, validation)
    if args.check:
        check_receipt(json.loads(Path(__file__).with_name("endpoints.json").read_text()), validation)
    if args.rows:
        output["endpoints"] = rows
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
