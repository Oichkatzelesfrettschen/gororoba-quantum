"""Calibration layer: class thresholds, template velocity offsets and the stated redshift error.

`calibration.json` is written by docs/evidence/spectra-layers/quasar_pairs.py ship: the thresholds of unflagged_sky.py
hold for sky fibers without the survey's BADSKYFIBER flag, the quasar error is that of quasar_pairs.py, and the rest
comes from sky_and_repeats.py there. An offset is the measured minus
the reference velocity, so the stated redshift is the measured one with the offset taken off.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

import numpy as np

from spectra.record import C_KMS
from spectra.redshift import Fit

PATH = Path(__file__).with_name("calibration.json")


@dataclass(frozen=True)
class Calibration:
    detect: dict[str, float]  # least chi-square improvement of each class
    offsets: dict[str, tuple[float, float]]  # template: velocity offset and its error, km/s
    unmeasured: dict[str, float]  # class: error added for a template without a measured offset, km/s
    scale: dict[str, float]  # class: factor on the statistical error
    floor: dict[str, float]  # class: error added in quadrature, km/s
    mismatch: dict[str, float] = field(default_factory=dict)  # class: scatter of an object against its template, km/s


@dataclass(frozen=True)
class Stated:
    """A redshift with its offset taken off. `random` differs between two spectra of one object; `common` does not
    when one template fits both."""

    z: float
    random: float  # km/s
    common: float  # km/s

    @property
    def velocity_error(self) -> float:
        return float(np.hypot(self.random, self.common))

    @property
    def z_error(self) -> float:
        return (1 + self.z) * self.velocity_error / C_KMS


def parse(record: dict) -> Calibration:
    offsets = {name: (row["kms"], row["error_kms"]) for name, row in record["offsets"].items()}
    return Calibration(
        record["detect"],
        offsets,
        record["unmeasured_kms"],
        record["scale"],
        record["floor_kms"],
        record.get("mismatch_kms", {}),
    )


@lru_cache(maxsize=1)
def load() -> Calibration:
    return parse(json.loads(PATH.read_text(encoding="utf-8")))


def stated(fit: Fit, calibration: Calibration | None = None) -> Stated:
    """The redshift and error to report for a fit; the error is NaN where the scan gives none."""
    used = calibration or load()
    offset, common = used.offsets.get(fit.template, (0.0, used.unmeasured[fit.kind]))
    statistical = C_KMS * fit.z_error / (1 + fit.z)
    random = float(np.hypot(used.scale[fit.kind] * statistical, used.floor[fit.kind]))
    shared = float(np.hypot(common, used.mismatch.get(fit.kind, 0.0)))
    return Stated((1 + fit.z) / (1 + offset / C_KMS) - 1, random, shared)


def pair_difference(
    first: Fit, second: Fit, reference: float, calibration: Calibration | None = None
) -> tuple[float, float]:
    """Velocity difference of two spectra of one object and its combined stated error, km/s.

    One template carries one offset, so its error cancels in the difference; that of two templates does not."""
    a, b = stated(first, calibration), stated(second, calibration)
    parts = [a.random, b.random] + ([a.common, b.common] if first.template != second.template else [])
    return C_KMS * (a.z - b.z) / (1 + reference), float(np.sqrt(np.sum(np.square(parts))))
