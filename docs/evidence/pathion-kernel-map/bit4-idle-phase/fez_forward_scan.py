"""Forward scan of a coherent idle phase (the M1 family of bit4_idle_phase.py) on the 2026-11-06 ibm_fez kernel map.

The A5-242 parent case found that no tested noise model predicts the positive G16 of the nullity-12 units on
ibm_fez; the tested models were incoherent. This script builds each replica region of the four primary units whose
G16 is defined from the retained compile (results/live/2026-11-06T183538.809814Z/isa.qpy) with Region and Prog of
gororoba_quantum/idle_phase_schedule.py under the ibm_fez durations, passed explicitly, and evaluates G16 at unit
visibility on a fixed grid of static wire detunings and edge ZZ phases over the idle windows, with no decoupling. It
does not fit, and the grid holds no random draw. The prediction was committed before the first run:
fez_scan_prediction.md.

Usage: "$PYTHON" -B -W error docs/evidence/pathion-kernel-map/bit4-idle-phase/fez_forward_scan.py
           (--out FILE | --check | --self-test)
Run with GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import itertools
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
import idle_phase_schedule as ips  # noqa: E402
from parallel import ordered_map  # noqa: E402

_SPEC = importlib.util.spec_from_file_location("bit4_idle_phase", HERE / "bit4_idle_phase.py")
if _SPEC is None or _SPEC.loader is None:
    raise SystemExit("cannot load bit4_idle_phase.py")
bip = importlib.util.module_from_spec(_SPEC)
sys.modules["bit4_idle_phase"] = bip
_SPEC.loader.exec_module(bip)


def fez_durations() -> dict[str, Any]:
    return bip.read_json(bip.TARGETS)["backends"]["ibm_fez"]["instructions"]


from qiskit import qpy  # noqa: E402

DURATIONS = fez_durations()  # the backend of the scanned run, passed to every Region

SCHEMA = "bit4-fez-forward-scan-v1"
RUN = bip.LIVE / "2026-11-06T183538.809814Z"
RETAINED = HERE / "fez_scan.json"
PINS = {
    "isa.qpy": "80011c3e21d54d452572ecdcf43afe37259925b9e9e1ff15820512f0be3dbdc9",
    "collect.json": "79eaf03b9c5f0af8dda754b780b7a3d497f55fc548a087a089c0213d5fc0f6e8",
    "record.json": "d748283ebb5a9f10ad9e0a3c60ad159099c558aacebf55dee8f2860651106719",
    "fez_durations": "3a7ae5b18ce65b5f914a58bd7d11a9c2c3148238f1cc6ab4311b56340a495b2a",
    "bit4_idle_phase.py": "e35fa1e69c7ccb0d61e9e2489da099afb8c3f8d597600cb58308eebdb6d0f61b",
}
# The primaries whose ideal Walsh support holds both characters 0 and 16, so G16 is defined; e1 + e17 (support {16})
# and e1 + e10 (support {0, 4, 8, 12}) are left out, found when the first run raised on them.
UNITS = {"kmap_e1pe26": 4, "kmap_e2pe27": 4, "kmap_e1pe18": 12, "kmap_e1pe24": 12}
UNDEFINED = ("kmap_e1pe17", "kmap_e1pe10")
SINGLE = (-100.0, -60.0, -30.0, -10.0, 10.0, 30.0, 60.0, 100.0)  # kHz
CORNER = 100.0
THRESHOLD = 0.02
ZERO_TOL = 1e-9
JOINT_SINGLE = (-100.0, -80.0, -60.0, -45.0, -30.0, -20.0, -10.0, -5.0, 5.0, 10.0, 20.0, 30.0, 45.0, 60.0, 80.0, 100.0)
JOINT_CORNERS = (20.0, 50.0, 100.0)
PATTERN = {"kmap_e1pe26": -1, "kmap_e2pe27": -1, "kmap_e1pe18": 1, "kmap_e1pe24": 1}
dec = bip.dec
require = bip.require


def durations_digest() -> str:
    """sha256 of the ibm_fez duration sub-table the schedules read (cz, sx, x, measure), as the producer pins its
    kingston table."""
    table = fez_durations()
    return hashlib.sha256(
        json.dumps({k: table[k] for k in ("cz", "sx", "x", "measure")}, sort_keys=True).encode()
    ).hexdigest()


def input_digests() -> dict[str, str]:
    found = {
        "isa.qpy": bip.sha256(RUN / "isa.qpy"),
        "collect.json": bip.sha256(RUN / "collect.json"),
        "record.json": bip.sha256(RUN / "record.json"),
        "fez_durations": durations_digest(),
        "bit4_idle_phase.py": bip.sha256(HERE / "bit4_idle_phase.py"),
    }
    for name, digest in found.items():
        require(digest == PINS[name], f"{name} differs from the pinned bytes: {digest}")
    return found


_CIRC: dict[str, Any] = {}


def circuits() -> dict[str, Any]:
    if not _CIRC:
        record = bip.read_json(RUN / "record.json")
        names = [pub["components"][0]["member"] for pub in record["execution_pubs"]]
        with open(RUN / "isa.qpy", "rb") as handle:
            loaded = qpy.load(handle)
        require(len(loaded) == len(names), "isa.qpy holds an unexpected number of PUBs")
        _CIRC.update(dict(zip(names, loaded, strict=True)))
    return _CIRC


def ideal_contrast(unit: str) -> np.ndarray:
    ideal = {m.name: np.asarray(m.ideal, dtype=float) for m in bip.pkm.pathion_kernel_map_group().members}
    return np.asarray(bip.pkm.output_contrast(ideal[f"{unit}_plus"], ideal[f"{unit}_minus"]))


def grid(n_wires: int, n_edges: int) -> list[np.ndarray]:
    """The fixed parameter grid: single parameters, wire-pair corners and uniform wire detunings (kHz)."""
    p = n_wires + n_edges
    points = []
    for i in range(p):
        for value in SINGLE:
            theta = np.zeros(p)
            theta[i] = value
            points.append(theta)
    for a, b in itertools.combinations(range(n_wires), 2):
        for sa, sb in itertools.product((-1.0, 1.0), repeat=2):
            theta = np.zeros(p)
            theta[a], theta[b] = sa * CORNER, sb * CORNER
            points.append(theta)
    for value in SINGLE:
        theta = np.zeros(p)
        theta[:n_wires] = value
        points.append(theta)
    return points


def scan_item(item: tuple[str, int]) -> dict[str, Any]:
    unit, r = item
    circ = circuits()
    reg = ips.Region(r, circ[f"{unit}_minus"], circ[f"{unit}_plus"], DURATIONS)
    eidx = {(min(e), max(e)): i for i, e in enumerate(reg.edges)}
    progs = {plus: ips.Prog(reg, plus, list(range(6)), eidx, "k", "none") for plus in (True, False)}
    c0 = ideal_contrast(unit)
    sign = np.sign(c0)
    zero = float(np.max(np.abs(ips.contrast(progs, np.zeros(progs[True].pk)) - c0)))
    require(zero <= ZERO_TOL, f"{unit} region {r}: zero parameters leave the ideal contrast by {zero}")
    values = []
    for theta in grid(6, len(reg.edges)):
        g = ips.g16_of(ips.contrast(progs, theta), sign)
        if g is None:
            raise RuntimeError(f"{unit} region {r}: G16 undefined on the ideal support")
        values.append(g)
    measured = bip.read_json(RUN / "collect.json")[1]["measured"]
    hw = np.asarray(
        bip.pkm.output_contrast(
            np.asarray(measured[f"{unit}_plus"][r], dtype=float), np.asarray(measured[f"{unit}_minus"][r], dtype=float)
        )
    )
    hg = ips.g16_of(hw, sign)
    return {
        "unit": unit,
        "region": r,
        "phys": reg.phys,
        "edges": len(reg.edges),
        "cz_per_arm": reg.n_cz[True],
        "grid_points": len(values),
        "hardware_g16": None if hg is None else dec(hg),
        "model_g16_max": dec(max(values)),
        "model_g16_min": dec(min(values)),
        "points_above_threshold": sum(v > THRESHOLD for v in values),
        "points_below_minus_threshold": sum(v < -THRESHOLD for v in values),
    }


def joint_grid(n_wires: int, n_edges: int) -> list[np.ndarray]:
    """The joint grid over one region's physical wires and couplers (kHz): single parameters, wire-pair corners at
    three magnitudes, and uniform wire detunings."""
    p = n_wires + n_edges
    points = []
    for i in range(p):
        for value in JOINT_SINGLE:
            theta = np.zeros(p)
            theta[i] = value
            points.append(theta)
    for a, b in itertools.combinations(range(n_wires), 2):
        for size in JOINT_CORNERS:
            for sa, sb in itertools.product((-1.0, 1.0), repeat=2):
                theta = np.zeros(p)
                theta[a], theta[b] = sa * size, sb * size
                points.append(theta)
    for value in JOINT_SINGLE:
        theta = np.zeros(p)
        theta[:n_wires] = value
        points.append(theta)
    return points


def joint_item(r: int) -> dict[str, Any]:
    """One parameter point per physical wire and coupler of region r drives all four units, mapped into each unit's
    wire order (kappa) and coupler labels (eidx) of the reference unit, as the producer's held-out path does."""
    circ = circuits()
    units = list(PATTERN)
    ref = ips.Region(r, circ[f"{units[0]}_minus"], circ[f"{units[0]}_plus"], DURATIONS)
    eidx = {(min(e), max(e)): i for i, e in enumerate(ref.edges)}
    progs: dict[str, dict[bool, Any]] = {}
    signs: dict[str, np.ndarray] = {}
    for u in units:
        reg = ips.Region(r, circ[f"{u}_minus"], circ[f"{u}_plus"], DURATIONS)
        require(sorted(reg.phys) == sorted(ref.phys), f"region {r}: {u} uses other qubits")
        kappa = [ref.phys.index(p) for p in reg.phys]
        progs[u] = {plus: ips.Prog(reg, plus, kappa, eidx, "k", "none") for plus in (True, False)}
        signs[u] = np.sign(ideal_contrast(u))
    hits = []
    for theta in joint_grid(6, len(ref.edges)):
        g = {}
        for u in units:
            value = ips.g16_of(ips.contrast(progs[u], theta), signs[u])
            if value is None:
                raise RuntimeError(f"region {r}: G16 undefined on {u}")
            g[u] = value
        if all(PATTERN[u] * g[u] > THRESHOLD for u in units):
            hits.append((float(np.max(np.abs(theta))), g))
    out: dict[str, Any] = {"region": r, "joint_points": len(joint_grid(6, len(ref.edges))), "pattern_points": len(hits)}
    if hits:
        size, g = min(hits, key=lambda h: h[0])
        out["smallest_pattern_point_max_kHz"] = dec(size, 1)
        out["g16_at_smallest_pattern_point"] = {u: dec(v) for u, v in g.items()}
    return out


def summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for unit, nullity in UNITS.items():
        mine = [x for x in rows if x["unit"] == unit]
        out[unit] = {
            "nullity": nullity,
            "hardware_g16_mean": dec(float(np.mean([float(x["hardware_g16"]) for x in mine])), 4),
            "regions_model_max_above_threshold": [x["region"] for x in mine if float(x["model_g16_max"]) > THRESHOLD],
            "regions_model_min_below_minus_threshold": [
                x["region"] for x in mine if float(x["model_g16_min"]) < -THRESHOLD
            ],
        }
    p1 = len(out["kmap_e1pe18"]["regions_model_max_above_threshold"])
    p2 = all(len(out[u]["regions_model_min_below_minus_threshold"]) >= 3 for u, n in UNITS.items() if n == 4)
    out["predictions_P3_joint"] = None  # filled by build
    out["predictions"] = {
        "P1_e1pe18_max_above_0.02_in_at_least_3_of_5": p1 >= 3,
        "P2_nullity4_min_below_-0.02_in_at_least_3_of_5": p2,
        "C1_falsified_e1pe18_never_above_0.02": p1 == 0,
    }
    return out


def items() -> list[tuple[str, int]]:
    measured = bip.read_json(RUN / "collect.json")[1]["measured"]
    return [(u, r) for u in UNITS for r in range(len(measured[f"{u}_plus"]))]


