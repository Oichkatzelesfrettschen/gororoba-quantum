"""The coupler check beside the A_5 kernel circuits: its jobs, and its reading of planted devices."""

import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import iqm_link_check as case  # noqa: E402

import iqm_records  # noqa: E402
from gram_decoder import require  # noqa: E402

JOB_SEED = 50866
SOURCE = case.contrast.RUNS / case.contrast.NAMES["2026-12-25 first-a"]


def test_a_job_holds_the_earlier_frames_and_every_probe_reads_one_string() -> None:
    patch = case.star.source_patch()
    rows = {c["name"]: c for c in case.job_circuits(patch, JOB_SEED)}
    require(len(rows) == 100, "100 names")
    sent = SOURCE / "circuits/first-a"
    for name, circuit in rows.items():
        gates = [s for s in circuit["instructions"] if s["name"] == "cz"]
        if case.is_kernel(name):
            old = name.replace("-c1", "-c0")
            require(circuit["instructions"] == json.loads((sent / f"{old}.json").read_text())["instructions"], name)
            continue
        bits = case.ideal_bits(circuit, patch)
        if name.startswith("read"):
            require(bits == [int(name.split("-")[1])] * 4 and not gates, name)
            continue
        link, _, depth, _ = name.split("-")
        require(len(gates) == int(depth), f"{name}: {len(gates)} CZ gates")
        pair = {patch[case.model.CENTER], patch[int(link[4:])]} if link != "link" else set()
        require(all(set(g["locus"]) == pair for g in gates), f"{name}: one coupler")
    flips = np.array([case.ideal_bits(c, patch) for n, c in rows.items() if n.startswith("link")])
    require(bool(((flips.mean(0) > 0.2) & (flips.mean(0) < 0.8)).all()), "outcomes of both signs on every qubit")


def test_a_probe_with_one_gate_missing_is_refused() -> None:
    patch = case.star.source_patch()
    draws = np.random.default_rng(4047)
    circuit = {"name": "odd", **case.link_circuit(patch, 0, "eq", 5, draws)}
    with pytest.raises(ValueError, match="not one string"):
        case.ideal_bits(circuit, patch)


@pytest.mark.parametrize(
    ("planted", "name"),
    [
        ("published figures", "recovered"),
        ("couplers of the day before", "links explain"),
        ("fixed loss of 0.27, couplers at 2 times", "links do not explain"),
    ],
)
def test_the_analysis_names_the_planted_loss(planted: str, name: str) -> None:
    found = case.trial((planted, 0))
    require(found["outcome"] == name, f"{planted}: {found['outcome']}, {found['log_loss']}")
    device = case.device_of(SOURCE)
    factor = case.PLANTED[planted].get("cz", 1.0)
    truth = case.device_of(case.contrast.RUNS / case.contrast.DAY_BEFORE).cz if factor == "day before" else None
    for leaf, listed in device.cz.items():
        want = truth[leaf] if truth else listed * factor
        row = found["links"][device.patch[leaf]]
        require(abs(row["cz_loss"] - want) < 5 * row["error"], f"{planted}: {row} against {want}")


def frame_tables(repeating: float, passing: float) -> list[case.Table]:
    """Two jobs whose frames differ by a part that repeats and a part that does not."""
    draws = np.random.default_rng(32575)
    fixed = {(key, n): repeating * draws.normal() for key in case.KEYS for n in range(case.FRAMES)}
    out = []
    for _ in case.JOBS:
        table = {}
        for (key, n), shift in fixed.items():
            zero = 0.5 + shift + passing * draws.normal()
            table["-".join((*key, f"f{n:02d}"))] = np.array([zero, 1 - zero])
        out.append(table)
    return out


def test_only_a_difference_that_repeats_counts_as_a_frame_effect() -> None:
    steady = case.repeat_test(frame_tables(0.02, 0.005))["both"]
    passing = case.repeat_test(frame_tables(0.0, 0.02))["both"]
    require(steady["level"] < case.REPEAT_LEVEL and abs(steady["spread"] - 0.02) < 0.008, f"{steady}")
    require(passing["level"] > case.REPEAT_LEVEL, f"scatter that does not repeat: {passing}")


@pytest.mark.parametrize(
    ("published", "linked", "name"),
    [
        ((0.1, 0.1), (0.0, 0.0), "recovered"),
        ((0.5, 0.1), (0.1, 0.1), "links explain"),
        ((0.5, 0.3), (0.1, 0.2), "links do not explain"),
        ((0.1, 0.1), (-0.2, 0.0), "links overpredict"),
    ],
)
def test_the_registered_rule(published: tuple[float, float], linked: tuple[float, float], name: str) -> None:
    found = case.outcome(*(dict(zip(("s124", "s808"), row, strict=True)) for row in (published, linked)))
    require(found == name, f"{found} is {name}")


def test_a_link_without_a_signal_is_no_reading() -> None:
    with pytest.raises(iqm_records.RecordError, match="not positive"):
        case.slope({0: (0.9, 0.01), 6: (0.1, 0.01), 14: (-0.01, 0.01)})
