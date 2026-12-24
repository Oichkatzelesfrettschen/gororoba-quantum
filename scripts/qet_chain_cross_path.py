"""Comparison of a qet-chain-reference record with its recomputation on another CPU's numeric path.

numpy and OpenBLAS select their kernels from the CPU, so two CPUs round the chain's correlators differently in the last
bits. docs/design/native-numeric-replay.md sets the rule: runs on one numeric path compare by bytes, and across paths
every string, integer and decision stays exact while each float stays within a bound of its field. The digits of a
rounding residual, the pair that attains a tied minimum and one orientation flag are the exceptions named below.

Bounds. CORRELATOR is the absolute error allowed in one Pfaffian expectation, and RELATIVE the rounding of two values
at ten significant digits. The bounds of the closed form and of the fits are propagated from the two. ENERGY,
WRONG_SIGN_DENSE, RESIDUAL and ANGLE_RESIDUAL are fixed tolerances. No error analysis of the SVD or of the Pfaffian
elimination derives CORRELATOR or a tolerance: they were set after one run on another path was read, and
docs/evidence/qet-chain-reference/prediction-cross-path.md names the runs that test them.

- An input of the model or of a prediction (INPUTS and the model block) is exact, and so is the product state at k = 0.
- <Y Y>, <X X>, <Z Z> connected and A_ab carry CORRELATOR; a sum over the energy terms carries ENERGY.
- E_B_closed = A^2 / (sqrt(C^2 + A^2) + C), A = h <Y Y>, moves by its own value at h (|<Y Y>| + CORRELATOR) less its
  value at |A|. An error e of C moves it by e E_B / sqrt(C^2 + A^2), which RELATIVE |E_B| covers while e <= ENERGY and
  C > 0.01. The ratio of two closed forms moves by its value with the first |<Y Y>| raised and the second lowered by
  CORRELATOR, less its value.
- A fitted coefficient moves by at most sum_j |pinv(design)_ij| dy_j, dy_j = -2 log(1 - CORRELATOR / |<Y Y>_j|) +
  RELATIVE for the logarithm of E_B and half the first term for that of |<Y Y>|.
- The dense minimizer resolves an angle to about 1e-7, and a wrong-sign energy is of first order in the angle, so its
  minimum carries WRONG_SIGN_DENSE.
- A residual (the names of is_residual) is a distance from zero made of rounding alone: both records keep it below
  RESIDUAL, or ANGLE_RESIDUAL for an angle, and their digits are not compared. check_record of the producer holds the
  stored one to the tighter threshold of its own validate.
- The pair that attains a passivity minimum can tie with others to rounding, by reflection or deep in the ordered
  chain: the pair of each record is one that its summary runs over, and its margin on this path equals the minimum of
  this path within the bound of that minimum, ENERGY + RELATIVE |minimum|.
- The orientation in which an SVD returns an unresolved lowest mode is no result, so its flag is not compared.

decisions() then requires every value a prediction band or a sign classifies, and the extremes of a range that a band
classifies, to lie farther from the edge than its bound, so agreement within the bounds implies the same decisions. The
bounds are computed from the record of this path, so an edit of the stored one widens none of them.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Iterator, Mapping, Sequence
from typing import Any

import numpy as np
from threadpoolctl import threadpool_limits

from parallel import ordered_map

CORRELATOR = 1e-14
ENERGY = 1e-12
WRONG_SIGN_DENSE = 1e-9
RESIDUAL = 1e-10
ANGLE_RESIDUAL = 1e-6
RELATIVE = 1e-9

PATH_KEYS = ("python", "numpy", "scipy", "machine", "numpy_dispatch", "blas")
"""The kernel caps are absent: numpy_dispatch and the core in blas name the path that a cap selects."""
RATIO_BAND = (1.99, 2.01)
"""The producer's validate holds exponent_ratio_E_B_over_YY strictly inside this band."""
INPUTS = frozenset({"k", "g", "band", "band_half_width", "band_minimum", "predicted"})
CORRELATORS = frozenset({"A_ab", "YY", "XX", "ZZ_connected"})
PLATFORM_FLAG = "ground_state_flipped_orientation"
Path = tuple[str | int, ...]
Task = tuple[int, float, tuple[int, int]]
Bounds = dict[Path, float]
MarginAt = Callable[[int, float, tuple[int, int]], float]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def same_path(written: Mapping[str, Any], here: Mapping[str, Any]) -> bool:
    """Whether two environment blocks name one numeric path; an absent key differs from every value."""
    return all(key in written and key in here and written[key] == here[key] for key in PATH_KEYS)


