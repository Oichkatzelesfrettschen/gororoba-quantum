"""Compare the gradient difference between filters with a fixed sky offset and a zenith term by held-out season."""

import json
from pathlib import Path

import numpy as np


def compare(rows):
    pairs = {}
    for y, t, band, _, _, w, e, n, slope in rows:
        if slope is not None and w > 0:
            pairs.setdefault((y, t), {})[band] = (np.array(slope), w, np.array([e, n]))
    samples = []
    for (y, _), bands in pairs.items():
        if "zg" in bands and "zr" in bands:
            g, gw, gz = bands["zg"]
            r, rw, rz = bands["zr"]
            samples.append((int(y), g - r, 1 / (1 / gw + 1 / rw), (gz + rz) / 2))
    if len({item[0] for item in samples}) < 3:
        raise ValueError("need paired observations in three seasons")
    year, grad, weight, zenith = map(np.array, zip(*samples, strict=True))
    folds = []
    for y in np.unique(year):
        train = year != y
        test = ~train
        w = weight[:, None]
        constant = np.average(grad[train], 0, weights=weight[train])
        power = (w * zenith**2)[train].sum()
        if power <= 0:
            raise ValueError("unidentified zenith coefficient")
        beta = (w * zenith * grad)[train].sum() / power

        def loss(model, w=w, test=test):
            return float((w * (grad - model) ** 2)[test].sum())

        folds.append(
            dict(
                held=int(y),
                pairs=int(test.sum()),
                fixed=loss(constant),
                zenith=loss(beta * zenith),
                zero=loss(0),
                coefficient=float(beta),
            )
        )
    return dict(
        folds=folds,
        totals={k: sum(r[k] for r in folds) for k in ("fixed", "zenith", "zero")},
        scope="Exploratory signed flux gradients in reference units per arcsec. "
        "Weights proxy gradient precision. Seeing, detector rotation and star colors remain unmodeled.",
    )


if __name__ == "__main__":
    print(
        json.dumps(
            compare(json.loads(Path(__file__).with_name("held-seasons.json").read_text())["records"]),
            indent=1,
            allow_nan=False,
        )
    )
