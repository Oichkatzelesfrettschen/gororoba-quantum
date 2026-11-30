"""IQM native-SDK tools: the pure parts of the compile comparison, the offline inversion and the transport capture."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import iqm_native_compile as nc  # noqa: E402
import iqm_rem_offline as rem  # noqa: E402


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def test_measure_of_two_qubits_counts_two_and_splits_into_keys() -> None:
    instructions = [
        {"name": "prx", "locus": ["QB1"], "args": {"angle": 1.0, "phase": 0.0}},
        {"name": "measure", "locus": ["QB2", "QB1"], "args": {"key": "m"}},
    ]
    require(nc.native_counts(instructions) == {"measure": 2, "prx": 1}, "one measure of two qubits counts two")
    split = nc.expand_measures(instructions)
    keys = [i["args"]["key"] for i in split if i["name"] == "measure"]
    require(keys == ["m_2_0_0", "m_2_0_1"], "the measured qubits take bits 0 and 1 of one register in locus order")
    require([i["locus"] for i in split if i["name"] == "measure"] == [["QB2"], ["QB1"]], "one qubit per measure")


def test_inversion_undoes_the_readout_channel() -> None:
    e01, e10 = 0.02, 0.05
    p0 = 0.3
    observed = (1 - e01) * p0 + e10 * (1 - p0)
    require(
        abs(rem.invert_zero_fraction(observed, e01, e10) - p0) < 1e-12, "the inversion returns the true zero fraction"
    )
    with pytest.raises(ValueError, match="no contrast"):
        rem.invert_zero_fraction(0.5, 0.5, 0.5)


def test_difference_of_arms_scales_by_the_contrast_and_a_ratio_does_not_move() -> None:
    e01, e10 = 0.001, 0.02
    plus, minus = 0.9, 0.2
    d_raw = plus - minus
    d_inv = rem.invert_zero_fraction(plus, e01, e10) - rem.invert_zero_fraction(minus, e01, e10)
    require(abs(d_inv * (1 - e01 - e10) - d_raw) < 1e-12, "an arm difference scales by 1 / (1 - e01 - e10)")


def test_readout_rates_prefer_the_heralded_variant() -> None:
    base = "metrics.ssro.measure.constant.QB1"
    metrics = {
        "observations": [
            {"dut_field": f"{base}.error_0_to_1", "value": 0.1},
            {"dut_field": f"{base}.error_1_to_0", "value": 0.2},
            {"dut_field": f"{base}.error_0_to_1:herald=measure.constant", "value": 0.01},
            {"dut_field": f"{base}.error_1_to_0:herald=measure.constant", "value": 0.02},
        ]
    }
    require(rem.readout_rates(metrics, "QB1") == (0.01, 0.02), "the heralded rates win")


def test_transport_capture_self_test() -> None:
    pytest.importorskip("iqm.iqm_client")
    import iqm_transport_capture as tc

    require(tc.self_test() == 0, "the capture self-test passes")


def test_propagated_estimates_keep_ratios_and_unresolved_visibility() -> None:
    # Both arms read (597, 1000, 500, 1000): D = 0.097 each, V = 0.194; the spread is binomial times PHI = 1.54.
    d, variance = 0.097, 1.54 * (0.597 * 0.403 / 1000 + 0.25 / 1000)
    se_v = (2 * variance) ** 0.5
    require(0.194 < 5.0 * se_v, "the observed counts leave the visibility unresolved")
    observed = {
        "d_real": d,
        "d_complex": d,
        "dd": 0.0,
        "se_dd": se_v,
        "visibility": 2 * d,
        "se_visibility": se_v,
        "ratio": None,
        "se_ratio": None,
        "n_c": None,
        "se_n_c": None,
    }
    e01, e10 = 0.001, 0.02
    gap = 1.0 - e01 - e10
    inverted = rem.propagate_rem(observed, e01, e10)
    require(inverted["n_c"] is None, "inversion leaves an unresolved N_c unresolved")
    require(abs(inverted["visibility"] - 2 * d / gap) < 1e-15, "a difference scales by 1 / gap")
    require(abs(inverted["se_visibility"] - se_v / gap) < 1e-15, "a standard error scales by 1 / gap")
    require(
        abs(inverted["visibility"] / inverted["se_visibility"] - 2 * d / se_v) < 1e-12,
        "the resolution z is the same before and after inversion",
    )


def test_propagated_ratio_estimates_are_unchanged() -> None:
    observed = {
        "d_real": 0.2,
        "d_complex": 0.5,
        "dd": 0.3,
        "se_dd": 0.01,
        "visibility": 0.7,
        "se_visibility": 0.01,
        "ratio": 3 / 7,
        "se_ratio": 0.02,
        "n_c": 16 * 0.5 / 0.7,
        "se_n_c": 0.16,
    }
    inverted = rem.propagate_rem(observed, 0.01, 0.03)
    for key in ("ratio", "se_ratio", "n_c", "se_n_c"):
        require(inverted[key] == observed[key], f"{key} keeps its value")
    with pytest.raises(ValueError, match="no contrast"):
        rem.propagate_rem(observed, 0.5, 0.5)


def test_native_compile_rejects_duplicate_circuit_names() -> None:
    entries = [{"file": "a.json"}, {"file": "b.json"}]
    with pytest.raises(ValueError, match="duplicate circuit name"):
        nc.row_keys(entries, ["c0", "c0"])
    require(nc.row_keys(entries, ["c0", "c1"]) == ["c0", "c1"], "distinct names pass")


def test_chunks_cover_the_circuits_in_order_and_hold_at_least_forty() -> None:
    require(nc.chunk_circuits(0, 32) == [], "no circuit gives no chunk, so no backend is built")
    for count in (1, 39, 40, 79, 80, 81, 119, 120, 161, 1000):
        for workers in (1, 2, 3, 32):
            spans = nc.chunk_circuits(count, workers)
            require([i for span in spans for i in span] == list(range(count)), f"{count}/{workers}: order and coverage")
            sizes = [len(span) for span in spans]
            require(max(sizes) - min(sizes) <= 1, f"{count}/{workers}: sizes differ by at most one")
            require(len(spans) <= max(1, workers), f"{count}/{workers}: no more chunks than workers")
            if len(spans) > 1:
                require(min(sizes) >= nc.MIN_CHUNK, f"{count}/{workers}: a pooled chunk holds at least MIN_CHUNK")
    require(len(nc.chunk_circuits(79, 32)) == 1, "below two chunks of forty the run stays serial")
    require([len(s) for s in nc.chunk_circuits(80, 32)] == [40, 40], "the 80-circuit case splits in two chunks of 40")


def test_analysis_modules_load_from_their_own_directories(tmp_path: Path) -> None:
    # The case branch keeps the decision module in gororoba_quantum and the analyzer in scripts.
    (tmp_path / "gororoba_quantum").mkdir()
    (tmp_path / "gororoba_quantum" / "probe_decision_module.py").write_text("VALUE = 7\n", encoding="utf-8")
    module = rem.analysis_module(tmp_path, "gororoba_quantum/probe_decision_module.py")
    require(getattr(module, "VALUE", None) == 7, "the module did not load from its own directory")
    with pytest.raises(FileNotFoundError):
        rem.analysis_module(tmp_path, "scripts/probe_decision_module.py")
