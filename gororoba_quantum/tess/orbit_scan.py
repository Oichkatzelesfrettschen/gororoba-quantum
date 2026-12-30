"""Shift-and-stack over orbits and rates on a CUDA card, with every running sum held in registers.

scan() returns, for each position, the largest signal-to-noise ratio over a family of orbits times a square grid of
rates, and the trial that gave it. It does the additions of the PyTorch form (scan of blind_s19_ccd3_ztf_stack.py) in
the same order and precision, and its results have the same bits. That form writes each partial sum of 77 rates back to
the card's memory, about five transfers an addition; here a thread keeps the sums of a few rates at a time and writes
one number at the end. Measured on an RTX 4070 Ti with 44 nights, 614 orbits, 5929 rates and 640 by 640 positions: 35 s
against 1010 s, and 1 GB of card memory.

Tables of one north rate row are built at a time: nights within group_days are summed on a coarse rate grid, in the
columns and rows that some rate reads. The weight is summed on a coarser grid, as there.
"""

from __future__ import annotations

import functools
import math
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

import numpy as np

CHUNKS = (7, 11, 5, 3, 2, 1)  # sums a thread holds at a time; 7 is the fastest of 7, 11 and 77 for 77 rates
# torch passes a Python float as a double and an int as a 32-bit int, so the kernels declare those types
SOURCE = r"""
extern "C" __global__ void group_sums(const float* __restrict__ maps, float* __restrict__ out,
    const int* __restrict__ first, const int* __restrict__ ix, const int* __restrict__ iy, const int* __restrict__ span,
    int side, int wide, int n, int groups) {
  const int x = blockIdx.x * blockDim.x + threadIdx.x, y = blockIdx.y, t = blockIdx.z, g = t / n, b = t % n;
  // span: the first column and row that a rate reads of a table, and the ones after the last
  if (x < span[4 * t] || x >= span[4 * t + 1] || y < span[4 * t + 2] || y >= span[4 * t + 3]) return;
  float s = 0.0f;
  for (int k = first[g]; k < first[g + 1]; k++)
    s += maps[((size_t)k * side + iy[k] + y) * side + ix[k * n + b] + x];
  out[((size_t)t * wide + y) * wide + x] = s;
}

extern "C" __global__ void roots(const float* __restrict__ shade, float* __restrict__ out, const int* __restrict__ dx,
    const int* __restrict__ dy, const int* __restrict__ east, double least, int wide, int size, int n, int groups,
    int rates, int rows) {
  const int x = blockIdx.x * blockDim.x + threadIdx.x, y = blockIdx.y * blockDim.y + threadIdx.y;
  const int u = blockIdx.z % rates, v = blockIdx.z / rates;
  if (x >= size || y >= size) return;
  float s = 0.0f;
  for (int g = 0; g < groups; g++)
    s += shade[((size_t)(g * n + east[u]) * wide + y + dy[g * rows + v]) * wide + x + dx[g * rates + u]];
  // the rate runs fastest, so that a position reads its rates in one run
  out[(((size_t)v * size + y) * size + x) * rates + u] = s > (float)least ? rsqrt(s) : 0.0f;
}

extern "C" __global__ void best_of(const float* __restrict__ table, const float* __restrict__ root,
    float* __restrict__ best, int* __restrict__ argument, const int* __restrict__ dx, const int* __restrict__ dy,
    const int* __restrict__ east, int wide, int size, int n, int groups, int rates, int rows, int coarse, int code) {
  const int x = blockIdx.x * blockDim.x + threadIdx.x, y = blockIdx.y;
  if (x >= size) return;
  const size_t at = (size_t)y * size + x, sheet = (size_t)wide * wide;
  const int small = size / coarse;
  float top = best[at];
  int which = argument[at];
  for (int v = 0; v < rows; v++) {
    const float* scale = root + (((size_t)v * small + y / coarse) * small + x / coarse) * rates;
    for (int u = 0; u < rates; u += CHUNK) {
      float s[CHUNK];
      #pragma unroll
      for (int j = 0; j < CHUNK; j++) s[j] = 0.0f;
      for (int g = 0; g < groups; g++) {
        const float* row = table + (size_t)(g * n) * sheet + (size_t)(y + dy[g * rows + v]) * wide + x;
        #pragma unroll
        for (int j = 0; j < CHUNK; j++) s[j] += row[(size_t)east[u + j] * sheet + dx[g * rates + u + j]];
      }
      #pragma unroll
      for (int j = 0; j < CHUNK; j++) {
        const float value = s[j] * scale[u + j];
        if (scale[u + j] > 0.0f && value > top) { top = value; which = code + v * rates + u + j; }
      }
    }
  }
  best[at] = top;
  argument[at] = which;
}
"""


