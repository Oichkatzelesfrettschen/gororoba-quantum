"""Exact zero-divisor criterion, kernel counts and throughput of Cayley-Dickson combiners on bounded operands."""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import cd_astro_nulling as nulling  # noqa: E402

RECORD = ROOT / "docs/evidence/cd-astro-nulling/result.json"
NAMED_COUNTS = {
    "textbook_two_stage_4_input": (6, 3, 3),
    "pairwise_bracewell_8_input": (4, 0, 0),
    "real_L_e1_e10": (8, 2, 0),
    "complex_L_e1_ie3": (0, 0, 0),
    "real_L_e1_e10_e18_e25_signed": (3, 0, 0),
    "complex_L_e1_ie10_e18_ie25": (14, 7, 4),
}


def require(condition: bool) -> None:
    if not condition:
        raise AssertionError


@pytest.mark.parametrize(("pair", "expected"), [((1, 10), 4), ((1, 9), 0), ((1, 2), 0), ((7, 15), 0), ((3, 12), 4)])
@pytest.mark.parametrize("sign", [1, -1])
def test_two_term_sedenion_nullity_follows_the_criterion(pair: tuple[int, int], expected: int, sign: int) -> None:
    count, criterion = nulling.two_term_row((*pair, sign))
    require(count == expected and criterion == (expected == 4))


def test_every_two_term_sedenion_agrees_with_the_criterion_and_the_mutant_does_not() -> None:
    elements = [(i, j, s) for i in range(1, 16) for j in range(i + 1, 16) for s in (1, -1)]
    rows = [nulling.two_term_row(e) for e in elements]
    require(len(elements) == 210 and sum(1 for n, _ in rows if n == 4) == 84)
    require(all((n == 4) == c and n in (0, 4) for n, c in rows))
    loose = [nulling.two_term_row_no_orthogonality(e) for e in elements]
    require(any((n == 4) != c for n, c in loose))


def test_single_condition_violations_lift_the_sedenion_kernel() -> None:
    row = nulling.point_row(nulling.integer_points(3)[1])
    require(row["all_four"] == (4, True))
    require(all(row[name] == (0, False) for name in nulling.POINT_VARIANTS if name != "all_four"))


def test_gram_spectrum_of_the_two_term_sedenion() -> None:
    vector = [0] * 16
    vector[1] = vector[10] = 1
    real, _ = nulling.left_parts(16, nulling.real_terms(vector))
    gram = nulling.fmpz_mat(real).transpose() * nulling.fmpz_mat(real)
    require(nulling.root_form(nulling.factored_polynomial(gram)) == "x^4 (x - 2)^8 (x - 4)^4")


def test_octonion_gram_identity_holds_and_a_flipped_sign_breaks_it() -> None:
    require(nulling.octonion_residual()[0] == 0)
    flipped = nulling.octonion_residual(
        lambda dim, p, q: (
            -nulling.cd_core.cd_sign(dim, p, q) if (p, q) == (5, 3) else nulling.cd_core.cd_sign(dim, p, q)
        )
    )
    require(flipped[0] > 0)


@pytest.mark.parametrize(("name", "counts"), list(NAMED_COUNTS.items()))
def test_named_combiner_counts(name: str, counts: tuple[int, int, int]) -> None:
    real, imag = nulling.named_combiner(name)
    result = nulling.analyze(real, imag, samples=True)
    require((result["dark"], result["kernels"], result["live"]) == counts)
    require(result["even_part_zero"] and result.get("response_odd_at_samples", True))
    if result["live"]:
        require(result["response_nonzero_at_samples"])


@pytest.mark.parametrize(
    ("operand", "value", "sigma"),
    [("textbook", Fraction(3, 4), 16), ("four_term", Fraction(7, 48), 12), ("best", Fraction(1, 4), 8)],
)
def test_throughput_is_exact_for_the_named_operands(operand: str, value: Fraction, sigma: int) -> None:
    if operand == "textbook":
        real, imag = nulling.textbook_rows()
    elif operand == "four_term":
        real, imag = nulling.named_combiner("complex_L_e1_ie10_e18_ie25")
    else:
        real, imag = nulling.left_parts(32, nulling.operand_terms((2, 10, 18, 26), ("i", "i", "1")))
    require(nulling.throughput(real, imag) == (value, value))
    require(nulling.largest_eigenvalue(real, imag) == (Fraction(sigma), Fraction(sigma)))


