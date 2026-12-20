"""GLS-Walsh forced photometry along a known orbit, scored against offset and reversed tracks.

Subcommands, run on the compute workstation from the repository's Python environment:
  tno2 OUT SECTOR T_MAX STEM
                           2010 WD81 in OUT/SECTOR (the tno2_forced_recovery.py layout) -> OUT/SECTOR/STEM.npz and
                           .tsv at 5.0 day lags, STEM-tmaxT.npz otherwise; an existing STEM.npz stops the run
  ed138 CONTROLS SECTOR T_MAX STEM
                           the ED138 control in CONTROLS/SECTOR (sector 39 from CONTROLS/../raw) -> same files there
                           (combine, drift and fluxscale read the retained 5.0 day gls.npz of the unnormalized kernel)
  combine OUT S1,S2,...    concatenate the sectors' bins per track -> OUT/gls-combined.tsv
  score TSV...             calibrated scores of each table against its 84 offset tracks, with its NaN track count
  nulltrend TSV...         per table and statistic, the Spearman correlation of offset S/N with |offset| and the
                           median offset S/N within 16 px and beyond 32 px
  drift OUT S1,S2,...      quartiles of the Walsh drift ratio over each sector's 84 offset tracks, and the forward's
  contrib NPZ TRACK        one track's S/N, its five largest per-bin shares and the bins within 0.5 d of mid-sector,
                           each with its variance over the track median
  gapvar NPZ LO HI         median bin variance over the track median in [LO, HI] days from mid-sector, forward
                           beside the offset quartiles
  robust NPZ...            calibrated IVW and Huber scores of each field from the same bins
  fluxscale OUT SECTOR     cadence count and spacing, ePSF grid sum, median cube flux and forward amplitude x grid sum
  fluxcombine NPZ...       offset-corrected inverse-variance combination of the sectors' forward amplitudes
  clipfrac NPZ...          fraction of bins beyond the Huber constant, forward and over the offset tracks
  nullcentre NPZ...        median offset-track S/N under IVW and Huber
PREDICTIONS-gls-walsh.md holds the forecast, committed before any run. The track map holds every worker's copy of the
residual cube: sector 59 and 73 runs at 32 workers reached the 16 GiB cap of a5-run, and GOROROBA_WORKERS=12 fits.
"""

from __future__ import annotations

import os
import sys
from functools import partial
from pathlib import Path

import numpy as np
from scipy.stats import rankdata

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2] / "gororoba_quantum"))

import parallel  # noqa: E402
from tess.dyadic_calibration import ivw_matched_amplitude, walsh_hadamard_null_calibration  # noqa: E402
from tess.effective_psf import get_psf  # noqa: E402
from tess.gls_photometry import HUBER_C, gls_track_amplitudes, huber_track_amplitude  # noqa: E402
from tess.star_subtract import fit_cube, subtract_star_model  # noqa: E402

OFFSETS = np.r_[0.0, np.linspace(-48, -8, 42), np.linspace(8, 48, 42)]
# The background lags reach from 1.5 days to T_MAX days; a run at another T_MAX writes gls-tmaxT.npz and .tsv.
T_MAX = 5.0
HEADER = "track\toffset\tamplitude\tstandard_error\tsnr\tbins\twalsh_snr_high\n"


def residual(src):
    matrix, _, over, *_ = get_psf(src, factor=2, psf_size=11, edge_compression=1e-4)
    params = fit_cube(matrix, src, over, power=1.4, reject_flagged=True)
    res, failed = subtract_star_model(src.flux, matrix, params, src.size)
    if failed.any() or not (np.isfinite(params).all() and np.isfinite(res).all()):
        raise ValueError("star model failed")
    a = res.astype(float)
    a[src.pixel_mask] = np.nan
    return a, np.nanmedian(params[:, :529], axis=0).reshape(23, 23)


def _stack(curve, a, t, grid, t_max):
    # The per-bin amplitudes survive a track too sparse for one statistic; summary() reports each statistic alone.
    return gls_track_amplitudes(a, t, curve, grid, t_max_days=t_max)


