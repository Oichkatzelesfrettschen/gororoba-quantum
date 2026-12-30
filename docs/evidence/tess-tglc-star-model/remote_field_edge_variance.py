"""Edge-bin weights of the B1 null and injection gates on one remote field (remote-field-photometry.md).

Usage: remote_field_edge_variance.py replay WORKDIR RAW SECTOR CCD SQUARE OUT | pairs OUT | scatter OUT
replay runs run_field at 0.5 electrons/s with spies on contrast, field_stage and response. It prints the surviving
offset pairs of both null directions and, for each injected copy, the bin with the smallest center variance. It
saves the arrays to OUT/diag.npz. pairs reads that file and, for each side of each offset pair of the forward null,
prints the effective size of the primary weights and the bin with the largest weight. It also prints whether that
bin is the first or last bin of a run of common bins. scatter compares, over the forward null's 84 offset tracks and
for each fit (0 the median template, whose variance sets the null weights; 1 the bin template), each bin's amplitude
less its track median, in units of its stated standard deviation and in units of the track's median standard
deviation, for bins within one bin of a run edge against the other bins, and for run starts and run ends apart.
The ratio of squared raw spread to median stated variance, at edges over inside, measures how far the stated
variance understates the edge deviation. It then divides, at each bin, the variance
of the offset amplitudes across tracks by the median stated variance there.
"""

import sys
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import remote_field_photometry as rfp  # noqa: E402

store: dict[str, Any] = {}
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
    Path(out).mkdir(parents=True, exist_ok=True)
    try:
        rfp.run_field(Path(workdir), Path(raw), int(sector), int(ccd), square, [0.5])
    finally:
        rfp.contrast, rfp.field_stage, rfp.response = (ORIGINAL[k] for k in ("contrast", "field_stage", "response"))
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
    print("fit", "bins", "count", "rms_z", "robust_z", "median_variance_ratio", "raw_spread", "signed_median", sep="\t")
    for fit in (0, 1):
        scatter_fit(d, fit)
    print("fit", "bins", "count", "median_empirical_over_stated", sep="\t")
    for fit in (0, 1):
        calibration_fit(d, fit)


def edge_mask(index, which="both"):
    breaks = np.diff(index) > 1
    starts, ends = index[np.r_[True, breaks]], index[np.r_[breaks, True]]
    chosen = {"both": np.r_[starts, ends], "start": starts, "end": ends}[which]
    near = {j for e in chosen.tolist() for j in (e - 1, e, e + 1)}
    return np.isin(index, list(near))


def scatter_fit(d, fit):
    amplitude, variance = d["contrast0_amplitude"][1:, :, fit], d["contrast0_variance"][1:, :, fit]
    z, ratio, at_edge, raw, at_start, at_end = [], [], [], [], [], []
    for a, v in zip(amplitude, variance, strict=True):
        index = np.flatnonzero(np.isfinite(a) & np.isfinite(v) & (v > 0))
        if index.size < 50:
            continue
        deviation = a[index] - np.median(a[index])
        z.append(deviation / np.sqrt(v[index]))
        raw.append(deviation / np.sqrt(np.median(v[index])))
        ratio.append(v[index] / np.median(v[index]))
        at_edge.append(edge_mask(index))
        at_start.append(edge_mask(index, "start"))
        at_end.append(edge_mask(index, "end"))
    z, ratio, at_edge, raw, at_start, at_end = (np.concatenate(x) for x in (z, ratio, at_edge, raw, at_start, at_end))
    understatement = {}
    for label, mask in (("edge", at_edge), ("interior", ~at_edge), ("run_start", at_start), ("run_end", at_end)):
        x, r = z[mask], raw[mask]
        robust = 1.4826 * np.median(abs(x - np.median(x)))
        spread = 1.4826 * np.median(abs(r - np.median(r)))
        rms = np.sqrt(np.mean(x**2))
        row = (f"{rms:.3f}", f"{robust:.3f}", f"{np.median(ratio[mask]):.3f}", f"{spread:.3f}", f"{np.median(r):.3f}")
        print(fit, label, x.size, *row, sep="\t")
        understatement[label] = spread**2 / np.median(ratio[mask])
    edge_over_interior = understatement["edge"] / understatement["interior"]
    print(fit, "understatement_edge_over_interior", f"{edge_over_interior:.2f}", sep="\t")


def calibration_fit(d, fit):
    amplitude, variance = d["contrast0_amplitude"][1:, :, fit], d["contrast0_variance"][1:, :, fit]
    ok = np.isfinite(amplitude) & np.isfinite(variance) & (variance > 0)
    tracks = ok.sum(1) >= 50
    a = np.where(ok, amplitude - np.nanmedian(np.where(ok, amplitude, np.nan), axis=1, keepdims=True), np.nan)[tracks]
    v = np.where(ok, variance, np.nan)[tracks]
    counts = np.isfinite(a).sum(0)
    usable = np.flatnonzero(counts >= 20)
    empirical = np.nanvar(a[:, usable], axis=0, ddof=1)
    stated = np.nanmedian(v[:, usable], axis=0)
    ratio = empirical / stated
    edge = edge_mask(usable)
    for label, mask in (("edge", edge), ("interior", ~edge)):
        print(fit, label, int(mask.sum()), f"{np.median(ratio[mask]):.3f}", sep="\t")


if __name__ == "__main__":
    if sys.argv[1:2] == ["replay"] and len(sys.argv) == 8:
        replay(*sys.argv[2:])
    elif sys.argv[1:2] == ["pairs"] and len(sys.argv) == 3:
        pairs(sys.argv[2])
    elif sys.argv[1:2] == ["scatter"] and len(sys.argv) == 3:
        scatter(sys.argv[2])
    else:
        raise SystemExit(__doc__)