def test_an_irrational_eigenvalue_is_enclosed_by_its_minimal_polynomial() -> None:
    item = ((1, 2, 24, 27), ("i", "1", "i"))
    real, imag = nulling.left_parts(32, nulling.operand_terms(*item))
    lower, upper = nulling.largest_eigenvalue(real, imag)
    require(lower < upper and (lower - 6) ** 2 < 20 < (upper - 6) ** 2)
    require(nulling.live_item(item) == (10, 4, 1))


def test_decimal_enclosure_rounds_outward() -> None:
    require(nulling.decimal_bound(Fraction(1, 3), False) == "0.333333333")
    require(nulling.decimal_bound(Fraction(1, 3), True) == "0.333333334")
    require(nulling.bounds_text(Fraction(1, 4), Fraction(1, 4)) == "1/4")


@pytest.mark.parametrize("inputs", [4, 5, 6])
def test_generic_combiner_reaches_the_closure_phase_count(inputs: int) -> None:
    row = nulling.generic_row(inputs)
    require(row["live"] == row["ceiling"] == (inputs - 1) * (inputs - 2) // 2)


def test_a_perturbed_dark_row_changes_the_textbook_counts() -> None:
    real, imag = nulling.textbook_rows()
    real[1][0] += 1
    require(nulling.analyze(real, imag)["dark"] == 5)


def test_four_term_operand_keeps_its_counts_through_the_pool() -> None:
    items = [(c, ts) for c in ((1, 10, 18, 25), (2, 10, 18, 26)) for ts in nulling.LIVE_PATTERNS]
    require(max(nulling.live_item(x)[2] for x in items) > 0)
    require(
        nulling.parallel.ordered_map(nulling.live_item, items, min_items=1) == [nulling.live_item(x) for x in items]
    )
    require(nulling.live_item(((1, 10, 18, 25), ("i", "1", "i"))) == (14, 7, 4))
    require(nulling.live_item(((2, 10, 18, 26), ("i", "i", "1")))[2] == 6)


def test_the_general_sample_is_retained_and_valid() -> None:
    sets = nulling.general_sets()
    require(len(sets) == 770 and len(set(sets)) == 770)


def test_the_retained_record_carries_the_exact_histograms() -> None:
    record = json.loads(RECORD.read_text(encoding="utf-8"))
    require(record["schema"] == nulling.SCHEMA)
    xor = record["search_xor_closed"]
    require(xor["operands"] == 79360 == sum(xor["live_histogram"].values()) and xor["max_live"] == 6)
    require(xor["live_histogram"] == {"0": 70120, "1": 2184, "2": 3780, "3": 672, "4": 1512, "5": 336, "6": 756})
    general = record["search_general_sample"]
    require(general["live_histogram"] == {"0": 49072, "1": 188, "2": 20} and general["operands"] == 49280)
    require(record["sedenion"]["two_term"]["nullity4_elements"] == 84)
    require(record["sedenion"]["two_term"]["criterion_disagreements"] == 0)
    require(record["sedenion"]["a5_two_term_control"]["nullity_histogram"] == {"0": 171, "4": 84, "8": 84, "12": 126})
    require(record["octonion"]["nonzero_residual_entries"] == 0)
    for name, counts in NAMED_COUNTS.items():
        row = record["named_combiners"][name]
        require((row["dark"], row["kernels"], row["live"]) == counts)
    shares = record["throughput_among_live_operands"]
    require(shares["max_rational_throughput"] == "1/4" and shares["maximum_is_rational"] is True)
    ceilings = record["generic_combiner"]["by_inputs"]
    require(all(row["live"] == row["ceiling"] for row in ceilings.values()) and ceilings["32"]["ceiling"] == 465)


def test_the_sparse_path_equals_the_dense_path_and_conjugation_keeps_the_counts() -> None:
    items = [(c, ts) for c in ((1, 10, 18, 25), (2, 10, 18, 26), (1, 2, 24, 27)) for ts in nulling.LIVE_PATTERNS]
    require(max(nulling.xor_item(x)[2] for x in items) > 0)
    require(nulling.xor_item(items[0])[3] is not None)
    for item in items:
        require(nulling.xor_item(item) == nulling.dense_xor_item(item))
        require(nulling.xor_item(nulling.canonical_item(item)) == nulling.xor_item(item))
        conjugate = (item[0], tuple(nulling.CONJUGATE[t] for t in item[1]))
        require(nulling.xor_item(conjugate) == nulling.xor_item(item))


@pytest.mark.audit
def test_the_qrng_sample_is_the_draw_of_its_retained_seed() -> None:
    draw = json.loads((ROOT / nulling.QRNG_DRAW).read_text(encoding="utf-8"))
    require(draw["values"][0] == 55329)
    require(nulling.general_sets(nulling.QRNG_SAMPLE) == nulling.draw_qrng_sample())
    require(
        nulling.sample_text(nulling.draw_qrng_sample(), f"{nulling.QRNG_DRAW}#0") == nulling.QRNG_SAMPLE.read_text()
    )
    require(nulling.qrng_seed_source() == f"{nulling.QRNG_DRAW}#0")


def test_the_retained_record_carries_both_general_samples() -> None:
    record = json.loads(RECORD.read_text(encoding="utf-8"))
    for key in ("search_general_sample", "search_general_sample_qrng"):
        sample = record[key]
        require(sample["operands"] == sum(sample["live_histogram"].values()))
        require(sample["live_operands"] == sample["operands"] - sample["live_histogram"]["0"])
    require(record["search_general_sample_qrng"]["seed_source"] == f"{nulling.QRNG_DRAW}#0")


def test_the_qrng_generator_fixture() -> None:
    draw = json.loads((ROOT / nulling.QRNG_DRAW).read_text(encoding="utf-8"))
    require(draw["values"][0] == 55329)
    sets = nulling.draw_qrng_sample()
    require(len(sets) == 768 and sets[:2] == [(5, 10, 11, 23), (1, 6, 11, 28)])


def test_overlapping_unequal_eigenvalue_enclosures_are_rejected() -> None:
    two, three, one, four = Fraction(2), Fraction(3), Fraction(1), Fraction(4)
    for best, candidate in (((two, three), (one, four)), ((one, four), (two, three)), ((one, three), (two, four))):
        with pytest.raises(ValueError, match="overlap"):
            nulling.larger_bounds(best, candidate)
    require(nulling.larger_bounds((one, one), (two, two)) == (two, two))
    require(nulling.larger_bounds((two, three), (two, three)) == (two, three))


def test_the_record_comparison_is_a_byte_comparison(tmp_path: Path) -> None:
    def build() -> dict[str, object]:
        return {"a": 1}

    path = tmp_path / "record.json"
    path.write_bytes(nulling.canonical(build()).encode())
    nulling.check(path, build)
    path.write_bytes(nulling.canonical(build()).encode().replace(b"\n", b"\r\n"))
    with pytest.raises(SystemExit):
        nulling.check(path, build)


def test_the_zero_vector_is_outside_the_criterion() -> None:
    require(nulling.nullity([0] * 16) == 16)
    require(nulling.zero_divisor_criterion([0] * 16) is False)


def test_the_positive_vectors_are_distinct_and_positive() -> None:
    vectors = {tuple(nulling.positive_vector(k)) for k in range(300)}
    require(len(vectors) == 300 and all(len(v) == 16 and min(v) >= 1 and max(v) <= 9 for v in vectors))


def test_the_integer_points_spread_over_the_cube() -> None:
    points = nulling.integer_points()
    require(len(points) == 200 and len(set(points)) == 200)
    require({p[0][0] for p in points} == {-2, -1, 0, 1, 2})
    for first, second in points:
        require(
            sum(t * t for t in first) == sum(t * t for t in second)
            and sum(x * y for x, y in zip(first, second, strict=True)) == 0
        )


@pytest.mark.parametrize("inputs", [4, 5, 6, 8])
def test_the_generic_combiner_throughput_is_two_over_n_minus_one_over_n_squared(inputs: int) -> None:
    row = nulling.generic_row(inputs)
    require(row["throughput"] == row["throughput_formula"] == str(Fraction(2 * (inputs - 1), inputs * inputs)))
