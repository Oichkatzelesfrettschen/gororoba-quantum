"""Frames keep the ideal law and the pulse pattern, hide a Pauli channel and expose a coherent error."""

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
import iqm_a5_pulse_model as model  # noqa: E402
import pauli_frames as frames  # noqa: E402

from gram_decoder import require  # noqa: E402

KEY = ("s124", "cplx", "plus")


def laws(error: float, stochastic: bool) -> list[model.Array]:
    """Outcome laws of the source circuit, its identity frame and four random frames without relaxation."""
    device = model.Device("a5-complex-kernel-garnet")
    device.t1, device.t2 = [1e9] * 4, [1e9] * 4
    if not stochastic:
        device.prx, device.cz, device.readout = [0.0] * 4, dict.fromkeys(model.LEAVES, 0.0), [(0.0, 0.0)] * 4
    source, draws = device.circuits[KEY], np.random.default_rng(1)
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
    device, draws = model.Device("a5-complex-kernel-garnet"), np.random.default_rng(2)
    source = device.circuits[KEY]
    identity = frames.frame(source, device.patch, None)
    for _ in range(3):
        other = frames.frame(source, device.patch, draws)
        require(frames.pulses(other) == frames.pulses(identity), "one pulse pattern")
        require(other != identity, "other phases")
