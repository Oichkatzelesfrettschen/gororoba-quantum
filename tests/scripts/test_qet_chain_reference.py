"""Contracts of the free-fermion chain reference: exact structure, dense agreement, controls and the retained record."""

from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest
import qet_chain_reference as chain_reference
import qet_two_qubit_reference as two_qubit
from threadpoolctl import threadpool_limits

ROOT = Path(__file__).resolve().parents[2]
RECORD = ROOT / "docs/evidence/qet-chain-reference/record.json"
SCRIPT = ROOT / "scripts/qet_chain_reference.py"

# Each row edits one expression of the script source; the self-test must then raise ValueError (the command exits 1).
SOURCE_EDITS = (
    ("Pfaffian pivot sign dropped", "                value = -value\n", "                value = +value\n"),
    (
        "feedback angle sign flipped",
        "phi_plus, phi_minus = math.atan2(-plus[2], -plus[1]), math.atan2(-minus[2], -minus[1])",
        "phi_plus, phi_minus = math.atan2(plus[2], -plus[1]), math.atan2(minus[2], -minus[1])",
    ),
    (
        "ground energy offset",
        "constant = 0.5 * float(singular.sum())\n",
        "constant = 0.5 * float(singular.sum()) + 1e-6\n",
    ),
    ("A_ab sign", "a_ab = plus[2] - minus[2]", "a_ab = plus[2] + minus[2]"),
    ("C_b sign", "c_b = -(plus[1] + minus[1])", "c_b = plus[1] + minus[1]"),
    (
        "hopping coefficient of M",
        "m[np.arange(1, n), np.arange(n - 1)] = 4 * k",
        "m[np.arange(1, n), np.arange(n - 1)] = 2 * k",
    ),
    ("field coefficient of M", "m[np.arange(n), np.arange(n)] = 2 * h", "m[np.arange(n), np.arange(n)] = 3 * h"),
    (
        "orientation correction disabled",
        "if orient and chain.expect(parity_string(n)) < 0:",
        "if False and chain.expect(parity_string(n)) < 0:",
    ),
    ("Z string i-power", "return 3, (2 * site, 2 * site + 1)", "return 1, (2 * site, 2 * site + 1)"),
    (
        "inversion count drops the smallest right index",
        "inversions = sum(len(a) - bisect_right(a, y) for y in b) if signed else 0",
        "inversions = sum(len(a) - bisect_right(a, y) for y in b[1:]) if signed else 0",
    ),
    (
        "inversion count counts ties",
        "len(a) - bisect_right(a, y)",
        'len(a) - __import__("bisect").bisect_left(a, y)',
    ),
)


def phase_chain(n: int, g: float) -> chain_reference.Chain:
    return chain_reference.ground_chain(n, 1.0, chain_reference.coupling(g))


def test_pfaffian_elimination_matches_the_definition_and_a_dropped_pivot_sign_fails() -> None:
    if not chain_reference.check_pfaffian():
        raise AssertionError("the Pfaffian departs from its first-row expansion")
    with chain_reference.patched("pfaffian", lambda m: chain_reference._pfaffian(m, False)):
        if chain_reference.check_pfaffian():
            raise AssertionError("a Pfaffian without its pivot sign passed the fixtures")


def test_majorana_map_reproduces_every_pauli_string_on_three_qubits() -> None:
    if not chain_reference.check_majorana_map():
        raise AssertionError("a Pauli string differs from its Majorana monomial")
    with chain_reference.patched("majorana_multiply", lambda x, y: chain_reference._majorana_multiply(x, y, False)):
        if chain_reference.check_majorana_map():
            raise AssertionError("Majorana products without anticommutation signs passed")


@pytest.mark.parametrize("coupling", chain_reference.TWO_QUBIT_COUPLINGS)
def test_two_sites_reproduce_the_two_qubit_script(coupling: float) -> None:
    reference = two_qubit.protocol(1.0, coupling)
    chain = chain_reference.ground_chain(2, 1.0, coupling)
    for a, b in ((0, 1), (1, 0)):
        row = chain_reference.pair_row(chain, a, b)
        for key, expected in (
            ("E_A", reference["injected"]),
            ("E_B", reference["extracted"]),
            ("total_after", reference["total_after"]),
        ):
            if abs(row[key] - expected) > 1e-12:
                raise AssertionError(f"k = {coupling}, pair {(a, b)}: {key} {row[key]} against {expected}")


@pytest.mark.parametrize("g", [g for _, g in chain_reference.PHASES])
def test_free_fermions_match_dense_diagonalization_at_eight_sites(g: float) -> None:
    summary = chain_reference.dense_item((8, 1.0, chain_reference.coupling(g), True))
    worst = summary["max_abs_difference"]
    for key in ("E_A", "total", "E_B", "C_b", "A_ab", "constant"):
        if worst[key] > 1e-10:
            raise AssertionError(f"g = {g}: {key} differs by {worst[key]}")
    if summary["pairs"] != 56:
        raise AssertionError("every ordered pair of eight sites is compared")


