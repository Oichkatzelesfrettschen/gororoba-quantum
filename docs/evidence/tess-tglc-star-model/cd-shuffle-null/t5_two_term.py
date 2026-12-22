"""T5: orthogonality of (L_ei + t L_ej) / sqrt 2 against sedenion zero-divisor membership."""

import sys
from itertools import combinations

import numpy as np

sys.path.insert(0, sys.argv[1])
from cd_core import cd_sign, sedenion_zero_divisor_corpus  # noqa: E402


def main() -> None:
    n = 16

    def L(p):
        M = np.zeros((n, n), dtype=np.int64)
        for q in range(n):
            M[p ^ q, q] = cd_sign(n, p, q)
        return M

    Ls = [L(p) for p in range(n)]
    corpus = sedenion_zero_divisor_corpus()
    in_zd = {(i, j) for i, j, *_ in corpus} | {(k, el) for _, _, _, k, el, _ in corpus}
    pairs = list(combinations(range(1, n), 2))
    nonzero = {(i, j) for i, j in pairs if np.any(Ls[i] @ Ls[j].T + Ls[j] @ Ls[i].T)}
    print("corpus rows", len(corpus), "pairs", len(pairs), "C != 0:", len(nonzero), "pairs in corpus:", len(in_zd))
    print("C != 0, not in corpus:", sorted(nonzero - in_zd), "| in corpus, C == 0:", sorted(in_zd - nonzero))
    for t in (1, -1):
        bad = [(i, j) for i, j in pairs if (i, j) in nonzero]
        i, j = bad[0] if bad else (1, 2)
        A = (Ls[i] + t * Ls[j]) / np.sqrt(2)
        ev = np.linalg.eigvalsh(A @ A.T)
        print(f"t={t} example {(i, j)}: eigenvalues of A A^T {sorted(set(np.round(ev, 6)))}")
    low = sorted(nonzero)
    print("pairs with C != 0 by i XOR j:", sorted({i ^ j for i, j in low}))
    print("pairs with C == 0 by i XOR j:", sorted({i ^ j for i, j in set(pairs) - nonzero}))


if __name__ == "__main__":
    main()
