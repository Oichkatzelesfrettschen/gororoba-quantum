"""The pulsars of the second EPTA data release as arrivals of the timing module.

The release (Zenodo 8300645) is written for TEMPO2. PINT converts its models from TCB to TDB, but it does not know five
conventions of its arrival files: a comment mark joined to the file name, TIME lines that shift the arrivals after them,
END, and the flags -padd (turns) and -addsat (seconds). Each moves arrivals by microseconds to a minute. The reader
applies them and gives PINT plain lines. The noise of the release lies in separate files: a factor and an added error
for each receiver group, power laws for red, dispersion and scattering noise, and one dip.
"""

from __future__ import annotations

import json
import re
import tempfile
from dataclasses import replace
from decimal import Decimal, localcontext
from pathlib import Path
from typing import Any

import numpy as np

from .timing import DAY, YEAR, Arrivals, from_pint, ordered, quadratures

REFERENCE_MHZ = 1400.0
# A power law by its name in the noise files: its kind in the dictionaries of counts, the power of the wavelength.
KINDS = {"red_noise": ("red", 0.0), "rn": ("red", 0.0), "dm_gp": ("dm", 2.0), "cn_4.0_gp": ("chrom", 4.0)}
DIP = re.compile(r"(expd-([0-9.]+)_\d+_\d+)_log10_Amp")


def flags(words: list[str]) -> dict[str, str]:
    """The flags of one arrival. A flag without a value, which the release has in a few lines, is left out."""
    out = {}
    for name, value in zip(words, [*words, "-"][1:], strict=True):
        if re.match(r"-[A-Za-z]", name) and not re.match(r"-([A-Za-z]|$)", value):
            out[name[1:]] = value
    return out


def arrival_lines(text: str, spin: Decimal) -> list[str]:
    """The arrivals of one file of the release, shifted as TEMPO2 shifts them, in lines that PINT reads."""
    out, shift = [], Decimal(0)
    for line in text.splitlines():
        words = line.split()
        # A line of flags alone stands after some arrivals; TEMPO2 reads no arrival in it and the fit holds without it.
        if not words or words[0][0] in "C#-" or words[0] in ("FORMAT", "MODE"):
            continue
        if words[0].lower() == "end":
            break
        if words[0] == "TIME":
            shift += Decimal(words[1])
            continue
        if len(words) < 5 or not re.fullmatch(r"[0-9.]+", words[1]):
            raise ValueError(f"neither an arrival nor a known command: {line[:60]}")
        held = flags(words[5:])
        if not held.keys() >= {"sys", "group"}:
            raise ValueError(f"an arrival without its receiver or group: {line[:60]}")
        with localcontext(prec=40):
            seconds = shift + Decimal(held.get("addsat", "0")) + Decimal(held.get("padd", "0")) / spin
            day = (Decimal(words[2]) + seconds / 86400).quantize(Decimal("1e-19"))
        out.append(f"toa {words[1]} {day} {words[3]} {words[4]} -sys {held['sys']} -group {held['group']}")
    return out


def load(folder: Path) -> tuple[Any, Any]:
    """(model, arrivals) of PINT for one pulsar folder, such as DR2full/J1022+1001."""
    from pint.models import get_model
    from pint.toa import get_TOAs

    par = folder / f"{folder.name}.par"
    spin = re.search(r"^F0\s+(\S+)", par.read_text(), re.M)
    if spin is None:
        raise ValueError(f"{par.name} has no spin frequency")
    lines = ["FORMAT 1"]
    for words in map(str.split, (folder / f"{folder.name}_all.tim").read_text().splitlines()):
        if words and words[0] == "INCLUDE":
            lines += arrival_lines((folder / words[1]).read_text(), Decimal(spin.group(1)))
    model = get_model(str(par), allow_tcb=True, allow_T2=True)
    with tempfile.NamedTemporaryFile("w", suffix=".tim") as file:
        file.write("\n".join(lines) + "\n")
        file.flush()
        return model, get_TOAs(file.name, model=model, usepickle=False)


def power_law(span_days: float, count: int, amplitude: float, slope: float) -> tuple[np.ndarray, np.ndarray]:
    """Frequencies (1/d) from 1 to COUNT cycles in the span, and the variance (s^2) of each sine and cosine."""
    span = span_days * DAY
    f = np.arange(1, count + 1) / span
    year = 1 / (YEAR * DAY)
    return f * DAY, 10 ** (2 * amplitude) / (12 * np.pi**2) * year**-3 * (f / year) ** -slope / span