def check_environment(written: Mapping[str, Any], here: Mapping[str, Any]) -> None:
    """Refuse an environment block that lacks a field, holds another type or names a forced kernel.

    A block that names no path would otherwise read as another path and pass under the bounds. An empty library list
    is what a macOS host with Accelerate writes, since threadpoolctl lists none there: it stands when the block's
    machine is "arm64", the name Darwin gives and Linux does not, or when this host lists none either. An empty target
    list stands when this host has none either, as a CPU below the first dispatch target of numpy does.
    """
    require(written.keys() == here.keys(), "the environment block has other fields than this producer writes")
    for key, value in here.items():
        require(type(written[key]) is type(value), f"environment.{key} has another type")
    for key in ("python", "numpy", "scipy", "machine"):
        require(written[key] != "", f"environment.{key} is empty")
    targets = written["numpy_dispatch"]
    require(
        (bool(targets) or not here["numpy_dispatch"]) and all(isinstance(name, str) and name for name in targets),
        "environment.numpy_dispatch names its targets",
    )
    pools, kinds = written["blas"], {"library": str, "core": str, "threads": int}
    accelerate = written["machine"] == "arm64" or not here["blas"]
    require(
        (bool(pools) or accelerate)
        and all(
            isinstance(pool, dict)
            and pool.keys() == kinds.keys()
            and all(type(pool[key]) is kind and pool[key] for key, kind in kinds.items())
            for pool in pools
        ),
        "environment.blas names each library with its core and threads",
    )
    flags = written["orientation_corrected_at_n64"]
    require(
        flags.keys() == here["orientation_corrected_at_n64"].keys()
        and all(isinstance(flag, bool) for flag in flags.values()),
        "environment.orientation_corrected_at_n64 holds one flag for each phase",
    )
    require(
        written["caps"].keys() == here["caps"].keys() and all(cap is None for cap in written["caps"].values()),
        "a record is written with no kernel cap",
    )


def is_input(path: Path) -> bool:
    return path[0] in {"model", "product_state"} or not INPUTS.isdisjoint(path)


def is_residual(path: Path) -> bool:
    name = str(path[-1])
    return (
        "max_abs_difference" in path
        or name.startswith("max_abs_")
        or name in {"max_sinusoid_residual", "constant_minus_2r"}
    )


def closed_form(c_b: float, a_ab: float) -> float:
    return a_ab * a_ab / (math.hypot(c_b, a_ab) + c_b)


def closed_form_bound(c_b: float, yy: float, h: float) -> float:
    require(c_b > 0.01, "the error of C_b stays below RELATIVE of E_B_closed")
    return closed_form(c_b, h * (abs(yy) + CORRELATOR)) - closed_form(c_b, h * abs(yy))


def fall_bound(near: Mapping[str, Any], far: Mapping[str, Any], h: float) -> float:
    """The bound of E_B_closed(near) / E_B_closed(far): the numerator at its largest, the denominator at its least."""
    y_near, y_far = abs(near["YY"]), abs(far["YY"])
    require(min(near["C_b"], far["C_b"]) > 0.01, "the error of C_b stays below RELATIVE of the fall")
    require(y_far > CORRELATOR, "the far correlator exceeds its error")
    largest = closed_form(near["C_b"], h * (y_near + CORRELATOR)) / closed_form(far["C_b"], h * (y_far - CORRELATOR))
    return largest - closed_form(near["C_b"], h * y_near) / closed_form(far["C_b"], h * y_far)


