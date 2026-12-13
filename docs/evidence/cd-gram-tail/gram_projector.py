"""Compare the Walsh trace, compressed blocks and Lanczos projector with dense controls."""

import argparse
import json
from pathlib import Path

import numpy as np
import quadrature
import witness
from scipy.linalg import eigh, hadamard, svdvals
from walsh import Left, require

base = quadrature.edge.base


def paired(h: int) -> int:
    m = 16
    d = m * h
    x = np.sin(np.arange(d) * np.sqrt(2) + 1) / np.sqrt(d / 2)
    table = base.table_for(d)
    keep = np.arange(d) % m != 0
    full = base.left_matrix(table, x)
    both = full[np.ix_(keep, keep)]
    x[~keep] = 0
    a = base.left_matrix(table, x)[np.ix_(keep, keep)]
    b = both - a
    phase = 1j ** (np.bitwise_count(np.arange(h)) % 4)
    z = hadamard(h) @ (phase[:, None] * x.reshape(h, m))
    low = base.table_for(m)
    for j in range(h):
        require(np.allclose(z[j], z[h - 1 - j].conj(), atol=1e-12, rtol=0), "complement")
    values = np.concatenate([svdvals(base.left_matrix(low, row)[1:, 1:]) for row in z])
    sa = svdvals(a)
    require(np.allclose(sa, np.sort(values)[::-1], atol=1e-10, rtol=0), "block law")
    sb = svdvals(b)
    sf = svdvals(full)
    require(np.isclose(np.sum(sb**2), len(sa) * np.sum(full[0, ~keep] ** 2)), "discarded norm")
    for t in (0.75, 1.0, 1.5, 2.0):
        for eta in (0.125, 0.25, 0.5):
            lost = int((sb > eta).sum())
            count = int((sf > t).sum())
            require(int((sa > t + eta).sum()) - lost <= count <= int((sa > t - eta).sum()) + lost + 2 * h, "threshold")
    return h


def trace() -> int:
    d = 1024
    w = np.bitwise_count(np.arange(d) // 4).astype(np.int64)
    x = np.where((np.arange(d) % 4 == 1) & (w % 2 == 0), 1 - 2 * ((w // 2) % 2), 0)
    left = Left(x)
    a = np.array(base.parallel.ordered_map(left.apply, list(np.eye(d)), min_items=1))
    require(np.array_equal(a, np.rint(a)), "integrality")
    result = float(np.sum((a @ a.T) ** 2))
    require(result == witness.trace_table()[7]["raw"], "Walsh trace")
    return int(result)


def probe() -> dict[str, float | bool]:
    d = 2048
    child = np.random.SeedSequence(quadrature.SEED).spawn(16)[8]
    rng = np.random.default_rng(child)
    x = base.unit(rng, d)
    v = base.unit(rng, d)
    a = base.left_matrix(base.table_for(d), x)
    g = a.T @ a
    lam, u = eigh(g)
    gap = float(np.min(abs(lam - 4)))
    require(gap > 1e-9, "dense resolution")
    dense = float(np.sum((u[:, lam > 4].T @ v) ** 2))
    slq, _, nearest = quadrature.rule(quadrature.run(x, v, 512), x[0])
    diff = abs(slq - dense)
    return dict(dense=dense, gap=gap, slq=slq, nearest_ritz=nearest, difference=diff, held=diff <= 1e-4)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    args = parser.parse_args()
    tests = base.parallel.ordered_map(paired, [2, 4, 8], min_items=1)
    record = dict(splits=tests, raw=trace(), probe=probe())
    raw = (json.dumps(record, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
    if args.check:
        require(raw == args.check.read_bytes(), "replay")
    else:
        args.out.write_bytes(raw)
    print(record)