def with_noise(
    data: Arrivals, groups: np.ndarray, radio_mhz: np.ndarray, source: Path, leave_out: tuple[str, ...] = ()
) -> Arrivals:
    """DATA with the noise that the release fitted. SOURCE is the file of the pulsar; the counts of frequencies lie in
    files beside it. LEAVE_OUT names the kinds, such as "red", that the caller fits itself. A name in the file that is
    not read here is an error, since DR2full and DR2new name alike things differently."""
    name = source.name.removesuffix("_noise.json")
    values = {k.removeprefix(f"{name}_"): float(v) for k, v in json.loads(source.read_text()).items()}
    sigma, residual = np.array(data.sigma), np.array(data.residual)
    here = set(np.unique(groups))
    for group in {k.removesuffix("_efac") for k in values if k.endswith("_efac")}:
        factor, added = values.pop(f"{group}_efac"), values.pop(f"{group}_log10_tnequad")
        sigma[groups == group] = np.hypot(factor * sigma[groups == group], 10**added)
        here.discard(group)
    if here:
        raise ValueError(f"no white noise for {sorted(here)}")
    bases, variances = [data.basis], [data.variance]
    for key, (kind, power) in KINDS.items():
        if f"{key}_log10_A" not in values:
            continue
        count = json.loads((source.parent / f"{kind}_dict.json").read_text())[name]
        law = values.pop(f"{key}_log10_A"), values.pop(f"{key}_gamma")
        if kind in leave_out:
            continue
        f, variance = power_law(float(np.ptp(data.days)), count, *law)
        waves = np.hstack([quadratures(data.days, x) for x in f])
        bases.append(waves * ((REFERENCE_MHZ / radio_mhz) ** power)[:, None])
        variances.append(np.repeat(variance, 2))
    for dip in [m for m in map(DIP.fullmatch, list(values)) if m]:
        # "expd-1.0" joins the kind and the power of the wavelength; the data fix the sense (README of the evidence).
        # A sudden early arrival that decays over tau days, as after the event of J1713+0747 in 2016.
        size, tau, start = (values.pop(f"{dip[1]}_{k}") for k in ("log10_Amp", "log10_tau", "t0"))
        after = data.days - start
        decay = np.where(after >= 0, np.exp(-np.maximum(after, 0) / 10**tau), 0.0)
        residual += 10**size * decay * (REFERENCE_MHZ / radio_mhz) ** float(dip[2])
    if values:
        raise ValueError(f"noise of {name} that is not read: {sorted(values)}")
    basis, variance = ordered(np.hstack(bases), np.concatenate(variances))
    return replace(data, residual=residual, sigma=sigma, basis=basis, variance=variance)


def without_empty(data: Arrivals) -> Arrivals:
    """DATA less the model columns that are zero at every arrival: J0030+0451 keeps the offset of a receiver whose
    arrivals the release leaves out."""
    live = np.flatnonzero(np.abs(data.design).max(axis=0) > 0)
    return replace(data, design=data.design[:, live], names=tuple(data.names[i] for i in live))


def arrivals(release: Path, pulsar: str, version: str = "DR2full", leave_out: tuple[str, ...] = ()) -> Arrivals:
    """One pulsar of the unpacked release with its timing model and its fitted noise."""
    source = release / "noisefiles" / version / f"{pulsar}_noise.json"
    return from_release(*load(release / version / pulsar), source, leave_out)


def rejoin(residual: np.ndarray, sigma: np.ndarray, turn: float) -> np.ndarray:
    """RESIDUAL with every arrival within half a TURN of the common phase. PINT folds a residual about zero, and a
    constant offset near half a turn, as in J1738+0333, then splits the arrivals over two turns."""
    center = np.angle(np.sum(sigma**-2 * np.exp(2j * np.pi * residual / turn))) * turn / (2 * np.pi)
    return np.asarray((residual - center + turn / 2) % turn - turn / 2 + center)


def timed(model: Any, toas: Any) -> Arrivals:
    """The arrivals of a loaded pulsar without the noise of the release."""
    data = without_empty(from_pint(model, toas))
    return replace(data, residual=rejoin(data.residual, data.sigma, 1 / float(model.F0.value)))


def from_release(model: Any, toas: Any, source: Path, leave_out: tuple[str, ...] = ()) -> Arrivals:
    groups = np.array([row["group"] for row in toas.table["flags"]])
    radio = np.asarray(toas.table["freq"], dtype=float)
    return with_noise(timed(model, toas), groups, radio, source, leave_out)