def summary(amplitudes, variances):
    try:
        ivw = ivw_matched_amplitude(amplitudes, variances)
    except ValueError:
        return [np.nan] * 5
    try:
        walsh = walsh_hadamard_null_calibration(amplitudes, variances).snr_high_sequency
    except ValueError:
        walsh = np.nan
    return [ivw.amplitude, ivw.standard_error, ivw.snr, ivw.n_valid, walsh]


def measure(src, times, pos, folder, t_max, stem):
    t = src.time
    a, grid = residual(src)
    xy = src.wcs.all_world2pix(np.stack([np.interp(t, times, c) for c in pos.T], 1), 0)
    rev = src.wcs.all_world2pix(np.stack([np.interp(t[0] + t[-1] - t, times, c) for c in pos.T], 1), 0)
    along = xy[-1] - xy[0]
    normal = np.array([-along[1], along[0]]) / np.linalg.norm(along)
    curves = [xy + o * normal for o in OFFSETS] + [rev]
    stacks = parallel.ordered_map(partial(_stack, a=a, t=t, grid=grid, t_max=t_max), curves)
    amps = np.stack([s[0] for s in stacks])
    variances = np.stack([s[1] for s in stacks])
    # gls.npz and gls-tmax*.npz hold amplitudes of the unnormalized kernel; later runs name their own stem, and no run
    # replaces a retained table, since a record cites each by its stem and the commit that wrote it.
    stem = stem if t_max == T_MAX else f"{stem}-tmax{t_max:g}"
    if (folder / f"{stem}.npz").exists():
        raise SystemExit(f"{folder / stem}.npz exists; name a new stem")
    np.savez_compressed(folder / f"{stem}.npz", amplitudes=amps, variances=variances, time=t)
    write_table(folder / f"{stem}.tsv", amps, variances)


def write_table(path, amps, variances):
    tags = ["forward"] * len(OFFSETS) + ["reverse"]
    offsets = [*OFFSETS, 0.0]
    lines = [HEADER]
    for tag, offset, am, va in zip(tags, offsets, amps, variances, strict=True):
        lines.append("\t".join(str(v) for v in [tag, offset, *summary(am, va)]) + "\n")
    partial_file = path.with_suffix(".partial")
    partial_file.write_text("".join(lines))
    partial_file.replace(path)
    print("".join(lines[:2] + lines[-1:]), end="")


def tno2(out, n, t_max, stem):
    import tno2_forced_recovery as tf

    src = tf.source(out, n)
    if src is None:
        raise SystemExit(f"sector {n}: square leaves the science pixels")
    times, pos = tf.ephemeris(out / str(n) / "ephem.json")
    measure(src, times, pos, out / str(n), t_max, stem)


def ed138(controls, n, t_max, stem):
    from paired_fields import ephemeris, read_source

    here = Path.cwd()
    if n == 39:
        from sector39 import load_source

        os.chdir(controls.parent)
        try:
            src = load_source()
            times, pos = ephemeris(n)
        finally:
            os.chdir(here)
    else:
        os.chdir(controls / str(n))
        try:
            loaded = read_source(n, 140)
        finally:
            os.chdir(here)
        if loaded is None:
            raise SystemExit(f"sector {n}: square leaves the science pixels")
        src, times, pos = loaded
    (controls / str(n)).mkdir(exist_ok=True)
    measure(src, times, pos, controls / str(n), t_max, stem)


def combine(out, sectors):
    if len(set(sectors)) != len(sectors):
        raise SystemExit("combine: a sector repeats")
    loaded = [np.load(out / str(n) / "gls.npz") for n in sectors]
    times = np.concatenate([d["time"] for d in loaded])
    if not np.all(np.diff(times) > 0):
        raise SystemExit("combine: sectors must be listed in time order; the Walsh statistic reads bin order")
    amps = np.concatenate([d["amplitudes"] for d in loaded], axis=1)
    variances = np.concatenate([d["variances"] for d in loaded], axis=1)
    write_table(out / "gls-combined.tsv", amps, variances)


