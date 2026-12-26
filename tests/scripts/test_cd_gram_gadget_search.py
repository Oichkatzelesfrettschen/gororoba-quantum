"""Bounded checks of the gadget-search producer: Walsh transform, Pauli form, closure, shapes and the record."""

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

import cd_gram_gadget_search as record  # noqa: E402

RESULT = ROOT / "docs/evidence/cd-gram-gadget-search/result.json"


def expect(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"{actual!r} differs from {expected!r}")


@functools.cache
def stored() -> dict[str, Any]:
    loaded: dict[str, Any] = json.loads(RESULT.read_text(encoding="utf-8"))
    return loaded


def test_the_walsh_transform_matches_the_character_matrix() -> None:
    expect(record.self_test_item(("walsh", 5)), True)


@pytest.mark.parametrize("n", [4, 5])
def test_the_sign_table_matches_the_chebyshev_producer(n: int) -> None:
    expect(record.self_test_item(("table", n)), True)


def test_the_pauli_form_rebuilds_every_defect_operator() -> None:
    expect(record.self_test_item(("dense", 4)), True)


def test_the_closure_reproduces_known_algebras_and_rejects_the_mutant() -> None:
    controls = record.controls()
    expect(controls["one_qubit"], 3)
    expect(controls["ising_chain"], {"2": 6, "3": 15, "4": 28, "5": 45})
    expect(controls["universal"], {"2": 15, "3": 63})
    expect(controls["anticommutator_mutant_chain_2"] != 6, True)


def test_the_shape_test_separates_paths_cycles_and_others() -> None:
    square = {a: 0 for a in range(record.COSET)}
    for a, b in ((0, 1), (1, 2), (2, 3), (3, 0)):
        square[a] |= 1 << b
        square[b] |= 1 << a
    expect(record.shape(square, 0b1111), "cycle")
    expect(record.shape(square, 0b0111), "path")
    expect(record.shape(square, 0b0101), None)
    square[0] |= 1 << 2
    square[2] |= 1 << 0
    expect(record.shape(square, 0b1111), None)


def gadget_algebra(units: tuple[int, ...]) -> dict[str, Any]:
    """The algebra of one n = 4 gadget, given as its units in cycle or path order."""
    edges = list(zip(units, units[1:] + units[:1] if len(units) == 4 else units[1:], strict=False))
    return record.algebra([record.pauli_form(4, min(a, b), max(a, b)) for a, b in edges])


def test_one_g2_cycle_and_one_su2_path_of_the_sedenion_block() -> None:
    adjacency = {a: 0 for a in range(record.COSET)}
    for a in range(record.COSET):
        for b in range(a + 1, record.COSET):
            if record.defect_vector(4, a, b).any():
                adjacency[a] |= 1 << b
                adjacency[b] |= 1 << a
    expect(record.shape(adjacency, sum(1 << a for a in (3, 4, 9, 10))), "cycle")
    cycle = [3, 4, 9, 10]
    order = [cycle[0]]
    while len(order) < 4:
        order.append(next(b for b in cycle if b not in order and adjacency[order[-1]] >> b & 1))
    expect(gadget_algebra(tuple(order)), {"dimension": 14, "perfect": True, "rank": 2, "class": "g2"})
    a, b = next((a, b) for a in range(16) for b in range(a + 1, 16) if adjacency[a] >> b & 1)
    c = next(c for c in range(16) if c not in (a, b) and adjacency[b] >> c & 1 and not adjacency[a] >> c & 1)
    expect(gadget_algebra((a, b, c)), {"dimension": 3, "perfect": True, "rank": 1, "class": "su2"})


@pytest.mark.audit
def test_one_sedenion_block_reproduces_the_stored_pattern() -> None:
    pattern = stored()["levels"][0]["coset_patterns"][0]
    expect(record.coset_item((4, 0))["gadgets"], pattern)