@pytest.mark.parametrize("g", [g for _, g in chain_reference.PHASES])
def test_closed_forms_and_controls_hold_for_every_pair(g: float) -> None:
    chain = phase_chain(12, g)
    rows = [chain_reference.pair_row(chain, a, b) for a in range(12) for b in range(12) if a != b]
    summary = chain_reference.all_pairs_summary(rows)
    for key in (
        "max_abs_E_B_minus_closed",
        "max_abs_A_minus_h_YY",
        "max_abs_C_minus_closed",
        "max_abs_E_A_minus_h_Z",
        "max_abs_wrong_sign_rise_minus_closed",
        "max_abs_no_communication_minus_closed",
        "max_sinusoid_residual",
    ):
        if summary[key] > 1e-11:
            raise AssertionError(f"g = {g}: {key} = {summary[key]}")
    if (
        summary["passivity_margin_min"] < 0
        or summary["wrong_sign_rise_minus_E_B_min"] <= 0
        or summary["no_communication_max"] > 1e-12
    ):
        raise AssertionError(f"g = {g}: a control failed: {summary}")


def test_product_state_extracts_nothing_and_the_coupled_chain_does() -> None:
    if not chain_reference.check_product_state(0.0) or chain_reference.check_product_state(0.5):
        raise AssertionError("the k = 0 control and its coupled mutant no longer separate")


def test_planted_faults_are_caught() -> None:
    if chain_reference.self_test() != 0:
        raise AssertionError("the self-test failed")


def test_ordered_chain_is_an_even_parity_cat_state_with_zero_energy() -> None:
    chain = phase_chain(64, 0.5)
    if abs(chain.energy()) > 1e-9 or abs(chain.expect(chain_reference.parity_string(64)) - 1) > 1e-9:
        raise AssertionError("the ordered chain left its even-parity ground state")
    if abs(chain.expect(((32, chain_reference.X_LETTER),))) > 1e-12 or chain.expect(((24, 1), (40, 1))) < 0.9:
        raise AssertionError("the cat state loses <X> = 0 or its long-range order")
    gamma = chain.gamma
    if np.abs(gamma @ gamma + np.eye(2 * 64)).max() > 1e-10:
        raise AssertionError("the covariance is not that of a pure Gaussian state")


def test_wrong_orientation_of_the_lowest_mode_is_corrected_and_its_absence_is_caught() -> None:
    if not chain_reference.check_orientation():
        raise AssertionError("the parity correction left the lowest mode reversed")
    if not chain_reference.mutant_caught(lambda: chain_reference.check_orientation(False)):
        raise AssertionError("a reversed lowest mode passed without the correction")


def test_an_empty_blas_list_passes_the_bound_on_darwin_alone() -> None:
    one = [{"library": "openblas", "core": "Zen", "threads": 1}]
    wide = [{"library": "openblas", "core": "Zen", "threads": 3}]
    verdicts = [
        chain_reference.blas_bound_holds([], "darwin"),
        chain_reference.blas_bound_holds([], "linux"),
        chain_reference.blas_bound_holds(one, "linux"),
        chain_reference.blas_bound_holds(wide, "linux"),
        chain_reference.blas_bound_holds(wide, "darwin"),
    ]
    if verdicts != [True, False, True, False, False]:
        raise AssertionError(f"bound verdicts {verdicts}")


def visible_blas_or_skip() -> None:
    """Skip on darwin when threadpoolctl lists no BLAS library (Apple Accelerate); fail on any other platform."""
    if chain_reference.blas_pools():
        return
    if sys.platform == "darwin":
        pytest.skip("threadpoolctl sees no BLAS library on this platform (Apple Accelerate)")
    raise AssertionError(f"threadpoolctl lists no BLAS library on {sys.platform}, where the bound requires one")


def test_blas_bound_holds_whatever_thread_count_the_caller_set() -> None:
    visible_blas_or_skip()
    with threadpool_limits(limits=3, user_api="blas"):
        wide = {pool["threads"] for pool in chain_reference.blas_pools()}
        with chain_reference.single_blas_thread():
            bound = {pool["threads"] for pool in chain_reference.blas_pools()}
        restored = {pool["threads"] for pool in chain_reference.blas_pools()}
    if wide == {1}:
        raise AssertionError("the control could not raise the BLAS thread count")
    if bound != {1} or restored != wide:
        raise AssertionError(f"BLAS threads {sorted(wide)}, bound {sorted(bound)}, restored {sorted(restored)}")