def calibrated(table):
    """Score the forward and reversed tracks of one table against its 84 offset tracks.

    The score is (S/N - median of the offset S/N) / (1.4826 MAD of the offset S/N), for the IVW S/N and for the
    Walsh high-sequency S/N; an offset track with a NaN S/N leaves that null, and a track with a NaN in either
    statistic is counted.
    """
    rows = [line.split("\t") for line in Path(table).read_text().splitlines()[1:]]
    forward = [r for r in rows if r[0] == "forward" and float(r[1]) == 0.0]
    offsets = [r for r in rows if r[0] == "forward" and float(r[1]) != 0.0]
    reverse = [r for r in rows if r[0] == "reverse"]
    if len(forward) != 1 or len(reverse) != 1 or len(offsets) != len(OFFSETS) - 1:
        raise ValueError(f"{table}: expected one forward, one reverse and {len(OFFSETS) - 1} offset rows")
    result = {"nan_tracks": sum(not (np.isfinite(float(r[4])) and np.isfinite(float(r[6]))) for r in rows)}
    for column, name in ((4, "ivw"), (6, "walsh")):
        null = np.array([float(r[column]) for r in offsets])
        null = null[np.isfinite(null)]
        centre = float(np.median(null))
        scale = 1.4826 * float(np.median(np.abs(null - centre)))
        if not (np.isfinite(scale) and scale > 0):
            raise ValueError(f"{table}: the offset {name} S/N has no spread to calibrate against")
        result[f"{name}_null_scatter"] = scale
        result[f"{name}_forward"] = (float(forward[0][column]) - centre) / scale
        result[f"{name}_reverse"] = (float(reverse[0][column]) - centre) / scale
        # The tail of the null: the largest offset score and how many offsets reach the forward S/N.
        result[f"{name}_offset_max"] = (float(np.max(null)) - centre) / scale
        result[f"{name}_offsets_at_or_above"] = int(np.sum(null >= float(forward[0][column])))
    return result


def score(tables):
    keys = [
        "nan_tracks",
        "ivw_null_scatter",
        "ivw_forward",
        "ivw_reverse",
        "ivw_offset_max",
        "ivw_offsets_at_or_above",
        "walsh_null_scatter",
        "walsh_forward",
        "walsh_reverse",
        "walsh_offset_max",
        "walsh_offsets_at_or_above",
    ]
    print("\t".join(["table", *keys]))
    for table in tables:
        result = calibrated(table)
        print("\t".join([table, *(str(result[k]) if isinstance(result[k], int) else f"{result[k]:.3f}" for k in keys)]))


def nulltrend(tables):
    print("table\tstatistic\tspearman_abs_offset\tmedian_within_16px\tmedian_beyond_32px")
    for table in tables:
        rows = [line.split("\t") for line in Path(table).read_text().splitlines()[1:]]
        offsets = [r for r in rows if r[0] == "forward" and float(r[1]) != 0.0]
        distance = np.array([abs(float(r[1])) for r in offsets])
        for column, name in ((4, "ivw"), (6, "walsh")):
            snr = np.array([float(r[column]) for r in offsets])
            keep = np.isfinite(snr)
            # Each |offset| occurs twice, so ties take their average rank, as Spearman's coefficient requires.
            ranks = [rankdata(v[keep]) for v in (distance, snr)]
            rho = float(np.corrcoef(*ranks)[0, 1])
            near = float(np.median(snr[keep & (distance <= 16)]))
            far = float(np.median(snr[keep & (distance > 32)]))
            print(f"{table}\t{name}\t{rho:.3f}\t{near:.3f}\t{far:.3f}")


def drift(out, sectors):
    print("sector\toffsets\tdrift_q25\tdrift_median\tdrift_q75\tforward_drift")
    for n in sectors:
        loaded = np.load(out / str(n) / "gls.npz")
        amps, variances = loaded["amplitudes"], loaded["variances"]
        ratios = []
        for i in range(1, len(OFFSETS)):
            try:
                ratios.append(walsh_hadamard_null_calibration(amps[i], variances[i]).drift_ratio)
            except ValueError:
                continue
        forward = walsh_hadamard_null_calibration(amps[0], variances[0]).drift_ratio
        q25, q50, q75 = np.quantile(ratios, [0.25, 0.5, 0.75])
        print(f"{n}\t{len(ratios)}\t{q25:.3f}\t{q50:.3f}\t{q75:.3f}\t{forward:.3f}")


