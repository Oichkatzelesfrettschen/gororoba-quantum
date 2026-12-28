"""The part of the Belenos block error that compiled meshes share, and the part a mean over meshes removes."""

from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import belenos_mode_swap_interleaved as swap  # noqa: E402

RUNS = ROOT / "results/quandela/runs"


def split(blocks):
    """Shared part F and mesh part V of the squared error; blocks maps a key to (error, shot variance) by mesh."""
    products, squares = [], []
    for rows in blocks.values():
        k = len(rows)
        if k < 2:
            continue
        total = sum(e for e, _ in rows)
        products.append((total**2 - sum(e * e for e, _ in rows)) / (k * (k - 1)))
        squares.append(sum(e * e - s for e, s in rows) / k)
    n = len(products)

    def share(skip=None):
        keep = [i for i in range(n) if i != skip]
        f, both = sum(products[i] for i in keep) / len(keep), sum(squares[i] for i in keep) / len(keep)
        return f, both - f, f / both

    shared, mesh, fraction = share()
    out = [share(i)[2] for i in range(n)]
    mean = sum(out) / n
    error = ((n - 1) / n * sum((x - mean) ** 2 for x in out)) ** 0.5
    return {
        "blocks": n,
        "meshes": sum(len(r) for r in blocks.values() if len(r) > 1),
        "shared_part": round(shared, 6),
        "mesh_part": round(mesh, 6),
        "shared_fraction": round(fraction, 3),
        "jackknife_error": round(error, 3),
    }


def errors():
    data = swap.collect_cells(swap.load_runs(sorted(RUNS.glob("*-qpu_belenos-belenos_mode_swap_interleaved-job-*"))))
    pooled = defaultdict(lambda: [0, 0])
    for (key, *_), cell in data["cells"].items():
        pooled[key, cell["mesh"]][0] += cell["hit"]
        pooled[key, cell["mesh"]][1] += cell["n"]
    out = {"half": defaultdict(list), "extreme": defaultdict(list)}
    for (key, _), (hit, n) in sorted(pooled.items(), key=str):
        p, share = data["info"][key]["p"], hit / n
        if p == 0.5:
            out["half"][key].append((share - p, share * (1 - share) / n))
        elif p in (0.0, 1.0):
            out["extreme"][key].append((abs(share - p), share * (1 - share) / n))
    return out


def slots():
    """Half blocks: the mean error product of two meshes, by whether they use the same output slot."""
    data = swap.collect_cells(swap.load_runs(sorted(RUNS.glob("*-qpu_belenos-belenos_mode_swap_interleaved-job-*"))))
    pooled = defaultdict(lambda: [0, 0])
    for (key, layout, *_), cell in data["cells"].items():
        if data["info"][key]["p"] == 0.5:
            pooled[key, layout, cell["mesh"]][0] += cell["hit"]
            pooled[key, layout, cell["mesh"]][1] += cell["n"]
    rows = defaultdict(list)
    for (key, layout, mesh), (hit, n) in sorted(pooled.items(), key=str):
        rows[key].append((layout, mesh, hit / n - 0.5))
    return by_slot(rows)


def by_slot(rows):
    """Mean product of the errors of two meshes of a block, over the blocks, for one slot and for two."""
    found = {"same_slot": [], "other_slot": []}
    for block in rows.values():
        pairs = [(a, b) for i, a in enumerate(block) for b in block[:i] if a[1] != b[1]]
        for name, same in (("same_slot", True), ("other_slot", False)):
            products = [a[2] * b[2] for a, b in pairs if (a[0] == b[0]) == same]
            found[name].append(sum(products) / len(products))
    out = {}
    for name, v in found.items():
        mean = sum(v) / len(v)
        error = (sum((x - mean) ** 2 for x in v) / (len(v) * (len(v) - 1))) ** 0.5
        out[name] = {"blocks": len(v), "shared_part": round(mean, 5), "error": round(error, 5)}
    return out


def self_test():
    shared = {k: [(0.1, 0.0), (0.1, 0.0)] for k in range(4)}
    random = {k: [(0.1, 0.0), (-0.1 if k % 2 else 0.1, 0.0)] for k in range(8)}
    if split(shared)["shared_fraction"] != 1 or split(random)["shared_fraction"] != 0:
        raise ValueError("the split misses a planted case")
    print("self-test passed")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    record = {name: split(blocks) for name, blocks in errors().items()}
    record["half_by_slot"] = slots()
    text = json.dumps(record, indent=1) + "\n"
    path = HERE / "seed-average.json"
    if args.check:
        if path.read_text() != text:
            sys.exit("seed-average.json differs from the replay")
        print("seed-average.json reproduced")
    else:
        path.write_text(text)
        print(text)


if __name__ == "__main__":
    main()
