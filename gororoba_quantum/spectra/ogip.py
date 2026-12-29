"""Read an X-ray source spectrum, its background and the channel energies from OGIP FITS files into a count record.

The background scale is the ratio of exposure times area (BACKSCAL) of source over background, channel by channel in
the files and required here to be one number. AREASCAL other than one, a rate or a background-subtracted spectrum in
place of counts, a correction file, a channel marked bad inside the energy range, channels that do not follow each
other, a channel that the energy table does not hold and a missing keyword are refused, since each would move the
result without a sign of it. The file's own GROUPING is advice for a fit and is not applied.
Energies are nominal channel energies from the EBOUNDS table; no response matrix is applied.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
from astropy.io import fits

from spectra.counts import CountSpectrum


def spectrum_table(path: Path) -> tuple[Any, Any]:
    """Header and table of the SPECTRUM extension of a PHA file."""
    with fits.open(path, memmap=False) as hdus:
        hdu = hdus["SPECTRUM"]
        table = np.array(hdu.data)
        # FITS column names ignore case, NumPy field names do not.
        table.dtype.names = tuple(name.upper() for name in table.dtype.names or ())
        return hdu.header.copy(), table


def quantity(header: Any, table: Any, name: str) -> float:
    """A scaling given as keyword or as column; a column must hold one value."""
    if name in (table.dtype.names or ()):
        values = np.unique(np.asarray(table[name], dtype=float))
        if len(values) != 1:
            raise ValueError(f"{name} differs between channels")
        value = float(values[0])
    elif name in header:
        value = float(header[name])
    else:
        raise ValueError(f"{name} is missing")
    if not (np.isfinite(value) and value > 0):
        raise ValueError(f"{name} needs a positive number")
    return value


def channel_counts(path: Path) -> tuple[np.ndarray, np.ndarray, float, float, np.ndarray]:
    """Channels, whole counts, exposure, BACKSCAL and the bad channels of one PHA file."""
    header, table = spectrum_table(path)
    if str(header.get("HDUCLAS2", "TOTAL")).strip().upper() == "NET":
        raise ValueError(f"{path.name} has its background subtracted")
    if header.get("POISSERR", True) is False:
        raise ValueError(f"{path.name} states errors that are not Poisson")
    if str(header.get("CORRFILE", "NONE")).strip().upper() not in ("NONE", ""):
        raise ValueError(f"{path.name} names a correction file")
    if "COUNTS" not in (table.dtype.names or ()):
        raise ValueError(f"{path.name} holds no counts")
    values = np.asarray(table["COUNTS"], dtype=float)
    if not np.isfinite(values).all() or np.any(values != np.rint(values)) or np.any(values < 0):
        raise ValueError(f"{path.name} holds values that are no counts")
    if quantity(header, table, "AREASCAL") != 1.0:
        raise ValueError(f"{path.name} has an AREASCAL other than one")
    channel = np.asarray(table["CHANNEL"], dtype=int)
    if np.any(np.diff(channel) != 1):
        raise ValueError(f"the channels of {path.name} do not follow each other")
    flag = table["QUALITY"] if "QUALITY" in table.dtype.names else header.get("QUALITY", 0)
    bad = np.broadcast_to(np.asarray(flag) != 0, channel.shape)
    exposure, area = quantity(header, table, "EXPOSURE"), quantity(header, table, "BACKSCAL")
    return channel, values.astype(int), exposure, area, bad


def channel_energies(path: Path) -> dict[int, tuple[float, float]]:
    """Lower and upper keV of each channel from the EBOUNDS table of a response file."""
    with fits.open(path, memmap=False) as hdus:
        hdu = hdus["EBOUNDS"]
        columns = [str(name).upper() for name in hdu.columns.names]
        for name in ("E_MIN", "E_MAX"):
            unit = hdu.columns[columns.index(name)].unit
            if str(unit).strip().lower() != "kev":
                raise ValueError(f"{name} is in {unit}, not keV")
        rows = zip(hdu.data["CHANNEL"], hdu.data["E_MIN"], hdu.data["E_MAX"], strict=True)
        return {int(c): (float(a), float(b)) for c, a, b in rows}


def read_ogip(source: Path, background: Path, response: Path, *, low: float, high: float, group: int) -> CountSpectrum:
    """The record of the channels that lie inside [low, high] keV, summed in runs of `group` channels.

    Channels left over at the upper end, fewer than `group`, are dropped."""
    if group < 1:
        raise ValueError("a group needs one channel or more")
    channel, on, exposure, area, bad = channel_counts(source)
    behind, off, exposure_behind, area_behind, bad_behind = channel_counts(background)
    if not np.array_equal(channel, behind):
        raise ValueError("source and background list different channels")
    bounds = channel_energies(response)
    missing = [int(c) for c in channel if int(c) not in bounds]
    if missing:
        raise ValueError(f"the energy table lacks {len(missing)} channels")
    edges = np.array([bounds[int(c)] for c in channel])
    inside = np.flatnonzero((edges[:, 0] >= low) & (edges[:, 1] <= high))
    inside = inside[: len(inside) // group * group]
    if len(inside) == 0:
        raise ValueError("no channel lies in the energy range")
    if np.any(np.diff(inside) != 1) or not np.allclose(edges[inside[:-1], 1], edges[inside[1:], 0], rtol=1e-5):
        raise ValueError("the channels of the energy range are not in a row")
    if np.any((bad | bad_behind)[inside]):
        raise ValueError("a channel of the energy range is marked bad")
    runs = inside.reshape(-1, group)
    return CountSpectrum(
        on[runs].sum(1),
        edges[runs[:, 0], 0],
        edges[runs[:, -1], 1],
        exposure,
        off[runs].sum(1),
        exposure * area / (exposure_behind * area_behind),
    )
