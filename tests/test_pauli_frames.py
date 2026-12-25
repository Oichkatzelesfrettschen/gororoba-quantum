"""Frames keep the ideal law and the pulse pattern, hide a Pauli channel and expose a coherent error."""

import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import iqm_a5_pulse_model as model  # noqa: E402
import pauli_frames as frames  # noqa: E402
from pauli_frame_plan import grover, kingston_device, retained, star_circuit, verdict  # noqa: E402

from gram_decoder import require  # noqa: E402

KEY = ("s124", "cplx", "plus")


def laws(error: float, stochastic: bool) -> list[model.Array]:
    """Outcome laws of the source circuit, its identity frame and four random frames without relaxation."""
    device = model.Device("a5-complex-kernel-garnet")
    device.t1, device.t2 = [1e9] * 4, [1e9] * 4
    if not stochastic:
        device.prx, device.cz, device.readout = [0.0] * 4, dict.fromkeys(model.LEAVES, 0.0), [(0.0, 0.0)] * 4
    source, draws = device.circuits[KEY], np.random.default_rng(5113)
    x = np.zeros(model.PARAMETERS)
    x[4:7] = error
    out = []
    for circuit in (
        source,
        frames.frame(source, device.patch, None),
        *(frames.frame(source, device.patch, draws) for _ in range(4)),
    ):
        device.circuits[KEY] = circuit
        out.append(device.law(KEY, x, "compiler"))
    return out


def test_every_frame_has_the_ideal_law() -> None:
    first, *rest = laws(0.0, stochastic=False)
    require(max(np.abs(law - first).max() for law in rest) < 1e-9, "the ideal law is kept")


def test_stochastic_errors_do_not_depend_on_the_frame() -> None:
    _, first, *rest = laws(0.0, stochastic=True)
    require(max(np.abs(law - first).max() for law in rest) < 1e-9, "a Pauli channel hides the frame")


