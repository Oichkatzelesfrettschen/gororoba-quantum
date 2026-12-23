"""Bounded checks of the kernel-branching record script: detectors against known inputs, and small exact cases."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from flint import fmpq_poly

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import a5_kernel_branching as record  # noqa: E402


def expect(actual: object, expected: object) -> None:
    if actual != expected:
        raise AssertionError(f"{actual!r} differs from {expected!r}")


def test_square_form_reads_squares_of_even_polynomials() -> None:
    expect(record.square_form(fmpq_poly([2, 0, 3, 0, 1]) ** 2), {"square": True, "degree": 2, "squarefree": True})
    expect(record.square_form(fmpq_poly([2, 0, 3, 0, 1]) * fmpq_poly([5, 0, 1]))["square"], False)
    expect(record.square_form(fmpq_poly([1, 1]) ** 2)["square"], False)
    expect(record.square_form(fmpq_poly([1, 0, 1]) ** 4)["squarefree"], False)


def test_layered_width_at_level_five() -> None:
    table = np.frombuffer(record.sign_table(5), dtype=np.uint8).reshape(32, 32)
    expect(max(record.layered_widths(table, 5, True)), 20)
    expect(max(record.layered_widths(table, 5, False)), 11)
    expect(max(record.layered_widths(table, 5, False)[0::2]), 6)


def test_every_unit_of_a4_has_bond_at_most_three() -> None:
    expect(max(record.unit_bond_item((4, p)) for p in range(1, 16)), 3)


def test_kernel_compression_is_square_and_controls_are_not() -> None:
    row = record.spectrum_item((5, record.NAMED["e1+e10"]))
    expect(row["kernel"], 8)
    expect(row["w1"], {"square": True, "degree": 2, "squarefree": True})
    expect(record.control_item("mutant"), {"square": False})
    expect(record.control_item("dense"), {"square": False})
    expect(record.control_item("coordinate"), {"square": True, "octonion_fourth_power": True})


def test_census_chunk_with_the_last_second_index() -> None:
    chunk = record.census5_item(29)
    expect(chunk["without"], {0: 8})
    expect(chunk["with16"], {})
