"""Replay the digest-bound HAT-P-32 b visits. Emit model-conditioned estimates."""

import argparse
import hashlib
import json
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from astropy.io import fits

from parallel import ordered_map
from tess.ccd_response import sky_trial
from tess.microobservatory import read_image, utc
from tess.transit_profile import DAY, barycentric, ephemeris, fit, physical

RECORD = "5a41699605f2fb21a5545ffa43da9a990fe466bb50ccd42fa670aa56ae8149eb"
SECTOR = "808d5c6fa9608095cc7638e91424fefac5232af2c2b0df3ee5b4766c6f5ebc69"
EPOCH, PERIOD = 2456265.154123, 2.150008197
SCALE = 6.05
IMPACT = SCALE * np.cos(np.deg2rad(88.9))


def checked(path, digest):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("input digest mismatch")
    return data


def read_code(raw):
    image, _, _ = read_image(raw)
    return image.astype(np.int16)


def ground(path):
    record = json.loads(checked(Path(__file__).with_name("cecilia.json"), RECORD))
    frames = [r for r in record["frames"] if "flux" in r]
    with ZipFile(BytesIO(checked(path, record["archive_sha256"]))) as archive:
        images = np.array(ordered_map(read_code, [archive.read(r["member"]) for r in frames], min_items=2))
    xy = np.array([r["xy"] for r in frames])
    parity = np.arange(len(frames)) % 2 == 0
    corrected = np.empty((len(frames), 3))
    control = []
    for ix, flux, trial in ordered_map(
        sky_trial, [(images, xy, record["ceiling"], fold) for fold in (parity, ~parity)], min_items=2
    ):
        corrected[ix] = flux
        control.append(trial)
    stamps = [utc(r["mid_utc"]) for r in frames]
    bjd = barycentric(stamps, 31.0427614, 46.6878512, -110.88, 31.68, 0)
    shift = (bjd - np.array([t.timestamp() / DAY + 2440587.5 for t in stamps])) * DAY
    cycle = round((np.median(bjd) - EPOCH) / PERIOD)
    hours = (bjd - (EPOCH + cycle * PERIOD)) * 24
    target, a, b = np.array([r["flux"] for r in frames]).T
    wide, wa, wb = np.array([r["wide_flux"] for r in frames]).T
    c, ca, cb = corrected.T
    ratio = target / np.sqrt(a * b)
    cases = {
        "primary": ratio,
        "sky": c / np.sqrt(ca * cb),
        "wide": wide / np.sqrt(wa * wb),
        "a": target / a,
        "b": target / b,
        "quadratic": ratio,
        "blend": ratio,
        "weak_limb": ratio,
        "geometry": ratio,
    }
    jobs = [(name, cycle, hours, y, np.ones(len(y)), 60.0) for name, y in cases.items()]
    return jobs, dict(sky=control, bjd_minus_utc_seconds=[shift.min(), shift.max()])


def space(path):
    with fits.open(BytesIO(checked(path, SECTOR)), memmap=False) as hdus:
        hdr = hdus[1].header
        required = dict(TICID=292152376, TIMESYS="TDB", TIMEREF="SOLARSYSTEM", TIMEPIXR=0.5, TIMEUNIT="d")
        if hdus[0].header["SECTOR"] != 58 or any(hdr[key] != val for key, val in required.items()):
            raise ValueError("unexpected target or time basis")
        data = hdus[1].data
        t = data["TIME"] + hdr["BJDREFI"] + hdr["BJDREFF"]
        y = data["PDCSAP_FLUX"].astype(float)
        err = data["PDCSAP_FLUX_ERR"].astype(float)
        keep = (data["QUALITY"] == 0) & np.isfinite(t) & np.isfinite(y) & np.isfinite(err) & (err > 0) & (y > 0)
        cycles = np.rint((t[keep] - EPOCH) / PERIOD).astype(int)
        jobs = []
        rejected = []
        for cycle in np.unique(cycles).tolist():
            h = (t - (EPOCH + cycle * PERIOD)) * 24
            use = keep & (abs(h) <= 3.5)
            x = h[use]
            coverage = [np.sum(x < -2), np.sum(x > 2), np.sum(abs(x + 1.4) < 0.2), np.sum(abs(x - 1.4) < 0.2)]
            if min(coverage) < 10 or np.sum(abs(x) < 1) < 45:
                rejected.append(cycle)
                continue
            for name in ("primary", "geometry", "weak_limb", "impact"):
                jobs.append((name, cycle, x, y[use], err[use], hdr["TIMEDEL"] * DAY))
    if not jobs:
        raise ValueError("no complete independent visits")
    return jobs, rejected


def solve(job):
    name, cycle, t, y, error, seconds = job
    params = fit(
        t,
        y,
        error,
        PERIOD,
        seconds,
        impact=0.35 if name == "impact" else IMPACT,
        scale=SCALE,
        limb=(0.2, 0.15) if name == "weak_limb" else (0.4, 0.2),
        dilution=0.03 if name == "blend" else 0,
        degree=2 if name == "quadratic" else 1,
        free_scale=name in ("geometry", "impact"),
    )
    params.update(cycle=cycle, model=name, bjd_tdb=EPOCH + PERIOD * cycle + params["offset_hours"] / 24)
    return params


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("sector", type=Path)
    args = parser.parse_args()
    optical, diagnostics = ground(args.archive)
    tess, rejected = space(args.sector)
    results = ordered_map(solve, optical + tess, min_items=2)
    visits = results[len(optical) :]
    primary = [r for r in visits if r["model"] == "primary"]
    cycles = [r["cycle"] for r in primary]
    times = [r["bjd_tdb"] for r in primary]
    clock = ephemeris(cycles, times)
    weighted = ephemeris(cycles, times, [r["cluster_se"]["20"][0] for r in primary])
    conditional = {}
    for model in ("geometry", "impact", "weak_limb", "primary"):
        subset = [r for r in visits if r["model"] == model]
        radius = np.array([r["radius_ratio"] for r in subset])
        scale = np.array([r["scale"] for r in subset])
        conditional[model] = dict(
            k=radius.mean(),
            k_sd=radius.std(ddof=1),
            scale=scale.mean(),
            scale_sd=scale.std(ddof=1),
            **physical(radius.mean(), scale.mean(), PERIOD, 1.219),
        )
    ground_primary = results[0]
    gap = clock["cycle"] - ground_primary["cycle"]
    bridge = (clock["epoch"] - ground_primary["bjd_tdb"]) / gap
    print(
        json.dumps(
            dict(
                cecilia=results[: len(optical)],
                detector=diagnostics,
                tess=results[len(optical) :],
                excluded_cycles=rejected,
                sector_clock=clock,
                weighted_clock=weighted,
                bridge_se_seconds=np.hypot(clock["epoch_se_seconds"], ground_primary["cluster_se"]["20"][0] * 3600)
                / gap,
                bridge_clock_shift_seconds=30 / gap,
                physical=conditional,
                bridge_period_days=bridge,
            ),
            indent=2,
            allow_nan=False,
        )
    )


if __name__ == "__main__":
    main()