def fit_bounds(
    curve: Sequence[Mapping[str, Any]], fit: Mapping[str, Any], column: str, floor: float
) -> dict[str, float]:
    """The bound of each coefficient of one retained fit, from the retained curve it was fitted to."""
    low, high = fit["window"]
    points = [row for row in curve if low <= row["d"] <= high and abs(row["A_ab"]) >= floor]
    require(len(points) == fit["points"], "the retained fit names the points of its retained curve")
    d = np.array([float(row["d"]) for row in points])
    names = ["intercept", "exponent"] if "exponent" in fit else ["intercept", "kappa", "power"]
    columns = [np.ones_like(d), -np.log(d)] if "exponent" in fit else [np.ones_like(d), -d, -np.log(d)]
    power = 1.0 if column == "YY" else 2.0
    size = np.array([abs(row["YY"]) for row in points])
    require(bool(np.all(size > CORRELATOR)), "each fitted correlator exceeds its error")
    moved = -power * np.log1p(-CORRELATOR / size) + RELATIVE
    inverse = np.linalg.pinv(np.stack(columns, axis=1))
    bounds = dict(zip(names, (np.abs(inverse) @ moved).tolist(), strict=True))
    return bounds | {"rms_residual": float(moved.max())}


def derived_bounds(record: Mapping[str, Any]) -> Bounds:
    """The bounds that depend on retained values: the closed forms, the fits and the quantities read from the fits."""
    floor, h = record["model"]["noise_floor"], record["model"]["h"]
    found: Bounds = {}

    def add_curve(path: Path, curve: Sequence[Mapping[str, Any]]) -> None:
        for index, row in enumerate(curve):
            found[(*path, index, "E_B_closed")] = closed_form_bound(row["C_b"], row["YY"], h)

    def add_fit(
        path: Path, curve: Sequence[Mapping[str, Any]], fit: Mapping[str, Any], column: str
    ) -> dict[str, float]:
        bounds = fit_bounds(curve, fit, column, floor)
        found.update({(*path, name): bound for name, bound in bounds.items()})
        return bounds

    fits: dict[str, dict[str, float]] = {}
    for name, phase in record["phases"].items():
        add_curve(("phases", name, "curve"), phase["curve"])
        fits[name] = add_fit(("phases", name, "fit"), phase["curve"], phase["fit"], "E_B_closed")
        if "fit_YY" in phase:
            fits[f"{name}_YY"] = add_fit(("phases", name, "fit_YY"), phase["curve"], phase["fit_YY"], "YY")
    lengths: dict[int, dict[str, float]] = {}
    for index, entry in enumerate(record["critical_scaling"]):
        path: Path = ("critical_scaling", index)
        add_curve((*path, "curve"), entry["curve"])
        moved = {
            key: add_fit((*path, key), entry["curve"], entry[key], column)["exponent"]
            for key, column in (("fit_E_B", "E_B_closed"), ("fit_E_B_long", "E_B_closed"), ("fit_YY", "YY"))
        }
        ratio, base = entry["exponent_ratio_E_B_over_YY"], entry["fit_YY"]["exponent"]
        found[(*path, "exponent_ratio_E_B_over_YY")] = (moved["fit_E_B"] + abs(ratio) * moved["fit_YY"]) / abs(base)
        lengths[entry["n"]] = moved
    sequence = record["prediction_check"]["addendum_exponent_sequence"]["lengths"]
    ordered = {row["d"]: row for row in record["phases"]["ordered"]["curve"]}
    values = {
        "paramagnet_kappa": fits["paramagnet"]["kappa"],
        "ordered_kappa": fits["ordered"]["kappa"],
        "critical_E_B_exponent": fits["critical"]["exponent"],
        "critical_YY_exponent": fits["critical_YY"]["exponent"],
        "critical_exponent_n96_minus_n64": lengths[96]["fit_E_B"] + fits["critical"]["exponent"],
        "ordered_E_B_fall_d4_to_d12": fall_bound(ordered[4], ordered[12], h),
        "addendum_n256_exponent": lengths[256]["fit_E_B"],
        "addendum_n256_long_window_exponent": lengths[256]["fit_E_B_long"],
        "addendum_n256_YY_exponent": lengths[256]["fit_YY"],
    }
    found.update({("prediction_check", name, "value"): bound for name, bound in values.items()})
    for index, n in enumerate(sequence):
        found[("prediction_check", "addendum_exponent_sequence", "values", index)] = lengths[n]["fit_E_B"]
    return found


