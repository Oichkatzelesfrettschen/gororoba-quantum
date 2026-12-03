"""Frozen M0 to M3 of bit4_idle_phase.py on the XX arm's own ibm_kingston compile, beside the cross-compile score.

bit4_idle_phase.py fitted the models on the baseline compile (results/live/2026-11-30T013833.990255Z) and scored the
XX arm by padding XX onto that compile. The XX arm ran on its own compile (results/live/2026-11-30T014017.250890Z):
the same six qubits and coupled edges per region, other routing. This script takes each region's retained parameters
and visibility from oos.json without refitting, maps them by physical qubit and edge name, and scores every unit
against the XX arm's counts twice: on the baseline compile padded with XX (cross-compile, the retained comparison) and
on the XX arm's isa.qpy padded with XX (own compile). Its XX padding equals the pulse timeline of the circuit the
service received (submitted-isa.qpy), which the record checks region by region. The prediction and decision rule were
committed before the first run: xx_isa_prediction.md.

Controls: the cross-compile G16 of the fit unit reproduces each region's retained g16_under_xx (the rounding of the
retained parameters, measured); zero parameters on the own compile give the ideal contrast under both paddings; the
fused simulator equals the Aer builder on region 0; and a wire-permuted M1 changes the own-compile score.

Usage: "$PYTHON" -B -W error docs/evidence/pathion-kernel-map/bit4-idle-phase/bit4_xx_isa.py
           (--out FILE | --check | --self-test)
Run with GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096.
"""

from __future__ import annotations

import argparse
import importlib.util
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

from qiskit import qpy  # noqa: E402

DURATIONS = bip.kingston()  # the ibm_kingston table the producer schedules with, passed explicitly

SCHEMA = "bit4-xx-isa-v1"
XX = bip.LIVE / bip.RUNS["dd_xx"]
RETAINED = HERE / "xx_isa.json"
PINS = {
    "isa.qpy": "de6d40cbd50b59b5be73ea4d67f12a5fd8ccf3a2e7be808a70fdea9159d36eef",
    "submitted-isa.qpy": "6696d9b9e0e80ff36dd42551fd5d197a8a0d9526d7888c99f54b9abdc27a0dcd",
    "collect.json": bip.PINS["collect_dd_xx.json"],
    "oos.json": "4ad6fc272a8546cbd69fb5644c4bf8197f5888d3be7c3c7f24724378c1b89f08",
    "bit4_idle_phase.py": "e35fa1e69c7ccb0d61e9e2489da099afb8c3f8d597600cb58308eebdb6d0f61b",
}
MODELS = ("M1", "M2", "M3")
REGIONS = 8
PARITY_TOL = 1e-3  # |G16| from 4-decimal kHz and 6-decimal rad parameters against the retained unrounded value
ZERO_TOL = 1e-9
AER_TOL = 1e-10
dec = bip.dec
require = bip.require


def input_digests() -> dict[str, str]:
    """sha256 of every input, the producer's own pinned inputs (baseline compile, its counts, the duration table)
    included, since region_data reads them."""
    base = bip.input_digests()
    found = {
        "isa.qpy": bip.sha256(XX / "isa.qpy"),
        "submitted-isa.qpy": bip.sha256(XX / "submitted-isa.qpy"),
        "collect.json": bip.sha256(XX / "collect.json"),
        "oos.json": bip.sha256(HERE / "oos.json"),
        "bit4_idle_phase.py": bip.sha256(HERE / "bit4_idle_phase.py"),
    }
    for name, digest in found.items():
        require(digest == PINS[name], f"{name} differs from the pinned bytes: {digest}")
    return {**{f"producer:{k}": v for k, v in base.items()}, **found}


_XX: dict[str, dict[str, Any]] = {}


def xx_circuits(name: str) -> dict[str, Any]:
    """The PUBs of the XX run's isa.qpy or submitted-isa.qpy, by member name (the PUB order of bip.PUBS)."""
    if name not in _XX:
        with open(XX / name, "rb") as handle:
            loaded = qpy.load(handle)
        require(len(loaded) == len(bip.PUBS), f"{name} holds an unexpected number of PUBs")
        _XX[name] = dict(zip(bip.PUBS, loaded, strict=True))
    return _XX[name]


def end_aligned(events: list[tuple[int, int, str, tuple[int, ...], tuple[float, ...]]]) -> list[tuple[Any, ...]]:
    """Start and end of every non-delay instruction relative to the circuit end, with its name, qubits and angles."""
    end = max(e for _, e, _, _, _ in events)
    return sorted((s - end, e - end, n, qs, p) for s, e, n, qs, p in events if n != "delay")


