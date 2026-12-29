"""The strap distance and fresh field studies: their self-tests, and the replay of their records on demand."""

import importlib.util
import json
import sys
from pathlib import Path
from types import ModuleType

import pytest
from numpy.testing import assert_equal as equal

FOLDER = Path(__file__).resolve().parents[1] / "docs/evidence/tess-tglc-star-model"
RECORDS = FOLDER / "strap-distance"


@pytest.fixture(scope="module")
def study() -> ModuleType:
    spec = importlib.util.spec_from_file_location("strap_distance", FOLDER / "strap_distance.py")
    if spec is None or spec.loader is None:
        raise ImportError("strap_distance.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules["strap_distance"] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def fields(study: ModuleType) -> ModuleType:
    spec = importlib.util.spec_from_file_location("post_gap_fresh_fields", FOLDER / "post_gap_fresh_fields.py")
    if spec is None or spec.loader is None:
        raise ImportError("post_gap_fresh_fields.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def text(record: object) -> str:
    return json.dumps(record, indent=1, sort_keys=True) + "\n"


def test_the_self_test(study: ModuleType) -> None:
    study.self_test()


@pytest.mark.audit
def test_the_distance_verdicts_replay(study: ModuleType) -> None:
    got = study.score(json.loads((RECORDS / "tracks.json").read_text()))
    equal(text(got), (RECORDS / "sd-1.json").read_text())
    equal((got["SD-1a"], got["SD-1b"]), ("fails", "fails"))


@pytest.mark.audit
@pytest.mark.parametrize(("columns", "record", "key"), [("columns-73", "sd-2", "SD-2"), ("columns-19", "sd-3", "SD-3")])
def test_the_raw_share_verdicts_replay(study: ModuleType, columns: str, record: str, key: str) -> None:
    got = study.raw_share(json.loads((RECORDS / f"{columns}.json").read_text()))
    equal(text(got), (RECORDS / f"{record}.json").read_text())
    equal(got[key], "no test")


def test_the_fresh_field_self_test(fields: ModuleType) -> None:
    fields.self_test()


@pytest.mark.audit
def test_the_fresh_field_verdicts_replay(fields: ModuleType) -> None:
    import numpy as np

    records = FOLDER / "post-gap-fresh-fields"
    screen = fields.screen((records / "gls-01.tsv").read_text())
    equal(text(screen), (records / "screen-01.json").read_text())
    with np.load(records / "gls-01.npz") as data:
        share = fields.share(data["amplitudes"], data["variances"], data["time"])
    equal(text(share), (records / "share-01.json").read_text())
    equal((screen["passes"], share["FF-2"]), (True, "holds"))
