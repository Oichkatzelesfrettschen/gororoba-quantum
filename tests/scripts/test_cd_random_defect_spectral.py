"""Contracts of the random-element defect record: exact counts, closed forms and the retained record."""

from __future__ import annotations

from fractions import Fraction

import cd_random_defect_spectral as defect
import numpy as np
import pytest


def test_self_test_rejects_a_flipped_sign_entry() -> None:
    defect.self_test()


@pytest.mark.parametrize("dim", [8, 16, 32])
def test_counts_equal_closed_forms(dim: int) -> None:
    table = defect.sign_table(dim)
    if defect.sector_sum(table) != (dim - 2) * (dim - 4) * (dim - 8) // 4:
        raise AssertionError(f"S({dim})")
    if defect.nonassociating_count(table) != (dim - 2) * (dim - 4) * (dim + 6) // 2:
        raise AssertionError(f"N({dim})")


def test_closed_forms_at_sixteen() -> None:
    if (defect.closed_alt(16), defect.closed_assoc(16), defect.closed_norm(16)) != (
        Fraction(7, 24),
        Fraction(231, 128),
        Fraction(7, 216),
    ):
        raise AssertionError("closed forms at D = 16 changed")


def test_retained_record_carries_every_dimension() -> None:
    import json

    record = json.loads(defect.RECORD.read_text(encoding="utf-8"))
    if [row["dim"] for row in record["samples"]] != list(defect.DIMS):
        raise AssertionError("record dimensions changed")
    for row in record["samples"]:
        for verdict in row["verdict"].values():
            if "z" in verdict and abs(verdict["z"]) > defect.Z_LIMIT:
                raise AssertionError(f"retained z outside the limit at {row['dim']}")
            if "z" not in verdict and not (verdict["exact"] == "0" and verdict["control_below_tol"]):
                raise AssertionError(f"a zero control without its tolerance verdict at {row['dim']}")


# An element of A_6 reached by the largest-product probe whose L_a has its top singular value 2 sqrt(2) with high
# multiplicity; np.linalg.svd raises "SVD did not converge" on left_matrix(table, a) under scipy-openblas 0.3.34 on
# x86-64 (measured).
GESDD_FAILURE_A = [
    "0x0.0p+0",
    "-0x1.b678790ca904ep-4",
    "0x1.66b1c61dde456p-3",
    "-0x1.0ff1b5d35c1bdp-4",
    "0x1.5784cbb6f630ep-3",
    "0x1.541bfc29def2cp-3",
    "-0x1.a60e449671c56p-7",
    "0x1.33bb2fae6a5ffp-3",
    "0x1.697a657e353c0p-32",
    "-0x1.f5608a9230f1cp-4",
    "-0x1.81209e9859d2ep-8",
    "0x1.df09192fc4479p-5",
    "-0x1.7b00e5f587bf3p-5",
    "0x1.19069a3d7022dp-5",
    "-0x1.41a4291a5e002p-2",
    "-0x1.155873059e313p-4",
    "-0x1.0000000000000p-51",
    "0x1.f5608aba4e035p-4",
    "0x1.81209f3c81c11p-8",
    "-0x1.df0918ea72368p-5",
    "0x1.7b00e5e14f3bbp-5",
    "-0x1.19069a218c26dp-5",
    "0x1.41a4291755b31p-2",
    "0x1.1558732062b6ep-4",
    "0x1.9b6c1159eed67p-34",
    "-0x1.b678791bac167p-4",
    "0x1.66b1c63396be2p-3",
    "-0x1.0ff1b5b408984p-4",
    "0x1.5784cbb464926p-3",
    "0x1.541bfc2109544p-3",
    "-0x1.a60e4424a56bdp-7",
    "0x1.33bb2fa3e9901p-3",
    "-0x1.f440a32446509p-54",
    "-0x1.f5608aba4e03bp-4",
    "-0x1.81209f3c81c44p-8",
    "0x1.df0918ea7235bp-5",
    "-0x1.7b00e5e14f3bcp-5",
    "0x1.19069a218c271p-5",
    "-0x1.41a4291755b2fp-2",
    "-0x1.1558732062b6fp-4",
    "-0x1.9b6c1d1d1be8dp-34",
    "0x1.b678791bac16cp-4",
    "-0x1.66b1c63396be1p-3",
    "0x1.0ff1b5b408984p-4",
    "-0x1.5784cbb46492ap-3",
    "-0x1.541bfc2109542p-3",
    "0x1.a60e4424a56afp-7",
    "-0x1.33bb2fa3e9900p-3",
    "-0x1.33799bd307bfap-53",
    "-0x1.b678790ca9052p-4",
    "0x1.66b1c61dde459p-3",
    "-0x1.0ff1b5d35c1c0p-4",
    "0x1.5784cbb6f6311p-3",
    "0x1.541bfc29def2dp-3",
    "-0x1.a60e449671c4fp-7",
    "0x1.33bb2fae6a5ffp-3",
    "0x1.697a61492e588p-32",
    "-0x1.f5608a9230f1ep-4",
    "-0x1.81209e9859d8cp-8",
    "0x1.df09192fc448cp-5",
    "-0x1.7b00e5f587bf4p-5",
    "0x1.19069a3d70233p-5",
    "-0x1.41a4291a5e004p-2",
    "-0x1.155873059e313p-4",
]


def test_top_singular_on_a_degenerate_left_matrix() -> None:
    table = defect.sign_table(64)
    a = np.array([float.fromhex(h) for h in GESDD_FAILURE_A])
    matrix = defect.left_matrix(table, a)
    value, vector = defect.top_singular(matrix)
    if abs(value - 2 * np.sqrt(2)) > 1e-12:
        raise AssertionError(f"top singular value {value}")
    if abs(float(np.linalg.norm(matrix @ vector)) - value) > 1e-12 or abs(float(np.linalg.norm(vector)) - 1.0) > 1e-12:
        raise AssertionError("top right singular vector")


def test_top_singular_matches_svd_on_a_generic_matrix() -> None:
    matrix = defect.left_matrix(
        defect.sign_table(32), np.linspace(-1.0, 1.0, 32) / np.linalg.norm(np.linspace(-1.0, 1.0, 32))
    )
    value, vector = defect.top_singular(matrix)
    if abs(value - float(np.linalg.svd(matrix, compute_uv=False)[0])) > 1e-12:
        raise AssertionError("top singular value differs from np.linalg.svd")
    if abs(float(np.linalg.norm(matrix @ vector)) - value) > 1e-12:
        raise AssertionError("top right singular vector")
