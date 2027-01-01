"""What the job on short rests shows at 151 beside its verdict, which "tips" withheld.

"ratios" are dip, return and near of the rule with their errors from the shots, pooled and for each pair of passes.
"one_rest" parts the swing of plain and pairs: in plain the first short rest follows no rest, or a long one, and five
follow a short one; in pairs all three follow a long one. So 3 a is the swing of pairs and a + 5 b that of plain.
"along_z" draws a line in time through plain and carries it on to other; "lifts" is what pairs of pulses add there.
"one_memory" lets every cz leave a remainder that turns the later ones and decays with one life.
"kept" is the least share of shots whose neighbor still reads 1, by kind.

Written after a look at the data. It decides nothing.

Usage: "$PYTHON" docs/evidence/kingston-cz-short-rests/after.py [--out FILE | --check FILE]
"""

from __future__ import annotations

import argparse
import copy
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]

import kernel_cz_short_rests_rule as rule  # noqa: E402

RUN = ROOT / "results/live/2027-01-01T214928.506292Z"
family = rule.family
LONG, AT = family.LONG, rule.AT
US = 4e-3  # one dt


Place = tuple[str, int]  # kind and rest of a turn


def ratio(
    states: list[dict[str, Any]], up: tuple[Place, Place], down: tuple[Place, Place], factor: int = 1
) -> list[float]:
    """factor (T(up 0) - T(up 1)) / (T(down 0) - T(down 1)), summed over the states, and its error."""
    weights: dict[tuple[int, Place], float] = {}
    above = sum(factor * (s[up[0]] - s[up[1]]) for s in (values(t) for t in states))
    below = sum(s[down[0]] - s[down[1]] for s in (values(t) for t in states))
    for n in range(len(states)):
        for key, weight in ((up[0], factor), (up[1], -factor), (down[0], -above / below), (down[1], above / below)):
            weights[n, key] = weights.get((n, key), 0.0) + weight / below
    error = math.sqrt(sum((w * states[n][kind][rest][1]) ** 2 for (n, (kind, rest)), w in weights.items()))
    return [round(above / below, 3), round(error, 3)]


def values(turns: dict[str, Any]) -> dict[Place, float]:
    return {(kind, rest): point[0] for kind, found in turns.items() for rest, point in found.items()}


def ratios(counts: rule.Counts) -> dict[str, list[float]]:
    states = [turns for bit in (0, 1) if (turns := rule.turns_of(counts, bit))]
    short, none, long = ("plain", AT), ("plain", 0), ("plain", LONG)
    return {
        "dip": ratio(states, (("other", AT), ("other", 0)), (short, none)),
        "return": ratio(states, (("other", AT), ("other", LONG)), (short, long)),
        "near": ratio(states, (("pairs", AT), long), (short, long), 2),
    }


def line(counts: rule.Counts, bit: int) -> dict[str, Any]:
    """A line in time through plain with the cz, carried on to other. Both hold the same gates with 138, no pulses."""
    points = [
        (US * (rule.rests_of("plain", rest) + family.MANY * family.LONGEST), *height(counts, "plain", bit, rest))
        for rest in family.TALL["plain"]
    ]
    weights = np.array([1 / error for _, _, error in points])
    times = np.array([time for time, _, _ in points])
    rows = np.column_stack([weights, times * weights])
    cover = np.linalg.inv(rows.T @ rows)
    start, slope = (float(v) for v in cover @ rows.T @ (weights * np.array([z for _, z, _ in points])))
    time = US * (rule.rests_of("other", AT) + family.MANY * family.LONGEST)
    at = np.array([1, time])
    return {
        "life_us": round(1 / slope),
        "other_8_by_the_line": [round(start + slope * time, 3), round(float(math.sqrt(at @ cover @ at)), 3)],
        "other_8_read": [round(v, 3) for v in height(counts, "other", bit, AT)],
    }


def height(counts: rule.Counts, kind: str, bit: int, rest: int) -> rule.growth.Point:
    return rule.mean(counts, kind, bit, 0 if kind.startswith(family.STILL) else family.MANY, rest, "z")


def lifts(counts: rule.Counts) -> dict[str, list[float]]:
    """What two pulses at once add along z behind each wait, without and with the cz, to plain of the same waits."""
    return {
        f"{kind} {bit}": [round(a[0] - b[0], 3), round(math.hypot(a[1], b[1]), 3)]
        for kind in ("stillearly", "early")
        for bit in (0, 1)
        for a, b in [(height(counts, kind, bit, LONG), height(counts, "plain", bit, LONG))]
    }