def test_a_coherent_error_spreads_over_the_frames() -> None:
    _, *framed = laws(0.03, stochastic=True)
    require(np.std([law[: len(law) // 2].sum() for law in framed]) > 1e-3, "a phase error shows the frame")


def test_all_frames_play_the_same_pulses() -> None:
    device, draws = model.Device("a5-complex-kernel-garnet"), np.random.default_rng(49366)
    source = device.circuits[KEY]
    identity = frames.frame(source, device.patch, None)
    for _ in range(3):
        other = frames.frame(source, device.patch, draws)
        require(frames.pulses(other) == frames.pulses(identity), "one pulse pattern")
        require(other != identity, "other phases")


def test_a_half_turn_keeps_two_quarter_turns() -> None:
    device = model.Device("a5-complex-kernel-garnet")
    framed = frames.frame(device.circuits[KEY], device.patch, np.random.default_rng(3470))
    slots: dict[str, int] = {}
    for name, locus in frames.pulses(framed):
        if name == "prx":
            slots[locus[0]] = slots.get(locus[0], 0) + 1
        else:
            require(all(slots.pop(q, 0) == 2 for q in locus), "two quarter turns stand before every CZ and measurement")
    require(not slots, "no quarter turn is left over")


def test_the_compiled_circuit_plays_more_pulses_than_its_frames() -> None:
    device = model.Device("a5-complex-kernel-garnet")
    device.count_pulses = True
    source = device.circuits[KEY]
    counts = [
        sum(device.pulses(step) for step in circuit if step["name"] == "prx")
        for circuit in (source, frames.frame(source, device.patch, None))
    ]
    require(counts == [142, 124], f"{counts}: a half turn takes two pulses, and a slot of a frame two")


def test_planted_errors_keep_the_norm_and_move_the_law() -> None:
    device = model.Device("a5-complex-kernel-garnet")
    before = device.law(KEY, np.zeros(model.PARAMETERS), "compiler")
    require(np.abs(device.law(KEY, np.zeros(model.PARAMETERS + 4), "compiler") - before).max() < 1e-12, "zero is zero")
    for planted in (slice(model.PARAMETERS, model.PARAMETERS + 3), slice(model.PARAMETERS + 3, model.PARAMETERS + 4)):
        x = np.zeros(model.PARAMETERS + 4)
        x[planted] = 0.05
        after = device.law(KEY, x, "compiler")
        require(abs(after.sum() - 1) < 1e-12 and after.min() > 0, "a law stays a law")
        require(np.abs(after - before).max() > 1e-3, "the planted error moves it")


def table(readings: list[float]) -> model.Array:
    """Selector-zero probabilities (1, row, 4) whose reading 8 + 8 r is the given one, contrast 0.4 in all."""
    rows = []
    for value in readings:
        r = (value - 8) / 8
        c, a = 0.2 * (1 + r), 0.2 * (1 - r)
        rows.append([0.5 - c / 2, 0.5 + c / 2, 0.5 - a / 2, 0.5 + a / 2])
    return np.array([rows])


CELLS = ("quiet", "frame_dependent", "unresolved", "shared", "hidden")
WIDE, STILL = [3.2, 4.8, 3.4, 4.6, 3.6, 4.4, 3.3, 4.7], [4.0, 4.1, 3.9, 4.0, 4.1, 3.9, 4.0, 4.0]


@pytest.mark.parametrize(
    ("compiled", "framed", "name"),
    [
        (5.0, WIDE, "frame_dependent"),
        (3.0, WIDE, "frame_dependent"),
        (5.0, STILL, "unresolved"),
        (5.0, [v + 1 for v in STILL], "shared"),
        (4.0, [v + 1 for v in STILL], "hidden"),
        (3.0, [v + 1 for v in STILL], "hidden"),
        (4.0, STILL, "quiet"),
        (4.2, STILL, "quiet"),
    ],
)
def test_the_verdict_names_the_planted_case(compiled: float, framed: list[float], name: str) -> None:
    found = verdict(table([compiled] * 8), table(framed), 40000, 4.0)
    require([k for k in CELLS if found[k][0]] == [name], f"compiled {compiled} is {name}")


def test_every_run_gets_one_verdict() -> None:
    draws = np.random.default_rng(264)
    copies, framed = (np.clip(table([4.0] * 8) + draws.normal(scale=0.03, size=(500, 8, 4)), 0, 1) for _ in range(2))
    found = verdict(copies, framed, 3600, 4.0)
    require(bool((np.sum([found[k] for k in CELLS], axis=0) == 1).all()), "the cells cover every run once")


def test_the_retained_readings_match_the_merged_analysis() -> None:
    second = retained()["second star, 2026-12-24"]
    require(second["s124"] == {"exact": 4.0, "reading": 4.43, "se": 0.23}, "4.43 +- 0.23 as in the retained case")
    require(second["s808"] == {"exact": 8.0, "reading": 8.41, "se": 0.11}, "8.41 +- 0.11 as in the retained case")


def test_the_star_circuits_read_the_grover_law_on_every_placement() -> None:
    for placement in range(3):
        device = kingston_device(placement)
        require(all(0 < loss < 0.05 for loss in device.cz.values()), "a calibrated CZ loss on every coupler")
        device.t1, device.t2 = [1e9] * 4, [1e9] * 4
        device.prx, device.cz, device.readout = [0.0] * 4, dict.fromkeys(model.LEAVES, 0.0), [(0.0, 0.0)] * 4
        for mark in grover.MARKS:
            source = star_circuit(mark)
            for circuit in (source, frames.frame(source, device.patch, np.random.default_rng(18108))):
                device.circuits[(mark, "", "")] = circuit
                law = device.law((mark, "", ""), np.zeros(model.PARAMETERS), "compiler")
                require(abs(law[grover.outcome(mark)] - grover.ideal_marked(1)) < 1e-9, "the marked probability")
