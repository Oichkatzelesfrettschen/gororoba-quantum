"""Edge-bin weights of the B1 null and injection gates on one remote field (remote-field-photometry.md).

Usage: remote_field_edge_variance.py replay WORKDIR RAW SECTOR CCD SQUARE OUT | pairs OUT | scatter OUT
replay runs run_field at 0.5 electrons/s with spies on contrast, field_stage and response. It prints the surviving
offset pairs of both null directions and, for each injected copy, the bin with the smallest center variance. It
saves the arrays to OUT/diag.npz. pairs reads that file and, for each side of each offset pair of the forward null,
prints the effective size of the primary weights and the bin with the largest weight. It also prints whether that
bin is the first or last bin of a run of common bins. scatter compares, over the forward null's 84 offset tracks,
each bin's B1 amplitude less its track median in units of the stated center standard deviation, for bins within one
bin of a run edge against the other bins.
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import remote_field_photometry as rfp  # noqa: E402

store = {}
calls = [0]


def contrast_spy(amplitude, variance, **kw):
    c = ORIGINAL["contrast"](amplitude, variance, **kw)
    n = sum(k.endswith("_keep") for k in store)
    store[f"contrast{n}_keep"] = c["keep"]
    store[f"contrast{n}_variance"] = np.asarray(variance)
    store[f"contrast{n}_amplitude"] = np.asarray(amplitude)
    print("contrast", n, "kept_pairs", int(c["keep"].sum()), sep="\t", flush=True)
    return c


def field_stage_spy(src, sector, track, lower_grids):
    out = ORIGINAL["field_stage"](src, sector, track, lower_grids)
    store["times"] = np.asarray(src.time, float)
    print("support", out["support"]["forward"], out["support"]["reverse"], sep="\t", flush=True)
    return out


def response_spy(before, after, variance, flux):
    k = calls[0]
    calls[0] += 1
    v = np.asarray(variance)
    store[f"resp{k}_variance"] = v
    ok = np.isfinite(v) & (v > 0)
    i = int(np.nanargmin(np.where(ok, v, np.nan)))
    lowest = " ".join(f"{x:.4g}" for x in np.sort(v[ok])[:5])
    print("resp", k, "min_bin", i, f"{store['times'][i]:.4f}", lowest, f"{np.median(v[ok]):.4g}", sep="\t", flush=True)
    return ORIGINAL["response"](before, after, variance, flux)


ORIGINAL = {"contrast": rfp.contrast, "field_stage": rfp.field_stage, "response": rfp.response}


def replay(workdir, raw, sector, ccd, square, out):
    rfp.contrast, rfp.field_stage, rfp.response = contrast_spy, field_stage_spy, response_spy
    try:
        rfp.run_field(Path(workdir), Path(raw), int(sector), int(ccd), square, [0.5])
    finally:
        np.savez(Path(out) / "diag.npz", **store)


def run_edges(index):
    breaks = np.diff(index) > 1
    return set(index[np.r_[True, breaks]].tolist()) | set(index[np.r_[breaks, True]].tolist())


def pairs(out):
    d = np.load(Path(out) / "diag.npz")
    amplitude, variance = d["contrast0_amplitude"], d["contrast0_variance"]
    n = amplitude.shape[1]
    ok = np.isfinite(amplitude).all(2) & np.isfinite(variance).all(2) & (variance > 0).all(2)
    common = ok[0] & ok[1:43] & ok[43:]
    pair_variance = (variance[0] + variance[1:]).reshape(2, 42, n, 2)[..., 0]
    print("side", "pair", "common", "effective", "top_bin", "top_weight", "top_at_run_edge", sep="\t")
    for side in range(2):
        for pair in range(42):
            c = common[pair]
            w = np.zeros(n)
            w[c] = pair_variance[side, pair, c].min() / pair_variance[side, pair, c]
            w /= w.sum()
            top = int(np.argmax(w))
            edge = top in run_edges(np.flatnonzero(c))
            print(side, pair, int(c.sum()), f"{1 / (w @ w):.2f}", top, f"{w[top]:.4f}", edge, sep="\t")


def scatter(out):
    d = np.load(Path(out) / "diag.npz")
    amplitude, variance = d["contrast0_amplitude"][1:, :, 0], d["contrast0_variance"][1:, :, 0]
    z, ratio, at_edge = [], [], []
    for a, v in zip(amplitude, variance, strict=True):
        index = np.flatnonzero(np.isfinite(a) & np.isfinite(v) & (v > 0))
        if index.size < 50:
            continue
        near = {j for e in run_edges(index) for j in (e - 1, e, e + 1)}
        z.append((a[index] - np.median(a[index])) / np.sqrt(v[index]))
        ratio.append(v[index] / np.median(v[index]))
        at_edge.append(np.isin(index, list(near)))
    z, ratio, at_edge = np.concatenate(z), np.concatenate(ratio), np.concatenate(at_edge)
    print("bins", "count", "rms_z", "robust_z", "median_variance_ratio", sep="\t")
    for label, mask in (("edge", at_edge), ("interior", ~at_edge)):
        x = z[mask]
        robust = 1.4826 * np.median(abs(x - np.median(x)))
        rms = np.sqrt(np.mean(x**2))
        print(label, x.size, f"{rms:.3f}", f"{robust:.3f}", f"{np.median(ratio[mask]):.3f}", sep="\t")


if __name__ == "__main__":
    if sys.argv[1:2] == ["replay"] and len(sys.argv) == 8:
        replay(*sys.argv[2:])
    elif sys.argv[1:2] == ["pairs"] and len(sys.argv) == 3:
        pairs(sys.argv[2])
    elif sys.argv[1:2] == ["scatter"] and len(sys.argv) == 3:
        scatter(sys.argv[2])
    else:
        raise SystemExit(__doc__)