@dataclass(frozen=True)
class Grid:
    """The constants of a stack: half-width of the positions, half-window in days, epoch, night groups, weight grid."""

    half: int
    window: float
    epoch: float
    group_days: float
    group_rate: float
    coarse: int


@dataclass(frozen=True)
class Plan:
    """Every index the kernels read that no orbit changes."""

    groups: list[list[int]]
    lag: np.ndarray  # [night, tick], arcsec a night moves against the middle of its group
    east: np.ndarray  # the tick of each rate
    fine: np.ndarray  # [group, rate], first column or row in a table of the maps
    rough: np.ndarray  # the same in a table of the weight
    reach: int


def plan(times: np.ndarray, rates: np.ndarray, grid: Grid) -> Plan:
    groups: list[list[int]] = []
    for k, t in enumerate(times):
        if groups and t - times[groups[-1][0]] <= grid.group_days:
            groups[-1].append(k)
        else:
            groups.append([k])
    middle = np.array([float(times[g].mean()) for g in groups])
    span, reach = math.ceil(np.abs(rates).max() / grid.group_rate), int(np.abs(rates).max() * grid.window) + 4
    own = np.concatenate([np.full(len(g), m) for g, m in zip(groups, middle, strict=True)])
    lag = np.multiply.outer(np.arange(-span, span + 1) * grid.group_rate, times - own).T
    far = reach + np.multiply.outer(middle - grid.epoch, rates)
    # np.rint and round() both take a half to the even side
    east = np.rint(rates / grid.group_rate) + span
    return Plan(groups, lag, east.astype(int), np.rint(far), np.rint(far / grid.coarse), reach)


def spans(first: np.ndarray, extent: int, east: np.ndarray, rows: np.ndarray, ticks: int) -> np.ndarray:
    """First and end column, first and end row of each table [group, tick] that the rates of these rows read."""
    out = np.zeros((len(first), ticks, 4))
    for b in range(ticks):
        some = first[:, east == b]
        if some.shape[1]:
            out[:, b, 0], out[:, b, 1] = some.min(1), some.max(1) + extent
    out[:, :, 2], out[:, :, 3] = first[:, rows].min(1)[:, None], (first[:, rows].max(1) + extent)[:, None]
    return out


@functools.cache
def _kernels(chunk: int) -> tuple[Any, Any, Any]:
    import torch

    text = f"#define CHUNK {chunk}\n{SOURCE}"
    group_sums, roots, best_of = (torch.cuda._compile_kernel(text, name) for name in ("group_sums", "roots", "best_of"))
    return group_sums, roots, best_of