def fluxscale(out, n):
    import tno2_forced_recovery as tf

    src = tf.source(out, n)
    if src is None:
        raise SystemExit(f"sector {n}: square leaves the science pixels")
    _, grid = residual(src)
    science = np.array(src.flux, dtype=float)
    science[np.broadcast_to(np.asarray(src.pixel_mask, dtype=bool), science.shape)] = np.nan
    loaded = np.load(out / str(n) / "gls.npz")
    ivw = ivw_matched_amplitude(loaded["amplitudes"][0], loaded["variances"][0])
    print(
        "sector\tcadences\tcadence_days\tgrid_sum\tgrid_max\tmedian_cube_flux\tforward_amplitude\tamplitude_x_grid_sum"
    )
    print(
        f"{n}\t{len(src.time)}\t{float(np.median(np.diff(src.time))):.6f}\t{float(grid.sum()):.6g}\t"
        f"{float(grid.max()):.6g}\t{float(np.nanmedian(science)):.6g}\t{ivw.amplitude:.6g}\t"
        f"{ivw.amplitude * float(grid.sum()):.6g}"
    )


def contrib(npz, track):
    """Print one track's IVW S/N, its five largest per-bin shares, and the bins within 0.5 day of mid-sector.

    Each line gives the bin time from mid-sector, its share of the S/N, its variance over the track median and its own
    S/N; a bin listed twice is both a large share and near mid-sector.
    """
    loaded = np.load(npz)
    amps, variances, t = loaded["amplitudes"][track], loaded["variances"][track], loaded["time"]
    ok = np.isfinite(amps) & np.isfinite(variances) & (variances > 0)
    weights = np.where(ok, 1.0 / np.where(ok, variances, 1.0), 0.0)
    share = np.where(ok, weights * np.nan_to_num(amps), 0.0) / np.sqrt(weights.sum())
    mid = 0.5 * (t[0] + t[-1])
    gap = int(np.argmax(np.diff(t)))
    median_variance = float(np.median(variances[ok]))
    print(
        f"# {npz} track {track}: S/N {share.sum():.3f} over {int(ok.sum())} bins; largest gap {t[gap] - mid:+.3f} to "
        f"{t[gap + 1] - mid:+.3f} d from mid-sector"
    )
    print("t_minus_mid\tshare\tvariance_over_median\tbin_snr")
    near = np.flatnonzero(ok & (np.abs(t - mid) < 0.5))
    for i in [*np.argsort(-share)[:5], *near]:
        ratio = variances[i] / median_variance
        print(f"{t[i] - mid:+.3f}\t{share[i]:.3f}\t{ratio:.4f}\t{amps[i] / np.sqrt(variances[i]):.2f}")


def gapvar(npz, lo, hi):
    """Compare the bin variances of the forward track with the offset tracks inside one stretch of time.

    For each track the statistic is the median, over its bins whose time from mid-sector lies in [lo, hi] days, of the
    bin variance over that track's median bin variance; the forward value is printed beside the quartiles over the
    offset tracks.
    """
    loaded = np.load(npz)
    variances, t = loaded["variances"], loaded["time"]
    mid = 0.5 * (t[0] + t[-1])
    inside = (t - mid >= lo) & (t - mid <= hi)
    ratios = []
    for row in variances[: len(OFFSETS)]:
        ok = np.isfinite(row) & (row > 0)
        ratios.append(float(np.median(row[ok & inside] / np.median(row[ok]))) if (ok & inside).any() else np.nan)
    offsets = np.array(ratios[1:])
    q25, q50, q75 = np.nanquantile(offsets, [0.25, 0.5, 0.75])
    print(f"{npz}\t{lo:+.3f}\t{hi:+.3f}\t{int(inside.sum())}\t{ratios[0]:.4f}\t{q25:.4f}\t{q50:.4f}\t{q75:.4f}")