def timeline_matches(reg: Any, sub: Any, plus: bool) -> bool:
    """The producer's XX padding of one region and arm against the submitted circuit, aligned at the circuit end."""
    require(reg.phys == sub.phys, "the submitted circuit measures the region on other qubits")
    model = [
        (s, e, i.operation.name, tuple(qs), tuple(float(p) for p in i.operation.params))
        for s, e, i, qs in reg.sched(plus, "all")
    ]
    circ = sub.subs[plus]
    clock = [0] * 6
    events = []
    for inst in circ.data:
        qs = [circ.find_bit(q).index for q in inst.qubits]
        op = inst.operation
        require(op.name != "barrier", "the submitted circuit holds a barrier")
        length = int(op.duration) if op.name == "delay" else reg.dur.get(op.name, qs, "dt")
        start = max(clock[q] for q in qs)
        for q in qs:
            clock[q] = start + length
        events.append((start, start + length, op.name, tuple(qs), tuple(float(p) for p in op.params)))
    return bool(end_aligned(model) == end_aligned(events))


def hardware_xx() -> dict[str, Any]:
    return bip.read_json(XX / "collect.json")[1]["measured"]


def frozen(r: int, d: Any) -> dict[str, tuple[np.ndarray, float]]:
    """Each model's retained parameters and visibility of region r, in the producer's parameter order."""
    region = bip.read_json(HERE / "oos.json")["regions"][r]
    require(region["region"] == r and region["phys"] == d.phys, f"oos.json region {r} names other qubits")
    names = bip.param_names(d.phys, [list(e) for e in d.reg[bip.UNIT].edges])
    out = {}
    for model in MODELS:
        theta = region["models"][model]["theta"]
        require(sorted(theta) == sorted(names[model]), f"region {r} {model}: parameter names differ from the producer")
        out[model] = (np.array([float(theta[n]) for n in names[model]]), float(region["models"][model]["v"]))
    out["M0"] = (np.zeros(0), float(region["V0"]))
    return out


