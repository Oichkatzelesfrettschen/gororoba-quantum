"""Leave one CCD out. Compare transferred Gumbel thresholds to observed maxima without pooling boxes."""

import csv
import json

import numpy as np
import selection as s


def diagnose(maxima):
    data = np.asarray(maxima, dtype=float)
    s.require(data.shape == (3, 3, 64) and np.isfinite(data).all(), "incomplete detector grid")
    result = {}
    for i, detector in enumerate(s.FIELDS):
        training = np.delete(data, i, axis=0).transpose(1, 0, 2).reshape(3, 128)
        loc, scale = s.fit(training)
        cut = s.threshold(loc, scale, 64)
        held = data[i]
        standardized = (held - loc[:, None]) / scale[:, None]
        # Estimate exceedance counts under the transferred law at nested tail probabilities.
        tail = -np.expm1(-np.exp(-standardized))
        counts = (held > cut[:, None]).sum(axis=1)
        result[detector] = {
            "median_maximum_cut": cut.tolist(),
            "above_cut": counts.tolist(),
            "different_cores_above_any_cut": int((held > cut[:, None]).any(axis=0).sum()),
            "exceedances_by_nominal_per_core_tail": {
                str(p): (tail <= p).sum(axis=1).tolist() for p in (0.1, 0.05, 0.01, 0.001)
            },
            "top_add_one_empirical_ranks": [
                (1 + int((t >= h.max()).sum())) / 129 for t, h in zip(training, held, strict=True)
            ],
        }
    return dict(
        boxes=list(s.SIZES),
        held_out=result,
        expected_count_at_cut=64 * (1 - 0.5 ** (1 / 64)),
        rank_floor=1 / 129,
        scope="Exploratory CCD transfer. Core locations recur across boxes. "
        "The three folds share training data. Gumbel extrapolation below 1/129 lacks rank resolution.",
    )


def main():
    data = []
    for folder in s.FIELDS.values():
        rows = []
        for size in s.SIZES:
            with (s.ROOT / folder / f"reverse-core-maxima-b{size}.tsv").open() as stream:
                rows.append(s.reversed_maxima(list(csv.DictReader(stream, delimiter="\t"))))
        data.append(rows)
    return diagnose(data)


if __name__ == "__main__":
    print(json.dumps(main(), indent=1, allow_nan=False))
