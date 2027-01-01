"""Readings of the eight known bodies taken after the verdict, from the retained sums and maps.  None enters a verdict.

    write    heights over the listed light, the share of each body in the stack, and the false passes of the joint
             score with their intervals; after.json
    check    recompute after.json

The height of a peak is its signal over the noise of the control stars beside it.  Each is given over the median of the
planted stars of the listed light.  The intervals draw blocks of maps again as po175_height_width.py does, with every
planted star wider by the excess and by the motion part.
"""

from __future__ import annotations

import argparse
import json
from typing import Any

import numpy as np
import po175_height_width as hw
import po175_joint_width as jw
import po175_sector as ps

bw = jw.bw
AS_LISTED = bw.EXPECTED


def parts(total: np.ndarray) -> dict[str, float]:
    """bw.measure with the signal of the peak and the noise of the controls apart."""
    found = bw.measure(total)
    value = total[0] / np.sqrt(ps.kappa() * total[1])
    controls = value[len(bw.GRID) :]
    best = int(np.argmin(((bw.GRID - (found["gx"], found["gy"])) ** 2).sum(1)))
    return {**found, "signal": float(value[best] - controls.mean()), "noise": float(controls.std(ddof=1))}


def light_of(at: dict[str, float], by_light: dict[float, list[dict[str, float]]]) -> dict[str, Any]:
    """The light, in units of the listed one, at which the median planted star gives this signal.  The filter clips
    bright bins, so the signal grows more slowly than the light.  Outside the planted range the nearer end stands."""
    lights = sorted(by_light)
    signals = [float(np.median([p["signal"] for p in by_light[v] if p["whole"]])) for v in lights]
    return {
        "light": float(np.interp(at["signal"], signals, lights)),
        "inside_the_planted_range": bool(signals[0] <= at["signal"] <= signals[-1]),
        "planted_signals": dict(zip(map(str, lights), signals, strict=True)),
    }


def over_planted(at: dict[str, float], planted: list[dict[str, float]]) -> dict[str, Any]:
    whole = [p for p in planted if p["whole"]]
    record: dict[str, Any] = {"planted_whole": len(whole)}
    for key in ("height", "signal", "noise"):
        record[key] = at[key] / float(np.median([p[key] for p in planted]))
    return {**record, "height_over_whole": at["height"] / float(np.median([p["height"] for p in whole]))}


def slope(planted: np.ndarray) -> float:
    """Width gained for one unit of height, from planted stars of 0.7 to 1.4 times the light at the same places."""
    low, high = ([bw.measure(total) for total in planted[:, kind]] for kind in (AS_LISTED - 1, AS_LISTED + 1))
    gain = {k: np.mean([b[k] - a[k] for a, b in zip(low, high, strict=True)]) for k in ("width", "height")}
    return float(gain["width"] / gain["height"])


def passes(added: float, seed: int) -> dict[str, Any]:
    """Matched and frozen shares of the new maps with every planted star wider by this much, and the intervals."""
    score = json.loads((hw.OUT / "score.json").read_text())
    held = hw.table(hw.kinds(hw.NEW)["star"])
    moved = hw.Table(held.bare, {**held.planted, "width": held.planted["width"] + added}, held.failed, held.places)
    ones = np.ones(len(held.bare["height"]))
    matched = hw.shares(moved, score["weight"], None, ones)
    frozen = hw.shares(moved, score["weight"], score["cutoffs"], ones)
    draws = [found for size in hw.BLOCKS.values() if (found := hw.resampled(moved, score, seed, size))]
    record: dict[str, Any] = {
        "added_px": added,
        "false_passes": {rule: round(v[0] * len(ones)) for rule, v in matched.items()},
        "recovered_at_old_cutoffs": {rule: v[1] for rule, v in frozen.items()},
    }
    for other in ("map_rule", "height"):
        ends = [found["matched"][f"joint_over_{other}"] for found in draws]
        record[f"joint_over_{other}"] = [min(e[0] for e in ends), max(e[1] for e in ends)]
    return record


def after_record() -> dict[str, Any]:
    import qrng_seeds

    seed, _, _ = qrng_seeds.resolve(hw.SEEDS["blocks"])
    held = {**jw.load_sums("old"), **jw.load_sums("low"), **jw.load_planted_86(*bw.BODIES)}
    light = jw.lights(jw.ORDER)
    verdicts = {"eight": jw.OUT / "verdict.json", "five": bw.OUT / "verdict.json"}
    gains = {}
    for name, path in verdicts.items():
        verdict = json.loads(path.read_text())
        at = verdict["all" if name == "eight" else "stack"]
        ends = {"low": at["excess_interval"][0], "excess": at["excess"], "high": at["excess_interval"][1]}
        gains[name] = {k: passes(round(v + bw.MOTION_PART, 3), seed) for k, v in ends.items()}
    return {
        **hw.seeded("blocks", seed),
        "over_listed_light": {
            n: over_planted(parts(held[f"body/{n}"]), [parts(t) for t in held[f"planted/{n}"][:, AS_LISTED]])
            for n in jw.ORDER
        },
        "light_over_listed": {
            n: light_of(
                parts(held[f"body/{n}"]),
                {jw.KINDS[k][0]: [parts(t) for t in held[f"planted/{n}"][:, k]] for k in jw.scales_of((n,))},
            )
            for n in jw.ORDER
        },
        "share_of_the_stack": dict(zip(jw.ORDER, (light**2 / (light**2).sum()).tolist(), strict=True)),
        "bodies_of_equal_weight": float((light**2).sum() ** 2 / (light**4).sum()),
        "width_per_height_2003_VS2": slope(held[f"planted/{jw.BRIGHTEST}"]),
        "false_passes": gains,
    }


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("write", "check"))
    args = parser.parse_args(argv)
    target = jw.OUT / "after.json"
    if args.command == "write":
        ps.write_json(target, after_record())
        print(target.read_text())
    else:
        ps.compare(json.loads(json.dumps(after_record())), json.loads(target.read_text()), "after", ps.TABLE_TOLERANCE)
        print("check passed: after")


if __name__ == "__main__":
    main()