def test_pool_items_run_on_one_blas_thread(monkeypatch: pytest.MonkeyPatch) -> None:
    seen: list[set[int]] = []
    solves: list[set[int]] = []
    row = chain_reference.pair_row
    solve = chain_reference.dense_ground

    def spy(chain: chain_reference.Chain, a: int, b: int) -> dict[str, float]:
        seen.append({pool["threads"] for pool in chain_reference.blas_pools()})
        return row(chain, a, b)

    def solve_spy(n: int, h: float, k: float, full: bool) -> tuple[float, np.ndarray, dict[str, float]]:
        solves.append({pool["threads"] for pool in chain_reference.blas_pools()})
        return solve(n, h, k, full)

    monkeypatch.setattr(chain_reference, "pair_row", spy)
    monkeypatch.setattr(chain_reference, "dense_ground", solve_spy)
    visible_blas_or_skip()
    with threadpool_limits(limits=3, user_api="blas"):
        chain_reference.pairs_item((6, 1.0, chain_reference.coupling(1.0), 0, (1, 2)))
        chain_reference.dense_item((4, 1.0, chain_reference.coupling(1.0), True))
    if len(seen) != 2 + 12 or any(threads != {1} for threads in seen):
        raise AssertionError(f"pair rows ran on BLAS threads {seen}")
    if solves != [{1}]:
        raise AssertionError(f"the dense eigensolve ran on BLAS threads {solves}")


def test_reversed_orientation_control_holds_on_a_library_that_returns_the_opposite_orientation(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    real = np.linalg.svd

    def opposite(matrix: np.ndarray, *args: Any, **kwargs: Any) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        u, singular, vt = real(matrix, *args, **kwargs)
        u[:, -1] = -u[:, -1]
        return u, singular, vt

    monkeypatch.setattr(np.linalg, "svd", opposite)
    if not chain_reference.check_orientation():
        raise AssertionError("the planted orientation fault follows the orientation the SVD returns")


def test_dense_wrong_sign_rise_follows_the_dense_optimum_and_not_the_free_fermion_angles() -> None:
    n, k = 6, chain_reference.coupling(1.0)
    ground, psi, _ = chain_reference.dense_ground(n, 1.0, k, True)
    dense = chain_reference.Dense(n, 1.0, k, -ground)
    own = chain_reference.dense_pair(dense, psi, 1, 3, (0.4, -0.4))
    other = chain_reference.dense_pair(dense, psi, 1, 3, (-1.1, 0.9))
    if own["wrong_sign_rise"] != other["wrong_sign_rise"]:
        raise AssertionError("the dense wrong-sign rise depends on the free-fermion angles")
    if own["total_at_ff_angles"] == other["total_at_ff_angles"]:
        raise AssertionError("the free-fermion angles no longer enter the total-energy comparison")


def test_exponential_and_power_fits_recover_planted_laws() -> None:
    kappa, power = 1.3, 2.5
    rows = [
        {"d": d, "A_ab": 1.0, "E_B_closed": math.exp(0.4 - kappa * d) * d ** (-power), "YY": d ** (-2.25)}
        for d in range(1, 25)
    ]
    fit = chain_reference.fit_rows(rows, (6, 20), "exponential")
    if abs(fit["kappa"] - kappa) > 1e-9 or abs(fit["power"] - power) > 1e-9:
        raise AssertionError(f"exponential fit {fit}")
    if abs(chain_reference.fit_rows(rows, (4, 14), "power", "YY")["exponent"] - 2.25) > 1e-9:
        raise AssertionError("power fit")


@pytest.mark.parametrize(("name", "old", "new"), SOURCE_EDITS, ids=[row[0] for row in SOURCE_EDITS])
def test_source_edit_makes_the_self_test_fail(name: str, old: str, new: str) -> None:
    source = SCRIPT.read_text(encoding="utf-8")
    if source.count(old) != 1:
        raise AssertionError(f"{name}: the edit anchor occurs {source.count(old)} times in the script")
    namespace: dict[str, Any] = {"__name__": "qet_chain_reference_edited", "__file__": str(SCRIPT)}
    exec(compile(source.replace(old, new), str(SCRIPT), "exec"), namespace)  # noqa: S102
    with pytest.raises(ValueError):
        namespace["self_test"]()


@pytest.mark.audit
def test_retained_record_validates_and_names_the_current_script() -> None:
    record = json.loads(RECORD.read_text(encoding="utf-8"))
    chain_reference.validate(record)
    digest = hashlib.sha256((ROOT / "scripts/qet_chain_reference.py").read_bytes()).hexdigest()
    if record["sources"]["qet_chain_reference.py"] != digest:
        raise AssertionError("the retained record was written by another version of the script")


@pytest.mark.audit
@pytest.mark.parametrize("g", [g for _, g in chain_reference.PHASES])
def test_free_fermions_match_dense_diagonalization_at_twelve_sites(g: float) -> None:
    summary = chain_reference.dense_item((12, 1.0, chain_reference.coupling(g), True))
    for key, value in summary["max_abs_difference"].items():
        if key == "angle":
            continue
        if value > 1e-10:
            raise AssertionError(f"g = {g}: {key} differs by {value}")
