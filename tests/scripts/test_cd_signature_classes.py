"""The isomorphisms, the vectorized rank and the rank-6 elements of the signatures of A_4 over F_3."""

from __future__ import annotations

import importlib.util
from pathlib import Path
from types import ModuleType

import numpy as np

SCRIPT = Path(__file__).resolve().parents[2] / "docs/evidence/cd-signature-classes/signature_classes.py"


def load() -> ModuleType:
    spec = importlib.util.spec_from_file_location("signature_classes", SCRIPT)
    if spec is None or spec.loader is None:
        raise ImportError(str(SCRIPT))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


classes = load()


def test_a_signature_maps_onto_the_standard_one_with_its_last_parameter() -> None:
    images = classes.isomorphism((1, -1, 1, 1))
    if len(set(images)) != 16:
        raise AssertionError(images)


def test_the_unit_has_full_rank_and_a_null_diagonal_pair_rank_six() -> None:
    table = classes.counts.parameter_table(4, (1, 1, 1, 1))
    unit = np.array(classes.unit(16, 0), dtype=np.int8)[:, None]
    if classes.ranks(unit, table).tolist() != [16]:
        raise AssertionError("the unit is singular")
    six = classes.rank_six_elements()
    if (six["rank"], six["elements"]) != (6, 1456):
        raise AssertionError(six)