def score_region(r: int) -> dict[str, Any]:
    d = bip.region_data(r)
    xx_isa, sub = xx_circuits("isa.qpy"), xx_circuits("submitted-isa.qpy")
    measured = hardware_xx()
    params = frozen(r, d)
    own: dict[str, Any] = {}
    matches = 0
    for u in bip.UNITS:
        reg = ips.Region(r, xx_isa[f"{u}_minus"], xx_isa[f"{u}_plus"], DURATIONS)
        require(sorted(reg.phys) == sorted(d.phys), f"region {r} unit {u}: the XX compile uses other qubits")
        require(
            sorted(tuple(sorted((reg.phys[a], reg.phys[b]))) for a, b in reg.edges)
            == sorted(tuple(sorted((d.phys[a], d.phys[b]))) for a, b in d.reg[bip.UNIT].edges),
            f"region {r} unit {u}: the XX compile couples other edges",
        )
        require(reg.n_cz[True] == reg.n_cz[False], f"region {r} unit {u}: the two arms route to different CZ counts")
        sreg = ips.Region(r, sub[f"{u}_minus"], sub[f"{u}_plus"], DURATIONS)
        matches += sum(timeline_matches(reg, sreg, plus) for plus in (True, False))
        own[u] = (reg, [d.phys.index(p) for p in reg.phys])
    require(matches == 2 * len(bip.UNITS), f"region {r}: the XX padding differs from the submitted circuit")
    hw = {}
    for u in bip.UNITS:
        pl = np.asarray(measured[f"{u}_plus"][r], dtype=float)
        mi = np.asarray(measured[f"{u}_minus"][r], dtype=float)
        hw[u] = np.asarray(bip.pkm.output_contrast(pl, mi))

    def progs(u: str, model: str, compile_: str) -> dict[bool, Any]:
        if compile_ == "cross":
            reg, kappa = d.reg[u], d.kappa[u]
        else:
            reg, kappa = own[u]
        return {plus: ips.Prog(reg, plus, kappa, d.eidx, bip.KINDS[model], "all") for plus in (True, False)}

    def matched(shape: np.ndarray, h: np.ndarray) -> tuple[float, float]:
        """The visibility that best scales a unit-visibility prediction onto the XX counts, and the RSS there."""
        v = float(np.dot(shape, h) / np.dot(shape, shape))
        return v, float(np.sum((v * shape - h) ** 2))

    units: dict[str, Any] = {}
    preds: dict[tuple[str, str, str], np.ndarray] = {}
    for u in bip.UNITS:
        row: dict[str, Any] = {"hardware_g16": None if (g := ips.g16_of(hw[u], d.sign[u])) is None else dec(g)}
        p0 = params["M0"][1] * d.c0[u]
        s0 = ips.score(p0, hw[u])
        v0m, r0m = matched(d.c0[u], hw[u])
        row["M0"] = {
            "rss": dec(s0["rss"]),
            "g16": None if (g := ips.g16_of(p0, d.sign[u])) is None else dec(g),
            "matched_v": dec(v0m, 4),
            "matched_rss": dec(r0m),
        }
        for model in MODELS:
            theta, v = params[model]
            entry = {}
            for compile_ in ("cross", "own"):
                shape = ips.contrast(progs(u, model, compile_), theta)
                pred = v * shape
                preds[(u, model, compile_)] = pred
                sc = ips.score(pred, hw[u])
                g = ips.g16_of(pred, d.sign[u])
                vm, rm = matched(shape, hw[u])
                entry[compile_] = {
                    "rss": dec(sc["rss"]),
                    "g16": None if g is None else dec(g),
                    "matched_v": dec(vm, 4),
                    "matched_rss": dec(rm),
                }
            row[model] = entry
        units[u] = row
    retained = bip.read_json(HERE / "oos.json")["regions"][r]["models"]
    parity = max(abs(float(units[bip.UNIT][m]["cross"]["g16"]) - float(retained[m]["g16_under_xx"])) for m in MODELS)
    require(parity <= PARITY_TOL, f"region {r}: the cross-compile G16 departs from the retained value by {parity}")
    zero = 0.0
    for u in bip.UNITS:
        reg, kappa = own[u]
        for dd in ("none", "all"):
            pg = {plus: ips.Prog(reg, plus, kappa, d.eidx, "kc", dd) for plus in (True, False)}
            zero = max(zero, float(np.max(np.abs(ips.contrast(pg, np.zeros(pg[True].pk + pg[True].pc)) - d.c0[u]))))
    require(zero <= ZERO_TOL, f"region {r}: zero parameters leave the ideal contrast by {zero}")
    theta1 = params["M1"][0].copy()
    theta1[:6] = np.roll(theta1[:6], 1)
    mutant = float(np.sum((params["M1"][1] * ips.contrast(progs(bip.UNIT, "M1", "own"), theta1) - hw[bip.UNIT]) ** 2))
    base = float(np.sum((preds[(bip.UNIT, "M1", "own")] - hw[bip.UNIT]) ** 2))
    require(abs(mutant - base) > 1e-6 * max(base, 1e-12), f"region {r}: a wire-permuted M1 leaves the score unchanged")
    out: dict[str, Any] = {
        "region": r,
        "phys": d.phys,
        "cz_per_arm": {
            "cross": {u: d.reg[u].n_cz[True] for u in bip.UNITS},
            "own": {u: own[u][0].n_cz[True] for u in bip.UNITS},
        },
        "timeline_matches_submitted": f"{matches} of {2 * len(bip.UNITS)}",
        "units": units,
        "measured": {"zero_parameters_max_abs": zero},
        "controls": {
            "cross_g16_against_retained_max_abs": f"{parity:.2e}",
            "zero_parameters_within": f"{ZERO_TOL:.0e}",
            "wire_permuted_M1_rss_change": dec(mutant - base),
        },
    }
    if r == 0:
        theta3 = params["M3"][0]
        pg = progs(bip.UNIT, "M3", "own")
        aer = max(float(np.max(np.abs(pg[plus].law(theta3) - pg[plus].aer_law(theta3)))) for plus in (True, False))
        permuted = next(u for u in bip.UNITS if own[u][1] != list(range(6)))
        pp = progs(permuted, "M3", "own")
        aer = max(
            aer, *(float(np.max(np.abs(pp[plus].law(theta3) - pp[plus].aer_law(theta3)))) for plus in (True, False))
        )
        out["controls"]["fused_against_aer_unit_with_permuted_wires"] = permuted
        require(aer <= AER_TOL, f"the fused simulator departs from the Aer builder by {aer}")
        out["controls"]["fused_against_aer_within"] = f"{AER_TOL:.0e}"
        out["measured"]["fused_against_aer_max_abs"] = aer
    return out


def count(regions: list[dict[str, Any]], test: Any) -> list[int]:
    return [x["region"] for x in regions if test(x["units"][bip.UNIT])]


