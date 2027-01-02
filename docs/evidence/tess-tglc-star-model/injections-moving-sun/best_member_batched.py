"""best_member_eight.read in whole batches on the card, with equal results.

read(images, data, members, at) takes the arguments of best_member_eight.read and returns its dictionary. That form
sends small index tables to the card for each member and orientation and leaves it waiting. Here one launch of a Triton
kernel sums all tracks of an orientation from their partial sums, and a second one takes the largest score over the
members at every place. The float32 sums keep their order, so scores and counts are equal to the bit. Tables go to the
card without blocking: a plain copy makes the host wait for every kernel in the queue.
"""

from __future__ import annotations

import functools
from typing import Any

import best_member_eight as ei
import blind_search_ccd as ccd
import numpy as np

Array = np.ndarray
GROUP = 5
BUDGET_BYTES = 2e9
INT32 = 2**31


@functools.cache
def kernels() -> tuple[Any, Any]:
    ccd._require_unfused_triton()
    import triton
    import triton.language as tl

    @triton.jit
    def sum_tracks(partials, base, out, runs, split, plane, h, w, wp, size, BLOCK: tl.constexpr):
        """out[image, track, y, x]: the partials of a track added in the order of its runs, each orbit by itself.

        SIZE is the length of one image: a count of tracks would fail at 1, which Triton passes as a constant."""
        m = tl.program_id(0)
        at = tl.program_id(1) * BLOCK + tl.arange(0, BLOCK)
        live = at < h * w
        y = at // w
        offset = (y * wp + at - y * w).to(tl.int64)
        u0 = tl.zeros((BLOCK,), tl.float32)
        w0 = tl.zeros((BLOCK,), tl.float32)
        s0 = tl.zeros((BLOCK,), tl.float32)
        u1 = tl.zeros((BLOCK,), tl.float32)
        w1 = tl.zeros((BLOCK,), tl.float32)
        s1 = tl.zeros((BLOCK,), tl.float32)
        for r in range(0, split):
            p = partials + tl.load(base + m * runs + r) + offset
            u0 += tl.load(p, mask=live, other=0.0)
            w0 += tl.load(p + 2 * plane, mask=live, other=0.0)
            s0 += tl.load(p + 3 * plane, mask=live, other=0.0)
        for r in range(split, runs):
            p = partials + tl.load(base + m * runs + r) + offset
            u1 += tl.load(p, mask=live, other=0.0)
            w1 += tl.load(p + 2 * plane, mask=live, other=0.0)
            s1 += tl.load(p + 3 * plane, mask=live, other=0.0)
        dst = out + m.to(tl.int64) * h * w + at
        tl.store(dst, u0 + u1, mask=live)
        tl.store(dst + size, w0 + w1, mask=live)
        tl.store(dst + size + size, s0 + s1, mask=live)

    @triton.jit
    def best_of_members(z, member, out, count, members, side, h, w, BLOCK: tl.constexpr):
        """At each place the largest score over the members, and how many have one. MEMBER holds (map, x, y)."""
        row = tl.program_id(0)
        col = tl.program_id(1) * BLOCK + tl.arange(0, BLOCK)
        live = col < side
        best = tl.full((BLOCK,), float("-inf"), tl.float32)
        seen = tl.zeros((BLOCK,), tl.int32)
        for k in range(0, members):
            y = tl.load(member + 3 * k + 2) + row
            x = tl.load(member + 3 * k + 1) + col
            ok = live & (y >= 0) & (y < h) & (x >= 0) & (x < w)
            src = (tl.load(member + 3 * k).to(tl.int64) * h + y) * w + x
            v = tl.load(z + src, mask=ok, other=float("-inf"))
            best = tl.maximum(best, v)
            seen += (v > float("-inf")).to(tl.int32)
        tl.store(out + row * side + col, best, mask=live)
        tl.store(count + row * side + col, seen, mask=live)

    return sum_tracks, best_of_members


def card(t: Any, table: Array) -> Any:
    """TABLE on the card without waiting for the kernels launched before."""
    return t.from_numpy(np.ascontiguousarray(table)).to("cuda", non_blocking=True)


