"""Counters of the four Nsight Compute profiles of the 8-bit product, and the two conditions they decide.

Usage: blind_s19_ccd3_int8_profiles.py CSV_DIR JSON writes the counters of p{1500,2600}-{2048,8192}.csv, as
blind_s19_ccd3_int8_residency.sh leaves them, with each file's sha256. blind_s19_ccd3_int8_profiles.py JSON reads them.
Both print the ratios; exit 1 when a condition fails. An input that is not four distinct profiles of the kernel at their
locked clocks, with positive counters in one unit, raises before anything is written.
"""

import csv
import hashlib
import json
import math
import sys
from pathlib import Path

CLOCKS, SIZES = (1500, 2600), (2048, 8192)
DRAM = ("dram__bytes_read.sum", "dram__bytes_write.sum")
LOOKUPS = ("lts__t_sectors_srcunit_tex_lookup_hit.sum", "lts__t_sectors_srcunit_tex_lookup_miss.sum")
CYCLES, SM_CLOCK = "Elapsed Cycles", "SM Frequency"
UNITS = {**dict.fromkeys(DRAM, "byte"), **dict.fromkeys(LOOKUPS, "sector"), CYCLES: "cycle", SM_CLOCK: "hz"}
KERNEL = ("gemm_kernel_nolb<", "IgemmTraits<", "Shape<32, 64, 64, 1>")
DRAM_LIMIT = 0.25
# Guards against a file of another lock. The registered 30 MHz condition concerns the timed rates, not these profiles.
CLOCK_TOLERANCE = 0.02


def read_profile(path: Path) -> dict:
    """The one profiled launch of a file: its kernel name and every metric; another count of launches raises."""
    with path.open(encoding="utf-8") as lines:
        rows = list(csv.DictReader(line for line in lines if line.startswith('"')))
    launches = {(r["ID"], r["Kernel Name"]) for r in rows}
    if len(launches) != 1:
        raise ValueError(f"{path.name}: {len(launches)} profiled launches, expected 1")
    metrics: dict[str, dict] = {}
    for r in rows:
        if r["Metric Name"] in metrics:
            raise ValueError(f"{path.name}: {r['Metric Name']} appears twice")
        if r["Metric Name"]:
            metrics[r["Metric Name"]] = {"unit": r["Metric Unit"], "value": float(r["Metric Value"].replace(",", ""))}
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    return {"csv_sha256": digest, "kernel": launches.pop()[1], "metrics": metrics}


def check_profiles(profiles: dict) -> None:
    """Raise unless the set holds four distinct profiles of the kernel, each at its lock, with usable counters."""
    if set(profiles) != {f"{f}-{n}" for f in CLOCKS for n in SIZES}:
        raise ValueError(f"profiles: {sorted(profiles)}")
    if len({p["csv_sha256"] for p in profiles.values()}) != len(profiles):
        raise ValueError("two profiles share one file")
    for name, p in profiles.items():
        if not all(part in p["kernel"] for part in KERNEL):
            raise ValueError(f"{name}: kernel {p['kernel']!r}")
        for metric, unit in UNITS.items():
            entry = p["metrics"][metric]
            floor = 0.0 if metric in LOOKUPS else 1.0
            if entry["unit"] != unit or not (math.isfinite(entry["value"]) and entry["value"] >= floor):
                raise ValueError(f"{name}: {metric} reads {entry}")
        lock = 1e6 * int(name.split("-")[0])
        if abs(p["metrics"][SM_CLOCK]["value"] - lock) > CLOCK_TOLERANCE * lock:
            raise ValueError(f"{name}: SM clock {p['metrics'][SM_CLOCK]['value']}")


def per_operation(profiles: dict, clock: int, names: tuple) -> float:
    """The summed counters at the small size over those at the large one, each divided by its n^3 operations."""
    small, large = (sum(profiles[f"{clock}-{n}"]["metrics"][k]["value"] for k in names) for n in SIZES)
    return (small / SIZES[0] ** 3) / (large / SIZES[1] ** 3)


def main(argv: list[str]) -> int:
    if len(argv) == 2:
        profiles = {f"{f}-{n}": read_profile(Path(argv[0]) / f"p{f}-{n}.csv") for f in CLOCKS for n in SIZES}
    elif len(argv) == 1:
        profiles = json.loads(Path(argv[0]).read_text(encoding="utf-8"))
    else:
        raise SystemExit(__doc__)
    check_profiles(profiles)
    if len(argv) == 2:
        Path(argv[1]).write_text(json.dumps(profiles, indent=1) + "\n", encoding="utf-8")
    kernels = {p["kernel"] for p in profiles.values()}
    ratios = {f: per_operation(profiles, f, DRAM) for f in CLOCKS}
    print(f"kernels: {len(kernels)}")
    for f in CLOCKS:
        lookups = per_operation(profiles, f, LOOKUPS)
        print(f"{f} MHz: DRAM bytes per operation {ratios[f]:.3f} of the large size, L2 lookups {lookups:.3f}")
    for n in SIZES:
        low, high = (profiles[f"{f}-{n}"]["metrics"][CYCLES]["value"] for f in CLOCKS)
        print(f"n = {n}: cycles at {CLOCKS[0]} over {CLOCKS[1]} MHz {low / high:.3f}")
    return 0 if len(kernels) == 1 and all(r <= DRAM_LIMIT for r in ratios.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
