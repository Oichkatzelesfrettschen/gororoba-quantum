"""Bounded checks of the level-spacing producer: the fold, the commutant count, the ratio, validate and the layout."""

from __future__ import annotations

import copy
import functools
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import cd_gram_fixed_space as fixed_space  # noqa: E402
import cd_gram_level_spacing as record  # noqa: E402

RESULT = ROOT / "docs/evidence/cd-gram-level-spacing/result.json"


def expect(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"{actual!r} differs from {expected!r}")


@functools.cache
def stored() -> dict[str, Any]:
    loaded: dict[str, Any] = json.loads(RESULT.read_text(encoding="utf-8"))
    return loaded


def integers(n: int) -> np.ndarray:
    """An integer operand without half units, every other coefficient nonzero."""
    x = np.array([(5 * p * p + 3 * p + 1) % 7 + 1 for p in range(1 << n)], dtype=float)
    x[record.half_units(n, 1)] = 0.0
    return x


@pytest.mark.parametrize("n", [4, 5, 6])
def test_every_unit_satisfies_the_exact_identities(n: int) -> None:
    rows = [record.exact_item((n, p, 0)) for p in record.exact_units(n)]
    expect(all(all(row.values()) for row in rows), True)
    expect(sum("half_unit" in row for row in rows), 2)


def test_a_reversed_sector_sign_fails_the_fold() -> None:
    expect(all(record.exact_item((5, p, 1)).get("folded", True) for p in record.exact_units(5)), False)


def test_the_folds_are_one_butterfly_of_the_complex_operand() -> None:
    n = 6
    x = integers(n)
    quarter = len(x) // 4
    a1, a2, b1, b2 = (x[i * quarter : (i + 1) * quarter] for i in range(4))
    for sector in (1, -1):
        folded = record.fold(n, x, sector)
        c = (a1 + 1j * b1) + sector * 1j * (a2 + 1j * b2)
        # Index q of an upper half folds to q xor h, so the quarters keep their inner order.
        expect(np.array_equal(folded[:quarter] + 1j * folded[quarter:], c), True)


def test_the_border_row_is_the_only_coupling() -> None:
    n = 6
    x = integers(n)
    t, h = 1 << (n - 1), 1 << (n - 2)
    bases = [re + 1j * im for re, im in (record.sector_basis(n, s) for s in (1, -1))]
    full = np.zeros((t, t), complex)
    full[1:, 1:] = record.compressed(n, x)
    cross = bases[0].conj().T @ full @ bases[1].conj()
    expect(float(np.abs(cross).max()), 0.0)
    expect(bool(np.abs(full[h] @ np.concatenate([b.conj() for b in bases], 1)).max() > 0), True)


def test_the_levels_are_a_quarter_of_the_dense_spectrum() -> None:
    n = 6
    x = integers(n)
    low = record.pair_levels(record.compressed(n, x)) + x[0] ** 2 + x[32] ** 2
    both = np.sort(np.repeat(np.append(low, x @ x), 4))
    expect(bool(np.abs(both - record.dense_levels(n, x)).max() < 1e-8 * (x @ x)), True)


@pytest.mark.parametrize("support", [(1, 2), (1, 2, 4), (3, 5, 10), (0, 8, 5), (1, 2, 4, 10, 15)])
def test_the_commutant_count_equals_the_solved_commutant(support: tuple[int, ...]) -> None:
    expect(record.commutant_count(4, support), fixed_space.commutant_dimension(4, support))


def test_the_ratio_on_known_spectra() -> None:
    expect(record.ratio(np.arange(6, dtype=float)), 1.0)
    expect(round(record.ratio(np.array([0.0, 1.0, 1.0, 3.0, 4.0])), 12), 0.5)


def test_interlacing_rejects_a_moved_level() -> None:
    merged = np.array([1.0, 3.0])
    expect(record.interlaces(np.array([0.5, 2.0, 4.0]), merged), True)
    expect(record.interlaces(np.array([0.5, 0.7, 4.0]), merged), False)
    expect(record.interlaces(np.array([0.5, 2.0]), merged), False)


def test_two_families_of_one_stored_sample_are_reproduced() -> None:
    n, index = 8, 0
    samples = stored()["samples"]["8"]
    unit = record.pair_levels(record.compressed(n, record.indicator(n, record.unit_support(n, index))))
    expect(record.scaled(record.ratio(unit)), samples["unit"][0])
    diii = record.antisymmetric(record.generator(record.FAMILIES["diii"], n, index), (1 << (n - 1)) - 1)
    expect(record.scaled(record.ratio(record.pair_levels(diii))), samples["diii"][0])


@pytest.mark.audit
def test_one_stored_sample_is_reproduced() -> None:
    row = record.sample_item((8, 0))
    expect(row, {key: values[0] for key, values in stored()["samples"]["8"].items()})


def current(result: dict[str, Any]) -> dict[str, Any]:
    """A copy of the stored record with the present source digests: validate then tests structure, not provenance."""
    copied = copy.deepcopy(result)
    copied["sources"] = record.sources()
    return copied


@pytest.mark.audit
def test_the_stored_sources_match_the_present_bytes() -> None:
    record.validate(stored())


def test_the_stored_record_is_valid_and_in_layout() -> None:
    record.validate(current(stored()))
    expect(record.serialize(stored()), RESULT.read_text(encoding="utf-8"))


def tamper_sample(r: dict[str, Any]) -> None:
    # The summary keeps seven decimals; a change below that resolution is left to the byte comparison of --check.
    r["samples"]["9"]["unit"][3] += 100


def tamper_verdict(r: dict[str, Any]) -> None:
    r["verdicts"]["S6"] = False


def tamper_count(r: dict[str, Any]) -> None:
    r["samples"]["10"]["gauss"].pop()


def tamper_exact(r: dict[str, Any]) -> None:
    r["exact"][2]["folded"]["checked"] -= 1


def tamper_commutant(r: dict[str, Any]) -> None:
    r["commutant"]["8"][0] = 1


def tamper_seed(r: dict[str, Any]) -> None:
    r["seed"]["value"] += 1


@pytest.mark.parametrize(
    "change", [tamper_sample, tamper_verdict, tamper_count, tamper_exact, tamper_commutant, tamper_seed]
)
def test_validate_rejects_a_changed_record(change: Any) -> None:
    changed = current(stored())
    change(changed)
    with pytest.raises(RuntimeError):
        record.validate(changed)


def test_a_wrong_summary_turns_a_verdict() -> None:
    changed = copy.deepcopy(stored())
    changed["summary"]["8"]["three_row"][0] = changed["summary"]["8"]["unit"][0]
    expect(record.verdicts(changed)["S6"], False)
    changed["summary"]["8"]["sector"][0] = 0.5996
    expect(record.verdicts(changed)["S7"], False)
