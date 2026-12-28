"""The coupler check beside the A_5 kernel circuits: its jobs, and its reading of planted devices."""

import json
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import cast

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import iqm_link_check as case  # noqa: E402

import coupler_probe_analysis as analysis  # noqa: E402
import iqm_records  # noqa: E402
from gram_decoder import require  # noqa: E402

RUNS = (
    "2026-12-25T183454Z-garnet-a5-kernel-link-check-garnet-check-a",
    "2026-12-25T183907Z-garnet-a5-kernel-link-check-garnet-check-b",
)
JOB_SEED = 50866
SOURCE = case.contrast.RUNS / case.contrast.NAMES["2026-12-25 first-a"]
PATCH = analysis.star.source_patch()


def test_a_job_holds_the_earlier_frames_and_balanced_probes() -> None:
    rows = {c["name"]: c for c in case.job_circuits(PATCH, JOB_SEED)}
    require(len(rows) == 96, f"{len(rows)} names")
    sent = SOURCE / "circuits/first-a"
    for name, circuit in rows.items():
        steps = circuit["instructions"]
        if analysis.is_kernel(name):
            old = name.replace("-c1", "-c0")
            require(steps == json.loads((sent / f"{old}.json").read_text())["instructions"], name)
            continue
        gates = [next(q for q in s["locus"] if q != PATCH[analysis.model.CENTER]) for s in steps if s["name"] == "cz"]
        part, kind, *rest = name.split("-")
        bits = analysis.ideal_bits(circuit, PATCH)
        if part == "read":
            require(bits == [int(b) for b in kind] and not gates, name)
            continue
        depth = int(rest[0])
        if part == "star":
            require(gates == [PATCH[leaf] for leaf in analysis.model.LEAVES] * depth, name)
        else:
            own = PATCH[int(part[4:])]
            require(gates[4:-4] == [own] * depth and own not in gates[:4] + gates[-4:], f"{name}: {gates}")
            require(all(gates[:4].count(q) == 2 for q in set(gates[:4])) and gates[:4] == gates[-4:], name)
    for name in (n for n in rows if n.startswith(("link", "star")) and n.endswith("-0")):
        pair = [analysis.ideal_bits(rows[n], PATCH) for n in (name, name[:-1] + "1")]
        require([1 - b for b in pair[0]] == pair[1], f"{name}: {pair} are complements")


def test_the_inputs_on_the_equator_feel_a_phase_and_those_in_the_z_basis_do_not() -> None:
    rows = [c for c in case.job_circuits(PATCH, JOB_SEED) if c["name"].startswith("link0")]
    device = case.device_of(SOURCE)
    still = np.zeros(analysis.model.PARAMETERS)
    clean = analysis.laws_of((device, rows, still))
    device.dephasing = dict.fromkeys(analysis.model.LEAVES, (0.9, 0.9, 1.0))
    after = analysis.laws_of((device, rows, still))
    for name, law in clean.items():
        moved = float(np.abs(law - after[name]).max())
        require(moved > 0.1 if "-eq-" in name else moved < 1e-9, f"{name}: the phase moves the law by {moved}")


def test_the_readout_errors_come_from_the_readout_circuits() -> None:
    planted = [(0.02, 0.2), (0.0, 0.1), (0.05, 0.15), (0.01, 0.03)]
    device = case.device_of(SOURCE)
    device.readout = planted
    device.prx = [0.0] * 4
    device.t1 = device.t2 = [1.0] * 4
    rows = [c for c in case.job_circuits(PATCH, JOB_SEED) if c["name"].startswith("read")]
    found = analysis.readout_of(analysis.laws_of((device, rows, np.zeros(analysis.model.PARAMETERS))), 4)
    require(np.allclose(found, planted, atol=1e-6), f"{found}")


