"""Second-star Garnet case of the A_5 complex kernel map: moved circuits, probe readings and the s124 rule."""

import json
from pathlib import Path
from typing import Any

import iqm_complex_kernel_case as base
import iqm_complex_kernel_star as star
import iqm_sim
import numpy as np
import pytest

import a5_complex_kernel_decision as decision
from gram_decoder import require

ROOT = Path(__file__).resolve().parent.parent
CALIBRATION = star.CASE_DIR / "calibration"
RUN = ROOT / "results/iqm/runs/2026-12-24T050250Z-garnet-a5-complex-kernel-garnet-star-kernel"
PREDICTION = json.loads((star.CASE_DIR / "prediction.json").read_text(encoding="utf-8"))
PATCH = tuple(PREDICTION["patch"])
KEPT = 18_000


def device_counts(errors: dict[str, Any]) -> tuple[dict[str, dict[str, decision.Counts]], star.Ones]:
    """Kernel and probe counts of a device that follows the calibration model with the given gate errors."""
    keys = [(op.name, kind, plus) for op in base.OPERANDS for kind in op.kinds for plus in (True, False)]
    zero: dict[str, dict[str, dict[str, float]]] = {}
    for name, kind, plus in keys:
        value = star.zero_of((name, kind, plus, errors, str(CALIBRATION), PATCH))
        zero.setdefault(name, {}).setdefault(kind, {})["plus" if plus else "minus"] = value
    return base.counts_from_zero(zero, KEPT), probe_counts(errors, 0.0)


def probe_counts(errors: dict[str, Any], offset: float) -> star.Ones:
    """Probe counts at the given gate errors, with every P(1) raised by the offset (a readout change)."""
    calibration = iqm_sim.Calibration.from_directory(CALIBRATION)
    ones: star.Ones = {}
    for name, pair_of_signs in star.probe_circuits(PATCH).items():
        laws = [
            base.exact_law(star.on_patch(circuit, PATCH), calibration, PATCH, errors=errors)
            for circuit in pair_of_signs
        ]
        for position in range(4 if name == "cal_prx" else 1):
            first, second = (round((star.one_probability(law, position) + offset) * KEPT) for law in laws)
            ones[(name, position)] = ((first, KEPT), (second, KEPT))
    return ones


def sizes(ones: star.Ones) -> dict[tuple[str, int], float | None]:
    rows = star.probe_sizes(PREDICTION["probes"]["readings"], ones)
    return {(row["probe"], row["position"]): row["size"] for row in rows}


def pair(leaf: int) -> frozenset[str]:
    return frozenset((PATCH[star.CENTER], PATCH[leaf]))


def test_the_star_shares_no_qubit_with_the_first_and_the_pulses_are_the_same() -> None:
    require(
        not set(PATCH) & set(star.source_patch()),
        "a star apart from the first",
    )
    for name in ("s124-cplx-plus-02", "s412-plain-minus-01"):
        ran = json.loads((star.SOURCE / f"circuits/{name}.json").read_text(encoding="utf-8"))["instructions"]
        sent = json.loads((star.CASE_DIR / f"circuits/{name}.json").read_text(encoding="utf-8"))["instructions"]
        require(
            [(op["name"], op["args"]) for op in ran] == [(op["name"], op["args"]) for op in sent],
            "the same gates, angles and phases",
        )
        require(
            [[star.source_patch().index(q) for q in op["locus"]] for op in ran]
            == [[PATCH.index(q) for q in op["locus"]] for op in sent],
            "the same local qubits",
        )


def test_probes_mirror_about_the_center_of_the_job() -> None:
    order = PREDICTION["order"]
    require(
        len(order) == base.MAX_CIRCUITS,
        "one full job",
    )
    require(
        {name for name in order if name.startswith("cal_")} == {*order[:10], *order[-10:]},
        "probes sit at the two ends",
    )
    for n in range(10):
        require(
            order[n].removesuffix("-00") == order[-1 - n].removesuffix("-01"),
            "the ends mirror each other",
        )


def test_a_circuit_without_a_cz_fails_the_exact_check(monkeypatch: pytest.MonkeyPatch) -> None:
    whole = star.source_circuit

    def cut(name: str, kind: str, plus: bool, patch: tuple[str, ...]) -> dict[str, Any]:
        circuit = whole(name, kind, plus, patch)
        first = next(n for n, op in enumerate(circuit["instructions"]) if op["name"] == "cz")
        del circuit["instructions"][first]
        return circuit

    monkeypatch.setattr(star, "source_circuit", cut)
    with pytest.raises(ValueError, match="noiseless circuit reads"):
        star.moved_operand(base.operand_named("s124"), CALIBRATION, PATCH)


