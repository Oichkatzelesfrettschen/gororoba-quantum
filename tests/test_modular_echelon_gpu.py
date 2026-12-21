"""Three-plane INT8 products of gororoba_quantum/modular_echelon_gpu.py against exact integer arithmetic.

The digit tests run everywhere. The device tests need torch, CuPy and a CUDA device and skip otherwise.
"""

from __future__ import annotations

import numpy as np
import pytest

import modular_echelon as me
import modular_echelon_gpu as mg

PRIMES = (3, 7, 251, 32507)
# ANU QRNG draw-2026-12-20T224850Z, indices 3, 4 and 6: the product, rref and batched-echelon families.
SEEDS = (32100, 20981, 18670)

needs_gpu = pytest.mark.skipif(not me.gpu_available(), reason="no CUDA device with torch and CuPy")


def _check(condition: bool) -> None:
    if not condition:
        raise AssertionError


@pytest.mark.parametrize("p", PRIMES)
def test_digits_fit_int8_and_rebuild_every_residue(p: int) -> None:
    a = np.arange(p, dtype=np.int64)
    h, lo, s = mg.three_plane_digits(a, p)
    for plane in (h, lo, s):
        _check(bool(plane.min() >= -128 and plane.max() <= 127))
    _check(bool(np.array_equal((128 * h + lo) % p, a)))
    _check(bool(np.array_equal(s, h + lo)))


def test_modulus_guard() -> None:
    mg.check_three_plane_modulus(32507)  # the largest prime at most THREE_PLANE_PMAX
    for bad in (32531, 32749, 2, 9):  # 32531 is the smallest prime above it
        with pytest.raises(ValueError):
            mg.check_three_plane_modulus(bad)


def _exact(x: np.ndarray, y: np.ndarray, p: int) -> np.ndarray:
    # object dtype keeps the integer product exact at every inner dimension
    return (x.astype(object) @ y.astype(object) % p).astype(np.int64)


def _extreme_residues(p: int) -> list[int]:
    """For each digit plane, a residue whose digit has the largest magnitude, so LL, HH and SS meet their worst case."""
    planes = mg.three_plane_digits(np.arange(p, dtype=np.int64), p)
    return sorted({int(np.argmax(np.abs(plane))) for plane in planes})


def _device_product(p: int, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    import torch

    d = mg.DeviceArithmetic3.get(p)
    xt = torch.as_tensor(x.astype(np.int32), device="cuda")
    yt = torch.as_tensor(y.astype(np.int32), device="cuda")
    return d.matmul(xt, yt).cpu().numpy().astype(np.int64)


@needs_gpu
@pytest.mark.parametrize("p", PRIMES)
@pytest.mark.parametrize("k", (1, 17, 65536, 70001))
def test_product_random_and_extreme(p: int, k: int) -> None:
    rng = np.random.default_rng(SEEDS[0])
    m, n = (3, 5) if k > 1000 else (37, 41)
    x = rng.integers(0, p, (m, k), dtype=np.int64)
    y = rng.integers(0, p, (k, n), dtype=np.int64)
    _check(bool(np.array_equal(_device_product(p, x, y), _exact(x, y, p))))
    for v in _extreme_residues(p):
        xe = np.full((m, k), v, dtype=np.int64)
        ye = np.full((k, n), v, dtype=np.int64)
        _check(bool(np.array_equal(_device_product(p, xe, ye), _exact(xe, ye, p))))


@needs_gpu
@pytest.mark.parametrize("p", PRIMES)
def test_split_kernel_matches_digits_on_every_residue(p: int) -> None:
    import torch

    d = mg.DeviceArithmetic3.get(p)
    x = d.cp.asarray(np.arange(p, dtype=np.int32).reshape(1, p))
    planes = [torch.empty((1, p), dtype=torch.int8, device="cuda") for _ in range(3)]
    d._split3(x, *planes)
    for device_plane, host_plane in zip(planes, mg.three_plane_digits(np.arange(p), p), strict=True):
        _check(bool(np.array_equal(device_plane.cpu().numpy()[0].astype(np.int64), host_plane)))


@needs_gpu
@pytest.mark.parametrize("p", (251, 32507))
def test_rref_matches_flint(p: int) -> None:
    import torch

    rng = np.random.default_rng(SEEDS[1])
    d = mg.DeviceArithmetic3.get(p)
    for m, n, k in ((300, 700, 120), (1200, 900, 600), (64, 64, 64)):
        a = (rng.integers(0, p, (m, k), dtype=np.int64) @ rng.integers(0, p, (k, n), dtype=np.int64)) % p
        rows, piv = d.rref(torch.as_tensor(a.astype(np.int32), device="cuda"))
        frows, fpiv = me.rref_flint(a, p)
        _check(bool(np.array_equal(rows.cpu().numpy().astype(np.int64), np.asarray(frows, dtype=np.int64))))
        _check(bool(np.array_equal(piv.cpu().numpy(), np.asarray(fpiv))))


@needs_gpu
def test_instances_are_per_class() -> None:
    _check(type(mg.DeviceArithmetic3.get(251)) is mg.DeviceArithmetic3)
    _check(type(me.DeviceArithmetic.get(251)) is me.DeviceArithmetic)


@needs_gpu
@pytest.mark.parametrize(("ncols", "batch", "p"), ((2500, 64, 32009), (700, 300, 32507)))
def test_gpu_batched_echelon_equals_host(ncols: int, batch: int, p: int) -> None:
    from modular_echelon_batched import BatchedEchelon

    rng = np.random.default_rng(SEEDS[2])
    host = BatchedEchelon(ncols, p, "compact", batch)
    dev = mg.GpuBatchedEchelon(ncols, p, batch)
    rank = 0
    for rows, k in ((400, 150), (900, 500), (300, 900), (200, 50)):
        x = (rng.integers(0, p, (rows, k), dtype=np.int64) @ rng.integers(0, p, (k, ncols), dtype=np.int64)) % p
        new_host = host.insert(x, 64)
        new_dev = dev.insert(x, 64)
        _check(bool(np.array_equal(new_host, new_dev)))
        _check(bool(np.array_equal(host.piv, dev.piv)))
        probe = rng.integers(0, p, (37, ncols), dtype=np.int64)
        _check(bool(np.array_equal(host.reduce(probe), dev.reduce(probe))))
        rank = len(host.piv)
    _check(bool(np.array_equal(host.rows(None), dev.rows(None))))
    empty = np.zeros((0, ncols), dtype=np.int64)
    _check(bool(np.array_equal(host.insert(empty, 64), dev.insert(empty, 64))))
    _check(rank == min(ncols, 1000))  # each insert has rank min(rows, k): 150 + 500 + 300 + 50
    _check(dev.upload_bytes > 0)
