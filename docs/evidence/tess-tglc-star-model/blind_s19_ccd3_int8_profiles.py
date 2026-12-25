"""Counters of the four Nsight Compute profiles of the 8-bit product, and the two conditions they decide.

Usage: blind_s19_ccd3_int8_profiles.py OUT_DIR JSON writes the counters of p{1500,2600}-{2048,8192}.csv, as
blind_s19_ccd3_int8_residency.sh leaves them in OUT_DIR, with each file's sha256.
blind_s19_ccd3_int8_profiles.py JSON prints the ratios. Exit 1 when a condition fails.
"""

import csv
import hashlib
import json
import sys
from pathlib import Path

CLOCKS, SIZES = (1500, 2600), (2048, 8192)
DRAM = ("dram__bytes_read.sum", "dram__bytes_write.sum")
LOOKUPS = ("lts__t_sectors_srcunit_tex_lookup_hit.sum", "lts__t_sectors_srcunit_tex_lookup_miss.sum")
CYCLES = "Elapsed Cycles"
DRAM_LIMIT = 0.25


def read_profile(path: Path) -> dict:
    """The one profiled launch of a file: its kernel name and every metric; another count of launches raises."""
    with path.open(encoding="utf-8") as lines:
        rows = list(csv.DictReader(line for line in lines if line.startswith('"')))
    launches = {(r["ID"], r["Kernel Name"]) for r in rows}
    if len(launches) != 1:
        raise ValueError(f"{path.name}: {len(launches)} profiled launches, expected 1")
    metrics = {
        r["Metric Name"]: {"unit": r["Metric Unit"], "value": float(r["Metric Value"].replace(",", ""))}
        for r in rows
        if r["Metric Name"]
    }
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    return {"csv_sha256": digest, "kernel": launches.pop()[1], "metrics": metrics}


def per_operation(profiles: dict, clock: int, names: tuple) -> float:
    """The summed counters at the small size over those at the large one, each divided by its n^3 operations."""
    small, large = (sum(profiles[f"{clock}-{n}"]["metrics"][k]["value"] for k in names) for n in SIZES)
    return (small / SIZES[0] ** 3) / (large / SIZES[1] ** 3)


def main(argv: list[str]) -> int:
    if len(argv) == 2:
        profiles = {f"{f}-{n}": read_profile(Path(argv[0]) / f"p{f}-{n}.csv") for f in CLOCKS for n in SIZES}
        Path(argv[1]).write_text(json.dumps(profiles, indent=1) + "\n", encoding="utf-8")
    elif len(argv) == 1:
        profiles = json.loads(Path(argv[0]).read_text(encoding="utf-8"))
    else:
        raise SystemExit(__doc__)
    kernels = {p["kernel"] for p in profiles.values()}
    ratios = {f: per_operation(profiles, f, DRAM) for f in CLOCKS}
    print(f"kernels: {len(kernels)}")
    for f in CLOCKS:
        lookups = per_operation(profiles, f, LOOKUPS)
        print(f"{f} MHz: DRAM bytes per operation {ratios[f]:.3f} of the large size, L2 lookups {lookups:.3f}")
    for n in SIZES:
        low, high = (profiles[f"{f}-{n}"]["metrics"][CYCLES]["value"] for f in CLOCKS)
        print(f"n = {n}: cycles at {CLOCKS[0]} over {CLOCKS[1]} MHz {low / high:.3f}")
    return 0 if len(kernels) == 1 and max(ratios.values()) <= DRAM_LIMIT else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
