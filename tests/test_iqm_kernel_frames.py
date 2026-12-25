"""The frame case of the A_5 kernel circuits: its jobs, and its verdict on planted shots."""

import json
import sys
from pathlib import Path
from types import SimpleNamespace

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
    require(len(circuits) == 100 and len(set(names)) == 100, "100 names")
    groups: dict[str, list[frames.Instructions]] = {}
    copies: dict[str, list[frames.Instructions]] = {}
    again: dict[str, list[frames.Instructions]] = {}
    for circuit in circuits:
        key, label = circuit["name"].rsplit("-", 1)
        {"c": copies, "f": groups, "r": again}[label[0]].setdefault(key, []).append(circuit["instructions"])
    require(all(len(v) == 2 and v[0] == v[1] for v in copies.values()), "two equal copies")
    source = {c["name"]: c["instructions"] for c in circuits}
    require(len(again) == 4 and all(v[0] == source[k + "-f00"] for k, v in again.items()), "one frame returns")
    for rows in groups.values():
        require(len(rows) == 10 and len({str(frames.pulses(r)) for r in rows}) == 1, "ten frames, one pattern")
        require(len({str(r) for r in rows}) == 10, "ten different frames")
    require(all(sum(n.endswith(f"c{b}") for n in (names[:48], names[48:])[b]) == 8 for b in (0, 1)), "a copy a block")


def planted_draws() -> np.random.Generator:
    return np.random.default_rng(13771)


def tables(offset: float, frame_offset: float, spread: float, unstable: float = 0.0) -> list[case.Table]:
    """Two jobs of planted zeros: contrast 0.4, both operands off their value by the offsets."""
    draws, out = planted_draws(), []
    for _ in range(2):
        table: case.Table = {}
        for operand, exact in case.plan.EXACT.items():
            repeated = 0.0
            for label in ("c0", "c1", *(f"f{n:02d}" for n in range(10)), "r00"):
                off = offset if label[0] == "c" else frame_offset + spread * draws.normal()
                if label == "f00":
                    repeated = off
                off = repeated if label == "r00" else off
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


def test_a_drift_of_equal_circuits_widens_the_error_of_the_compiled_reading() -> None:
    calm, drifting = (case.judge(tables(0.0, 0.0, 0.0, unstable)) for unstable in (0.0, 0.0045))
    wider = []
    for name, row in drifting.items():
        per = row["equal_circuits"]["chi_square"] / row["equal_circuits"]["freedom"] / case.decision.PHI
        wider.append(per > 1)
        require(row["verdict"] != "void", f"{name}: a drift that does not void, {per}")
        require(abs(row["compiled_se"] / calm[name]["compiled_se"] / max(1, per) ** 0.5 - 1) < 0.05, f"{name}: {row}")
    require(any(wider), "one operand scatters beyond the assumed noise")


def test_kept_shares_compare_frames_with_equal_copies() -> None:
    draws, steady = planted_draws(), tables(0.0, 0.0, 0.0)
    even = [{k: (z, int(3400 + 40 * draws.normal())) for k, (z, _) in t.items()} for t in steady]
    skewed = [{k: (z, n + 60 * int(k[3][1:]) * (k[3][0] == "f")) for k, (z, n) in t.items()} for t in even]
    require(case.kept_shares(even, 4800)["level"] > 0.005, "scatter that copies share is no frame effect")
    require(case.kept_shares(skewed, 4800)["level"] < 0.005, "a share that follows the frame shows")


def test_a_jump_between_two_jobs_is_no_difference_of_frames() -> None:
    before, after = tables(0.0, 0.0, 0.0)[0], tables(0.5, 0.5, 0.0)[1]
    for name, row in case.judge([before, after]).items():
        require(not row["frames_differ"], f"{name}: equal frames, two states of the chip: {row}")
        require(abs(row["frames_by_job"][1] - row["frames_by_job"][0] - 0.5) < 0.1, f"{name}: the jump is reported")


