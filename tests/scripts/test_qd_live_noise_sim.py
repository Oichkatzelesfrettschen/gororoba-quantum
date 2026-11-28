"""Bounded fixtures for the live-figure noisy simulation of Belenos runs (qd_live_noise_sim)."""

from __future__ import annotations

import json
import pickle
from pathlib import Path
from typing import Any

import pytest
import qd_live_noise_sim as sim
import qd_native_circuit as native

PERFS = {
    "Clock (MHz)": 4.94,
    "Dark counts (detection/s)": [0.0] * 24,
    "HOM (%)": 58.3,
    "Transmission per mode (%)": {"t_in": [0.0] * 24, "t_out": [100.0] * 24},
    "Transmittance (%)": 2.69,
    "g2 (%)": 1.1,
}


def test_perfs_reader_accepts_catalogue_submission_and_bare_perfs(tmp_path: Path) -> None:
    shapes = {
        "catalogue": {"processors": {sim.CHIP: {"perfs": PERFS}}},
        "submission": {"perfs_at_plan": PERFS},
        "bare": {"perfs": PERFS},
    }
    figures = []
    for name, body in shapes.items():
        path = tmp_path / f"{name}.json"
        path.write_text(json.dumps(body), encoding="utf-8")
        figures.append(sim.read_perfs(path))
    if figures[0] != figures[1] or figures[1] != figures[2]:
        raise AssertionError(figures)
    if figures[0].hom != pytest.approx(0.583) or figures[0].g2 != pytest.approx(0.011):
        raise AssertionError(figures[0])
    if figures[0].transmittance != pytest.approx(0.0269):
        raise AssertionError(figures[0])


def test_perfs_reader_rejects_a_record_without_transmittance(tmp_path: Path) -> None:
    broken = {key: value for key, value in PERFS.items() if key != "Transmittance (%)"}
    path = tmp_path / "broken.json"
    path.write_text(json.dumps({"perfs": broken}), encoding="utf-8")
    with pytest.raises(sim.SimError, match="Transmittance"):
        sim.read_perfs(path)


def test_a_larger_g2_lowers_in_block_and_raises_multi_click_mass() -> None:
    low = sim.one_click_distribution(
        "|1,0>", sim.beam_splitter_text(), {"hom": 1.0, "g2": 0.0, "transmittance": 0.1}, None
    )
    high = sim.one_click_distribution(
        "|1,0>", sim.beam_splitter_text(), {"hom": 1.0, "g2": 0.2, "transmittance": 0.1}, None
    )
    if not high["multi"] > low["multi"] == 0.0 or abs(sum(low["p"]) - 1.0) > 1e-9:
        raise AssertionError((low, high))


def test_a_served_circuit_with_a_symbolic_expression_is_refused_before_any_evaluation() -> None:
    from perceval import PS, Circuit, P
    from perceval.serialization import serialize

    text = str(serialize(Circuit(2).add(0, PS(P("a") * 2 + 1))))
    with pytest.raises(native.NativeCircuitError, match="symbolic"):
        sim.one_click_distribution("|1,0>", text, None, None)


def test_perfs_reader_rejects_a_record_without_the_per_mode_transmission(tmp_path: Path) -> None:
    for broken in (
        {k: v for k, v in PERFS.items() if k != "Transmission per mode (%)"},
        {**PERFS, "Transmission per mode (%)": {"t_in": [0.0] * 24}},
    ):
        path = tmp_path / "broken.json"
        path.write_text(json.dumps({"perfs": broken}), encoding="utf-8")
        with pytest.raises(sim.SimError, match="Transmission|t_out"):
            sim.read_perfs(path)


def test_noise_parameters_carry_the_figures_as_the_noise_model_fields() -> None:
    perfs = sim.Perfs(0.583, 0.011, 0.0269, 4.94, (100.0,) * sim.MODES, (0.0,) * sim.MODES)
    if sim.noise_parameters(perfs) != {"g2": 0.011, "indistinguishability": 0.583, "transmittance": 0.0269}:
        raise AssertionError(sim.noise_parameters(perfs))


