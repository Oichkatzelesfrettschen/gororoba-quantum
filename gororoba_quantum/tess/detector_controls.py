"""Conditional sky-search controls and directional calibration on disjoint support."""

from itertools import product

import numpy as np
from scipy.spatial import cKDTree
from scipy.stats import beta


def independent_upper(trial_ids, flags):
    """One-sided exact 95% binomial bound. Independence requires a separate provenance check."""
    bits = np.asarray(flags)
    n = len(trial_ids)
    if not n or len(set(trial_ids)) != n or bits.shape != (n,) or bits.dtype != bool:
        raise ValueError("need distinct trials and one Boolean decision per trial")
    k = int(bits.sum())
    return 1.0 if k == n else float(beta.ppf(0.95, k + 1, n - k))


def sign_maxima(blocks):
    """One column per supported track. Change signs jointly over the whole search."""
    x = np.asarray(blocks, float)
    if x.ndim != 2 or not 1 <= len(x) <= 12 or not x.shape[1] or not np.isfinite(x).all():
        raise ValueError("need one to twelve complete blocks on a nonempty bank")
    signs = np.array(list(product((1.0, -1.0), repeat=len(x))))
    return (signs @ x).max(axis=1)


def encounters(times, path, catalog_times, tracks, radius=2.0):
    """Return every body and exposure within the inclusive pixel radius."""
    t, p, c = map(np.asarray, (times, path, tracks))
    if (
        t.ndim != 1
        or len(t) < 2
        or not np.all(np.diff(t) > 0)
        or not np.array_equal(t, catalog_times)
        or p.shape != (len(t), 2)
        or c.ndim != 3
        or c.shape[1:] != p.shape
        or not len(c)
        or not all(np.isfinite(x).all() for x in (t, p, c))
        or not 0 < radius < np.inf
    ):
        raise ValueError("need simultaneous finite pixel tracks")
    return np.linalg.norm(c - p, axis=-1) <= radius


def profiles(stamps):
    """Estimate the pedestal on the outer ring. Return normalized samples and photocenter phase."""
    x = np.asarray(stamps, float)
    if x.ndim != 3 or x.shape[1:] != (9, 9) or not len(x) or not np.isfinite(x).all():
        raise ValueError("expected finite nine-pixel stamps")
    y, u = np.indices((9, 9)) - 4
    edge = np.maximum(abs(y), abs(u)) == 4
    light = np.maximum(0, x - np.median(x[:, edge], axis=1)[:, None, None])
    total = light.sum((1, 2))
    if np.any(total <= 0):
        raise ValueError("empty stellar profile")
    light /= total[:, None, None]
    return light, np.column_stack([(light * u).sum((1, 2)), (light * y).sum((1, 2))])


def phase_model(train, phases, neighbors=16, *, positions=None):
    """Predict complete stamps from neighboring photocenter phases on a disjoint field."""
    light, xy = profiles(train)
    query = np.asarray(phases, float)
    if (
        type(neighbors) is not int
        or not 1 <= neighbors <= len(train)
        or query.ndim != 2
        or query.shape[1] != 2
        or not len(query)
        or not np.isfinite(query).all()
    ):
        raise ValueError("insufficient training or invalid phases")
    if positions is not None:
        past, current = map(np.asarray, positions)
        if past.shape != xy.shape or current.shape != query.shape:
            raise ValueError("unaligned positions")
        xy = np.column_stack((xy, past / 1024))
        query = np.column_stack((query, current / 1024))
    _, idx = cKDTree(xy).query(query, k=np.arange(1, neighbors + 1))
    model = np.median(light[idx], axis=1)
    norm = model.sum((1, 2))
    if np.any(norm <= 0):
        raise ValueError("empty phase bin")
    return model / norm[:, None, None]


def line_velocity(wavelength, spectra, rest):
    """Measure a continuum-subtracted line in the observed frame with flanking sidebands."""
    wave, x = np.asarray(wavelength, float), np.asarray(spectra, float)
    if (
        wave.ndim != 1
        or not (np.diff(wave) > 0).all()
        or x.ndim != 2
        or not len(x)
        or x.shape[1] != len(wave)
        or not np.isfinite(wave).all()
        or not np.isfinite(x).all()
        or not 0 < rest < np.inf
    ):
        raise ValueError("invalid spectra")
    v = 299792.458 * (wave / rest - 1)
    core = abs(v) < 400
    edge = (abs(v) > 470) & (abs(v) < 610)
    if core.sum() < 5 or (edge & (v < 0)).sum() < 1 or (edge & (v > 0)).sum() < 1:
        raise ValueError("incomplete wavelength coverage")
    signal = x[:, core] - np.median(x[:, edge], axis=1)[:, None]
    weight = np.maximum(signal, 0)
    noise = x[:, edge].std(axis=1)
    strong = (signal.max(axis=1) > 5 * noise) & (weight.sum(axis=1) > 0)
    return (weight[strong] @ v[core]) / weight[strong].sum(axis=1), strong


def spectral_lag(approaching, receding):
    """Positive lag means the receding spectrum shifts to larger wavelengths."""
    from scipy.ndimage import gaussian_filter1d

    x = np.array([approaching, receding], float)
    if x.ndim != 2 or x.shape[1] < 80 or not np.isfinite(x).all():
        raise ValueError("need two complete spectra")
    a, b = x - gaussian_filter1d(x, 12, axis=1)

    def unit(v):
        norm = np.linalg.norm(v, axis=-1, keepdims=True)
        if np.any(norm == 0):
            raise ValueError("flat spectral feature")
        return v / norm

    lags = np.arange(-8, 9)
    shifts = b[np.arange(16, len(b) - 16) + lags[:, None]]
    scores = unit(shifts) @ unit(a[16:-16])
    if np.count_nonzero(scores == scores.max()) != 1:
        raise ValueError("ambiguous shift")
    return int(lags[scores.argmax()])