@pytest.mark.parametrize(
    ("planted", "name"),
    [
        ("T1 and T2 at a tenth", "measured errors explain"),
        ("dephasing of 0.03 a gate", "measured errors explain"),
        ("fixed loss of 0.27, couplers at 2 times", "not explained"),
    ],
)
def test_the_analysis_names_the_planted_loss(planted: str, name: str, monkeypatch: pytest.MonkeyPatch) -> None:
    for module in (case, analysis):
        monkeypatch.setattr(module, "FRAMES", 2)  # two of the five frames, for the time budget of a test
    found = case.trial((planted, 0), parts=())
    require(found["outcome"] == name, f"{planted}: {found['outcome']}, {found['log_loss']}")
    cause = case.PLANTED[planted]
    for qubit, (fitted, published) in found["cz_loss"].items():
        require(abs(fitted - published * cause.get("cz", 1.0)) < 0.004, f"{planted}, {qubit}: {fitted}")
        kept = cause.get("dephasing", (1.0, 1.0, 1.0))
        require(np.allclose(found["dephasing"][qubit], kept, atol=0.008), f"{found['dephasing']}")
        after, listed = np.array(found["microseconds"][qubit]).reshape(2, 2)
        relax = cause.get("relax")
        if relax:
            require(np.allclose(after / listed, relax, rtol=0.35), f"{planted}, {qubit}: {after} of {listed}")
        else:
            require(abs(listed[1] / after[1] - 1) < 0.5, f"{planted}, {qubit}: T2 of {after[1]} against {listed[1]}")


def frame_draws() -> np.random.Generator:
    return np.random.default_rng(32575)


def frame_tables(
    repeating: float, passing: float, loud: float = 1.0, draws: np.random.Generator | None = None, frame: int = -1
) -> tuple[list[analysis.Table], analysis.Table]:
    """Two jobs whose frames differ by a part that repeats and a part that does not, the latter larger by the factor
    loud in the first circuit or, with frame, in that frame of every circuit, with another mean in the second job; and
    the flat law the model expects."""
    draws = draws or frame_draws()
    fixed = {(key, n): repeating * draws.normal() for key in analysis.KEYS for n in range(analysis.FRAMES)}
    out, flat = [], {}
    for job in range(2):
        table = {}
        for (key, n), shift in fixed.items():
            name = "-".join((*key, f"f{n:02d}"))
            zero = (
                0.5
                + shift
                + 0.1 * job
                + passing * (loud if (n == frame if frame >= 0 else key == analysis.KEYS[0]) else 1) * draws.normal()
            )
            table[name] = 3744 * np.array([zero, 1 - zero])
            flat[f"{name}@0"] = np.array([0.5, 0.5])
        out.append(table)
    return out, flat


def test_only_a_difference_that_repeats_counts_as_a_frame_effect() -> None:
    steady = analysis.repeat_test(*frame_tables(0.02, 0.005))
    require(steady["both"]["level"] < analysis.REPEAT_LEVEL, f"{steady}")
    require(all(abs(steady[o]["spread"] - 0.02) < 0.008 for o in analysis.plan.EXACT), f"{steady}")
    for loud in (1.0, 5.0):
        passing = analysis.repeat_test(*frame_tables(0.0, 0.02, loud))["both"]
        require(passing["level"] > analysis.REPEAT_LEVEL, f"scatter that does not repeat: {passing}")


def test_a_frame_that_scatters_more_than_the_others_keeps_the_level() -> None:
    # At a rate of 0.07, which permutations alone give, 4 or fewer of 150 come up in 1 run of 50.
    hits = sum(case.null_hit(("one loud frame", number)) for number in range(150))
    require(hits <= 4, f"{hits} of 150 nulls below the level")


def test_a_difference_that_the_model_expects_is_no_frame_effect() -> None:
    tables, _ = frame_tables(0.02, 0.002)
    expected = {f"{name}@0": law / law.sum() for name, law in tables[0].items()}
    require(analysis.repeat_test(tables, expected)["both"]["level"] > analysis.REPEAT_LEVEL, "the model holds it")