def summary(regions: list[dict[str, Any]]) -> dict[str, Any]:
    def rss(row: dict[str, Any], model: str, compile_: str) -> float:
        return float(row["M0"]["rss"]) if model == "M0" else float(row[model][compile_]["rss"])

    def g16_mean(model: str, compile_: str) -> str:
        return dec(float(np.mean([float(x["units"][bip.UNIT][model][compile_]["g16"]) for x in regions])), 4)

    hw = [float(x["units"][bip.UNIT]["hardware_g16"]) for x in regions]
    out: dict[str, Any] = {
        "fit_unit_g16_mean": {c: {m: g16_mean(m, c) for m in MODELS} for c in ("cross", "own")},
        "hardware_xx_g16_mean": dec(float(np.mean(hw)), 4),
        "hardware_xx_g16_sd": dec(float(np.std(hw, ddof=1)), 4),
        "hardware_xx_g16_se": dec(float(np.std(hw, ddof=1) / np.sqrt(len(hw))), 4),
    }
    for c in ("cross", "own"):
        out[f"{c}_M1_rss_below_M2"] = count(regions, lambda row, c=c: rss(row, "M1", c) < rss(row, "M2", c))
        out[f"{c}_M1_within_10pct_of_M0"] = count(
            regions, lambda row, c=c: abs(rss(row, "M1", c) - rss(row, "M0", c)) < 0.1 * rss(row, "M0", c)
        )
        out[f"{c}_M1_rss_below_M0"] = count(regions, lambda row, c=c: rss(row, "M1", c) < rss(row, "M0", c))

    def mrss(row: dict[str, Any], model: str, compile_: str) -> float:
        return float(row["M0"]["matched_rss"]) if model == "M0" else float(row[model][compile_]["matched_rss"])

    for c in ("cross", "own"):
        out[f"matched_v_{c}_M1_rss_below_M2"] = count(regions, lambda row, c=c: mrss(row, "M1", c) < mrss(row, "M2", c))
        out[f"matched_v_{c}_M1_rss_below_M0"] = count(regions, lambda row, c=c: mrss(row, "M1", c) < mrss(row, "M0", c))
        out[f"matched_v_{c}_M1_within_10pct_of_M0"] = count(
            regions, lambda row, c=c: abs(mrss(row, "M1", c) - mrss(row, "M0", c)) < 0.1 * mrss(row, "M0", c)
        )
    held = {}
    for u in bip.HELD:
        held[u] = {
            c: {
                "M1_below_M2": [
                    x["region"] for x in regions if rss(x["units"][u], "M1", c) < rss(x["units"][u], "M2", c)
                ],
                "M1_below_M0": [
                    x["region"] for x in regions if rss(x["units"][u], "M1", c) < rss(x["units"][u], "M0", c)
                ],
            }
            for c in ("cross", "own")
        }
    out["held_out_units"] = held
    m1, m2 = float(out["fit_unit_g16_mean"]["own"]["M1"]), float(out["fit_unit_g16_mean"]["own"]["M2"])
    p3 = len(out["own_M1_rss_below_M2"])
    p4 = len(out["own_M1_within_10pct_of_M0"])
    out["predictions"] = {
        "P1_M1_mean_g16_within_0.03_of_-0.0026": abs(m1 - -0.0026) <= 0.03,
        "P2_M2_mean_g16_below_-0.08": m2 < -0.08,
        "P3_M1_rss_below_M2_in_at_least_5_of_8": p3 >= 5,
        "P4_M1_within_10pct_of_M0_in_at_least_5_of_8": p4 >= 5,
    }
    out["decision"] = {
        "M1_advantage_over_M2_survives_on_own_compile": p3 >= 5,
        "M1_rss_below_M0_regions_of_8": {c: len(out[f"{c}_M1_rss_below_M0"]) for c in ("cross", "own")},
        "reading": "post hoc; favors a predictor only; isolates no idle phase and no causal effect of the decoupling",
        "matched_visibility_reading": (
            "post hoc, added after review: one visibility per model, region and unit refitted on the XX counts;"
            " it separates the shape of each frozen prediction from its baseline visibility"
        ),
    }
    return out


def build() -> dict[str, Any]:
    digests = input_digests()
    regions = ordered_map(score_region, list(range(REGIONS)), min_items=1)
    for region in regions:
        region.pop("measured")  # last-bit values: printed by --self-test, kept out of the replayed bytes
    return {
        "schema": SCHEMA,
        "inputs_sha256": digests,
        "fit_unit": bip.UNIT,
        "held_out_units": bip.HELD,
        "parity_tolerance": f"{PARITY_TOL:.0e}",
        "regions": regions,
        "summary": summary(regions),
    }


def self_test() -> int:
    input_digests()
    out = score_region(0)
    measured = out.pop("measured")
    print(bip.render(out), end="")
    for name, value in measured.items():
        print(f"bit4_xx_isa: {name} = {value:.3e}")
    print("bit4_xx_isa: self-test passed (region 0 controls)")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--out", type=Path, help="write the record to FILE")
    group.add_argument("--check", action="store_true", help="rebuild the record and compare it with xx_isa.json")
    group.add_argument("--self-test", action="store_true", help="run the controls on region 0")
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    text = bip.render(build())
    if args.out:
        args.out.write_text(text, encoding="utf-8")
        return 0
    if RETAINED.read_text(encoding="utf-8") != text:
        print("bit4_xx_isa: xx_isa.json differs from a fresh computation", file=sys.stderr)
        return 1
    print("bit4_xx_isa: xx_isa.json matches")
    return 0


if __name__ == "__main__":
    sys.exit(main())