def test_the_model_device_reads_no_displacement() -> None:
    counts, ones = device_counts({})
    require(star.decide(counts)["s124"]["verdict"] == "does not recur", "the model device shows no displacement")
    clean = list(sizes(ones).values())
    require(all(size is not None and abs(size) < 1e-3 for size in clean), "the probes of a clean device read zero")


@pytest.mark.parametrize("offset", [0.0, 0.03])
def test_probes_recover_planted_errors_under_a_readout_offset(offset: float) -> None:
    planted = {
        "prx_scale": {PATCH[0]: -0.035, PATCH[1]: -0.02, PATCH[2]: 0.01, PATCH[3]: 0.0},
        "cphase": {pair(0): 0.02},
        "zres": {(pair(3), PATCH[star.CENTER]): 0.05, (pair(1), PATCH[1]): -0.015, (pair(0), PATCH[0]): 0.03},
    }
    read = sizes(probe_counts(planted, offset))
    expected = {
        ("cal_prx", 0): -0.035,
        ("cal_prx", 1): -0.02,
        ("cal_prx", 2): 0.01,
        ("cal_leaf0_c0", 0): 0.03,
        ("cal_leaf0_c1", 0): 0.05,
        ("cal_center3_c0", 0): 0.05,
        ("cal_leaf1_c0", 0): -0.015,
    }
    for key, size in expected.items():
        require(read[key] == pytest.approx(size, abs=0.004), f"{key} reads {read[key]}, planted {size}")


def test_a_probe_beyond_its_amplitude_has_no_size() -> None:
    ones = probe_counts({}, 0.0)
    ones[("cal_prx", 0)] = ((KEPT, KEPT), (0, KEPT))
    require(sizes(ones)[("cal_prx", 0)] is None, "a saturated probe gives no size")


@pytest.mark.parametrize(("shift", "verdict"), [(0.05, "recurs"), (0.027, "unresolved"), (-0.05, "unresolved")])
def test_a_shift_of_the_s124_circuits_moves_the_verdict(shift: float, verdict: str) -> None:
    counts, _ = device_counts({})
    k_plus, n_plus, k_minus, n_minus = counts["s124"]["cplx"]
    counts["s124"]["cplx"] = (k_plus + round(shift * n_plus), n_plus, k_minus, n_minus)
    out = star.decide(counts)["s124"]
    require(out["verdict"] == verdict, f"a shift of {shift} reads {out}")


def test_a_failed_null_or_a_lost_visibility_gives_no_reading() -> None:
    counts, _ = device_counts({})
    k_plus, n_plus, k_minus, n_minus = counts["s808"]["cplx"]
    moved = {**counts, "s808": {**counts["s808"], "cplx": (k_plus + round(0.12 * n_plus), n_plus, k_minus, n_minus)}}
    require(star.decide(moved)["s124"]["verdict"] == "no reading", "a moved null gives no reading")
    flat = (KEPT // 2, KEPT, KEPT // 2, KEPT)
    lost = {**counts, "s124": {"real": flat, "cplx": flat}}
    require(star.decide(lost)["s124"]["verdict"] == "no reading", "a lost visibility gives no reading")
    certain = {"real": (KEPT, KEPT, 0, KEPT), "cplx": (KEPT, KEPT, 0, KEPT)}
    require(star.decide({**counts, "s124": certain})["s124"]["verdict"] == "no reading", "no spread gives no reading")


def test_split_counts_keeps_the_probe_signs_apart_and_refuses_a_wrong_width() -> None:
    names = PREDICTION["order"]
    widths = {
        n: len(
            json.loads((star.CASE_DIR / f"circuits/{n}.json").read_text(encoding="utf-8"))["instructions"][-1]["locus"]
        )
        for n in names
    }
    measurements = [{"m": np.eye(widths[n], dtype=int).tolist()} for n in names]
    _, ones, kept = star.split_counts(names, measurements, PREDICTION)
    require(
        ones[("cal_prx", 3)] == ((1, 4), (1, 4)) and ones[("cal_leaf0_c0", 0)] == ((1, 2), (1, 2)),
        "ones and shots of both copies",
    )
    require(
        kept == sum(widths.values()),
        "every kept shot is counted",
    )
    measurements[0] = {"m": [[0, 1]]}
    with pytest.raises(star.iqm_records.RecordError, match="not 4 bits"):
        star.split_counts(names, measurements, PREDICTION)


@pytest.mark.audit
def test_the_retained_run_replays_to_its_analysis() -> None:
    text = json.dumps(star.analyze_run(RUN), indent=1, sort_keys=True) + "\n"
    require(text == (RUN / "analysis.json").read_text(encoding="utf-8"), "the analysis of the retained run")
