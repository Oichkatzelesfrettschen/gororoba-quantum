"""Hand-written readings for the neighbor readout shift and the job order of the Tuna-17 crosstalk arm."""

from __future__ import annotations

import datetime
import importlib.util
from pathlib import Path
from types import ModuleType

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / "docs/evidence/qi-tuna17-interleaved-rounds/readout_context.py"


def load() -> ModuleType:
    spec = importlib.util.spec_from_file_location("readout_context", SCRIPT)
    if spec is None or spec.loader is None:
        raise ImportError(str(SCRIPT))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


context = load()


def test_each_class_reads_its_shift_from_the_circuit_that_flips_the_other_class() -> None:
    rest, flip_a, flip_b = [0.01] * 17, [0.5] * 17, [0.25] * 17
    shift = context.readout_shift({"readout-0.cq": rest, "xt-prep1-A.cq": flip_a, "xt-prep1-B.cq": flip_b})
    if shift != {q: pytest.approx(0.24 if q in context.CLASS_A else 0.49) for q in range(17) if q != 2}:
        raise AssertionError(shift)


def test_the_order_check_names_a_batch_that_finishes_out_of_queue_order() -> None:
    def at(second: float) -> datetime.datetime:
        return datetime.datetime(2026, 11, 20, tzinfo=datetime.UTC) + datetime.timedelta(seconds=second)

    serial = [(at(8.5), at(16)), (at(0), at(8))]
    crossed = [(at(0), at(20)), (at(1), at(10))]
    found = context.order({"serial": serial, "crossed": crossed})
    if found["queue_and_finish_order_differ"] != ["crossed"]:
        raise AssertionError(found)
    if context.order({"serial": serial})["seconds_from_finish_to_next_queue_entry"] != {"least": 0.5, "most": 0.5}:
        raise AssertionError(found)
