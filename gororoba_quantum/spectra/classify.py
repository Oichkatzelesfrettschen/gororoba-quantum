"""Class layer: the class of the best template fit, or "undecided"."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from functools import partial

import parallel
from spectra import calibration
from spectra.record import Record, vacuum_record
from spectra.redshift import Fit, Template, fit_template

UNDECIDED = "undecided"
T_MARGIN = 9.0  # minimum improvement of the best class over the second


@dataclass(frozen=True)
class Verdict:
    label: str
    reason: str
    best: Fit | None  # None when the label is undecided for lack of any detection
    margin: float

    @property
    def redshift(self) -> calibration.Stated | None:
        """The redshift to report: template offset taken off, with the calibrated error."""
        return None if self.best is None else calibration.stated(self.best)


def best_by_class(record: Record, templates: Sequence[Template]) -> dict[str, Fit]:
    """Best fit of each class; templates are vacuum, so the record is converted first."""
    record = vacuum_record(record)
    best: dict[str, Fit] = {}
    for fit in parallel.ordered_map(partial(fit_template, record), templates, min_items=2):
        if fit.kind not in best or fit.delta > best[fit.kind].delta:
            best[fit.kind] = fit
    return best


def decide(
    best: dict[str, Fit], detect: float | Mapping[str, float] | None = None, margin: float = T_MARGIN
) -> Verdict:
    """The class of the largest improvement, held against the threshold of that class alone.

    `detect` is one threshold a class or one number for all; without it the calibrated ones apply. A best class under
    its own threshold leaves the spectrum undecided, also when the second class passes a lower one."""
    limits = calibration.load().detect if detect is None else detect
    ranked = sorted(best.values(), key=lambda fit: fit.delta, reverse=True)
    top = ranked[0]
    lead = top.delta - (ranked[1].delta if len(ranked) > 1 else 0.0)
    limit = limits[top.kind] if isinstance(limits, Mapping) else limits
    if top.delta < limit:
        return Verdict(UNDECIDED, f"the best class, {top.kind}, improves chi-square by less than {limit}", None, lead)
    if lead < margin:
        return Verdict(UNDECIDED, f"two classes within {margin} in chi-square", top, lead)
    return Verdict(top.kind, "best template fit", top, lead)


def classify(record: Record, templates: Sequence[Template]) -> Verdict:
    return decide(best_by_class(record, templates))