def _snr(estimator, amplitudes, variances):
    try:
        return estimator(amplitudes, variances).snr
    except ValueError:
        return np.nan


def robust(npzs):
    """Score each field's tracks with the inverse-variance mean and the Huber M-estimate from the same bins.

    For each estimator the calibrated score is (S/N - median of the 84 offset S/N) / (1.4826 MAD of the offset S/N),
    as calibrated() computes for a table; at_or_above counts the offsets whose S/N reaches the forward's.
    """
    columns = ["null_scatter", "forward", "reverse", "offset_max", "at_or_above"]
    print("\t".join(["npz", *(f"{e}_{c}" for e in ("ivw", "huber") for c in columns)]))
    for npz in npzs:
        loaded = np.load(npz)
        amps, variances = loaded["amplitudes"], loaded["variances"]
        if amps.shape[0] != len(OFFSETS) + 1:
            raise ValueError(f"{npz}: expected {len(OFFSETS) + 1} tracks")
        cells = []
        for estimator in (ivw_matched_amplitude, huber_track_amplitude):
            snr = np.array([_snr(estimator, a, v) for a, v in zip(amps, variances, strict=True)])
            null = snr[1 : len(OFFSETS)]
            null = null[np.isfinite(null)]
            centre = float(np.median(null))
            scale = 1.4826 * float(np.median(np.abs(null - centre)))
            if not (np.isfinite(scale) and scale > 0):
                raise ValueError(f"{npz}: the offset S/N has no spread to calibrate against")
            cells += [
                f"{scale:.3f}",
                f"{(snr[0] - centre) / scale:.3f}",
                f"{(snr[-1] - centre) / scale:.3f}",
                f"{(float(np.max(null)) - centre) / scale:.3f}",
                str(int(np.sum(null >= snr[0]))),
            ]
        print("\t".join([npz, *cells]))


def nullcentre(npzs):
    """Median of the 84 offset-track S/N of each field under the inverse-variance mean and the Huber M-estimate."""
    print("npz\tivw_offset_median\thuber_offset_median")
    for npz in npzs:
        loaded = np.load(npz)
        amps, variances = loaded["amplitudes"], loaded["variances"]
        cells = []
        for estimator in (ivw_matched_amplitude, huber_track_amplitude):
            snr = np.array([_snr(estimator, amps[k], variances[k]) for k in range(1, len(OFFSETS))])
            cells.append(f"{float(np.median(snr[np.isfinite(snr)])):.2f}")
        print("\t".join([npz, *cells]))


def clipfrac(npzs):
    """Fraction of bins beyond the Huber constant on the forward track and over the 84 offset tracks of each field."""

    def fraction(a, v):
        ok = np.isfinite(a) & np.isfinite(v) & (v > 0)
        a, v = a[ok], v[ok]
        fit = huber_track_amplitude(a, v)
        r = (a - fit.amplitude) / np.sqrt(v)
        x = r / (1.4826 * np.median(np.abs(r - np.median(r))))
        return float(np.mean(np.abs(x) > HUBER_C))

    print("npz\tforward\toffset_median\toffset_q90")
    for npz in npzs:
        loaded = np.load(npz)
        amps, variances = loaded["amplitudes"], loaded["variances"]
        offsets = [fraction(amps[k], variances[k]) for k in range(1, len(OFFSETS))]
        forward = fraction(amps[0], variances[0])
        print(f"{npz}\t{forward:.3f}\t{np.median(offsets):.3f}\t{np.quantile(offsets, 0.9):.3f}")


