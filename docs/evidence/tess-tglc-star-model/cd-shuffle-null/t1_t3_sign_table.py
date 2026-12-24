"""T1 and T3: the Cayley-Dickson sign matrix is Hadamard for dims 2 to 256, and pair signs cancel a static residual."""

import sys

import numpy as np

sys.path.insert(0, sys.argv[1])
from cd_core import cd_sign  # noqa: E402


def main() -> None:
    for k in range(1, 9):
        d = 1 << k
        m = np.array([[cd_sign(d, p, q) for q in range(d)] for p in range(d)], dtype=np.int64)
        hadamard = np.array_equal(m @ m.T, d * np.eye(d, dtype=np.int64))
        balanced = bool(np.all(m[1:].sum(axis=1) == 0))
        print(f"T1 dim {d}: Hadamard {hadamard}, rows p != 0 balanced {balanced}")
    for n, d in ((189, 256), (140, 256), (128, 128)):
        worst = 0.0
        for p in range(1, d):
            live = [q for q in range(n) if (p ^ q) < n]
            pairs_opposite = all(cd_sign(d, p, q) == -cd_sign(d, p, p ^ q) for q in live)
            if not pairs_opposite:
                raise SystemExit(f"pair signs not opposite at p = {p}")
            if live:
                worst = max(worst, abs(sum(cd_sign(d, p, q) for q in live)) / len(live))
        print(f"T3 {n} bins in dim {d}: pairs opposite for every unit; largest constant-source leakage {worst}")


if __name__ == "__main__":
    main()