def build() -> dict[str, Any]:
    digests = input_digests()
    rows = ordered_map(scan_item, items(), min_items=1)
    joint = ordered_map(joint_item, sorted({r for _, r in items()}), min_items=1)
    summ = summary(rows)
    pattern_regions = [x["region"] for x in joint if x["pattern_points"] > 0]
    summ.pop("predictions_P3_joint")
    summ["joint_pattern_regions"] = pattern_regions
    summ["predictions"]["P3_joint_pattern_in_at_least_3_of_5"] = len(pattern_regions) >= 3
    return {
        "schema": SCHEMA,
        "inputs_sha256": digests,
        "grid_kHz": {"single": [dec(v, 1) for v in SINGLE], "pair_corner": dec(CORNER, 1), "uniform": "single values"},
        "threshold": dec(THRESHOLD, 2),
        "visibility": "unit",
        "units_without_g16": list(UNDEFINED),
        "decoupling": "none",
        "rows": rows,
        "joint": joint,
        "summary": summ,
    }


def self_test() -> int:
    input_digests()
    out = scan_item(("kmap_e1pe18", 0))
    print(bip.render(out), end="")
    print("fez_forward_scan: self-test passed (kmap_e1pe18 region 0, zero-parameter control)")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--out", type=Path, help="write the record to FILE")
    group.add_argument("--check", action="store_true", help="rebuild the record and compare it with fez_scan.json")
    group.add_argument("--self-test", action="store_true", help="run one region with its controls")
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    text = bip.render(build())
    if args.out:
        args.out.write_text(text, encoding="utf-8")
        return 0
    if RETAINED.read_text(encoding="utf-8") != text:
        print("fez_forward_scan: fez_scan.json differs from a fresh computation", file=sys.stderr)
        return 1
    print("fez_forward_scan: fez_scan.json matches")
    return 0


if __name__ == "__main__":
    sys.exit(main())