def test_a_flat_contrast_is_not_read() -> None:
    flat = [{k: (n // 2, n) for k, (_, n) in t.items()} for t in tables(0.0, 0.0, 0.0)]
    require(all(r["verdict"] == "unread" for r in case.judge(flat).values()), "no contrast, no reading")


def table_of(differences: list[tuple[float, float]]) -> case.Table:
    """One job whose copies are exact and whose ten frames hold the given (cplx, real) selector differences."""
    table: case.Table = {}
    for operand, exact in case.plan.EXACT.items():
        rows = {"c0": (exact / 32, 0.5 - exact / 32), "c1": (exact / 32, 0.5 - exact / 32)}
        rows |= {f"f{n:02d}": d for n, d in enumerate(differences)} | {"r00": differences[0]}
        for label, pair in rows.items():
            for kind, difference in zip(("cplx", "real"), pair, strict=True):
                for sign, side in (("minus", -1), ("plus", 1)):
                    table[(operand, kind, sign, label)] = (round(20000 * (0.5 + side * difference / 2)), 20000)
    return table


def test_frames_of_opposite_contrast_are_not_read() -> None:
    cancel = [table_of([(0.5, 0.3)] * 10), table_of([(-0.1, -0.3)] * 10)]
    require(all(r["verdict"] == "unread" for r in case.judge(cancel).values()), "the pool is no mean of the readings")


def test_a_stopped_sequence_reports_whole_stars_only(monkeypatch: pytest.MonkeyPatch) -> None:
    listed = json.loads((case.CASE_DIR / "cases.json").read_text(encoding="utf-8"))["jobs"]
    compiled = json.loads((case.CASE_DIR / "prediction.json").read_text(encoding="utf-8"))["calibration_set"]
    draws, names = np.random.default_rng(22823), iter(("first-a", "second-a", "second-b"))

    def fake(_directory: Path) -> SimpleNamespace:
        name = next(names)
        row = next(j for j in listed if j["job"] == name)
        widths = [case.base.block_of(case.base.operand_named(Path(c["file"]).stem[:4])).d + 1 for c in row["circuits"]]
        return SimpleNamespace(
            row=row,
            completed_measurements=lambda: [{"m": draws.integers(0, 2, size=(50, w)).tolist()} for w in widths],
            submission={"job": name, "qc": "garnet", "job_id": name},
            results={"status": "completed"},
            job={"compilation": {"calibration_set_id": compiled}},
            billed_seconds=6,
        )

    monkeypatch.setattr(case.iqm_records, "read_run", fake)
    found = case.analyze_runs([case.CASE_DIR] * 3, case.CASE_DIR)
    require("incomplete" in found["stars"]["first"], "one job of two gives no verdict")
    require(set(found["stars"]["second"]["operands"]) == {"s124", "s808"}, "a whole star is judged")


def test_the_four_ceilings_fit_the_balance() -> None:
    require(case.MAX_CREDITS * len(case.JOBS) <= 27, "the ceilings together stay within 27 credits")
    require([star for star, _ in case.JOBS.values()] == ["first", "second", "second", "first"], "mirrored stars")


def test_a_circuit_of_one_value_hides_no_disagreement() -> None:
    rows = np.array([[[0, 1000], [100, 1000]], [[0, 1000], [900, 1000]]], dtype=float)
    value, freedom = case.disagreement(rows)
    require(value > 100 and freedom == 1, f"the silent circuit adds nothing, the other one shows: {value}, {freedom}")
    jobs = tables(0.0, 0.0, 0.0)
    for table in jobs:
        for (operand, kind, sign, label), (_, kept) in list(table.items()):
            if operand == "s808" and kind == "cplx" and sign == "minus":
                table[(operand, kind, sign, label)] = (0, kept)
            if (operand, kind, sign, label) == ("s808", "cplx", "plus", "c0"):
                table[(operand, kind, sign, label)] = (kept // 10, kept)
    require(case.judge(jobs)["s808"]["verdict"] == "void", "copies that disagree void the operand")


def test_equal_circuits_of_one_value_are_no_control() -> None:
    silent = [{k: (0, n) for k, (_, n) in t.items()} for t in tables(0.0, 0.0, 0.0)]
    with pytest.raises(case.iqm_records.RecordError):
        case.judge(silent)


def test_the_error_of_the_pooled_ratio_matches_resampled_frames() -> None:
    draws = np.random.default_rng(JOB_SEED)
    size, ratio = np.linspace(0.1, 0.45, 20), draws.normal(-0.5, 0.05, 20)
    c, a = size * (1 + ratio), size * (1 - ratio)
    framed = 0.5 + np.stack([-c, c, -a, a], axis=1) / 2
    pools = framed[draws.integers(0, 20, size=(4000, 20))].mean(1)
    seen = float((8 * case.plan.ratio(pools)).std())
    found = case.plan.pooled_error(framed, 1e9)
    require(abs(found / seen - 1) < 0.1, f"{found} from the slope, {seen} from resampling")
