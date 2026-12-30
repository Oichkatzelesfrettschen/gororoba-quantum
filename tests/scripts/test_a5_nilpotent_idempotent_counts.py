"""Nilpotent and idempotent counts of the Cayley-Dickson algebra over F_p on bounded fixtures."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import a5_nilpotent_idempotent_counts as record
import pytest

RECORD = Path(__file__).resolve().parents[2] / "docs/evidence/a5-nilpotent-idempotent-counts/result.json"


def require(condition: bool) -> None:
    if not condition:
        raise AssertionError


def test_a2_over_f3_counts_match_the_formulas() -> None:
    row = record.run_case(2, 3, False)
    require((row["nil2"], row["nil4"], row["idempotents"]) == (9, 9, 12))
    require((row["identity_failures"], row["predicate_mismatches"]) == (0, 0))


def test_a3_over_f3_counts_match_the_formulas() -> None:
    row = record.run_case(3, 3, False)
    require((row["nil2"], row["idempotents"]) == (729, 756))
    require(row["nil2"] == row["formula_nil2"] and row["idempotents"] == row["formula_idempotents"])


def test_one_negated_sign_breaks_the_identity_and_the_predicate() -> None:
    row = record.run_case(2, 3, True)
    require((row["identity_failures"], row["predicate_mismatches"], row["nil2"]) == (36, 8, 1))


def test_the_complex_numbers_over_f3_lie_outside_the_idempotent_formula() -> None:
    row = record.run_case(1, 3, False)
    require(row["idempotents"] == 0 and row["formula_idempotents"] == 2)


def test_count_check_rejects_one_changed_count() -> None:
    row = record.run_case(2, 3, False)
    record.require_counts(row, "A_2 over F_3")
    row["nil2"] += 1
    with pytest.raises(RuntimeError, match="nilpotent count"):
        record.require_counts(row, "A_2 over F_3")


def test_count_check_rejects_a_count_forged_together_with_its_formula() -> None:
    row = record.run_case(2, 3, False)
    row["nil2"] = row["nil4"] = row["formula_nil2"] = 10
    with pytest.raises(RuntimeError, match="closed forms"):
        record.require_counts(row, "A_2 over F_3")


def _forge(result: dict[str, Any], path: tuple[str | int, ...], value: object) -> None:
    node: Any = result
    for key in path[:-1]:
        node = node[key]
    node[path[-1]] = value


@pytest.mark.parametrize(
    ("path", "value", "match"),
    [
        (("cases", 0, "gammas"), [1, 1], "on a cd_core row"),
        (("controls", 2, "gammas"), [-1], "on a cd_core row"),
        (("cases", 0, "flip"), True, "flipped sign"),
        (("declared_map", "levels"), [1], "declared map"),
        (("parameter_controls", 1, "idempotents"), 12, "parameter control"),
        (("two_term_kernels", 1, "nu_histogram"), {"0": 343, "4": 167, "8": 168, "12": 252}, "histogram"),
        (("two_term_kernels", 1, "odd_prime_rank_mismatches"), {}, "two-term kernels at D = 32"),
    ],
)
def test_validate_accepts_the_record_and_rejects_a_forged_field(
    path: tuple[str | int, ...], value: object, match: str
) -> None:
    result = json.loads(RECORD.read_text(encoding="utf-8"))
    record.validate(result)
    _forge(result, path, value)
    with pytest.raises(RuntimeError, match=match):
        record.validate(result)


def test_validate_rejects_another_schema() -> None:
    with pytest.raises(RuntimeError, match="schema"):
        record.validate({"schema": "a5-nilpotent-idempotent-counts/1"})


def test_parameterized_doubling_equals_cd_core_at_all_minus_one() -> None:
    require(record.declared_map()["mismatches"] == 0)


def test_counts_do_not_depend_on_the_parameters_for_n_at_least_two() -> None:
    for gammas in ((1, -1), (2, 2), (2, 1)):
        row = record.run_case(2, 3, False, gammas)
        require((row["nil2"], row["idempotents"], row["identity_failures"]) == (9, 12, 0))
        require(row["isotropic_lines"] == row["formula_isotropic_lines"] == 16)


def test_the_n_equal_one_count_follows_the_parameter() -> None:
    split = record.run_case(1, 3, False, (1,))
    anisotropic = record.run_case(1, 3, False, (-1,))
    require((split["idempotents"], anisotropic["idempotents"]) == (2, 0))


def test_a_generic_antisymmetric_table_keeps_the_identity_and_the_counts() -> None:
    table = record.generic_tables(record.GENERIC_SEED)[3][0]
    row = record.run_table(3, 3, table)
    require((row["identity_failures"], row["nil2"], row["idempotents"]) == (0, 729, 756))
    require(row["basis_associator_failures"] > 0)
    require(record.run_table(3, 3, record.flipped(table))["identity_failures"] > 0)


def test_the_negated_sign_also_breaks_associativity() -> None:
    require(record.basis_associator_failures(record.cd_table(2)) == 0)
    require(record.basis_associator_failures(record.flipped(record.cd_table(2))) == 10)


def test_two_term_kernels_reduce_modulo_odd_primes_and_halve_modulo_two() -> None:
    row = record.two_term_kernels(16)
    require(row["nu_histogram"] == {"0": 126, "4": 84})
    require((row["gram_failures"], row["sign_dependent_pairs"], row["f2_rank_other_than_half"]) == (0, 0, 0))
    require(not any(row["odd_prime_rank_mismatches"].values()))


def test_rank_helpers_agree_on_a_known_singular_block() -> None:
    m = [[1, 1], [1, 1]]
    require((record.rank_rational(m), record.rank_mod(m, 3), record.rank_mod([[1, 1], [-1, 1]], 2)) == (1, 1, 1))
    require(record.rank_mod([[1, 1], [-1, 1]], 3) == 2)


def test_parameters_enter_in_doubling_order() -> None:
    # e_1^2 = g_1, e_2^2 = g_2 and e_3^2 = -g_1 g_2 for (a, b)(c, d) = (ac + g conj(d) b, da + b conj(c)).
    table = record.parameter_table(2, (2, 5))
    require((table[1][1], table[2][2], table[3][3]) == (2, 5, -10))
    require(record.parameter_table(2, (1, -1)) != record.parameter_table(2, (-1, 1)))


def test_gram_check_rejects_a_failure_of_either_condition_alone() -> None:
    # G = 0 satisfies the polynomial with trace 0; the circulant has trace 2D and Gram eigenvalues 4, 1, 1.
    require(not record.gram_spectrum_holds([[0, 0], [0, 0]]))
    require(not record.gram_spectrum_holds([[1, 1, 0], [0, 1, 1], [1, 0, 1]]))
    require(record.gram_spectrum_holds(record.left_matrix(16, 1, 2, 1)))


def test_the_tables_share_one_parallel_map(monkeypatch: pytest.MonkeyPatch) -> None:
    sizes: list[int] = []

    def ordered_map(function: Any, items: list[Any]) -> list[Any]:
        sizes.append(len(items))
        return [(int(start == 0), int(start == 0), 0, 0, 0) for _, _, start, _ in items]

    monkeypatch.setattr(record.parallel, "ordered_map", ordered_map)
    record.run_enumerations(record.GENERIC_SEED)
    require(len(sizes) == 1 and sizes[0] >= record.parallel.MIN_PARALLEL_ITEMS)


def test_rows_of_a_shared_map_equal_the_rows_of_separate_maps() -> None:
    specs = [(2, 3, record.cd_table(2)), (3, 3, record.cd_table(3)), (2, 5, record.parameter_table(2, (2, 1)))]
    require(record.run_tables(specs) == [record.run_table(*spec) for spec in specs])