def bound_of(path: Path, value: float, derived: Bounds) -> float:
    if path in derived:
        absolute = derived[path]
    elif path[-1] in CORRELATORS:
        absolute = CORRELATOR
    elif path[-1] == "dense_wrong_sign_rise_minus_E_B_min":
        absolute = WRONG_SIGN_DENSE
    else:
        absolute = ENERGY
    return absolute + RELATIVE * abs(value)


def leaves(stored: Any, here: Any, path: Path = ()) -> Iterator[tuple[Path, Any, Any]]:
    """Each pair of leaves of two records of one shape; a difference in keys, lengths or types raises."""
    label = ".".join(map(str, path)) or "record"
    require(type(stored) is type(here), f"{label}: the types differ")
    if isinstance(stored, dict):
        require(stored.keys() == here.keys(), f"{label}: the keys differ")
        for key in stored:
            yield from leaves(stored[key], here[key], (*path, key))
    elif isinstance(stored, list):
        require(len(stored) == len(here), f"{label}: the lengths differ")
        for index, (left, right) in enumerate(zip(stored, here, strict=True)):
            yield from leaves(left, right, (*path, index))
    else:
        yield path, stored, here


def summarized_pairs(record: Mapping[str, Any], path: Path, n: int) -> set[tuple[int, int]]:
    """The ordered pairs a summary runs over: every one of the chain, or those of the curve beside it."""
    if path[0] == "phases":
        return {(a, b) for a in range(n) for b in range(n) if a != b}
    return {(row["a"], row["b"]) for row in record["critical_scaling"][path[1]]["curve"]}


def minimum_pairs(record: Mapping[str, Any]) -> Iterator[tuple[Path, int, float, Mapping[str, Any]]]:
    """Each all-pairs or curve summary with its path, chain length and coupling."""
    for name, phase in record["phases"].items():
        yield ("phases", name, "all_pairs"), record["model"]["n_long"], phase["k"], phase["all_pairs"]
    for index, entry in enumerate(record["critical_scaling"]):
        yield ("critical_scaling", index, "summary"), entry["n"], record["phases"]["critical"]["k"], entry["summary"]


def decisions(record: Mapping[str, Any], derived: Bounds) -> int:
    """Require each classified value to clear its band edge or its sign by more than its bound; return how many do."""
    cleared = 0

    def clear(path: Path, value: float, edge: float, slack: float = 0.0) -> None:
        nonlocal cleared
        bound = bound_of(path, value, derived) + slack
        label = ".".join(map(str, path))
        require(abs(value - edge) > bound, f"{label}: {value} lies within its bound {bound:.1e} of the edge {edge}")
        cleared += 1

    for name, entry in record["prediction_check"].items():
        path: Path = ("prediction_check", name)
        if "band_half_width" in entry:
            for key in ("min", "max"):
                for sign in (-1, 1):
                    clear((*path, key), entry[key], entry["predicted"] + sign * entry["band_half_width"])
        elif "values" in entry:
            values = entry["values"]
            for index, (left, right) in enumerate(zip(values, values[1:], strict=False)):
                clear((*path, "values", index), left, right, bound_of((*path, "values", index + 1), right, derived))
        else:
            for edge in entry["band"] if "band" in entry else [entry["band_minimum"]]:
                clear((*path, "value"), entry["value"], edge)
    for index, entry in enumerate(record["critical_scaling"]):
        for edge in RATIO_BAND:
            clear(("critical_scaling", index, "exponent_ratio_E_B_over_YY"), entry["exponent_ratio_E_B_over_YY"], edge)
    signed = [(path, summary) for path, _, _, summary in minimum_pairs(record)]
    signed += [(("dense_agreement", index), row) for index, row in enumerate(record["dense_agreement"])]
    for path, summary in signed:
        for key, value in summary.items():
            if key.endswith(("passivity_margin_min", "minus_E_B_min", "no_communication_max")):
                clear((*path, key), value, 0.0)
    return cleared