def shared_bins(t: Any, tracks: Any, best: Any) -> Any:
    """best_member_eight.shared_bins without a count of the places inside, which would make the host wait."""
    near, room = ei.bm.NEAR_PX, ei.bm.REACH + ei.bm.NEAR_PX
    side, width, block = 2 * room + 1, 2 * near + 1, 256
    most = t.zeros((side, side), device="cuda")
    for i in range(0, len(tracks), block):
        d = best[None] - tracks[i : i + block] + room
        inside = ((d >= 0) & (d < side)).all(-1)
        which = t.arange(len(d), device="cuda")[:, None]
        flat = t.where(inside, which * side * side + d[..., 1] * side + d[..., 0], 0)
        hits = t.zeros(len(d) * side * side, device="cuda")
        hits.index_add_(0, flat.reshape(-1), inside.reshape(-1).to(t.float32))
        boxes = t.nn.functional.avg_pool2d(hits.view(-1, 1, side, side), width, stride=1, padding=near)
        most = t.maximum(most, t.round(boxes * width**2).amax(0)[0])
    return most[near:-near, near:-near]


def patterns(gpu: Any, shifts: Array) -> tuple[list[tuple[int, int]], list[Any]]:
    """The runs of bins and, for each, the distinct relative tracks and which one every track has."""
    runs = gpu.runs(GROUP)
    keys = []
    for a, e in runs:
        relative = (shifts[:, a:e] - shifts[:, a : a + 1]).reshape(len(shifts), -1)
        _, first, inverse = np.unique(
            np.ascontiguousarray(relative).view(np.dtype((np.void, relative.shape[1] * relative.itemsize))).ravel(),
            return_index=True,
            return_inverse=True,
        )
        keys.append((relative[first], inverse))
    return runs, keys


def chunks(gpu: Any, shifts: Array) -> list[tuple[int, int, Any, Any]]:
    """Consecutive tracks whose partial sums fit in BUDGET_BYTES: (first, end, runs, keys)."""
    plane = gpu.data.shape[2] * gpu.data.shape[3]
    out, start, size = [], 0, len(shifts)
    while start < len(shifts):
        runs, keys = patterns(gpu, shifts[start : start + size])
        if sum(len(k[0]) for k in keys) * 16 * plane > BUDGET_BYTES and size > 1:
            size = (size + 1) // 2
            continue
        end = min(start + size, len(shifts))
        out.append((start, end, runs, keys))
        start = end
    return out


