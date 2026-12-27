"""Distinct rounded gather patterns of a cross-sector family, per strip and joint; score-free."""

import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import torch

quantum, root, famdir, out = (Path(a) for a in sys.argv[1:5])
limit = int(sys.argv[5]) if len(sys.argv) > 5 else None
sys.path.insert(0, str(quantum / "docs/evidence/tess-tglc-star-model"))
sys.path.insert(0, str(quantum / "gororoba_quantum"))
import blind_s19_ccd3_cross_score as cs  # noqa: E402


def to_signed(v):
    return v - (1 << 64) if v >= 1 << 63 else v


MULT = (to_signed(0x9E3779B97F4A7C15), to_signed(0xC2B2AE3D27D4EB4F))
INIT = (to_signed(0xCBF29CE484222325), to_signed(0x84222325CBF29CE4))


def hashes(flat):
    out = []
    for m, h0 in zip(MULT, INIT, strict=True):
        h = torch.full((flat.shape[0],), h0, dtype=torch.int64, device=flat.device)
        for b in range(flat.shape[1]):
            h = h * m + flat[:, b]
            h = h ^ (h >> 29)
        out.append(h)
    return out


family, space, world, dev = cs.prepare(root, famdir, log=lambda *a: None)
frame = world.frame
store: dict[Any, tuple[list[np.ndarray], list[np.ndarray]]] = {key: ([], []) for key in world.skies}
members, untested, started = 0, {key: 0 for key in world.skies}, time.time()
for s, a, b in family.chunks(1 << 17):
    if limit is not None and members >= limit:
        break
    P = np.asarray(s["params"][a:b])
    codes = cs.unpack_codes(np.asarray(s["codes"][a:b]))
    members += len(P)
    for sector, keys in space.strips.items():
        for i, key in enumerate(keys):
            rows = np.flatnonzero(codes[sector] == i + 1)
            untested[key] += len(P) - len(rows) if len(keys) == 1 else 0
            if not len(rows):
                continue
            sky = world.skies[key]
            tr = sky.torch_track(frame, P[rows], dev)
            ny, nx = sky.shape
            cover = (
                (tr[..., 0] >= -1.5)
                & (tr[..., 0] <= nx - 1 + 1.5)
                & (tr[..., 1] >= -1.5)
                & (tr[..., 1] <= ny - 1 + 1.5)
            )
            x = torch.round(torch.where(cover, tr[..., 0], 0.0)).to(torch.int64)
            y = torch.round(torch.where(cover, tr[..., 1], 0.0)).to(torch.int64)
            nb = tr.shape[1]
            flat = torch.arange(nb, device=dev, dtype=torch.int64)[None, :] * (ny * nx) + y * nx + x
            flat = torch.where(cover, flat, torch.full_like(flat, -1))
            h1, h2 = hashes(flat)
            store[key][0].append(h1.cpu().numpy())
            store[key][1].append(h2.cpu().numpy())
result: dict[str, Any] = {
    "members": members,
    "seconds_tracks": round(time.time() - started, 1),
    "untested": untested,
    "strips": {},
}
joint = []
for key, (a1, a2) in store.items():
    h1, h2 = np.concatenate(a1), np.concatenate(a2)
    d1, d2 = len(np.unique(h1)), len(np.unique(h2))
    result["strips"][key] = {"tested": len(h1), "distinct_h1": d1, "distinct_h2": d2, "fraction": d1 / len(h1)}
    joint.append(h1)
if all(len(j) == members for j in joint):
    combo = joint[0] * np.int64(MULT[1]) ^ joint[1]
    result["joint_distinct"] = int(len(np.unique(combo)))
    result["joint_fraction"] = result["joint_distinct"] / members
result["seconds"] = round(time.time() - started, 1)
(out / "census.json").write_text(json.dumps(result, indent=1) + "\n")
print(json.dumps(result))
