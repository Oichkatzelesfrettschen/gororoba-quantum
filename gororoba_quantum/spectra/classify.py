"""Class layer: the class of the best template fit, or "undecided"."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from functools import partial

import parallel
from spectra.record import Record, vacuum_record
from spectra.redshift import Fit, Template, fit_template

UNDECIDED = "undecided"
T_DETECT = 24.0  # minimum chi-square improvement: 5 of 1000 development noise spectra are classified (calibration.json)
T_MARGIN = 9.0  # minimum improvement of the best class over the second


@dataclass(frozen=True)
class Verdict:
    label: str
    reason: str
    best: Fit | None  # None when the label is undecided for lack of any detection
    margin: float


def best_by_class(record: Record, templates: Sequence[Template]) -> dict[str, Fit]:
    """Best fit of each class; templates are vacuum, so the record is converted first."""
    record = vacuum_record(record)
    best: dict[str, Fit] = {}
    for fit in parallel.ordered_map(partial(fit_template, record), templates, min_items=2):
        if fit.kind not in best or fit.delta > best[fit.kind].delta:
            best[fit.kind] = fit
    return best


def decide(best: dict[str, Fit], detect: float = T_DETECT, margin: float = T_MARGIN) -> Verdict:
    ranked = sorted(best.values(), key=lambda fit: fit.delta, reverse=True)
    top = ranked[0]
    lead = top.delta - (ranked[1].delta if len(ranked) > 1 else 0.0)
    if top.delta < detect:
        return Verdict(UNDECIDED, f"no template improves chi-square by {detect}", None, lead)
    if lead < margin:
        return Verdict(UNDECIDED, f"two classes within {margin} in chi-square", top, lead)
    return Verdict(top.kind, "best template fit", top, lead)


def classify(record: Record, templates: Sequence[Template]) -> Verdict:
    return decide(best_by_class(record, templates))