def maps(images: Any, shifts: Array, plan: list[tuple[int, int, Any, Any]], turn: Array) -> Any:
    """images.forced of every track of SHIFTS under TURN, as one tensor (tracks, y, x)."""
    t, gpu = images.torch, images.gpu
    h, w, pad = gpu.height, gpu.width, gpu.pad
    hp, wp = gpu.data.shape[2], gpu.data.shape[3]
    parts = []
    for start, end, runs, keys in plan:
        turned = [((k.reshape(len(k), -1, 2) @ turn).reshape(len(k), -1), inverse) for k, inverse in keys]
        counts = [len(k) for k, _ in turned]
        need = sum(counts) * 4 * hp * wp
        if getattr(gpu, "pool", None) is None or gpu.pool.numel() < need:
            gpu.pool = None
            gpu.pool = t.empty(max(need, int(BUDGET_BYTES // 4)), dtype=t.float32, device="cuda")
        if 4 * gpu.count * hp * wp < INT32:
            tables = tuple(card(t, a) for a in ccd.pattern_tables(runs, turned, counts))
            gpu.launch_partials(gpu.pool[:need], tables, sum(counts), tables[2].shape[1])
        else:
            gpu.loop_partials(gpu.pool[:need].view(sum(counts), 4, hp, wp), runs, turned, counts)
        first = np.cumsum([0, *counts[:-1]])
        anchor = shifts[start:end][:, [a for a, _ in runs]] @ turn
        base = np.stack([f + inverse for f, (_, inverse) in zip(first, turned, strict=True)], axis=1) * 4 * hp * wp
        base = base + (pad + anchor[..., 1]) * wp + pad + anchor[..., 0]
        n, split, block = end - start, sum(e <= gpu.split for _, e in runs), 1024
        acc = t.empty((3, n, h, w), dtype=t.float32, device="cuda")
        kernels()[0][(n, ccd.triton_cdiv(h * w, block))](
            gpu.pool, card(t, base), acc, len(runs), split, hp * wp, h, w, wp, n * h * w, BLOCK=block
        )
        z = (acc[0] / (np.sqrt(images.kappa) * t.sqrt(t.clamp(acc[1], min=1e-30))) - images.mean) / images.scale
        z = t.where((acc[2] >= images.cover) & (acc[1] > 0) & t.isfinite(z), z, -t.inf)
        best = t.nn.functional.max_pool2d(z[:, None], 3, stride=1, padding=1)[:, 0]
        best[:, 0], best[:, -1], best[:, :, 0], best[:, :, -1] = (-t.inf,) * 4
        parts.append(best)
    return parts[0] if len(parts) == 1 else t.cat(parts)


def read(images: Any, data: dict[str, Any], members: list[int], at: tuple[int, int] = (0, 0)) -> dict[str, Any]:
    """Best score of the MEMBERS moved by AT, its rank among all eight orientations (p) and among its own (p_one)."""
    import blind_s19_cross_search as xs

    bm, times, t, reach = ei.bm, data["times"], images.torch, ei.bm.REACH
    none = {"score": None, "p": 1.0, "p_one": 1.0, "members": len(members), "scored": 0, "places": 0, "best": None}
    if not members:
        return none
    shifts, groups, reference, _ = xs.build_trials(data["pixels"][members], times, times, 0.5 * (times[0] + times[-1]))
    shapes = np.stack([np.asarray(s, dtype=np.int64) for s in shifts])
    which = np.empty(len(members), dtype=np.int64)
    for k, group in enumerate(groups):
        which[group] = k
    centers = np.rint(reference).astype(np.int64)
    middle = np.rint(centers.mean(axis=0)).astype(np.int64)
    side, (ny, nx) = 2 * reach + 1, images.shape
    if np.max(np.abs(shapes)) > images.gpu.pad:
        raise ValueError("shift beyond the padding")
    plan, tallies = chunks(images.gpu, shapes), []
    own, winner, needed, extent = np.full(len(members), -np.inf), 0, 0, [0, 0]
    best = np.zeros((len(times), 2), dtype=np.int64)
    for k, turn in enumerate(ei.TURNS):
        images.turn_to(k)
        z = maps(images, shapes, plan, turn)
        moved, edge = middle + (centers - middle) @ turn, 0 if k == 0 else ei.MARGIN
        x, y = moved.T
        here = np.flatnonzero((x >= -edge) & (x < nx + edge) & (y >= -edge) & (y < ny + edge))
        table = np.column_stack([which[here], x[here] - reach, y[here] - reach]).astype(np.int32)
        grid = t.empty((side, side), dtype=t.float32, device="cuda")
        count = t.empty((side, side), dtype=t.int32, device="cuda")
        kernels()[1][(side, ccd.triton_cdiv(side, 256))](
            z, card(t, table), grid, count, len(here), side, ny, nx, BLOCK=256
        )
        tracks = moved[:, None] + (shapes @ turn)[which]
        if k == 0:
            px, py = x[here] + at[0], y[here] + at[1]
            inside = (px >= 0) & (px < nx) & (py >= 0) & (py < ny)
            spot = which[here][inside] * ny * nx + py[inside] * nx + px[inside]
            held = count[reach + at[1], reach + at[0]].to(t.float32)
            *scores, seen = t.cat([z.reshape(-1)[card(t, spot)], held[None]]).tolist()
            own[here[inside]] = scores
            if not np.isfinite(own).any():
                images.turn_to(0)
                return none
            winner = int(np.argmax(own))
            extent = [int(v) for v in np.ptp(tracks[np.isfinite(own)], axis=0).max(axis=0)]
            best, needed = tracks[winner] + np.array(at), int(seen)
        shared = shared_bins(t, card(t, tracks), card(t, best))
        kept = (shared <= bm.SHARED * len(times)) & (count >= needed) & t.isfinite(grid)
        tallies.append(t.stack([(kept & (grid >= own[winner])).sum(), kept.sum()]))
    images.turn_to(0)
    by_turn = t.stack(tallies).tolist()
    above, places = (sum(v[i] for v in by_turn) for i in (0, 1))
    return {
        "score": float(own[winner]),
        "p": (1 + above) / (1 + places) if places >= bm.LEAST_PLACES else 1.0,
        "p_one": (1 + by_turn[0][0]) / (1 + by_turn[0][1]) if by_turn[0][1] >= bm.LEAST_PLACES else 1.0,
        "members": len(members),
        "scored": int(np.isfinite(own).sum()),
        "extent": extent,
        "places": places,
        "by_turn": by_turn,
        "best": int(members[winner]),
    }
