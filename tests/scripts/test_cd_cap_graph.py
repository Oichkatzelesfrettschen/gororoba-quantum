"""Exact cap-graph and phase checks for the two signed doubling branches."""

from itertools import product

import numpy as np
import pytest
from cd_left_gram_spectrum import left_matrix, table_for
from flint import fmpz_mat


def left(x: np.ndarray) -> np.ndarray:
    return left_matrix(table_for(len(x)), x)


def complex_unit(d: int) -> np.ndarray:
    return left(np.eye(d, dtype=np.int64)[d // 2])


def gram(x: np.ndarray) -> np.ndarray:
    return left(x).T @ left(x)


def check_cap(x: np.ndarray, graph: np.ndarray) -> None:
    d = len(x)
    scale = int(x @ x)
    g = gram(x)
    cap = g - (d // 8) * scale * np.eye(d, dtype=np.int64)
    if np.any(cap @ graph) or fmpz_mat(graph.tolist()).rank() != 4 or fmpz_mat(cap.tolist()).rank() != d - 4:
        raise AssertionError("cap graph")
    if fmpz_mat(g.tolist()).rank() != 4 * (d.bit_length() - 1) - 4:
        raise AssertionError("maximal nullity")
    reflected = graph.copy()
    reflected[d // 2 :] *= -1
    if np.any(g @ reflected) or not np.any(cap @ reflected):
        raise AssertionError("reversed sign")
    rotated = 3 * x + 4 * (complex_unit(d) @ x)
    if not np.array_equal(gram(rotated), 25 * g):
        raise AssertionError("phase")


@pytest.mark.parametrize("signs", list(product((-1, 1), repeat=2)))
def test_cap_graph(signs: tuple[int, int]) -> None:
    basis = np.eye(8, dtype=np.int64)
    a, b = basis[1], basis[2]
    x = np.concatenate((a, b))
    c = basis[4:].T
    graph = np.vstack((c, left(left(a) @ b) @ c))
    check_cap(x, graph)
    for sign in signs:
        j = complex_unit(len(x))
        x = np.concatenate((x, sign * (j @ x)))
        graph = np.vstack((graph, sign * (j @ graph)))
        check_cap(x, graph)


def test_distinct_cap_spaces() -> None:
    basis = np.eye(8, dtype=np.int64)
    u = np.concatenate((basis[1], basis[2]))
    v = np.concatenate((basis[4], basis[7]))
    shift = 2 * int(u @ u) * np.eye(16, dtype=np.int64)
    first, second = gram(u) - shift, gram(v) - shift
    if any(fmpz_mat(m.tolist()).rank() != 12 for m in (first, second)):
        raise AssertionError("lower cap dimensions")
    if fmpz_mat(np.vstack((first, second)).tolist()).rank() == 12:
        raise AssertionError("different quaternion planes")
    x = np.concatenate((u, v))
    if fmpz_mat((gram(x) - 4 * int(x @ x) * np.eye(32, dtype=np.int64)).tolist()).rank() != 32:
        raise AssertionError("distinct cap spaces attain the doubled cap")
