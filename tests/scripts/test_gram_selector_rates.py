"""Inject one selector error and check the target and comparator projections."""

import gram_selector_rates as replay
import numpy as np
import pytest

from gram_decoder import require


def test_selector_projection() -> None:
    n = replay.context.SHOTS
    measured = {}
    for arm in ("target", "joint", "reference", "read"):
        for pulse in ("",) if arm in ("read", "reference") else ("", "xx_"):
            for j in range(16):
                row = np.zeros(16 if arm in ("target", "reference") else 256)
                row[j if arm != "joint" else j * 17] = 1
                measured[arm + "_" + pulse + replay.gram_retention.preparation(j)] = [row]
    row = measured["joint_xx_gram_readout_0"][0]
    row[0] -= 1 / n
    row[5] += 1 / n
    result = replay.rates(measured)
    require([e["total"] for e in result["joint"]["effects"]] == [1, 0, 1, 0], "double flip")
    require(
        result["paired"]["effects"][2]["total"] == 0 and result["joint"]["effects"][2]["radius"] == 1355,
        "high marginal",
    )
    row[5] += 1 / n
    with pytest.raises(ValueError, match="count grid"):
        replay.rates(measured)
    row[5] -= 1 / n
    require(result["joint"]["selector_by_input"] == [1] + [0] * 15, "input order")
    require(all(result[k]["baseline"] == [0] * 4 for k in result), "control order")
    measured["target_gram_readout_0"] *= 2
    with pytest.raises(ValueError, match="single replica"):
        replay.rates(measured)
