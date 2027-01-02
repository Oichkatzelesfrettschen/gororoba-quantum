"""scripts/ghost_residual.py fits, scores and rechecks a whole record, and --check rejects each corruption of it.

The exact laws take minutes, so a stand-in law on counts drawn from it carries the record here; gate core-786 checks
the retained record under the exact laws.
"""

from __future__ import annotations

import copy
import functools
import json
import sys
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import ghost_maximum  # noqa: E402
import ghost_residual  # noqa: E402

# One worker keeps the module, since each worker would fit the record again.
pytestmark = [pytest.mark.audit, pytest.mark.xdist_group("ghost-residual")]

LARGE, SOURCE, CONTROL = ghost_residual.RUNS
TRUE_GLOBAL: dict[tuple[Any, ...], float] = {("c",): 2.0, ("r",): 1.5, ("kappa",): 2.5, ("m",): 0.06}


@functools.cache
def outcomes_of(payload: bytes) -> int:
    return 2 ** int(ghost_residual.loaded(payload).num_clbits)


def stand_in_law(item: Any) -> list[float]:
    """A smooth law that moves with every parameter a replica carries and with the placebo."""
    plain, _, positions, _, model = item
    place = np.arange(outcomes_of(plain))
    rates = [rate for _, rate in sorted(model["cz"].items(), key=lambda pair: sorted(pair[0]))]
    rates += [*model["e01"], *model["e10"]]
    sign = -1.0 if model["placebo"] else 1.0
    rates += [sign * (model["kappa"] or 0.0) * bool(positions), sign * 40 * model["m"]]
    exponent = sum(0.1 * rate * np.cos((k + 1) * (place + 0.5)) for k, rate in enumerate(rates))
    weight = np.exp(exponent - np.max(exponent)) + 1e-3
    return [float(v) for v in weight / weight.sum()]


def synthetic_models() -> dict[str, Any]:
    """The retained circuits and groups with counts drawn from the stand-in law under rates that differ by element."""
    models: dict[str, Any] = ghost_residual.load_models()
    generator = np.random.Generator(np.random.PCG64(ghost_residual.SPLIT_SEED))
    for model in models.values():
        for k, (replica, params) in enumerate(zip(model.replicas, true_parameters(model), strict=True)):
            law = ghost_residual.law(model.item(k, params, False)[1])
            replica["counts"] = generator.multinomial(int(replica["counts"].sum()), law)
        ghost_residual.split(model.replicas, generator)
    return models


@pytest.fixture(scope="module")
def bench(tmp_path_factory: pytest.TempPathFactory) -> Iterator[tuple[dict[str, Any], dict[str, Any]]]:
    path = tmp_path_factory.mktemp("ghost") / "result.json"
    with pytest.MonkeyPatch.context() as patch:
        # One process, since a spawned worker would import the exact law again.
        patch.setenv("GOROROBA_WORKERS", "1")
        patch.setattr(ghost_residual, "law", stand_in_law)
        models = synthetic_models()
        patch.setattr(ghost_residual, "load_models", lambda: models)
        patch.setattr(ghost_residual, "worker_models", lambda: models)
        ghost_residual.run(path)
        yield models, json.loads(path.read_text(encoding="utf-8"))


def held_per_group(runs: dict[str, Any]) -> None:
    row = runs[LARGE]["rungs"]["5"]
    row["held_per_group"] = [999.0 for _ in row["held_per_group"]]


def parameter_count(runs: dict[str, Any]) -> None:
    runs[LARGE]["rungs"]["5"]["parameters"] = 1


def unidentified_groups(runs: dict[str, Any]) -> None:
    runs[LARGE]["rungs"]["3"]["unidentified_groups"] = []


def control_fields(runs: dict[str, Any]) -> None:
    runs[LARGE]["rungs"]["5"]["control"].update(all_fit=[0.0], shift=999, shifts=999)


def passing_deleted(runs: dict[str, Any]) -> None:
    del runs[LARGE]["passing"]


def rung_deleted(runs: dict[str, Any]) -> None:
    del runs[SOURCE]["rungs"]["5"]


def transfer_parameters(runs: dict[str, Any]) -> None:
    runs[CONTROL]["transfer"]["kappa"]["params"] = [["kappa", -999.0]]


def left_out_score(runs: dict[str, Any]) -> None:
    runs[SOURCE]["rungs"]["5"]["leave_one_out"]["held"] = 0.0001


def left_out_row(runs: dict[str, Any]) -> None:
    runs[SOURCE]["rungs"]["5"]["leave_one_out"]["rows"][0][1] *= 0.5


