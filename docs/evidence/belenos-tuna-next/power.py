"""Design power of the two next-run candidates, without a random number.

Tuna-17: a normal approximation for the difference of two least-squares slopes against CZ count, a gate arm less a
wait arm, with a fixed offset of each circuit beside the shot noise. Belenos: the distance between two
readings of the dark outputs of one served mesh, from the derivative of its amplitudes with respect to every coupler
angle, for an error that recurs and for one drawn anew.

Usage: python3 docs/evidence/belenos-tuna-next/power.py (--out PATH | --check)
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]

import qd_belenos_mesh as mesh  # noqa: E402

import parallel  # noqa: E402

RECORD = Path(__file__).with_name("result.json")
RUN = ROOT / "results/quandela/runs/2026-12-22T205956Z-qpu_belenos-belenos_input_override-override"

DEPTHS = (0, 1, 2, 4, 8, 16)
SHOTS = 8192
COPIES = 4  # two final states, each run twice
T1_US = 22.9  # median of the characterization of 2026-11-16, docs/notes/quantum_inspire/tuna-17.md
GATE_US = 0.060
P11 = 0.959  # mean P(1|1) of the same record
OFFSETS = (0.015, 0.030)  # assumed scatter of a circuit beside its shot noise
LOSSES = (0.003, 0.007, 0.014, 0.020)  # share a gate, the range of the Garnet records
THRESHOLD = 3.0

ROUGHNESS = 0.060  # rad on every coupler, docs/evidence/quandela/noise-model/README.md
SAMPLES = 10000
STEP = 1e-4


def cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def weights() -> list[float]:
    mean = sum(DEPTHS) / len(DEPTHS)
    total = sum((n - mean) ** 2 for n in DEPTHS)
    return [(n - mean) / total for n in DEPTHS]


def held(n: int) -> float:
    """Reading of 1 after n gate times without a loss at the gate."""
    return P11 * math.exp(-n * GATE_US / T1_US)


def lost(n: int, rate: float, phase: float | None) -> float:
    """Drop of the reading of 1 after n gates: independent losses, or the geometric sum of equal amplitudes."""
    if phase is None:
        return held(n) * (1.0 - (1.0 - rate) ** n)
    half = math.sin(phase / 2.0)
    amplitude = float(n) if abs(half) < 1e-12 else math.sin(n * phase / 2.0) / half
    return held(n) * min(rate * amplitude**2, 0.5)


def standard_error(offset: float, shares: int = COPIES) -> float:
    """Of slope(gate) - slope(wait). The point at zero gates is one circuit in both arms and cancels. `shares` is the
    number of independent offsets in a point: every copy for a batch offset, one a final state for a circuit's own."""
    variance = 0.0
    for n, w in zip(DEPTHS, weights(), strict=True):
        if n:
            p = held(n)
            variance += 2.0 * w**2 * (p * (1.0 - p) / SHOTS / COPIES + offset**2 / shares)
    return math.sqrt(variance)


def power(rate: float, offset: float, coherent: bool, shares: int = COPIES) -> float:
    phases: list[float | None] = [None]
    if coherent:
        phases = [2.0 * math.pi * (k + 0.5) / 720 for k in range(720)]
    error = standard_error(offset, shares)
    total = 0.0
    for phase in phases:
        signal = sum(w * lost(n, rate, phase) for n, w in zip(DEPTHS, weights(), strict=True))
        # Both tails of the rule, so a loss of zero gives the false positive.
        total += cdf(signal / error - THRESHOLD) + cdf(-signal / error - THRESHOLD)
    return total / len(phases)


def tuna() -> dict[str, Any]:
    rows = [
        {
            "loss_per_gate": rate,
            "offset": offset,
            "power_pulsed": f"{power(rate, offset, False):.2f}",
            "power_bare_equal_gates": f"{power(rate, offset, True):.2f}",
            "power_pulsed_offset_fixed_by_circuit": f"{power(rate, offset, False, 2):.2f}",
        }
        for offset in OFFSETS
        for rate in LOSSES
    ]
    return {
        "standard_error_per_gate": {str(o): f"{standard_error(o):.5f}" for o in OFFSETS},
        "false_positive": f"{2 * cdf(-THRESHOLD):.4f}",
        "rows": rows,
    }


def amplitudes(arch: list[Any], source: int, coupler: int = -1, shift: float = 0.0) -> Any:
    """The output amplitudes of one photon, with one coupler angle shifted."""
    psi = np.zeros(mesh.MODES, dtype=complex)
    psi[source] = 1
    index = 0
    for kind, m, p in arch:
        if kind == "bs":
            theta = p[0] + (shift if index == coupler else 0.0)
            index += 1
            c, s = math.cos(theta / 2), math.sin(theta / 2)
            top, bottom = psi[m], psi[m + 1]
            psi[m] = c * top + 1j * s * bottom
            psi[m + 1] = 1j * s * top + c * bottom
        else:
            psi[m] *= np.exp(1j * p)
    return psi


def slope(item: tuple[list[Any], int, int]) -> Any:
    """The derivative of the output amplitudes with respect to one coupler angle."""
    elements, source, k = item
    return (amplitudes(elements, source, k, STEP) - amplitudes(elements, source, k, -STEP)) / (2 * STEP)


def belenos() -> list[dict[str, Any]]:
    """For each distinct served mesh of the retained job: the light its coupler error puts outside the two lit modes,
    to second order, and how far two readings of that pattern lie apart if the error recurs or is drawn anew."""
    entries = json.loads((RUN / "results.json").read_text(encoding="utf-8"))["iterations"]
    meshes: dict[str, int] = {}
    for entry in entries:
        fields = entry["result_fields"]
        found = re.search(r"\|([\d,]+)>", fields["computed_input"])
        if found is None:
            raise SystemExit("power: computed_input holds no occupation")
        meshes[fields["computed_circuit"]] = [int(v) for v in found.group(1).split(",")].index(1)
    rows = []
    for text, source in meshes.items():
        elements = mesh.decode(text)
        ideal = np.abs(amplitudes(elements, source)) ** 2
        dim = [int(k) for k in np.argsort(ideal)[:-2]]
        couplers = sum(1 for kind, _, _ in elements if kind == "bs")
        slopes = parallel.ordered_map(slope, [(elements, source, k) for k in range(couplers)])
        derivative = np.stack(slopes, axis=1)[dim]
        g = ROUGHNESS**2 * derivative @ derivative.conj().T
        h = ROUGHNESS**2 * derivative @ derivative.T
        mean = ideal[dim] + np.real(np.diag(g))
        covariance = np.abs(g) ** 2 + np.abs(h) ** 2
        noise = float(np.sum(mean * (1 - mean))) / SAMPLES
        spread = float(np.trace(covariance))
        rows.append(
            {
                "source_mode": source,
                "light_outside_the_two_brightest_modes": f"{float(mean.sum()):.4f}",
                "rms_distance_if_the_error_recurs": f"{math.sqrt(2 * noise):.4f}",
                "rms_distance_if_drawn_anew": f"{math.sqrt(2 * (spread + noise)):.4f}",
                "standard_error_of_that_light": f"{math.sqrt(float(mean.sum() * (1 - mean.sum())) / SAMPLES):.4f}",
            }
        )
    return rows


def main() -> None:
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    record = {"schema": "belenos-tuna-next-power-v1", "tuna_17": tuna(), "belenos": belenos()}
    text = json.dumps(record, indent=1) + "\n"
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    elif text != RECORD.read_text(encoding="utf-8"):
        raise SystemExit("power: the record differs from the recomputation")


if __name__ == "__main__":
    main()