def fluxcombine(npzs):
    """Inverse-variance combination of per-sector forward amplitudes, each corrected by its offset-track null.

    Per sector and estimator, with S/N = amplitude / SE, offset median m and offset scatter s, the corrected amplitude
    is amplitude - m SE with error s SE, and its calibrated score z is the sector's calibrated forward score. Equal
    true amplitudes give a combined score of sqrt(sum z^2) and a chi-square of about 2 on 2 degrees of freedom.
    """
    print("estimator\tsector_npz\tamplitude\terror\tz")
    for name, estimator in (("ivw", ivw_matched_amplitude), ("huber", huber_track_amplitude)):
        corrected, errors = [], []
        for npz in npzs:
            data = np.load(npz)
            a, v = data["amplitudes"], data["variances"]
            if a.shape[0] != len(OFFSETS) + 1:
                raise ValueError(f"{npz}: expected {len(OFFSETS) + 1} tracks")
            offsets = np.array([_snr(estimator, a[k], v[k]) for k in range(1, len(OFFSETS))])
            offsets = offsets[np.isfinite(offsets)]
            median = float(np.median(offsets))
            scatter = 1.4826 * float(np.median(np.abs(offsets - median)))
            if not (np.isfinite(scatter) and scatter > 0):
                raise ValueError(f"{npz}: the offset S/N has no spread to calibrate against")
            forward = estimator(a[0], v[0])
            corrected.append(forward.amplitude - median * forward.standard_error)
            errors.append(scatter * forward.standard_error)
            print(f"{name}\t{npz}\t{corrected[-1]:.6g}\t{errors[-1]:.6g}\t{corrected[-1] / errors[-1]:.3f}")
        amp, err = np.array(corrected), np.array(errors)
        weights = 1.0 / err**2
        mean = float(np.sum(weights * amp) / np.sum(weights))
        combined = mean * float(np.sqrt(np.sum(weights)))
        quadrature = float(np.sqrt(np.sum((amp / err) ** 2)))
        chi2 = float(np.sum(weights * (amp - mean) ** 2))
        print(
            f"# {name}: combined amplitude {mean:.6g} +- {1 / np.sqrt(np.sum(weights)):.6g}, score {combined:.3f}, "
            f"sqrt(sum z^2) {quadrature:.3f}, ratio {combined / quadrature:.3f}, chi2 {chi2:.3f} on {len(amp) - 1} dof"
        )


def main():
    command, *args = sys.argv[1:] or [""]
    if command in ("tno2", "ed138") and len(args) == 4:
        (tno2 if command == "tno2" else ed138)(Path(args[0]).resolve(), int(args[1]), float(args[2]), args[3])
    elif command == "combine" and len(args) == 2:
        combine(Path(args[0]).resolve(), [int(v) for v in args[1].split(",")])
    elif command == "score" and args:
        score(args)
    elif command == "nulltrend" and args:
        nulltrend(args)
    elif command == "drift" and len(args) == 2:
        drift(Path(args[0]).resolve(), [int(v) for v in args[1].split(",")])
    elif command == "gapvar" and len(args) == 3:
        print("npz\tfrom_mid_days\tto_mid_days\tbins\tforward_ratio\toffset_q25\toffset_median\toffset_q75")
        gapvar(args[0], float(args[1]), float(args[2]))
    elif command == "contrib" and len(args) == 2:
        contrib(args[0], int(args[1]))
    elif command == "robust" and args:
        robust(args)
    elif command == "nullcentre" and args:
        nullcentre(args)
    elif command == "clipfrac" and args:
        clipfrac(args)
    elif command == "fluxcombine" and len(args) >= 2:
        fluxcombine(args)
    elif command == "fluxscale" and len(args) == 2:
        fluxscale(Path(args[0]).resolve(), int(args[1]))
    else:
        raise SystemExit(
            "usage: gls_forced_recovery.py tno2 OUT SECTOR T_MAX STEM | ed138 CONTROLS SECTOR T_MAX STEM"
            " | combine OUT S1,S2 | score TSV... | nulltrend TSV... | drift OUT S1,S2 | contrib NPZ TRACK"
            " | gapvar NPZ LO HI | robust NPZ... | fluxscale OUT SECTOR | fluxcombine NPZ... | clipfrac NPZ..."
            " | nullcentre NPZ..."
        )


if __name__ == "__main__":
    main()
