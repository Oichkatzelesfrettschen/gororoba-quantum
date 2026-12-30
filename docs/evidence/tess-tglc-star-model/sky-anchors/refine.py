"""Reject uncertain Horizons positions before expanding the simultaneous veto."""

import csv
import json
import os
from pathlib import Path

import detector
import numpy as np
import sky

S = Path(os.environ["S"])
t, w, control = detector.catalog(Path(os.environ["X"]), S)
with Path("tracks.tsv").open() as f:
    distant = [r for r in csv.reader(f, delimiter="\t") if float(r[4]) >= 15]
names = [r[1].split(")")[0][1:] if r[1].startswith("(") else r[1].replace(" ", "") for r in distant]
extra = ("2002VD95", "2004TU357", "2024XX49", "2025BD4", "2000YD2", "2005YM292")
if len(names) != 16 or set(names) != set(detector.NAMES).union(extra):
    raise ValueError("unaccounted distant crossings")
for name, r in zip(names, distant, strict=True):
    if name in detector.NAMES and (r[6] != name or float(r[7]) <= 2):
        raise ValueError("changed two-body control")
tracks = {}
for name in extra:
    file = Path(name + ".json")
    times, a, d = sky.horizons(file)
    if not (times[0] <= t.min() and times[-1] >= t.max() and np.diff(times).max() < 0.126):
        raise ValueError("incomplete or wrong ephemeris")
    text = json.loads(file.read_text())["result"]
    if not (name in text.split("Target body name:")[1][:40].replace(" ", "") and "RA_3sigma" in text):
        raise ValueError("incomplete or wrong ephemeris")
    headers = [line for line in text.split("$SOE")[0].splitlines() if line.startswith("Date_")]
    expected = ["Date_________JDUT", "", "", "R.A.___(ICRF)", "DEC____(ICRF)", "RA_3sigma", "DEC_3sigma", ""]
    if len(headers) != 1 or [v.strip() for v in next(csv.reader(headers))] != expected:
        raise ValueError("unexpected Horizons column order")
    if "around nominal position. Units: ARCSECONDS" not in text:
        raise ValueError("wrong uncertainty unit")
    rows = list(csv.reader(text.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines()))
    if any(len(row) != len(expected) for row in rows):
        raise ValueError("inconsistent Horizons row")
    errors = np.array([[float(r[5]), float(r[6])] for r in rows])
    if not np.isfinite(errors).all() or (errors < 0).any():
        raise ValueError("invalid angular uncertainty")
    bound = np.hypot(*errors.T).max()
    x, y = w.all_world2pix(np.interp(t, times, a), np.interp(t, times, d), 1)
    use = (x >= 44.5) & (x < 2092.5) & (y >= 0.5) & (y < 2048.5)
    print(name, bound, int(use.sum()))
    if bound < 5 and use.any():
        tracks[name] = np.column_stack([x, y])
if len(t) != 190 or set(tracks) != {"2025BD4"}:
    raise ValueError("changed track support")
bank = dict(zip(detector.NAMES, control, strict=True)) | tracks
if not detector.encounters(t, tracks["2025BD4"], t, np.array(list(bank.values())))[-1].all():
    raise ValueError("failed self match")
with open("extended.npz", "xb") as f:
    np.savez_compressed(f, allow_pickle=True, time=t, **bank)