@pytest.mark.parametrize(
    ("published", "measured", "start", "jobs", "name"),
    [
        ((0.1, 0.1), (0.0, 0.0), (0.0, 0.0), 0.0, "recovered"),
        ((0.5, 0.3), (0.0, 0.0), (0.0, 0.0), 0.21, "unstable"),
        ((0.5, 0.3), (0.0, 0.0), (0.0, 0.0), 0.19, "measured errors explain"),
        ((0.16, 0.0), (0.14, 0.0), (0.0, 0.0), 0.0, "measured errors explain"),
        ((0.5, 0.3), (0.16, 0.0), (0.2, 0.2), 0.0, "not explained"),
        ((0.5, 0.3), (-0.2, 0.0), (0.0, 0.0), 0.0, "overpredicted"),
        ((0.5, 0.1), (0.1, 0.1), (0.3, 0.3), 0.0, "measured errors explain"),
        ((0.5, 0.3), (0.1, 0.2), (0.1, 0.1), 0.0, "start state explains"),
        ((0.5, 0.3), (0.1, 0.2), (0.1, 0.2), 0.0, "not explained"),
        ((0.5, 0.3), (0.1, 0.2), (0.1, -0.2), 0.0, "not explained"),
    ],
)
def test_the_registered_rule(
    published: tuple[float, float], measured: tuple[float, float], start: tuple[float, float], jobs: float, name: str
) -> None:
    first, second, third = (dict(zip(analysis.plan.EXACT, row, strict=True)) for row in (published, measured, start))
    found = analysis.outcome(first, second, third, jobs)
    require(found == name, f"{found} is {name}")


@pytest.mark.parametrize(
    ("turns", "name"),
    [
        ((0.006, 0.001), "couplers in turn lose more"),
        ((0.005, 0.001), "not explained"),
        ((0.006, 0.003), "not explained"),
    ],
)
def test_a_loss_that_only_alternating_couplers_show(turns: tuple[float, float], name: str) -> None:
    published, measured = {"s124": 0.5, "s808": 0.3}, {"s124": 0.3, "s808": 0.1}
    require(analysis.outcome(published, measured, measured, 0.0, turns) == name, name)


def test_a_lost_signal_is_unread_and_no_crash() -> None:
    circuits = case.job_circuits(PATCH, JOB_SEED)
    flat = {c["name"]: np.full(2 ** len(c["instructions"][-1]["locus"]), 200.0) for c in circuits}
    found = analysis.assess([flat, flat], [circuits, circuits], case.device_of(SOURCE), parts=())
    require(found["outcome"] == "unread", f"{found['outcome']}")


def test_the_counts_follow_the_bit_order_of_the_measurement() -> None:
    shots = [[1, 0, 0], [1, 0, 0], [0, 0, 1]]
    row = {"circuits": [{"file": "circuits/check-a/s124-cplx-plus-c0.json"}]}
    run = SimpleNamespace(row=row, completed_measurements=lambda: [{"m": shots}])
    require(
        list(case.counts_of(cast(iqm_records.Run, run))["s124-cplx-plus-c0"]) == [0, 2, 0, 0, 1, 0, 0, 0],
        "first qubit is the low bit",
    )
    empty = SimpleNamespace(row=row, completed_measurements=lambda: [{"m": []}])
    with pytest.raises(iqm_records.RecordError, match="not bits"):
        case.counts_of(cast(iqm_records.Run, empty))


def test_the_analysis_reads_the_circuits_of_the_run_and_not_those_of_the_case(tmp_path: Path) -> None:
    for name in ("cases.json", "prediction.json"):
        (tmp_path / name).write_bytes((case.CASE_DIR / name).read_bytes())
    runs = [case.contrast.RUNS / name for name in RUNS]
    found = case.read_runs(runs, tmp_path)
    require([len(rows) for _, rows, _ in found.values()] == [96, 96], "the circuits of the runs are missing")