def remainder(rests: list[int], life: float) -> float:
    """Sum over the gates behind the first of what all earlier ones leave, if each leaves 1 and it decays."""
    left = total = 0.0
    for rest in rests[:-1]:
        left = (left + 1) * math.exp(-(family.LONGEST + rest) / life)
        total += left
    return total


def one_memory(states: list[dict[str, Any]]) -> dict[str, Any]:
    """A remainder with one life for both states, fitted to plain from 8 dt on alone, and what it says of pairs."""
    rests = [rest for rest in family.SWEEP if rest >= AT]
    best = (math.inf, 0.0)
    for life in np.arange(10, 400, 1.0):
        x = np.array([remainder(family.waits("plain", rest), life) for rest in rests])
        chi2 = 0.0
        for turns in states:
            values, errors = np.array([turns["plain"][rest] for rest in rests]).T
            fit = np.polynomial.Polynomial.fit(x, values, 1, w=1 / errors)
            chi2 += float((((values - fit(x)) / errors) ** 2).sum())
        best = min(best, (chi2, float(life)))
    chi2, life = best
    short, long, pairs = (
        remainder(family.waits(*which), life) for which in (("plain", AT), ("plain", LONG), ("pairs", AT))
    )
    none = remainder(family.waits("plain", 0), life)
    return {
        "life_dt": life,
        "chi2": round(chi2, 1),
        "degrees": 2 * len(rests) - 5,
        "near_by_it": round(2 * (pairs - long) / (short - long), 3),
        "swing_from_0_to_8_by_it_over_8_to_310": round((short - none) / (short - long), 3),
    }


def kept(counts: rule.Counts) -> dict[str, float]:
    out: dict[str, float] = {}
    for kind, bit, repeats, rest, axes in family.rows():
        for axis in axes if bit else "":
            law = counts[family.name_of(kind, bit, repeats, rest, axis)]
            share = sum(law[2:]) / sum(law)
            out[kind] = round(min(share, out.get(kind, 1.0)), 3)
    return out


def read() -> dict[str, Any]:
    _, group = json.loads((RUN / "collect.json").read_text(encoding="utf-8"))
    whole = json.loads((RUN / "record.json").read_text(encoding="utf-8"))
    layouts = [r["initial_layout"] for r in whole["groups"][0]["replicas"]]
    sent = rule.first_rule.collected(group, {c.name for c in family.design()}, family.SHOTS)
    index = family.placed(layouts)
    if index is None:
        raise ValueError(f"placements {layouts}")
    subject = rule.fours(sent[index[0]])
    pooled, found = rule.pooled(subject), rule.read_site(subject, layouts[index[0]])
    level = copy.deepcopy(found)
    one_rest = {}
    for bit, state in level["neighbor_in"].items():
        state["along_z"] = dict.fromkeys(state["along_z"], 0.0)
        behind_long = state["pairs_swing"] / 3
        behind_short = (state["swing"] - behind_long) / 5
        one_rest[bit] = {"behind_a_long_one": round(behind_long, 3), "behind_a_short_one": round(behind_short, 3)}
    return {
        "schema": "kernel-cz-short-rests-after-v1",
        "run": RUN.name,
        "verdict_if_not_withheld": rule.verdict(level),
        "ratios": {
            "all": ratios(pooled),
            **{f"passes {p[0]}{p[1]}": ratios(rule.pooled(subject, p)) for p in rule.PAIRS},
            **{
                f"passes {p[0]}{p[1]}": ratios(rule.pooled(subject, p))
                for p in (tuple(n for n in family.PASSES if n not in pair) for pair in rule.PAIRS)
            },
        },
        "one_rest": one_rest,
        "along_z": {str(bit): line(pooled, bit) for bit in (0, 1)},
        "lifts": {str(layouts[n][0]): lifts(rule.pooled(rule.fours(sent[n]))) for n in index},
        "one_memory": one_memory([turns for bit in (0, 1) if (turns := rule.turns_of(pooled, bit))]),
        "kept": {str(layouts[n][0]): kept(rule.pooled(rule.fours(sent[n]))) for n in index},
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument("--out", type=Path)
    choice.add_argument("--check", type=Path)
    args = parser.parse_args()
    text = json.dumps(read(), indent=1) + "\n"
    if args.check:
        same = args.check.read_text(encoding="utf-8") == text
        print(f"{args.check.name}: {'recomputed' if same else 'differs'}")
        return 0 if same else 1
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