def scan(
    top: np.ndarray,
    weight: np.ndarray,
    times: np.ndarray,
    offsets: np.ndarray,
    rates: np.ndarray,
    grid: Grid,
    progress: Callable[[int], None] | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    """The largest S at each position within grid.half of the reference path, and the trial that gave it.

    top and weight are the float32 numerator and weight of each night, [night, row, column], about the path;
    offsets[c, k] is orbit c's place at times[k] against the path. The code of a trial is (c * R + north) * R + east,
    and -1 where no trial has weight. A quarter of the weight at the middle of the maps is the least a trial needs."""
    import torch

    if not torch.cuda.is_available():
        raise RuntimeError("orbit_scan needs a CUDA card")
    device = torch.device("cuda")

    def on_card(values: np.ndarray) -> torch.Tensor:
        return torch.as_tensor(np.ascontiguousarray(values.astype(np.int32)), device=device)

    p, side, count = plan(times, rates, grid), top.shape[1], len(rates)
    half, size, coarse, ticks, nights = side // 2, 2 * grid.half, grid.coarse, p.lag.shape[1], len(times)
    wide, small, shorter = size + 2 * p.reach, (size + 2 * p.reach) // coarse, size // coarse
    group_sums, roots, best_of = _kernels(next(c for c in CHUNKS if count % c == 0))
    if size % coarse or (np.diff(rates) <= 0).any() or len(offsets) * count**2 > np.iinfo(np.int32).max:
        raise ValueError("the grid is no whole number of blocks, the rates do not rise, or the trials pass 32 bits")
    maps, load = (torch.as_tensor(m.astype(np.float32, copy=False), device=device) for m in (top, weight))
    pooled = torch.nn.functional.avg_pool2d(load[:, None, : 2 * half, : 2 * half], coarse)[:, 0].contiguous()
    least = 0.25 * float(load[:, half - 60 : half + 61, half - 60 : half + 61].mean((1, 2)).sum())
    tables = len(p.groups) * ticks
    first, east, dx, px = (on_card(v) for v in (np.cumsum([0, *map(len, p.groups)]), p.east, p.fine, p.rough))
    rows = [(int(a), np.flatnonzero(p.east == a)) for a in np.unique(p.east)]
    each: list[tuple[Any, ...]] = [
        (a, v, *(on_card(h[:, v]) for h in (p.fine, p.rough)))
        + tuple(on_card(spans(h, e, p.east, v, ticks).ravel()) for h, e in ((p.fine, size), (p.rough, shorter)))
        for a, v in rows
    ]
    table = torch.empty((tables, wide, wide), device=device)
    shade = torch.empty((tables, small, small), device=device)
    root = torch.empty((max(len(v) for _, v in rows), shorter, shorter, count), device=device)
    best = torch.full((size, size), -torch.inf, device=device)
    argument = torch.full((size, size), -1, device=device, dtype=torch.int32)
    start = half - grid.half - p.reach

    def launches(extent: int, block: int) -> int:
        return -(-extent // block)

    for c in range(len(offsets)):
        shift = offsets[c][:, :, None] + p.lag[:, None, :] + half - grid.half - p.reach  # [night, axis, tick]
        x, y = (np.rint(shift[:, k]) for k in (0, 1))
        xs, ys = (np.rint(shift[:, k] / coarse) for k in (0, 1))
        low, high = min(m.min() for m in (x, y, xs, ys)), max(x.max(), y.max())
        if low < 0 or high + wide > side or max(xs.max(), ys.max()) + small > pooled.shape[1]:
            raise ValueError(f"orbit {c} leaves the maps, whose margin is {start} cells")
        packed = np.concatenate([x.ravel(), xs.ravel(), y.T.ravel(), ys.T.ravel()]).astype(np.int32)
        ix, jx, iy, jy = torch.as_tensor(packed).pin_memory().to(device, non_blocking=True).split(nights * ticks)
        for a, v, dy, py, seen, dim in each:
            group_sums(
                grid=(launches(wide, 256), wide, tables),
                block=(256, 1, 1),
                args=[maps, table, first, ix, iy[a * nights :], seen, side, wide, ticks, len(p.groups)],
            )
            group_sums(
                grid=(launches(small, 256), small, tables),
                block=(256, 1, 1),
                args=[pooled, shade, first, jx, jy[a * nights :], dim, pooled.shape[1], small, ticks, len(p.groups)],
            )
            roots(
                grid=(launches(shorter, 32), launches(shorter, 4), count * len(v)),
                block=(32, 4, 1),
                args=[shade, root, px, py, east, least, small, shorter, ticks, len(p.groups), count, len(v)],
            )
            best_of(
                grid=(launches(size, 128), size, 1),
                block=(128, 1, 1),
                args=[
                    table,
                    root,
                    best,
                    argument,
                    dx,
                    dy,
                    east,
                    wide,
                    size,
                    ticks,
                    len(p.groups),
                    count,
                    len(v),
                    coarse,
                ]
                + [(c * count + int(v[0])) * count],
            )
        if progress:
            progress(c)
    return best.cpu().numpy(), argument.cpu().numpy().astype(np.int64)
