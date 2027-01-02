"""The batched read of the best-member ranks against the read of one member at a time. Needs a CUDA card."""

import os
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest

HERE = Path(__file__).resolve().parents[1] / "docs/evidence/tess-tglc-star-model/injections-moving-sun"
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parents[3] / "gororoba_quantum")]
torch = pytest.importorskip("torch")
if not torch.cuda.is_available():
    pytest.skip("no CUDA card", allow_module_level=True)
pytest.importorskip("triton")
os.environ.setdefault("TRITON_DEFAULT_FP_FUSION", "0")

import best_member_batched as batched  # noqa: E402
import best_member_eight as eight  # noqa: E402
import blind_search_ccd as ccd  # noqa: E402


def test_the_batched_read_equals_the_read_member_by_member(monkeypatch: pytest.MonkeyPatch) -> None:
    rng, bins, shape = np.random.default_rng(7254), 23, (90, 130)
    times = np.concatenate([np.arange(12) / 8, 3 + np.arange(11) / 8])
    weight = rng.uniform(0.5, 1.5, (bins, *shape))
    weight[4, 20:40, 30:60] = 0.0
    gpu = ccd.GpuStack(rng.normal(size=weight.shape), weight, weight, (weight > 0).astype(float), 12, 40)
    images: Any = object.__new__(eight.Images)
    images.gpu, images.torch, images.kappa, images.cover, images.shape = gpu, torch, 1.3, 20, shape
    images.scales = [
        tuple(
            torch.as_tensor(rng.uniform(low, low + 1, shape), dtype=torch.float32, device="cuda") for low in (0.0, 1.0)
        )
        for _ in eight.TURNS
    ]
    images.turn_to(0)
    start = rng.uniform((20, 15), (110, 75), (40, 2))
    pixels = start[:, None] + rng.normal((4.0, 1.5), 0.6, (40, 1, 2)) * times[None, :, None]
    data, members = {"times": times, "pixels": pixels.astype(np.float32)}, list(range(40))
    shapes = np.rint(pixels - pixels[:, :1]).astype(np.int64)
    for budget, int32, parts in ((2e9, 2**31, 1), (2e7, 2**31, 3), (2e9, 0, 1)):
        monkeypatch.setattr(batched, "BUDGET_BYTES", budget)
        monkeypatch.setattr(batched, "INT32", int32)  # 0 takes the loop that wide indices need
        if len(batched.chunks(gpu, shapes)) < parts:
            raise AssertionError("the tracks were not split")
        for at in ((0, 0), (9, -14)):
            want, got = eight.read(images, data, members, at), batched.read(images, data, members, at)
            if want["score"] is None or got != want:
                raise AssertionError((got, want))
    for few in ([3], [3, 4]):
        want, got = eight.read(images, data, few), batched.read(images, data, few)
        if want["score"] is None or got != want:
            raise AssertionError((few, got, want))
    if batched.read(images, data, []) != eight.read(images, data, []):
        raise AssertionError("no members")