def test_the_ideal_arm_splits_one_photon_evenly_and_a_noisy_arm_keeps_the_split_symmetric() -> None:
    perfs = sim.Perfs(0.9, 0.0, 0.5, 4.94, (100.0,) * sim.MODES, (0.0,) * sim.MODES)
    bs = sim.beam_splitter_text()
    ideal = sim.simulate_arm("ideal", bs, "|1,0>", perfs)
    noisy = sim.simulate_arm("noise", bs, "|1,0>", perfs)
    if abs(ideal["p"][0] - 0.5) > 1e-9 or abs(noisy["p"][0] - noisy["p"][1]) > 1e-9:
        raise AssertionError((ideal, noisy))


def test_dark_clicks_add_expected_counts_and_total_in_proportion_to_the_pulses() -> None:
    perfs = sim.Perfs(1.0, 0.0, 1.0, 1.0, (1.0,) * sim.MODES, (10.0,) * sim.MODES)
    distribution = {"p": [0.5, 0.5], "multi": 0.0, "global_perf": 1.0}
    quiet, quiet_total = sim.expected_counts(distribution, 1000, 0.01, perfs, False)
    dark, dark_total = sim.expected_counts(distribution, 1000, 0.01, perfs, True)
    if quiet != [500, 500] or quiet_total != 1000 or dark_total <= quiet_total or dark[0] <= quiet[0]:
        raise AssertionError((quiet, dark, dark_total))
    # 1000 samples / 0.01 = 1e5 pulses, so 10 / s x 1e5 / 1e6 = 1 extra click per mode.
    if dark != [501, 501]:
        raise AssertionError(dark)


def test_an_entry_reading_covers_every_arm_and_the_reference_input(monkeypatch: pytest.MonkeyPatch) -> None:
    """read_entry runs in a pool worker, so the item pickles and the reading carries every arm."""

    def fake_cell(counts: list[int], total: int, *rest: Any) -> dict[str, Any]:
        return {key: float(total) for key in sim.KEEP}

    def source_mode(text: str) -> int:
        return text.rsplit("|", 1)[1].rstrip(">").split(",").index("1")

    monkeypatch.setattr(sim.mesh_lib, "decode", lambda text: [])
    monkeypatch.setattr(sim.mesh_lib, "run_architecture", lambda elements: [])
    monkeypatch.setattr(sim.mesh_lib, "mesh_phases", lambda arch, elements: [])
    monkeypatch.setattr(sim.cone_lib, "source_mode", source_mode)
    monkeypatch.setattr(sim.cone_lib, "cell", fake_cell)
    perfs = sim.Perfs(1.0, 0.0, 1.0, 1.0, (1.0,) * sim.MODES, (10.0,) * sim.MODES)
    served = sim.Entry(0, sim.beam_splitter_text(), "|1,0>", "|0,1>", 1, 1000, 0.01, 0, 2, (0,), sim.ARMS, perfs)
    same = sim.Entry(1, sim.beam_splitter_text(), "|0,1>", "|0,1>", 1, 1000, 0.01, 0, 2, (0,), ("ideal",), perfs)
    for item in (served, same):
        if pickle.loads(pickle.dumps(item)) != item:
            raise AssertionError("the entry does not pickle")
    reading = sim.read_entry(served)
    if set(reading) != set(sim.ARMS) or any(
        set(pair) != {"served_input", "reference_input"} for pair in reading.values()
    ):
        raise AssertionError(reading)
    if (
        reading["noise_dark"]["served_input"]["one_click_samples"]
        <= reading["noise"]["served_input"]["one_click_samples"]
    ):
        raise AssertionError(reading)
    if sim.read_entry(same)["ideal"]["reference_input"] != sim.read_entry(same)["ideal"]["served_input"]:
        raise AssertionError("an entry on the reference mode reads one input")
