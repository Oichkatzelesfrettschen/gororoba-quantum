"""Recount conditional ranks, crossed score changes and external calibration on retained measurements."""

import json
import math
from itertools import permutations, product
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent
PILOT = [4, 20, 36]
FIRST = [*PILOT, 0, 8, 16, 24, 32, 40]
BINS = [11, 25, 47, 67, 122, 143, 160, 177]


def require(condition, label):
    if not condition:
        raise ValueError(label)


def rows(name):
    return [json.loads(line) for line in (ROOT / (name + ".jsonl")).read_text().splitlines()]


def hit(reading, count):
    score, p, n = reading
    require(
        n == count
        and math.isfinite(score)
        and 0 < p <= 1
        and round(p * (n + 1)) >= 1
        and abs(p * (n + 1) - round(p * (n + 1))) < 1e-9,
        "invalid score or rank",
    )
    return p <= 0.01


def signed(arms, reflected):
    original = {}
    for parity, arm in enumerate(arms):
        order = list(product(range(parity, 48, 2), (0.26, -0.26, -0.7)))
        require([tuple(x[:2]) for x in arm] == order, "draw or flux order")
        for i, f, *read in arm:
            hit(read, 1312)
            original[i, f] = read
    rest = [i for i in range(48) if i not in FIRST]
    order = [(None, 0), *product(FIRST + rest[::2] + rest[1::2], (-0.26, -0.7))]
    require([tuple(x[:2]) for x in reflected] == order, "reflected order")
    reverse = {}
    for i, f, low, rev in reflected:
        hit(low, 1312)
        reverse[i, f] = hit(rev, 1312)
        if i is not None:
            require(original[i, f] == low, "paired score differs")
    return {
        "add_then_max": [
            sum(hit(original[i, 0.26], 1312) for i in ids) for ids in (PILOT, sorted(set(range(48)) - set(PILOT)))
        ],
        "low_max": [sum(hit(original[i, f], 1312) for i in range(48)) for f in (-0.26, -0.7)],
        "reflected_blank": reverse[None, 0],
        "reflect_then_max": [[sum(reverse[i, f] for i in ids) for ids in (FIRST, rest)] for f in (-0.26, -0.7)],
    }


def factors():
    effects = rows("effects")
    require([r[:2] for r in effects[:4]] == [["cross", i] for i in [None, *PILOT]], "factor draws")
    require([tuple(r[:4]) for r in effects[4:]] == list(product(["home"], [0.26, 0.70], PILOT, [0, 1])), "home draws")
    require(all(hit(r[4], 1312) for r in effects[4:]), "home pilot")
    codes = [f"{i:04b}" for i in range(16)]
    for _, i, grid in effects[:4]:
        require(sorted(grid) == codes, "factor support")
        for key in codes:
            require(hit(grid[key], 1776) == (i is not None and key[1] == "1"), "mode rule")
    blank, *plants = [r[2] for r in effects[:4]]
    ends = rows("endpoints")
    require([tuple(r[:2]) for r in ends] == list(product(["original", "masked"], PILOT)), "endpoint order")
    for label, i, site, kind, *values in ends:
        key = "0000" if label == "original" else "1111"
        require(
            site == [16, 16]
            and kind == "between"
            and all(abs(x - y) <= 1e-10 for x, y in zip(plants[PILOT.index(i)][key], values[:3], strict=True)),
            "native endpoints",
        )
    fixed = rows("fixed")
    require([tuple(r[:3]) for r in fixed] == list(product([None, *PILOT], [0, 1], [0, 1])), "frozen order")
    for i, _, b, *reading in fixed:
        require(hit(reading, 1776) == (i is not None and b == 1), "frozen mode rule")
    for subtract in (False, True):
        y = {k: mean(row[k][0] for row in plants) - subtract * blank[k][0] for k in codes}
        changes = [[] for _ in range(4)]
        for order in permutations(range(4)):
            k = "0000"
            for j in order:
                nxt = k[:j] + "1" + k[j + 1 :]
                changes[j].append(y[nxt] - y[k])
                k = nxt
        delta = list(map(mean, changes))
        require(abs(sum(delta) - y["1111"] + y["0000"]) < 1e-10, "factor closure")
        print(
            "gain" if subtract else "score",
            "total",
            sum(delta),
            "support alone",
            y["1000"] - y["0000"],
            "order means",
            delta,
        )


def plate():
    for name in ("registration", "annulus"):
        runs = rows(name)
        require([r["bin"] for r in runs] == BINS, "plate dates")
        for r in runs:
            for key in ("other", "translated", "frozen", "shift"):
                row = r[key]
                med, p95 = row["corrected"]
                require(0 <= med <= p95 < math.inf and row["n"] == (46 if name == "annulus" else 36), "plate quantiles")
                if name == "annulus":
                    require(row["supported"] == row["n"], "lost reference")
            require(r["shift"]["corrected"][0] > 0.4, "insensitive shift")
        for key in ("other", "translated", "frozen"):
            print(
                name,
                key,
                "median and p95 ranges",
                [(min(x), max(x)) for x in zip(*(r[key]["corrected"] for r in runs), strict=True)],
            )


def movers():
    data = json.loads((ROOT / "movers.json").read_text())
    tracks = data["tracks"]
    require(
        list(tracks) == (ROOT / "targets").read_text().splitlines() and len(tracks) == data["checked"] == 36, "catalog"
    )
    for t in tracks.values():
        require(
            0 <= t["coarse"] <= 2 and 0 <= t["bins"] <= 190 and min(t["bound"], t["interpolation"]) >= 0,
            "track support",
        )
        require(t["accepted"] == (t["bound"] < 5 and t["bins"] > 0 and t["interpolation"] < 0.25), "admission")
    added = {k for k, v in tracks.items() if v["accepted"]}
    require(len(added) + 11 == data["bank"], "bank size")
    shifts = [list(map(int, r.split())) for r in (ROOT / "shifted.txt").read_text().splitlines()]
    require([tuple(r[:2]) for r in shifts] == list(product((-10, 0, 10), repeat=2)), "displacements")
    flags = {}
    for line in (ROOT / "veto.txt").read_text().splitlines()[4:]:
        core, rank, _, body, n, old = line.split()
        require(body in added and int(n) > 0 and old in ("True", "False"), "veto row")
        if old == "False":
            pair = flags.setdefault((core, rank), {})
            require(body not in pair, "duplicate encounter")
            pair[body] = int(n)
    require(
        shifts[4][2:]
        == [
            len(flags),
            sum(sum(v.values()) == 1 for v in flags.values()),
            sum(max(v.values()) > 1 for v in flags.values()),
            max(max(v.values()) for v in flags.values()),
        ],
        "zero displacement",
    )
    print(
        "accepted",
        len(added),
        "active crossings",
        [k for k, v in tracks.items() if v["active_near"]],
        "new",
        len(flags),
        "translated",
        [r[2] for r in shifts if any(r[:2])],
    )


def run():
    arms = [rows("even"), rows("odd")]
    reflected = rows("reflect") + rows("rest0") + rows("rest1")
    print(signed(arms, reflected))
    for malformed in (
        reflected[:-1],
        [reflected[1], *reflected[1:]],
        [*reflected[:-1], [*reflected[-1][:3], [1, 0, 1312]]],
    ):
        try:
            signed(arms, malformed)
        except ValueError:
            continue
        raise ValueError("mutation survives")
    factors()
    plate()
    movers()


if __name__ == "__main__":
    run()
