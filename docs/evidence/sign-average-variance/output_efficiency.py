"""Half blocks of the Belenos mode-swap runs, each count divided by the output transmission read at submission."""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import seed_average  # noqa: E402
from seed_average import RUNS, swap  # noqa: E402


def halves(order):
    """Error of the share of each half block, by block, layout and mesh; order picks how t_out meets the modes."""
    pooled, reading = defaultdict(lambda: [0.0, 0.0]), {}
    for run in swap.load_runs(sorted(RUNS.glob("*-qpu_belenos-belenos_mode_swap_interleaved-job-*"))):
        manifest, plan = run["manifest"], json.loads((run["run"] / "submission.json").read_text())
        if manifest["mitigations"] != []:
            raise ValueError(f"{run['job']}: the server corrected these counts")
        found = [v for k, v in plan["perfs_at_plan"].items() if k.startswith("Transmission per mode")]
        t_out = found[0]["t_out"]
        weight = {"none": [1.0] * 24, "t_out": t_out, "reversed": t_out[::-1]}[order]
        bound, _ = swap.bind_iterations(manifest["settings"], run["results"])
        for index, entry in bound.items():
            setting = manifest["settings"][index]
            mesh = entry["result_fields"]["computed_circuit"]
            clicks = [([int(v) for v in k.strip("|>").split(",")], n) for k, n in entry["counts"].items()]
            for block in setting["blocks"]:
                if block["p_algebra"] != "1/2":
                    continue
                low, roles = block["offset"], block["roles"]
                if reading.setdefault((json.dumps(block["m"]), block["t"]), t_out) != t_out:
                    raise ValueError("a block spans two readings of t_out")
                cell = pooled[(json.dumps(block["m"]), block["t"]), setting["layout"], mesh]
                for modes, count in clicks:
                    window = modes[low : low + len(roles)]
                    if sum(window) == 1:
                        k = window.index(1)
                        value = count / weight[low + k]
                        cell[1] += value
                        cell[0] += value if roles[k] != "dilation" else 0.0
    rows = defaultdict(list)
    for (key, layout, mesh), (hit, total) in sorted(pooled.items()):
        rows[key].append((layout, mesh, hit / total - 0.5))
    return rows, reading


def by_reading(rows, reading):
    """The part of same-slot meshes for the blocks of each reading of t_out."""
    groups = defaultdict(dict)
    for key, block in rows.items():
        groups[json.dumps(reading[key])][key] = block
    return [seed_average.by_slot(groups[k])["same_slot"] for k in sorted(groups, key=lambda k: len(groups[k]))]


def slope(points):
    """Least-squares slope and correlation of y on x."""
    n = len(points)
    mx, my = sum(x for x, _ in points) / n, sum(y for _, y in points) / n
    sxx, syy = sum((x - mx) ** 2 for x, _ in points), sum((y - my) ** 2 for _, y in points)
    sxy = sum((x - mx) * (y - my) for x, y in points)
    return sxy / sxx, sxy / (sxx * syy) ** 0.5


def predicted(raw, divided):
    """Mean error of each slot against the part that the division takes off, with the spread over meshes in a slot."""
    points, spread = defaultdict(list), {"none": [], "t_out": []}
    for key, block in raw.items():
        for layout in ("packed", "swapped"):
            pair = [[e for name, _, e in rows if name == layout] for rows in (block, divided[key])]
            means = [sum(v) / len(v) for v in pair]
            points[key[0]].append((means[0] - means[1], means[0]))
            for name, v, mean in zip(spread, pair, means, strict=True):
                spread[name].append(sum((e - mean) ** 2 for e in v) / (len(v) - 1))
    fit, r = slope([p for v in points.values() for p in v])
    out = [slope([p for k, v in points.items() if k != skip for p in v])[0] for skip in points]
    n, mean = len(out), sum(out) / len(out)
    return {
        "slots": sum(len(v) for v in points.values()),
        "slope": round(fit, 2),
        "slope_error_by_matrix": round(((n - 1) / n * sum((x - mean) ** 2 for x in out)) ** 0.5, 2),
        "correlation": round(r, 2),
        "spread_over_meshes": {k: round((sum(v) / len(v)) ** 0.5, 4) for k, v in spread.items()},
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    record, blocks = {}, {order: halves(order) for order in ("none", "t_out", "reversed")}
    for order, (rows, reading) in blocks.items():
        errors = [e for block in rows.values() for _, _, e in block]
        record[order] = {
            **seed_average.by_slot(rows),
            "same_slot_by_reading": by_reading(rows, reading),
            "mean_error": round(sum(errors) / len(errors), 4),
            "rms_error": round((sum(e * e for e in errors) / len(errors)) ** 0.5, 4),
        }
    record["slot_error_on_t_out"] = predicted(blocks["none"][0], blocks["t_out"][0])
    text = json.dumps(record, indent=1) + "\n"
    path = HERE / "output-efficiency.json"
    if args.check:
        if path.read_text() != text:
            sys.exit("output-efficiency.json differs from the replay")
        print("output-efficiency.json reproduced")
    else:
        path.write_text(text)
        print(text)


if __name__ == "__main__":
    main()
