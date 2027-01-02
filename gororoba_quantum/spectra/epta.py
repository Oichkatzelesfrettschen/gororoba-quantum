"""The pulsars of the second EPTA data release as arrivals of the timing module.

The release (Zenodo 8300645) is written for TEMPO2. PINT converts its models from TCB to TDB, but it does not know five
conventions of its arrival files: a comment mark joined to the file name, TIME lines that shift the arrivals after them,
END, and the flags -padd (turns) and -addsat (seconds). Each moves arrivals by microseconds to a minute. The reader
applies them and gives PINT plain lines. The noise of the release lies in separate files: a factor and an added error
for each receiver group, and power laws for red noise and for the dispersion.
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
KINDS = {"red_noise": ("red", 0.0), "dm_gp": ("dm", 2.0), "chrom_gp": ("chrom", 4.0)}


def flags(words: list[str]) -> dict[str, str]:
    """The flags of one arrival. A flag without a value, which the release has in a few lines, is left out."""
    out = {}
    for name, value in zip(words, [*words[1:], "-"], strict=True):
        if re.match(r"-[A-Za-z]", name) and not re.match(r"-([A-Za-z]|$)", value):
            out[name[1:]] = value
    return out


def arrival_lines(text: str, spin: Decimal) -> list[str]:
    """The arrivals of one file of the release, shifted as TEMPO2 shifts them, in lines that PINT reads."""
    out, shift = [], Decimal(0)
    for line in text.splitlines():
        words = line.split()
        if not words or words[0][0] in "C#" or words[0] in ("FORMAT", "MODE"):
            continue
        if words[0].lower() == "end":
            break
        if words[0] == "TIME":
            shift += Decimal(words[1])
            continue
        if words[0].isupper() and words[0].isalpha():
            raise ValueError(f"unknown command {words[0]}")
        held = flags(words[5:])
        with localcontext(prec=40):
            seconds = shift + Decimal(held.get("addsat", "0")) + Decimal(held.get("padd", "0")) / spin
            day = (Decimal(words[2]) + seconds / 86400).quantize(Decimal("1e-19"))
        out.append(f"toa {words[1]} {day} {words[3]} {words[4]} -group {held['group']}")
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


def with_noise(data: Arrivals, groups: np.ndarray, radio_mhz: np.ndarray, source: Path) -> Arrivals:
    """DATA with the noise that the release fitted. SOURCE is the file of the pulsar; the counts of frequencies lie in
    files beside it."""
    values = json.loads(source.read_text())
    name = source.name.removesuffix("_noise.json")
    sigma = np.array(data.sigma)
    for group in np.unique(groups):
        here = groups == group
        factor, added = (values[f"{name}_{group}_{key}"] for key in ("efac", "log10_tnequad"))
        sigma[here] = np.hypot(factor * sigma[here], 10**added)
    bases, variances = [data.basis], [data.variance]
    for key, (kind, power) in KINDS.items():
        if f"{name}_{key}_log10_A" not in values:
            continue
        count = json.loads((source.parent / f"{kind}_dict.json").read_text())[name]
        f, variance = power_law(
            float(np.ptp(data.days)), count, values[f"{name}_{key}_log10_A"], values[f"{name}_{key}_gamma"]
        )
        waves = np.hstack([quadratures(data.days, x) for x in f])
        bases.append(waves * ((REFERENCE_MHZ / radio_mhz) ** power)[:, None])
        variances.append(np.repeat(variance, 2))
    basis, variance = ordered(np.hstack(bases), np.concatenate(variances))
    return replace(data, sigma=sigma, basis=basis, variance=variance)


def arrivals(release: Path, pulsar: str, version: str = "DR2full") -> Arrivals:
    """One pulsar of the unpacked release with its timing model and its fitted noise."""
    model, toas = load(release / version / pulsar)
    groups = np.array([row["group"] for row in toas.table["flags"]])
    radio = np.asarray(toas.table["freq"], dtype=float)
    return with_noise(from_pint(model, toas), groups, radio, release / "noisefiles" / version / f"{pulsar}_noise.json")
