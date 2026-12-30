"""The twist formula and the parity law of the Cayley-Dickson sign blocks on small cases, and one broken table."""

from __future__ import annotations

import importlib.util
from pathlib import Path
from types import ModuleType

import numpy as np

SCRIPT = Path(__file__).resolve().parents[2] / "docs/evidence/cd-block-sign-parity/sign_parity.py"


def load() -> ModuleType:
    spec = importlib.util.spec_from_file_location("sign_parity", SCRIPT)
    if spec is None or spec.loader is None:
        raise ImportError(str(SCRIPT))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


parity = load()


def test_the_formula_gives_the_quaternion_table() -> None:
    wanted = [[1, 1, 1, 1], [1, -1, 1, -1], [1, -1, -1, 1], [1, 1, -1, -1]]
    if (1 - 2 * parity.table(2)).tolist() != wanted:
        raise AssertionError((1 - 2 * parity.table(2)).tolist())


def test_parallel_flats_of_a4_hold_an_even_number_of_minus_signs() -> None:
    signs = parity.table(4)
    if any(parity.odd_flats(signs, h, h) for h in parity.planes(16)):
        raise AssertionError("a parallel pair is odd")


def test_the_check_sees_one_changed_sign() -> None:
    signs = parity.table(4)
    signs[5, 9] ^= 1
    if not all(parity.odd_flats(signs, h, h) == 16 for h in parity.planes(16)):
        raise AssertionError("one changed sign must make one block of every subgroup odd")


def test_a_canonical_class_ignores_signs_and_order() -> None:
    block = np.array([[1, 1, 1, 1], [1, -1, 1, 1], [1, 1, -1, 1], [1, 1, 1, -1]])
    moved = (block * np.array([[1], [-1], [1], [-1]]) * np.array([1, 1, -1, 1]))[[2, 0, 3, 1]][:, [3, 1, 0, 2]]
    if parity.canonical(block) != parity.canonical(moved):
        raise AssertionError("an equivalent block has another class")
