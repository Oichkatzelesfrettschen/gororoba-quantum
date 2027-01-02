"""Red noise fitted over the whole band of a period scan, and the scan under each fit.

A release fits red noise as a power law at a few low frequencies. Here the waves reach the shortest period scanned. All
inner products of the waves, the sinusoids of the scan and the residuals are taken once, with the timing parameters and
the other noise marginalized. A change of the power law then costs one factorization of the size of the waves and no
pass over the arrivals, so each trial of a test can have a fit of its own.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
from scipy.linalg import cho_factor, cho_solve, solve_triangular
from scipy.optimize import minimize

from .timing import DAY, YEAR, Arrivals, Marginal, frequency_grid, quadratures

AMPLITUDES = (-18.0, -9.0)  # log10, in the convention of enterprise
SLOPES = (0.0, 7.0)


def deviations(frequencies: np.ndarray, span: float, amplitude: float, slope: float) -> np.ndarray:
    """Standard deviation (s) of each sine and cosine of a power law; FREQUENCIES in 1/d and SPAN in d."""
    f, year = frequencies / DAY, 1 / (YEAR * DAY)
    power = 10 ** (2 * amplitude) / (12 * np.pi**2) * year**-3 * (f / year) ** -slope / (span * DAY)
    return np.repeat(np.sqrt(power), 2)


@dataclass(frozen=True)
class Reading:
    """The inner products of residual vectors with the waves of the noise and with the sinusoids of the grid."""

    waves: np.ndarray
    sines: np.ndarray


class BandNoise:
    """DATA without red noise of its own, its waves of red noise down to SHORTEST days, and a grid of sinusoids."""

    def __init__(self, data: Arrivals, shortest: float = 30.0, floor: float = 1e-6) -> None:
        self.marginal, self.span = Marginal(data), float(np.ptp(data.days))
        self.grid = frequency_grid(data.days, shortest)
        self.frequencies = np.arange(1, int(self.span / shortest) + 1) / self.span
        waves = np.hstack([quadratures(data.days, f) for f in self.frequencies])
        sines = np.hstack([quadratures(data.days, f) for f in self.grid])
        self.left_waves, self.left_sines = self._left(waves), self._left(sines)
        self.waves, self.cross = self.left_waves @ waves, self.left_waves @ sines
        pairs = sines.reshape(len(data.days), -1, 2)
        self.blocks = np.einsum("fan,nfb->fab", self.left_sines.reshape(-1, 2, len(data.days)), pairs)
        white = np.einsum("nfa,n,nfb->fab", pairs, data.sigma**-2, pairs)
        self.smallest = floor * np.linalg.eigvalsh(white)[:, 1]

    def _left(self, columns: np.ndarray) -> np.ndarray:
        m = self.marginal
        white, held = m.residue(columns)
        return np.asarray((white - m.columns @ cho_solve(m.factor, held)).T * m.white)

    def read(self, residual: np.ndarray) -> Reading:
        """RESIDUAL holds one vector (s) a column."""
        return Reading(self.left_waves @ residual, self.left_sines @ residual)

    def _factor(self, law: tuple[float, float]) -> tuple[np.ndarray, np.ndarray]:
        size = deviations(self.frequencies, self.span, *law)
        whole = np.eye(len(size)) + size[:, None] * self.waves * size
        return size, cho_factor(whole, lower=True)[0]

    def log_likelihood(self, waves: np.ndarray, law: tuple[float, float]) -> float:
        """Of one residual vector, against the same model without red noise."""
        size, lower = self._factor(law)
        part = solve_triangular(lower, size * waves, lower=True)
        return float(part @ part / 2 - np.log(np.diag(lower)).sum())

    def fit(self, waves: np.ndarray) -> tuple[float, float]:
        """The most likely (log10 amplitude, slope)."""

        def loss(law: np.ndarray) -> float:
            return -self.log_likelihood(waves, (float(law[0]), float(law[1])))

        starts = [np.array([a, g]) for a in np.arange(-15.5, -10.9, 0.5) for g in (0.0, 0.5, 2.0, 4.0)]
        law = min(starts, key=loss)
        # A strong shallow law has a narrow ridge, on which one run of the search can stop early: a second starts anew.
        for reach in (np.diag([0.3, 0.5]), np.diag([0.05, 0.1])):
            simplex = np.clip(np.vstack([law, law + reach]), *np.transpose([AMPLITUDES, SLOPES]))
            law = minimize(
                loss,
                law,
                method="Nelder-Mead",
                bounds=(AMPLITUDES, SLOPES),
                options={"xatol": 0.01, "fatol": 0.01, "initial_simplex": simplex},
            ).x
        return float(law[0]), float(law[1])

    def gram(self, sines: np.ndarray, law: tuple[float, float]) -> np.ndarray:
        """Inner products of any columns (arrivals, count) under the whole noise model."""
        size, lower = self._factor(law)
        part = solve_triangular(lower, size[:, None] * (self.left_waves @ sines), lower=True)
        return np.asarray(self.marginal.inner(sines, sines) - part.T @ part)

    def sizes(self, columns: np.ndarray, law: tuple[float, float]) -> np.ndarray:
        """The diagonal of gram, for many columns at the cost of one matrix product."""
        m = self.marginal
        size, lower = self._factor(law)
        white, held = m.residue(columns)
        part = solve_triangular(lower, size[:, None] * (self.left_waves @ columns), lower=True)
        kept = (white**2).sum(axis=0) - (held * cho_solve(m.factor, held)).sum(axis=0)
        return np.asarray(kept - (part**2).sum(axis=0))

    def scan(self, reading: Reading, law: tuple[float, float]) -> np.ndarray:
        """The statistic of each grid frequency (first axis) for the vectors of READING (second), NaN where the model
        leaves nothing of the sinusoid."""
        size, lower = self._factor(law)
        through = solve_triangular(lower, size[:, None] * self.cross, lower=True)
        part = solve_triangular(lower, size[:, None] * reading.waves, lower=True)
        left = (reading.sines - through.T @ part).reshape(len(self.grid), 2, -1)
        pairs = through.reshape(len(size), -1, 2)
        gram = self.blocks - np.einsum("kfa,kfb->fab", pairs, pairs)
        gram = (gram + gram.transpose(0, 2, 1)) / 2
        out = np.full((len(self.grid), left.shape[2]), np.nan)
        usable = np.linalg.eigvalsh(gram)[:, 0] > self.smallest
        out[usable] = np.einsum("fij,fij->fj", left[usable], np.linalg.solve(gram[usable], left[usable]))
        return out

    def noise(self, rng: np.random.Generator, law: tuple[float, float], count: int) -> np.ndarray:
        """Draws (arrivals, count) of the whole noise model."""
        days = self.marginal.data.days
        waves = np.hstack([quadratures(days, f) for f in self.frequencies])
        size = deviations(self.frequencies, self.span, *law)
        red = waves @ (size[:, None] * rng.standard_normal((len(size), count)))
        return np.asarray(self.marginal.noise(rng, count) + red)

    def laws(self, slopes: int = 29, step: float = 0.075) -> list[tuple[float, float]]:
        """A grid of power laws, and first the one too weak to matter. For each slope the lowest frequency runs from a
        tenth of what the arrivals could show in one wave to 3,000 times that. Strong shallow noise has the narrowest
        likelihood: there the best law of the grid stands up to 0.81 under the best of all in log-likelihood in the
        test, and up to 0.42 on the pulsars of the EPTA release."""
        shown = float(np.median(np.diag(self.waves)) ** -0.5)
        out = [(AMPLITUDES[0], 0.0)]
        for slope in np.linspace(*SLOPES, slopes):
            unit = deviations(self.frequencies[:1], self.span, 0.0, float(slope))[0]
            out += [(float(np.log10(shown / unit) + x), float(slope)) for x in np.arange(-1.0, 3.5, step)]
        return out

    def joint(self, reading: Reading, laws: list[tuple[float, float]], xp: Any = np) -> tuple[np.ndarray, np.ndarray]:
        """Twice the gain in log-likelihood of a sinusoid and a law fitted together over a law alone, for each grid
        frequency and vector, and the index of the best law alone of each vector. XP is NumPy or CuPy.

        The laws of one slope differ by a factor, so one eigenbasis makes all of them diagonal, and a law costs one
        matrix product for all vectors."""
        waves, sines, cross = (xp.asarray(x) for x in (reading.waves, reading.sines, self.cross))
        whole = [xp.asarray(self.blocks[:, i, j]) for i, j in ((0, 0), (0, 1), (1, 1))]
        smallest = xp.asarray(self.smallest)
        both = xp.full((len(self.grid), waves.shape[1]), -xp.inf)
        alone, best = xp.full(waves.shape[1], -xp.inf), xp.zeros(waves.shape[1], dtype=int)
        for slope in dict.fromkeys(s for _, s in laws):
            members = [(i, a) for i, (a, s) in enumerate(laws) if s == slope]
            top = max(a for _, a in members)
            size = deviations(self.frequencies, self.span, top, slope)
            values, vectors = np.linalg.eigh(size[:, None] * (self.waves + self.waves.T) / 2 * size)
            turn = xp.asarray((vectors * size[:, None]).T)
            values, seen, through = xp.asarray(values.clip(0)), turn @ waves, turn @ cross
            x, y = through[:, ::2], through[:, 1::2]
            taken = (x * x, x * y, y * y)
            for i, amplitude in members:
                share = 10 ** (2 * (amplitude - top))
                weight = share / (1 + share * values)
                value = weight @ seen**2 - xp.log1p(share * values).sum()
                better = value > alone
                alone, best = xp.where(better, value, alone), xp.where(better, i, best)
                left = sines - through.T @ (weight[:, None] * seen)
                xx, xy, yy = (w - weight @ t for w, t in zip(whole, taken, strict=True))
                held = (xx + yy) / 2 - xp.sqrt(((xx - yy) / 2) ** 2 + xy**2) > smallest
                scale = xp.where(held, 1 / xp.where(held, xx * yy - xy**2, 1.0), xp.nan)
                u, v = left[::2], left[1::2]
                gain = (yy[:, None] * u**2 - 2 * xy[:, None] * u * v + xx[:, None] * v**2) * scale[:, None]
                both = xp.fmax(both, value + gain)
        both = xp.where(xp.isfinite(both), both, xp.nan) - alone
        return (both, best) if xp is np else (xp.asnumpy(both), xp.asnumpy(best))
