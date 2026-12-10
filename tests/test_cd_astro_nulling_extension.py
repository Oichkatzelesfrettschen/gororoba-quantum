"""Bounded checks of the six- and eight-term kernel-nuller extension (scripts/cd_astro_nulling_extension.py)."""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import cd_astro_nulling_extension as ext  # noqa: E402

RECORD = ROOT / "docs/evidence/cd-astro-nulling/extension_result.json"
WITNESS = ((1, 2, 9, 10, 17, 18, 25, 26), ("-i", "i", "-1", "-1", "i", "-i", "1"))
LIVE_EIGHT = ((1, 2, 9, 10, 17, 18, 25, 26), ("1", "-i", "-i", "i", "i", "-1", "-1"))


def require(condition: bool) -> None:
    if not condition:
        raise AssertionError


def test_family_sizes() -> None:
    require(len(ext.six_term_sets()) == 27776)
    require(len(ext.coset_sets()) == 620)


def test_cosets_are_affine_and_a_perturbed_set_is_not() -> None:
    require(all(ext.affine(c) for c in ext.coset_sets()))
    require(not ext.affine((0, 1, 2, 3, 4, 5, 6, 8)))


@pytest.mark.parametrize("length", [4, 6, 8])
def test_classes_cover_every_pattern_once_per_conjugation_orbit(length: int) -> None:
    listed = [p for p, _ in ext.classes(length)]
    conjugates = [tuple(ext.base.CONJUGATE[t] for t in p) for p in listed]
    require(len(set(listed)) == len(listed))
    require(not (set(listed) & {c for p, c in zip(listed, conjugates, strict=True) if c != p}))
    require(len(set(listed) | set(conjugates)) == 4 ** (length - 1))
    require(all(w == (1 if p == c else 2) for (p, w), c in zip(ext.classes(length), conjugates, strict=True)))


def test_the_sparse_path_equals_the_dense_path_on_six_and_eight_terms() -> None:
    six = ext.six_term_sets()[0]
    dark_six = next((six, p) for p, _ in ext.classes(6) if ext.base.xor_item((six, p))[0] >= 2)
    for item in (dark_six, WITNESS, LIVE_EIGHT):
        require(ext.base.xor_item(item)[:3] == ext.base.dense_xor_item(item)[:3])
    require(ext.base.xor_item(LIVE_EIGHT)[2] == 8)
    require(ext.base.xor_item(WITNESS) == (24, 12, 6, (Fraction(3, 8), Fraction(3, 8))))


def test_family_through_the_pool_and_with_no_live_operand(forced_pool: Any) -> None:
    four = ext.family([(1, 2, 17, 18), (2, 10, 18, 26)])
    require(bool(forced_pool.pools))
    require(four["operands"] == 128 and four["max_live"] == 6)
    require(four["throughput"]["max_rational"] == "1/4" and four["throughput"]["maximum_is_rational"])
    six = ext.family([ext.six_term_sets()[0]])
    require(six["operands"] == 1024 and six["max_live"] == 0 and six["throughput"] is None)


def test_threshold_verdicts_fail_closed() -> None:
    quarter = Fraction(1, 4)
    require(ext.verdict(Fraction(1, 5), Fraction(1, 4), quarter) == "holds")
    require(ext.verdict(Fraction(3, 8), Fraction(3, 8), quarter) == "misses")
    require(ext.verdict(Fraction(1, 5), Fraction(1, 3), quarter) == "inconclusive")


def test_the_baselines() -> None:
    lines = ext.baselines()
    require(lines["textbook_bank"] == {"units": 8, "outputs": 56, "live": 24, "throughput": "3/4"})
    require(lines["hadamard_unitary"] == {"outputs": 32, "dark": 31, "live": 15, "throughput": "31/32"})


def test_the_record_comparison_is_a_byte_comparison(tmp_path: Path) -> None:
    def build() -> dict[str, object]:
        return {"a": 1}

    path = tmp_path / "record.json"
    path.write_bytes(ext.base.canonical(build()).encode())
    ext.check(path, build)
    path.write_bytes(ext.base.canonical(build()).encode().replace(b"\n", b"\r\n"))
    with pytest.raises(SystemExit):
        ext.check(path, build)


def test_the_retained_record_is_consistent() -> None:
    record = json.loads(RECORD.read_text(encoding="utf-8"))
    require(record["schema"] == ext.SCHEMA)
    for name, sets, length in (("six_term_xor_zero", 27776, 6), ("eight_term_cosets", 620, 8)):
        family = record[name]
        require(family["index_sets"] == sets and family["operands"] == sets * 4 ** (length - 1))
        require(sum(family["live_histogram"].values()) == family["operands"])
        require(sum(family["dark_histogram"].values()) == family["operands"])
        live = sum(v for k, v in family["live_histogram"].items() if k != "0")
        require(live == family["operands_with_live_kernel"])
    require(record["six_term_xor_zero"]["throughput"] is None)
    require(record["prediction_checks"]["E4_throughput_at_most_four_term"] == "misses")
