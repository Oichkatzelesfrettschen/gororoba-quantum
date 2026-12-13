"""Common-time contrasts for displaced tracks with intermittent valid exposures."""

import numpy as np


def paired_contrast(values):
    """Return support, target-minus-offset means and a robust descriptive score."""
    if values.ndim != 2 or values.shape[0] < 2 or np.isinf(values).any():
        raise ValueError("expected a target and controls with finite amplitudes or NaN gaps")
    diff = values[0] - values[1:]
    counts = np.isfinite(diff).sum(axis=1)
    keep = counts >= 50
    means = np.full(len(counts), np.nan)
    means[keep] = np.nanmean(diff[keep], axis=1)
    score = None
    if keep.sum() >= 40:
        center = np.median(means[keep])
        spread = 1.4826 * np.median(abs(means[keep] - center))
        if not np.isfinite(spread) or spread <= 0:
            raise ValueError("degenerate offset distribution")
        score = float(center / spread)
        if not np.isfinite(score):
            raise ValueError("nonfinite contrast")
    return counts, means, score


def on_science_pixels(left: int, bottom: int, size: int) -> bool:
    """Check the entire square in one-based TESS raw detector coordinates."""
    return size > 0 and 45 <= left and left + size - 1 <= 2092 and 1 <= bottom and bottom + size - 1 <= 2048


def tile_corner(header):
    """Evaluate the physical WCS at the first one-based pixel on each axis."""
    corner = []
    for axis in (1, 2):
        step = header[f"{axis}CDL5P"]
        value = header[f"{axis}CRV5P"] + (1 - header[f"{axis}CRP5P"]) * step
        if step != 1 or not np.isfinite(value) or value != int(value):
            raise ValueError("expected integer detector positions on a unit grid")
        corner.append(int(value))
    return corner
