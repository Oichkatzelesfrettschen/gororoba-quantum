"""T7: associating basis units of a pair against the aligned-pair defect, at one level dimension M.

For nonzero distinct a, b < M, count x < M with (e_a e_x) e_b = e_a (e_x e_b) and compare with 4 + d_M(a, b).
Usage: python3 t7_associator.py QUANTUM_ROOT M [--transpose | --flip35 | --twist]
--twist applies the basis sign change e_i -> -e_i for i in {3, 5, 6, 9, 12}:
s(a, b) -> eps_a eps_b eps_(a xor b) s(a, b).
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(sys.argv[1]) / "gororoba_quantum"))
from cd_core import cd_sign  # noqa: E402


def main() -> int:
    m = int(sys.argv[2])
    s = np.array([[cd_sign(m, p, q) for q in range(m)] for p in range(m)], dtype=np.int8)
    if "--transpose" in sys.argv:
        s = np.ascontiguousarray(s.T)
    if "--flip35" in sys.argv:
        s[3, 5] = -s[3, 5]
    if "--twist" in sys.argv:
        eps = np.ones(m, dtype=np.int8)
        eps[[i for i in (3, 5, 6, 9, 12) if i < m]] = -1
        idx = np.arange(m)
        s = eps[:, None] * eps[None, :] * eps[np.bitwise_xor.outer(idx, idx)] * s
    x = np.arange(m)
    bad = checked = 0
    for a in range(1, m):
        b = np.arange(1, m)
        b = b[b != a]
        ax = a ^ x
        left = s[a, x][None, :] * s[ax[None, :], b[:, None]]
        xb = x[None, :] ^ b[:, None]
        right = s[x[None, :], b[:, None]] * s[a, xb]
        assoc = (left == right).sum(axis=1)
        r = x
        ra, rb = r[None, :] ^ a, r[None, :] ^ b[:, None]
        c = s[a, ra] * s[b[:, None], ra] + s[b[:, None], rb] * s[a, rb]
        defect = np.count_nonzero(c, axis=1)
        miss = assoc != 4 + defect
        bad += int(miss.sum())
        checked += len(b)
        if miss.any() and bad <= 3:
            k = int(np.argmax(miss))
            print(f"MISMATCH M {m} a {a} b {int(b[k])}: associating {int(assoc[k])}, 4 + d = {4 + int(defect[k])}")
    print(f"M {m}: pairs {checked}, mismatches {bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
