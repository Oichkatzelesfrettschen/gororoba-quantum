"""The frame case of the A_5 kernel circuits: its jobs, and its verdict on planted shots."""

import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import iqm_kernel_frames as case  # noqa: E402
import pauli_frames as frames  # noqa: E402

from gram_decoder import require  # noqa: E402

JOB_SEED = 2657


def test_a_job_holds_copies_and_distinct_frames_of_one_pulse_pattern() -> None:
    circuits = case.job_circuits(case.patches()["second"], JOB_SEED)
    names = [c["name"] for c in circuits]
    require(len(circuits) == 96 and len(set(names)) == 96, "96 names")
    groups: dict[str, list[frames.Instructions]] = {}
    copies: dict[str, list[frames.Instructions]] = {}
    for circuit in circuits:
        key, label = circuit["name"].rsplit("-", 1)
        (copies if label[0] == "c" else groups).setdefault(key, []).append(circuit["instructions"])
    require(all(len(v) == 2 and v[0] == v[1] for v in copies.values()), "two equal copies")
    for rows in groups.values():
        require(len(rows) == 10 and len({str(frames.pulses(r)) for r in rows}) == 1, "ten frames, one pattern")
        require(len({str(r) for r in rows}) == 10, "ten different frames")
    require(all(sum(n.endswith(f"c{b}") for n in names[48 * b : 48 * b + 48]) == 8 for b in (0, 1)), "a copy a block")


def tables(offset: float, frame_offset: float, spread: float, unstable: float = 0.0) -> list[case.Table]:
    """Two jobs of planted zeros: contrast 0.4, both operands off their value by the offsets."""
    draws, out = np.random.default_rng(13771), []
    for _ in range(2):
        table: case.Table = {}
        for operand, exact in case.plan.EXACT.items():
            for label in ("c0", "c1", *(f"f{n:02d}" for n in range(10))):
                off = offset if label[0] == "c" else frame_offset + spread * draws.normal()
                r = (exact + off - 8) / 8
                for kind, half in (("cplx", 0.1 * (1 + r)), ("real", 0.1 * (1 - r))):
                    for sign, side in (("minus", -1), ("plus", 1)):
                        p = 0.5 + side * half + (unstable * draws.normal() if label[0] == "c" else 0.0)
                        table[(operand, kind, sign, label)] = (round(40000 * p), 40000)
        out.append(table)
    return out


@pytest.mark.parametrize(
    ("planted", "name"),
    [
        ((0.0, 0.0, 0.0), "quiet"),
        ((0.8, 0.0, 0.5), "frame_dependent"),
        ((0.8, 0.0, 0.0), "unresolved"),
        ((0.8, 0.8, 0.0), "shared"),
        ((0.0, -0.8, 0.0), "hidden"),
        ((0.8, 0.8, 0.0, 0.05), "void"),
    ],
)
def test_the_analysis_names_the_planted_case(planted: tuple[float, ...], name: str) -> None:
    found = case.judge(tables(*planted))
    require(all(row["verdict"] == name for row in found.values()), f"{found} is {name}")


def test_the_four_ceilings_fit_the_balance() -> None:
    require(case.MAX_CREDITS * len(case.JOBS) <= 27, "the ceilings together stay within 27 credits")
    require([star for star, _ in case.JOBS.values()] == ["first", "second", "second", "first"], "mirrored stars")
