"""Offline design only. No Runtime client or submission operation."""

import argparse
import json
import math
from statistics import NormalDist
from typing import Any

import kingston_signed_box as box

FILE = box.CASE.with_name("kingston-focus.json")
HASH = "e84df5c8937e2e8e41c7fda4cb80fe28405980ddbbb9d6cadd00c5a06e1dd7ce"
MAPS = (151, 138)
BLOCKS = (
    ("plant", 0, "X"),
    ("plant", 0, "Y"),
    ("plant", 310, "Y"),
    ("plant", 310, "X"),
    ("null", 0, "Y"),
    ("null", 310, "Y"),
    ("center", 0, "X"),
    ("null", 0, "X"),
    ("shift", 0, "X"),
)


def binding(data: Any) -> str:
    return box.digest(json.dumps(data, sort_keys=True, allow_nan=False).encode())


def replay() -> dict[str, Any]:
    raw = box.CASE.read_bytes()
    if box.digest(raw) != box.CASE_HASH:
        raise ValueError("archive changed")
    case = json.loads(raw)
    if box.audit(case["bins"]) != case:
        raise ValueError("calibration or circuit mismatch")
    return case


def plan() -> dict[str, Any]:
    case = replay()
    rows = case["schedule"]
    lookup = {tuple(row[:5]): i for i, row in enumerate(rows[:64])}
    order = [
        lookup[label, wait, axis, sign, q]
        for j, (label, wait, axis) in enumerate(BLOCKS)
        for q in (MAPS if j % 2 == 0 else MAPS[::-1])
        for sign in (1, -1)
    ]
    order += [127 - i for i in reversed(order)]
    scenarios = []
    chosen = []
    for n in (256, 4096, 5120, 6144):
        shots = [n if rows[i][0] == "plant" and rows[i][2] == "Y" else 256 for i in order]
        ns = sum((250000 + rows[i][6]) * m for i, m in zip(order, shots, strict=True))
        stress = 5_000_000_000 + ns
        feasible = stress <= 30_000_000_000 and sum(shots) <= 100000
        scenarios.append([n, sum(shots), ns + 2_300_000_000, stress, feasible])
        if feasible:
            chosen = shots
    if not chosen or len(order) != 72 or len(set(order)) != 72:
        raise ValueError("infeasible allocation")
    n = max(chosen)
    if chosen.count(n) != 16:
        raise ValueError("primary row count")
    gains = [(rows[lookup["plant", 0, "X", 1, q]][8] - rows[lookup["plant", 0, "X", -1, q]][8]) / 2 for q in MAPS]
    normal = NormalDist()
    cutoff = 4 / math.sqrt(n)
    power = []
    for a, b in ((0.0, 0.0), (0.082, 0.0), (0.0, 0.082), (0.082, 0.082), (0.041, 0.0)):
        d = gains[0] * math.sin(a) - gains[1] * math.sin(b)
        for rho in (0.0, 0.0001, 0.001):
            se = math.sqrt((1 + (n - 1) * rho) / n)

            # Retain the archived independent cutoff and also report the inflated one.
            def tail(limit: float, mean: float = d, scale: float = se) -> float:
                return normal.cdf((mean - limit) / scale) + normal.cdf((-mean - limit) / scale)

            power.append([a, b, rho, round(d, 8), round(se, 8), round(tail(cutoff), 8), round(tail(4 * se), 8)])
    return {
        "schema": "kingston-focus-v1",
        "archive": box.CASE_HASH,
        "live_ceiling": 0,
        "allocation_fields": "primary shots_total nominal_ns stress_ns admitted",
        "allocations": scenarios,
        "cutoff": cutoff,
        "power_fields": "angle151 angle138 rho D se fixed_tail inflated_tail",
        "power": power,
        "row_fields": "archive_index shots",
        "rows": [[i, m] for i, m in zip(order, chosen, strict=True)],
    }


def verified() -> dict[str, Any]:
    raw = FILE.read_bytes()
    if box.digest(raw) != HASH or json.loads(raw) != plan():
        raise ValueError("stale design")
    return json.loads(raw)


def reduce_fixture(receipt: dict[str, Any], nonce: str) -> dict[str, Any]:
    """Consume synthetic rows bound to an independently supplied fixture token."""
    design = verified()
    archive = json.loads(box.CASE.read_bytes())["schedule"]
    if (
        not nonce
        or receipt.keys() != {"offline_token", "design", "counts"}
        or receipt["offline_token"] != nonce
        or receipt["design"] != HASH
    ):
        raise ValueError("wrong fixture")
    counts = receipt["counts"]
    if not isinstance(counts, list) or len(counts) != 72:
        raise ValueError("incomplete fixture")
    tables: list[dict[tuple[Any, ...], float]] = [{}, {}]
    for j, ((index, n), item) in enumerate(zip(design["rows"], counts, strict=True)):
        row = archive[index]
        token = binding([nonce, HASH, j, index, n, row[-1]])
        if (
            not isinstance(item, list)
            or len(item) != 3
            or item[0] != token
            or type(item[1]) is not int
            or item[1] != n
            or type(item[2]) is not int
            or not 0 <= item[2] <= n
        ):
            raise ValueError("unbound row")
        tables[j // 36][tuple(row[:5])] = 2 * item[2] / n - 1
    effects = []
    common = []
    phase = []
    valid = True
    for table in tables:
        delta = []
        turns = []
        for q in MAPS:

            def odd(
                label: str, wait: int, axis: str, selector: int = q, values: dict[tuple[Any, ...], float] = table
            ) -> float:
                return (values[label, wait, axis, 1, selector] - values[label, wait, axis, -1, selector]) / 2

            x, xw = odd("plant", 0, "X"), odd("plant", 310, "X")
            y, yw = odd("plant", 0, "Y"), odd("plant", 310, "Y")
            valid &= min(x, xw) > 0.8 and odd("center", 0, "X") > 0.15 and odd("shift", 0, "X") < -0.75
            valid &= max(abs(odd("null", w, k)) for w, k in ((0, "X"), (0, "Y"), (310, "Y"))) < 0.18
            delta.append(yw - y)
            turns.append(math.atan2(yw, xw) - math.atan2(y, x))
        effects.append(delta[0] - delta[1])
        common.append(sum(delta) / 2)
        phase.append(turns[0] - turns[1])
    d = sum(effects) / 2
    turn = sum(phase) / 2
    cutoff = design["cutoff"]
    valid &= abs(effects[0] - effects[1]) <= 1.5 * cutoff
    passes = abs(d) > cutoff and effects[0] * effects[1] > 0 and d * turn > 0 and abs(turn) > 0.04
    verdict = "invalid" if not valid else "unresolved" if not passes else "positive" if d > 0 else "opposite"
    return {"conditional_screen": verdict, "passes": effects, "common": common, "phase_difference": turn}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--print-plan", action="store_true")
    args = parser.parse_args()
    if args.check:
        verified()
        print("72 prospective PUBs verified offline. Live ceiling zero.")
    else:
        print(json.dumps(plan(), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