def test_the_path_deficit_is_the_paths_with_an_interior_least_unit() -> None:
    """The exploratory search grew paths from their least unit, so it found only those whose least unit is an end."""
    n = 4
    adjacency = {a: 0 for a in range(record.COSET)}
    for a in range(record.COSET):
        for b in range(a + 1, record.COSET):
            if record.defect_vector(n, a, b).any():
                adjacency[a] |= 1 << b
                adjacency[b] |= 1 << a
    all_paths: dict[int, int] = {}
    end_paths: dict[int, int] = {}
    for subset in range(1, 1 << record.COSET):
        if subset.bit_count() >= 3 and record.shape(adjacency, subset) == "path":
            units = subset.bit_count()
            least = (subset & -subset).bit_length() - 1
            all_paths[units] = all_paths.get(units, 0) + 1
            if (adjacency[least] & subset).bit_count() == 1:
                end_paths[units] = end_paths.get(units, 0) + 1
    expect(all_paths, {3: 210, 4: 210, 5: 210})
    expect(end_paths, {3: 105, 4: 105, 5: 70})


def test_every_sedenion_defect_operator_is_an_octonion_associator() -> None:
    """S_(a, 8+b) = [[0, -A], [A, 0]] with A(x) = (e_a e_b) x - e_a (e_b x), exactly, for a != b in 1 to 7."""
    table = record.sign_table(3)

    def left(i: int) -> np.ndarray:
        out = np.zeros((8, 8), dtype=np.int64)
        for j in range(8):
            out[i ^ j, j] = table[i, j]
        return out

    for a in range(1, 8):
        for b in range(1, 8):
            if a == b:
                continue
            associator = table[a, b] * left(a ^ b) - left(a) @ left(b)
            full = record.dense(4, record.pauli_form(4, a, 8 + b)) * 2
            expect(np.array_equal(full[8:, :8], associator), True)
            expect(np.array_equal(full[:8, 8:], -associator), True)
            expect(np.any(full[:8, :8]) or np.any(full[8:, 8:]), False)


def current(result: dict[str, Any]) -> dict[str, Any]:
    """A copy of the stored record with the present source digests: validate then tests structure, not provenance."""
    copied = copy.deepcopy(result)
    copied["sources"] = record.sources()
    return copied


@pytest.mark.audit
def test_the_stored_sources_match_the_present_bytes() -> None:
    record.validate(stored())


def test_the_stored_record_validates() -> None:
    record.validate(current(stored()))


def test_the_stored_verdicts_follow_from_the_record() -> None:
    expect(record.verdicts(stored()), stored()["verdicts"])
    expect(stored()["verdicts"], {"G1": True, "G2": False, "G3": True, "G4": True, "K1": True})


@pytest.mark.parametrize("field", ["count", "verdict", "cosets"])
def test_a_tampered_record_fails_validate(field: str) -> None:
    tampered = current(stored())
    if field == "count":
        tampered["levels"][2]["size_two"]["count"] += 1
    elif field == "verdict":
        tampered["verdicts"]["G2"] = True
    else:
        tampered["levels"][3]["cosets"] -= 1
    with pytest.raises(RuntimeError):
        record.validate(tampered)


def test_a_class_with_the_wrong_dimension_fails_g3() -> None:
    tampered = current(stored())
    pattern = tampered["levels"][0]["coset_patterns"][0]
    pattern["cycle:4:g2:1:12"] = pattern.pop("cycle:4:g2:1:14")
    expect(record.verdicts(tampered)["G3"], False)


def test_an_empty_pattern_fails_validate() -> None:
    tampered = current(stored())
    tampered["levels"][1]["coset_patterns"] = []
    with pytest.raises(RuntimeError):
        record.validate(tampered)


def test_a_dimension_fifteen_gadget_fails_g4() -> None:
    tampered = current(stored())
    pattern = tampered["levels"][0]["coset_patterns"][0]
    pattern["cycle:4:other:1:15"] = pattern.pop("cycle:4:g2:1:14")
    expect(record.verdicts(tampered)["G4"], False)
    expect(record.verdicts(tampered)["G3"], False)


def test_the_serialized_record_is_byte_stable() -> None:
    expect(record.serialize(stored()), RESULT.read_text(encoding="utf-8"))
    expect(np.array_equal(record.hadamard(np.ones(8, dtype=np.int64)), np.array([8, 0, 0, 0, 0, 0, 0, 0])), True)
