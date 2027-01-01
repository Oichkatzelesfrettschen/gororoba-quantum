"""Apply the thresholds of PREDICTIONS.md to the records of nbody_injections.py.

score_predictions.py ccd3.json ccd4.json --out FILE
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from statistics import median
from typing import Any

TESS = Path(__file__).resolve().parents[1]
REST, MOVING = "sun_at_rest", "sun_moving"
ALPHA = 0.01
NEAR_PX = 2.0  # NEAR_PX of blind_s19_ccd3_cross_score.py: no member is kept beyond it, and the record then holds None


def retained(path: str, body: str) -> set[str]:
    with (TESS / path).open() as f:
        return {row[body] for row in csv.DictReader(f, delimiter="\t")}


def require_complete(one: dict[str, Any], two: dict[str, Any]) -> None:
    """Raise unless each record holds every body, arm and flux, and with them every retained control row."""
    sets: list[tuple[list[dict[str, Any]], str, int, tuple[float, ...], str, str]] = [
        (
            one["rows"],
            "body",
            17,
            (0.0, 0.45, 0.68, 0.91, 1.5, 2.5),
            "blind-s19-ccd3/cross-sector/narrow/injections-pixel-0.68.tsv",
            "orbit",
        )
    ]
    cross = "blind-s19-candidate/cross-sector"
    sets.append((two["sector59"], "member", 16, (0.0, 0.36, 0.72), f"{cross}/59-1-4/injections-0.72.tsv", "member"))
    for key, seed in (("73-1-4", 1), ("73-1-3", 10)):
        rows = [r for r in two["sector73"] if r["key"] == key]
        sets.append((rows, "member", 16, (0.0, 0.72), f"{cross}/{key}/injections73-0.72-index{seed}.tsv", "member"))
    for rows, body, count, fluxes, path, column in sets:
        want = {(a, f) for a in (REST, MOVING) for f in fluxes}
        got = {(r["arm"], r["flux"]) for r in rows}
        for arm, flux in want | got:
            bodies = [str(r[body]) for r in rows if (r["arm"], r["flux"]) == (arm, flux)]
            whole = len(bodies) == len(set(bodies)) == count and retained(path, column) <= set(bodies)
            if (arm, flux) not in want or not whole:
                raise ValueError(f"{arm} at {flux} e/s holds {len(bodies)} bodies and not the {count} of {path}")


def pick(rows: list[dict[str, Any]], **want: Any) -> list[dict[str, Any]]:
    got = [r for r in rows if all(r[k] == v for k, v in want.items())]
    if not got:
        raise ValueError(f"no row for {want}")
    return got


def differences(rest: list[dict[str, Any]], moving: list[dict[str, Any]], body: str, value: str) -> list[float]:
    twin = {r[body]: r[value] for r in rest}
    if set(twin) != {r[body] for r in moving}:
        raise ValueError("the arms hold different bodies")
    return [r[value] - twin[r[body]] for r in moving if r[value] is not None and twin[r[body]] is not None]


def first_set(record: dict[str, Any]) -> dict[str, Any]:
    rows = [r for r in record["rows"] if r["body"] != "edge"]
    edge = {r["arm"]: r for r in pick(record["rows"], body="edge", flux=2.5)}
    arms = {f: {a: pick(rows, arm=a, flux=f) for a in (REST, MOVING)} for f in (0.0, 2.5)}
    count = {f: {a: sum(r["p"] <= ALPHA for r in v) for a, v in arms[f].items()} for f in arms}
    lost = count[2.5][REST] - count[2.5][MOVING]
    change = differences(arms[2.5][REST], arms[2.5][MOVING], "body", "J")

    def stretch(arm: str) -> dict[str, float]:
        return {r["body"]: r["nearest_d_au"] / r["d_au"] - 1 for r in arms[0.0][arm] if r["nearest_d_au"] is not None}

    def distance(row: dict[str, Any]) -> float:
        return NEAR_PX if row["nearest_px"] is None else float(row["nearest_px"])

    rest, moving = stretch(REST), stretch(MOVING)
    farther = {b: abs(moving[b]) - abs(rest[b]) for b in moving if b in rest}
    miss = max(distance(r) for r in arms[0.0][MOVING])
    extra = max(farther.values(), default=1.0)  # no body with a member: the whole distance counts as error
    return {
        "I1_ccd3": {"passes": count[0.0], "holds": max(count[0.0].values()) <= 1},
        "I2": {"passes": count[2.5], "lost": lost, "holds": lost <= 2},
        "I3": {"median_change": median(change), "compared": len(change), "holds": abs(median(change)) <= 0.5},
        "I4": {
            "largest_miss_px": miss,
            "largest_extra_distance_error": extra,
            "median_signed_change": median([moving[b] - rest[b] for b in farther] or [1.0]),
            "holds": miss <= 0.6 and extra <= 0.01,
        },
        "I5": {"p": {a: r["p"] for a, r in edge.items()}, "holds": edge[MOVING]["p"] > ALPHA >= edge[REST]["p"]},
        "I9": {
            "nearest_px": {a: r["nearest_px"] for a, r in edge.items()},
            "holds": distance(edge[MOVING]) > 1 and distance(edge[REST]) < 0.6,
        },
    }


def second_set(record: dict[str, Any]) -> dict[str, Any]:
    near = record["sector59"]
    count = {f: {a: sum(r["passes"] for r in pick(near, arm=a, flux=f)) for a in (REST, MOVING)} for f in (0.0, 0.72)}
    middle = {a: median(r["snr"] or 0.0 for r in pick(near, arm=a, flux=0.72)) for a in (REST, MOVING)}
    out: dict[str, Any] = {
        "I6": {
            "passes": count[0.72],
            "median_score": middle,
            "holds": abs(count[0.72][MOVING] - count[0.72][REST]) <= 2 and abs(middle[MOVING] - middle[REST]) <= 0.5,
        }
    }
    empty, same, read = {"59-1-4": count[0.0]}, {}, {}
    for key in ("73-1-4", "73-1-3"):
        by = {f: {a: pick(record["sector73"], key=key, arm=a, flux=f) for a in (REST, MOVING)} for f in (0.0, 0.72)}
        empty[key] = {a: sum(r["p"] <= ALPHA for r in v) for a, v in by[0.0].items()}
        read[key] = {a: sum(r["p"] <= ALPHA for r in v) for a, v in by[0.72].items()}
        same[key] = {a: median(r["same_state_score"] or 0.0 for r in v) for a, v in by[0.72].items()}
    out["I1_ccd4"] = {"passes": empty, "holds": max(n for v in empty.values() for n in v.values()) <= 1}
    out["I7"] = {"median_score": same, "holds": all(v[MOVING] < v[REST] / 2 for v in same.values())}
    out["I8"] = {"passes": read, "holds": all(abs(v[MOVING] - v[REST]) <= 3 for v in read.values())}
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("ccd3", type=Path)
    parser.add_argument("ccd4", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    a = parser.parse_args()
    one, two = (json.loads(p.read_text()) for p in (a.ccd3, a.ccd4))
    require_complete(one, two)
    off = {"ccd3": one["control_rows_off"], "ccd4": two["control_rows_off"]}
    verdicts = {"I0": {"rows_off": off, "holds": not any(off.values())}, **first_set(one), **second_set(two)}
    a.out.write_text(json.dumps(verdicts, indent=1, allow_nan=False) + "\n")
    for name, v in verdicts.items():
        print(name, "holds" if v["holds"] else "FAILS", {k: x for k, x in v.items() if k != "holds"})


if __name__ == "__main__":
    main()
