"""IQM Garnet case: the couplers of the first star and the A_5 kernel circuits in the same two jobs.

On 2026-12-25 the Pauli frames of the kernel circuits kept 0.38 (s124) and 0.61 (s808) of their contrast where the
published calibration predicts 0.65 and 0.87. A loss in the couplers and a loss that does not grow with the number of CZ
gates both fit those two numbers. Each job therefore holds, in one shuffled order:

kernel   two copies of the eight compiled circuits and the first five frames that job first-a of the earlier case sent;
         both jobs send the same frames, so a frame effect has to repeat in another order
links    per coupler a train of 2 or 16 CZ gates in random Pauli frames, from inputs on the equator and in the Z basis;
         two CZ gates on each other coupler before and after the train hold the other leaves in wait during it
star     the three couplers in turn, 2 or 6 gates each, as a check that no fit sees
readout  four bit patterns

analyze reads per coupler a loss that acts on every Pauli operator and three kinds of dephasing, per leaf the decay
while it waits, and the readout errors. The noise model with those numbers and no other change predicts the contrast of
the kernel frames. No kernel circuit enters a fit.

Usage: "$PYTHON" scripts/iqm_link_check.py build DIR (--calibration SRC | --live)
       "$PYTHON" scripts/iqm_link_check.py check DIR
       "$PYTHON" scripts/iqm_link_check.py simulate [--out FILE]
       "$PYTHON" scripts/iqm_link_check.py (analyze | spread) RUN_DIR RUN_DIR [--case-dir DIR] [--out FILE [--replay]]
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

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import iqm_a5_pulse_model as model  # noqa: E402
import iqm_complex_kernel_case as base  # noqa: E402
import iqm_complex_kernel_star as star  # noqa: E402
import iqm_kernel_contrast as contrast  # noqa: E402
import iqm_kernel_frames as earlier  # noqa: E402
import iqm_sim  # noqa: E402
import pauli_frame_plan as plan  # noqa: E402
import pauli_frames as frames  # noqa: E402
from iqm_jobs import CASE_SCHEMA, ceiling_credits, ceiling_seconds, dump  # noqa: E402
from iqm_platform import sha256  # noqa: E402

import a5_complex_kernel_decision as decision  # noqa: E402
import iqm_records  # noqa: E402
import parallel  # noqa: E402
import qrng_seeds  # noqa: E402
from coupler_probe_analysis import (  # noqa: E402
    COPIES,
    DEPTHS,
    EXPLAINED,
    FRAMES,
    INPUTS,
    KEYS,
    PARTS,
    RECOVERED,
    REPEAT_LEVEL,
    STAR_ROUNDS,
    UNSTABLE,
    VISIBLE,
    Circuit,
    Table,
    _rounded,
    assess,
    fitted,
    fixed_loss,
    ideal_bits,
    is_kernel,
    kernel_contrast,
    laws_of,
    readout_of,
    repeat_test,
    slopes_of,
)

CASE = "a5-kernel-link-check-garnet"
CASE_DIR = ROOT / "results/iqm/cases" / CASE
SEED_FILE = "docs/evidence/anu_qrng/draw-2026-12-25T163723Z.json"
JOBS = {"check-a": 0, "check-b": 1}  # job -> index of its seed in SEED_FILE
SIMULATION_SEED = 39632  # index 2 of SEED_FILE
PATTERNS = ("0000", "1111", "0101", "1010")
SHOTS = 4800
MAX_CREDITS = 6.5
OVERRUN = 1.5
REDRAWN = 16
ANOMALY_SET = "7e0a2ceb-14e5-4a6f-aa82-072e9751a054"  # the calibration set of the runs that lost contrast
QUESTION = (
    "Do the losses of the three couplers and of the readout, measured in the same job, account for the contrast that "
    "the A_5 kernel circuits lose on the first Garnet star, and do the differences between Pauli frames repeat?"
)


def seed_refs() -> list[str]:
    return [f"qrng:{SEED_FILE}#{index}" for index in JOBS.values()]


def kernel_circuits() -> list[Circuit]:
    """The compiled circuits in copies, and frames f00 to f04 of job first-a byte for byte."""
    listed = json.loads((earlier.CASE_DIR / "cases.json").read_text(encoding="utf-8"))["jobs"][0]
    digests = {row["file"]: row["sha256"] for row in listed["circuits"]}
    out = []
    for key in KEYS:
        for old, new in [("c0", f"c{n}") for n in range(COPIES)] + [(f"f{n:02d}", f"f{n:02d}") for n in range(FRAMES)]:
            file = f"circuits/first-a/{'-'.join((*key, old))}.json"
            data = (earlier.CASE_DIR / file).read_bytes()
            if sha256(data) != digests[file]:
                raise ValueError(f"{file} differs from the digest of the earlier case")
            out.append({**json.loads(data), "name": "-".join((*key, new))})
    return out


def probe(
    patch: tuple[str, ...], order: list[int], kind: str, flips: Any, inverted: int, draws: np.random.Generator
) -> Circuit:
    """All four qubits in a product state, CZ gates between the center and the leaves in the given order, an even number
    on each, and the inverse preparation, after which qubit n reads flips[n] without noise. inverted turns every input
    of the Z basis into its complement."""
    steps: frames.Instructions = []
    ends = []
    for qubit, flip in zip(patch, flips, strict=True):
        if kind == "eq":
            phase = math.pi / 2 * int(draws.integers(4))
            steps.append(star.prx(qubit, 0.5, phase))
            ends.append(star.prx(qubit, 0.5, phase + math.pi * (1 - int(flip))))
            continue
        excited = int(draws.integers(2)) ^ inverted
        steps += [star.prx(qubit, 1.0, 0.0)] * excited
        ends += [star.prx(qubit, 1.0, 0.0)] * (excited ^ int(flip))
    steps += [{"name": "cz", "locus": [patch[model.CENTER], patch[leaf]], "args": {}} for leaf in order]
    return {"instructions": earlier.rounded(frames.frame([*steps, *ends, star.measure(patch)], patch, draws))}


def train(leaf: int, depth: int) -> list[int]:
    guard = [other for other in model.LEAVES if other != leaf for _ in range(2)]
    return [*guard, *[leaf] * depth, *guard]


def probe_circuits(patch: tuple[str, ...], draws: np.random.Generator) -> list[Circuit]:
    """Every cell holds two random frames whose noiseless outcomes are complements of each other, so an offset of the
    readout cancels in a correlator of one qubit."""
    cells = [(f"link{leaf}", kind, d, train(leaf, d)) for leaf in model.LEAVES for kind in INPUTS for d in DEPTHS]
    cells += [("star", kind, n, list(model.LEAVES) * n) for kind in INPUTS for n in STAR_ROUNDS]
    out = []
    for part, kind, depth, order in cells:
        flips = draws.integers(2, size=len(patch))
        seeds = [int(v) for v in draws.integers(2**31, size=2)]
        for n, bits in enumerate((flips, 1 - flips)):
            # In the Z basis both frames take the same Paulis on complementary inputs, so a waiting qubit is as often in
            # 1 as in 0 and its relaxation multiplies the mean correlator.
            own = np.random.default_rng(seeds[0 if kind == "zz" else n])
            circuit = {"name": f"{part}-{kind}-{depth}-{n}", **probe(patch, order, kind, bits, n, own)}
            if ideal_bits(circuit, patch) != list(bits):
                raise ValueError(f"{circuit['name']}: the noiseless outcome is not the planned one")
            out.append(circuit)
    for pattern in PATTERNS:
        steps = [star.prx(q, 1.0, 0.0) for q, bit in zip(patch, pattern, strict=True) if bit == "1"]
        out += [{"name": f"read-{pattern}-{n}", "instructions": [*steps, star.measure(patch)]} for n in range(2)]
    return out


def job_circuits(patch: tuple[str, ...], seed: int) -> list[Circuit]:
    draws = np.random.default_rng(seed)
    rows = kernel_circuits() + probe_circuits(patch, draws)
    if len(rows) > base.MAX_CIRCUITS:
        raise ValueError(f"{len(rows)} circuits, more than {base.MAX_CIRCUITS}")
    return [rows[n] for n in draws.permutation(len(rows))]


def device_of(calibration_parent: Path) -> model.Device:
    """The noise model with the published figures of the calibration/ folder under the given directory."""
    return contrast.calibrated_device(str(calibration_parent.resolve()))


def build_from(calibration_dir: Path) -> tuple[dict[str, str], dict[str, Any]]:
    calibration = iqm_sim.Calibration.from_directory(calibration_dir)
    linearity, _ = base.parallel_train_linearity()
    patch = star.source_patch()
    if frozenset(patch) not in {frozenset(row["patch"]) for row in base.rank_stars(calibration, linearity)}:
        raise ValueError("the first star is not among the usable stars of this calibration set")
    price = float(base.sizing.load_inputs()["price_garnet"])
    files, jobs, orders = dict[str, str](), [], {}
    for name, index in JOBS.items():
        seed = qrng_seeds.resolve(f"qrng:{SEED_FILE}#{index}")[0]
        circuits = job_circuits(patch, seed)
        sized = base.size_job(circuits, SHOTS)["adopted"]
        runtime, expected = sized["expected_runtime_seconds"], round(sized["expected_execution_seconds"], 3)
        if ceiling_credits(expected, price) > MAX_CREDITS:
            raise ValueError(f"{name}: the expected runtime prices above {MAX_CREDITS} credits")
        if OVERRUN * runtime > ceiling_seconds(MAX_CREDITS, price) - base.CANCEL_MARGIN:
            raise ValueError(f"{name}: an overrun of {OVERRUN} times {runtime:.2f} s reaches the cancel threshold")
        listed = []
        for circuit in circuits:
            file = f"circuits/{name}/{circuit['name']}.json"
            files[file] = dump(circuit)
            listed.append({"file": file, "sha256": sha256(files[file].encode())})
        orders[name] = {"seed": seed, "expected_runtime": round(runtime, 3)}
        jobs.append(
            {
                "job": name,
                "circuits": listed,
                "shots": SHOTS,
                "options": {**base.OPTIONS, "calibration_set_id": {"garnet": calibration.set_id}},
                "expected_seconds": expected,
                "max_credits": {"garnet": MAX_CREDITS, "garnet:mock": 0.0},
            }
        )
    prediction = {
        "calibration_set": calibration.set_id,
        "same_set_as_the_lost_contrast": calibration.set_id == ANOMALY_SET,
        "patch": list(patch),
        "frames_from": {
            "case": earlier.CASE_DIR.relative_to(ROOT).as_posix(),
            "cases_sha256": sha256((earlier.CASE_DIR / "cases.json").read_bytes()),
            "job": "first-a",
        },
        "jobs": orders,
        "seed_source": qrng_seeds.seed_record("scripts/iqm_link_check.py", "JOBS", CASE, seed_refs()),
        "decision": {
            "log_loss_recovered_below": RECOVERED,
            "log_loss_explained_within": EXPLAINED,
            "log_loss_unstable_above": UNSTABLE,
            "visible_standard_errors": VISIBLE,
            "frames_repeat_level": REPEAT_LEVEL,
            "phi": decision.PHI,
        },
        "cost": {"adopted": {"max_credits_per_job": MAX_CREDITS, "max_credits": MAX_CREDITS * len(JOBS)}},
    }
    files["prediction.json"] = dump(prediction)
    files["cases.json"] = dump(
        {
            "schema": CASE_SCHEMA,
            "case": CASE,
            "prediction_sha256": sha256(files["prediction.json"].encode()),
            "question": QUESTION,
            "qcs": base.QCS,
            "jobs": jobs,
        }
    )
    return files, prediction


# Planted devices. cz: factor on the published losses, or the losses of the day before; fixed: log share of the kernel
# shots that read at random; phase: size of the coherent phases of a coupler; dephasing: kept coherence of leaf, center
# and parity per CZ gate; readout: errors of every qubit; relax: factor on T1 and T2; leakage and crosstalk: the last
# entries of x in iqm_a5_pulse_model.Device.law; excited: share of a start in 1 per qubit; second: cz in the second job.
PLANTED: dict[str, dict[str, Any]] = {
    "published figures": {},
    "couplers of the day before": {"cz": "day before"},
    "couplers at 3 times the loss": {"cz": 3.0},
    "dephasing of 0.03 a gate": {"dephasing": (0.97, 0.97, 1.0)},
    "parity dephasing of 0.05 a gate": {"dephasing": (1.0, 1.0, 0.95)},
    "T1 and T2 at a third": {"relax": 1 / 3},
    "T1 and T2 at a tenth": {"relax": 0.1},
    "readout errors of 0.02 and 0.20": {"readout": (0.02, 0.20)},
    "readout errors of 0.12 and 0.15": {"readout": (0.12, 0.15)},
    "center starts in 1 at 0.15": {"excited": (0, 0, 0.15, 0)},
    "every qubit starts in 1 at 0.10": {"excited": (0.1,) * 4},
    "fixed loss of 0.35": {"fixed": 0.35},
    "fixed loss of 0.27, couplers at 2 times": {"fixed": 0.27, "cz": 2.0},
    "leakage of 0.04 a gate": {"leakage": 0.04},
    "phase of 0.15 between the leaves": {"crosstalk": 0.15},
    "coherent coupler phases of 0.1": {"phase": 0.1},
    "couplers at 5 times in the second job": {"second": 5.0},
    "loss of 0.02 when the coupler changes": {"switching": 0.02},
    "the device as measured": {"measured": True},
    "the device as measured, fixed loss of 0.17": {"measured": True, "fixed": 0.17},
}
MEASURED = contrast.RUNS / "2026-12-25T183907Z-garnet-a5-kernel-link-check-garnet-check-b/analysis.json"
KEPT = 0.78


def planted_laws(device: model.Device, circuits: list[Circuit], cause: dict[str, Any], x: model.Array) -> Table:
    share = cause.get("excited", (0.0,) * 4)
    laws = {name: (1 - sum(share)) * law for name, law in laws_of((device, circuits, x)).items()}
    for qubit, weight in enumerate(share):
        if weight:
            started = copy.copy(device)
            started.start = 1 << qubit
            for name, law in laws_of((started, circuits, x)).items():
                laws[name] = laws[name] + weight * law
    keep = math.exp(-cause.get("fixed", 0.0))
    return {name: keep * law + (1 - keep) / len(law) if is_kernel(name) else law for name, law in laws.items()}


def trial(item: tuple[str, int], parts: tuple[str, ...] = PARTS) -> dict[str, Any]:
    """One planted device, two sampled jobs, and the analysis with the published figures of the last calibration."""
    name, number = item
    cause = PLANTED[name]
    draws = np.random.default_rng([SIMULATION_SEED, list(PLANTED).index(name), number])
    source = contrast.RUNS / contrast.NAMES["2026-12-25 first-a"]
    planted, analyst = device_of(source), device_of(source)
    if cause.get("cz") == "day before":
        planted.cz = device_of(contrast.RUNS / contrast.DAY_BEFORE).cz
    else:
        planted.cz = {k: v * cause.get("cz", 1.0) for k, v in planted.cz.items()}
    if "dephasing" in cause:
        planted.dephasing = dict.fromkeys(model.LEAVES, cause["dephasing"])
    if "readout" in cause:
        planted.readout = [cause["readout"]] * 4
    planted.switching = cause.get("switching", 0.0)
    if "measured" in cause:
        seen = json.loads(MEASURED.read_text(encoding="utf-8"))
        for leaf in model.LEAVES:
            qubit = planted.patch[leaf]
            planted.cz[leaf] = seen["cz_loss"][qubit][0]
            one, two, three = (min(1.0, v) for v in seen["dephasing"][qubit])
            planted.dephasing = planted.dephasing | {leaf: (one, two, three)}
            planted.t1[leaf], planted.t2[leaf] = (1e-6 * v for v in seen["microseconds"][qubit][:2])
        planted.readout = [(row[0], row[1]) for row in (seen["readout"][q] for q in planted.patch)]
    planted.t1, planted.t2 = ([v * cause.get("relax", 1.0) for v in row] for row in (planted.t1, planted.t2))
    x = np.zeros(model.PARAMETERS + 4)
    x[4:13] = cause.get("phase", 0.0) * draws.normal(size=9)
    x[model.PARAMETERS :] = [cause.get("leakage", 0.0)] * 3 + [cause.get("crosstalk", 0.0)]
    jobs = [job_circuits(planted.patch, int(draws.integers(2**31))) for _ in JOBS]
    tables: list[Table] = []
    laws: Table = {}
    for n, rows in enumerate(jobs):
        device = copy.copy(planted)
        device.cz = {k: v * (cause.get("second", 1.0) if n else 1.0) for k, v in planted.cz.items()}
        again = {k: v for k, v in laws.items() if is_kernel(k) and "second" not in cause}  # one circuit in both jobs
        laws = planted_laws(device, [c for c in rows if c["name"] not in again], cause, x) | again
        tables.append({k: draws.multinomial(round(KEPT * SHOTS), v / v.sum()).astype(float) for k, v in laws.items()})
    return assess(tables, jobs, analyst, parts)


SCATTER = {"one loud frame": (0.008, 0.008, 0.008, 0.008, 0.05), "ramp": (0.008, 0.016, 0.032, 0.064, 0.128)}
NULLS = 400


def null_table(name: str, number: int) -> tuple[list[Table], Table]:
    """Two jobs whose frames scatter around 0.5 by the listed standard deviations and share no difference."""
    draws = np.random.default_rng([SIMULATION_SEED, 1000 + list(SCATTER).index(name), number])
    names = [("-".join((*key, f"f{n:02d}")), sd) for key in KEYS for n, sd in enumerate(SCATTER[name])]
    out = []
    for _ in JOBS:
        zero = {k: float(np.clip(0.5 + sd * draws.normal(), 0.01, 0.99)) for k, sd in names}
        out.append({k: draws.multinomial(round(KEPT * SHOTS), (p, 1 - p)).astype(float) for k, p in zero.items()})
    return out, {f"{k}@0": np.array([0.5, 0.5]) for k, _ in names}


def null_hit(item: tuple[str, int]) -> bool:
    return repeat_test(*null_table(*item), permutations=2000)["both"]["level"] < REPEAT_LEVEL


def relaxed_hits(number: int) -> int:
    """Frame tests below the level among 50 samples of the kernel frames at a tenth of T1 and T2, with the model's
    expectation from the link circuits of one simulated run."""
    draws = np.random.default_rng([SIMULATION_SEED, 2000, number])
    source = contrast.RUNS / contrast.NAMES["2026-12-25 first-a"]
    planted, analyst = device_of(source), device_of(source)
    planted.t1, planted.t2 = [0.1 * v for v in planted.t1], [0.1 * v for v in planted.t2]
    still = np.zeros(model.PARAMETERS)
    jobs = [job_circuits(planted.patch, int(draws.integers(2**31))) for _ in JOBS]
    rows = [{**c, "name": f"{c['name']}@{n}"} for n, job in enumerate(jobs) for c in job]
    probes = [c for c in rows if c["name"].startswith("link")]
    reads = [c for c in rows if c["name"].startswith("read")]
    framed = [c for c in rows if is_kernel(c["name"]) and "-f" in c["name"] and c["name"].endswith("@0")]
    laws = laws_of((planted, probes + reads + framed, still))
    shares = {k: draws.multinomial(round(KEPT * SHOTS), v / v.sum()) / round(KEPT * SHOTS) for k, v in laws.items()}
    bits = {c["name"]: ideal_bits(c, planted.patch) for c in probes}
    readout = readout_of(shares, len(planted.patch))
    full = fitted(analyst, probes, bits, slopes_of(shares, bits, readout))
    full.readout = readout
    expected = laws_of((full, framed, still))
    hits = 0
    for _ in range(50):
        tables = [
            {
                c["name"][:-2]: draws.multinomial(round(KEPT * SHOTS), laws[c["name"]] / laws[c["name"]].sum()).astype(
                    float
                )
                for c in framed
            }
            for _ in JOBS
        ]
        hits += repeat_test(tables, expected, permutations=2000)["both"]["level"] < REPEAT_LEVEL
    return hits


def null_rates() -> dict[str, list[int]]:
    """Runs without a frame effect in which the frame test fires, of NULLS."""
    out = {}
    for name in SCATTER:
        out[name] = [sum(parallel.ordered_map(null_hit, [(name, n) for n in range(NULLS)], min_items=1)), NULLS]
    out["T1 and T2 at a tenth"] = [sum(parallel.ordered_map(relaxed_hits, range(NULLS // 50), min_items=1)), NULLS]
    return out


def simulate(trials: int = 16) -> dict[str, Any]:
    items = [(name, n) for name in PLANTED for n in range(trials)]
    found = parallel.ordered_map(trial, items, min_items=1)
    out = {}
    for name in PLANTED:
        rows = [row for (planted, _), row in zip(items, found, strict=True) if planted == name]
        named = [r["outcome"] for r in rows]
        read = [r for r in rows if "log_loss" in r]
        out[name] = {
            "outcomes": {k: named.count(k) for k in sorted(set(named))},
            "frames_repeat": sum(r["frames_repeat"]["both"]["level"] < REPEAT_LEVEL for r in read),
            "log_loss": {
                cause: {o: round(float(np.mean([r["log_loss"][cause][o] for r in read])), 3) for o in plan.EXACT}
                for cause in ("published", *PARTS, "all", "start")
                if read
            },
            "scatter_all": {
                o: round(float(np.std([r["log_loss"]["all"][o] for r in read])), 3) for o in plan.EXACT if read
            },
        }
    return {"schema": "iqm-link-check-simulation-v1", "trials": trials, "devices": out, "null_rates": null_rates()}


def counts_of(run: iqm_records.Run) -> Table:
    out: Table = {}
    for row, circuit in zip(run.row["circuits"], run.completed_measurements(), strict=True):
        name, shots = Path(row["file"]).stem, np.asarray(circuit["m"])
        if shots.ndim != 2 or not len(shots) or not np.isin(shots, (0, 1)).all():
            raise iqm_records.RecordError(f"{row['file']}: the shots are not bits")
        width = shots.shape[1]
        out[name] = np.bincount(shots @ (1 << np.arange(width)), minlength=2**width).astype(float)
    return out


def read_runs(run_dirs: list[Path], case_dir: Path) -> dict[str, tuple[Table, list[Circuit], dict[str, Any]]]:
    """Counts, circuits and facts per job. The circuits come from the run, whose digests read_run checks."""
    prediction = json.loads((case_dir / "prediction.json").read_text(encoding="utf-8"))
    found: dict[str, tuple[Table, list[Circuit], dict[str, Any]]] = {}
    for directory in run_dirs:
        run = iqm_records.read_run(directory)
        name = run.submission["job"]
        if run.submission["qc"] != "garnet" or name in found or run.results["status"] != "completed":
            raise iqm_records.RecordError(f"{directory.name}: not one completed Garnet run of an unread job")
        for file in ("cases.json", "prediction.json"):
            if (directory / file).read_bytes() != (case_dir / file).read_bytes():
                raise iqm_records.RecordError(f"{directory.name}/{file} differs from the case")
        if run.job["compilation"]["calibration_set_id"] != prediction["calibration_set"]:
            raise iqm_records.RecordError(f"{directory.name}: compiled against another calibration set")
        circuits = [json.loads((directory / r["file"]).read_text(encoding="utf-8")) for r in run.row["circuits"]]
        facts = {"run": directory.name, "job_id": run.submission["job_id"], "billed_seconds": run.billed_seconds}
        found[name] = counts_of(run), circuits, facts
    if set(found) != set(JOBS):
        raise iqm_records.RecordError(f"the jobs read are {sorted(found)}, not {sorted(JOBS)}")
    return found


def analyze_runs(run_dirs: list[Path], case_dir: Path) -> dict[str, Any]:
    found = read_runs(run_dirs, case_dir)
    rows = [found[name] for name in JOBS]
    result = assess([r[0] for r in rows], [r[1] for r in rows], device_of(run_dirs[0]))
    kept = {name: round(float(np.mean([v.sum() for v in found[name][0].values()])) / SHOTS, 4) for name in JOBS}
    runs = {name: found[name][2] for name in JOBS}
    return {"schema": "iqm-link-check-analysis-v1", "runs": runs, "kept": kept, **result}


def losses_of(item: tuple[list[Table], list[list[Circuit]], Path]) -> dict[str, Any]:
    tables, jobs, directory = item
    row = assess(tables, jobs, device_of(directory), ("growing",))
    return {"outcome": row["outcome"], "cz_loss": row.get("cz_loss")} | row.get("log_loss", {})


def neighbors(run_dirs: list[Path], circuits: list[list[Circuit]], patch: tuple[str, ...]) -> dict[str, list[float]]:
    """Correlation per qubit of a wrong bit with one in the next kept shot, mean over the equator circuits, and its
    error for independent shots."""
    found, kept = [], 0
    for directory, rows in zip(run_dirs, circuits, strict=True):
        run = iqm_records.read_run(directory)
        ideal = {c["name"]: ideal_bits(c, patch) for c in rows if "-eq-" in c["name"]}
        for row, measured in zip(run.row["circuits"], run.completed_measurements(), strict=True):
            if Path(row["file"]).stem in ideal:
                wrong = np.asarray(measured["m"]) != np.array(ideal[Path(row["file"]).stem])
                centered = wrong - wrong.mean(0)
                found.append((centered[1:] * centered[:-1]).mean(0) / centered.var(0))
                kept += len(wrong)
    return {"correlation": [round(float(v), 4) for v in np.mean(found, 0)], "error": [round(1 / math.sqrt(kept), 4)]}


def spread(run_dirs: list[Path], case_dir: Path) -> dict[str, Any]:
    """Exploratory, chosen after the result: the verdict with the coupler, star and readout circuits of one job alone,
    the scatter of the log losses over counts redrawn from the measured frequencies, the contrast that the same frames
    had in job first-a of the earlier case, and the loss of the link circuits that does not grow with the train."""
    found = read_runs(run_dirs, case_dir)
    tables, jobs = [found[n][0] for n in JOBS], [found[n][1] for n in JOBS]
    items = []
    for table, circuits in zip(tables, jobs, strict=True):
        probes = {k: v for k, v in table.items() if not is_kernel(k)}
        listed = [c for c in circuits if not is_kernel(c["name"])]
        mixed = [{k: v for k, v in t.items() if is_kernel(k)} | probes for t in tables]
        items.append((mixed, [[c for c in job if is_kernel(c["name"])] + listed for job in jobs], run_dirs[0]))
    draws = np.random.default_rng([SIMULATION_SEED, 4000])
    for _ in range(REDRAWN):
        again = [{k: draws.multinomial(int(v.sum()), v / v.sum()).astype(float) for k, v in t.items()} for t in tables]
        items.append((again, jobs, run_dirs[0]))
    rows = parallel.ordered_map(losses_of, items, min_items=1)
    before = iqm_records.read_run(contrast.RUNS / contrast.NAMES["2026-12-25 first-a"])
    names = {f"{'-'.join(key)}-f{n:02d}" for key in KEYS for n in range(FRAMES)}
    same = {k: v / v.sum() for k, v in counts_of(before).items() if k in names}
    if set(same) != names:
        raise iqm_records.RecordError("job first-a lacks a frame of this case")
    return {
        "schema": "iqm-link-check-spread-v1",
        "one_job": dict(zip(JOBS, rows, strict=False)),
        "redrawn": {
            "runs": REDRAWN,
            "outcomes": {o: sum(r["outcome"] == o for r in rows[2:]) for o in sorted({r["outcome"] for r in rows[2:]})},
            "deviation": {
                part: {o: round(float(np.std([r[part][o] for r in rows[2:]], ddof=1)), 3) for o in plan.EXACT}
                for part in ("growing", "all", "start")
            },
        },
        "earlier_contrast_of_these_frames": _rounded(kernel_contrast(same, "f")),
        "loss_that_does_not_grow": fixed_loss(tables, jobs, device_of(run_dirs[0])),
        "wrong_bits_of_neighboring_shots": neighbors(run_dirs, jobs, device_of(run_dirs[0]).patch),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    build = sub.add_parser("build")
    build.add_argument("directory", type=Path)
    group = build.add_mutually_exclusive_group(required=True)
    group.add_argument("--calibration", type=Path)
    group.add_argument("--live", action="store_true")
    sub.add_parser("check").add_argument("directory", type=Path)
    planned = sub.add_parser("simulate")
    planned.add_argument("--out", type=Path)
    for name in ("analyze", "spread"):
        reader = sub.add_parser(name)
        reader.add_argument("run_dirs", type=Path, nargs=2)
        reader.add_argument("--case-dir", type=Path, default=CASE_DIR)
        reader.add_argument("--out", type=Path)
        reader.add_argument("--replay", action="store_true", help="compare with --out instead of writing it")
    args = parser.parse_args()
    if args.command == "build":
        base.write(args.directory, args.calibration, args.live, build_from)
        return 0
    if args.command == "check":
        base.check(args.directory, build_from)
        return 0
    if args.command == "simulate":
        result = simulate()
    else:
        result = (spread if args.command == "spread" else analyze_runs)(args.run_dirs, args.case_dir)
    text = json.dumps(result, indent=1, sort_keys=True) + "\n"
    if getattr(args, "replay", False):
        if args.out is None or args.out.read_text(encoding="utf-8") != text:
            raise SystemExit("the analysis differs from the record named by --out")
    elif args.out:
        args.out.write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