def left_out_refit(runs: dict[str, Any]) -> None:
    kept = runs[SOURCE]["rungs"]["5"]["leave_one_out"]
    for row in kept["params"][0][1]:
        low, high, _ = ghost_residual.KINDS[row[0]]
        row[-1] = (row[-1] + low + high) / 3


def left_out_rung(runs: dict[str, Any]) -> None:
    del runs[SOURCE]["rungs"]["5"]["leave_one_out"]


def left_out_replica(runs: dict[str, Any]) -> None:
    kept = runs[SOURCE]["rungs"]["5"]["leave_one_out"]
    for key in ("replicas", "rows", "params"):
        kept[key].pop()


CORRUPTIONS: tuple[Callable[[dict[str, Any]], None], ...] = (
    held_per_group,
    parameter_count,
    unidentified_groups,
    control_fields,
    passing_deleted,
    rung_deleted,
    transfer_parameters,
    left_out_score,
    left_out_row,
    left_out_refit,
    left_out_rung,
    left_out_replica,
)


def test_a_record_reproduces(bench: tuple[dict[str, Any], dict[str, Any]]) -> None:
    models, record = bench
    ghost_residual.check_record(record, models)


def true_parameters(model: Any) -> list[dict[tuple[Any, ...], float]]:
    """The rates that made the counts of synthetic_models."""
    out = []
    for k in range(len(model.replicas)):
        params = dict(TRUE_GLOBAL)
        for rung in ("2", "3"):
            for element in ghost_residual.element_names(model.replicas, [k], rung):
                params |= {name: 0.5 + sum(name[1:]) % 5 for name in element}
        out.append(params)
    return out


def test_the_ladder_nears_the_floor_of_counts_made_by_its_own_terms(
    bench: tuple[dict[str, Any], dict[str, Any]],
) -> None:
    """The search moves one parameter at a time and stops short of the maximum, so it gets two floors, not one."""
    rungs = bench[1]["runs"][SOURCE]["rungs"]
    full, left_out = rungs["5"], rungs["5"]["leave_one_out"]
    ghost_residual.require(rungs["0"]["held"] > 5 * full["floor"], "the baseline already explains the counts")
    ghost_residual.require(full["held"] < 2 * full["floor"], "the combination stays far above its floor")
    ghost_residual.require(left_out["held"] < 2 * full["floor"], "a replica left out stays far above the floor")


def test_a_joint_climb_reaches_the_likelihood_of_the_true_rates(
    bench: tuple[dict[str, Any], dict[str, Any]], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("GOROROBA_WORKERS", "1")
    monkeypatch.setattr(ghost_residual, "law", stand_in_law)
    model, row = bench[0][SOURCE], bench[1]["runs"][SOURCE]["rungs"]["5"]
    params = [ghost_residual.decode(p) for p in row["params"]]
    found, reached = ghost_maximum.climb(model, params, row["rungs"])
    true = true_parameters(model)
    truth = ghost_maximum.likelihood(model, ghost_maximum.laws_at(model, true))
    ghost_residual.require(reached >= truth, f"the climb ends at {reached}, below {truth} of the true rates")
    held, best = (float(np.mean(ghost_residual.held_distances(model, p))) for p in (found, true))
    ghost_residual.require(held < best + 0.5 * row["floor"], f"the climb holds {held} where the true rates hold {best}")


def test_a_left_out_replica_stays_unseen(bench: tuple[dict[str, Any], dict[str, Any]]) -> None:
    """Other counts on the replica that is left out change nothing in its refit."""
    models, record = bench
    row = record["runs"][SOURCE]["rungs"]["5"]
    k = row["leave_one_out"]["replicas"][0]
    replica = models[SOURCE].replicas[k]
    kept = replica["fit"]
    try:
        replica["fit"] = kept[::-1].copy()
        refitted = ghost_residual.refit_without((SOURCE, row["rungs"], k, row["params"], None))
    finally:
        replica["fit"] = kept
    ghost_residual.require(refitted == row["leave_one_out"]["params"][0][1], "the refit read the replica left out")


@pytest.mark.parametrize("corrupt", CORRUPTIONS, ids=lambda f: f.__name__)
def test_corruption_fails(
    bench: tuple[dict[str, Any], dict[str, Any]], corrupt: Callable[[dict[str, Any]], None]
) -> None:
    models, record = bench
    changed = copy.deepcopy(record)
    corrupt(changed["runs"])
    ghost_residual.require(changed != record, "the corruption changes nothing")
    with pytest.raises(SystemExit):
        ghost_residual.check_record(changed, models)