class MarginItem:
    """One pool item: the margin of one ordered pair on one BLAS thread, whatever thread count the caller set."""

    def __init__(self, margin_at: MarginAt) -> None:
        self.margin_at = margin_at

    def __call__(self, task: Task) -> float:
        with threadpool_limits(limits=1, user_api="blas"):
            return self.margin_at(*task)


def margins(margin_at: MarginAt, tasks: Sequence[Task]) -> dict[Task, float]:
    """The margin of each distinct pair; two records that name one pair share its ground state."""
    distinct = list(dict.fromkeys(tasks))
    return dict(zip(distinct, ordered_map(MarginItem(margin_at), distinct, min_items=2), strict=True))


def compare(stored: Mapping[str, Any], here: Mapping[str, Any], margin_at: MarginAt) -> dict[str, int]:
    """Raise at the first field outside its rule; return how many fields each rule covered.

    "moved" counts the bounded and residual fields whose recorded digits differ, so a pass on a path that returns the
    record's own digits shows itself as no test of the bounds.
    """
    derived = derived_bounds(here)
    counts = {"exact": 0, "bounded": 0, "residual": 0, "tied pairs": 0, "not compared": 0, "moved": 0}
    summaries = {path: summary for path, _, _, summary in minimum_pairs(here)}
    pairs = {(*path, "passivity_margin_min_pair") for path in summaries}
    for path, left, right in leaves(stored, here):
        label = ".".join(map(str, path))
        if path[-1] == PLATFORM_FLAG:
            counts["not compared"] += 1
        elif path[:-1] in pairs:
            continue
        elif not isinstance(left, float) or is_input(path):
            require(left == right, f"{label}: {left!r} against {right!r}")
            counts["exact"] += 1
        elif is_residual(path):
            limit = ANGLE_RESIDUAL if path[-1] == "angle" else RESIDUAL
            require(0 <= left < limit and 0 <= right < limit, f"{label}: a residual reaches {limit}")
            counts["residual"] += 1
            counts["moved"] += int(left != right)
        else:
            bound = bound_of(path, right, derived)
            require(abs(left - right) <= bound, f"{label}: {left} against {right} exceeds the bound {bound:.1e}")
            counts["bounded"] += 1
            counts["moved"] += int(left != right)
    named: list[tuple[Path, Task]] = []
    for record in (stored, here):
        for path, n, k, summary in minimum_pairs(record):
            a, b = summary["passivity_margin_min_pair"]
            label = f"{'.'.join(map(str, path))}: the pair ({a}, {b})"
            require((a, b) in summarized_pairs(here, path, n), f"{label} is outside the pairs of its summary")
            named.append((path, (n, k, (a, b))))
    found = margins(margin_at, [task for _, task in named])
    for path, task in named:
        margin, least = found[task], summaries[path]["passivity_margin_min"]
        require(
            abs(margin - least) <= bound_of((*path, "passivity_margin_min"), least, derived),
            f"{'.'.join(map(str, path))}: the pair {task[2]} has margin {margin} here against the minimum {least}",
        )
        counts["tied pairs"] += 1
    return counts | {"decisions": decisions(here, derived)}
