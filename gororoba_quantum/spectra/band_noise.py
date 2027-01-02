"""Red noise fitted over the whole band of a period scan, and the scan under each fit.

A release fits red noise as a power law at a few low frequencies. Here the waves reach the shortest period scanned. All
inner products of the waves, the sinusoids of the scan and the residuals are taken once, with the timing parameters and
the other noise marginalized. A change of the power law then costs one factorization of the size of the waves and no
pass over the arrivals, so each trial of a test can have a fit of its own.
"""

from __future__ import annotations

import functools
from dataclasses import dataclass
from typing import Any, NamedTuple

import numpy as np
from scipy.linalg import cho_factor, cho_solve, solve_triangular
from scipy.optimize import minimize

from .timing import DAY, YEAR, Arrivals, Marginal, frequency_grid, quadratures

AMPLITUDES = (-18.0, -9.0)  # log10, in the convention of enterprise
SLOPES = (0.0, 7.0)
COLUMNS = 16384  # vectors times laws in one matrix product
GROUP_DEX = 1.1  # range of the amplitudes that share one product in double precision
GAIN_KERNEL = """
double top = prior;
ptrdiff_t g = i / vectors, v = i % vectors;
double p = near[2 * g * vectors + v], q = near[(2 * g + 1) * vectors + v];
for (int l = 0; l < laws; ++l) {
    double x = p - taken[(2 * g * laws + l) * vectors + v], y = q - taken[((2 * g + 1) * laws + l) * vectors + v];
    ptrdiff_t at = g * laws + l;
    double gain = (a[at] * x + b[at] * y) * x + c[at] * y * y + held[at] + value[l * vectors + v];
    if (gain > top) top = gain;
}
best = top;
"""


def deviations(frequencies: np.ndarray, span: float, amplitude: float, slope: float) -> np.ndarray:
    """Standard deviation (s) of each sine and cosine of a power law; FREQUENCIES in 1/d and SPAN in d."""
    f, year = frequencies / DAY, 1 / (YEAR * DAY)
    power = 10 ** (2 * amplitude) / (12 * np.pi**2) * year**-3 * (f / year) ** -slope / (span * DAY)
    return np.repeat(np.sqrt(power), 2)


type Law = tuple[float, ...]
"""(log10 amplitude, slope), or with a third number, the log10 of a flat part over that amplitude."""


@dataclass(frozen=True)
class Reading:
    """The inner products of residual vectors with the waves of the noise and with the sinusoids of the grid."""

    waves: np.ndarray
    sines: np.ndarray


class Shape(NamedTuple):
    """The eigenvalues of laws that differ by a factor, for the largest of them, and the turn into their basis."""

    turn: Any
    values: Any


class BandNoise:
    """DATA without red noise of its own, its waves of red noise down to SHORTEST days, and a grid of sinusoids."""

    def __init__(self, data: Arrivals, shortest: float = 30.0, floor: float = 1e-6, single: bool = False) -> None:
        self.single = single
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
        self._shapes: dict[Any, Shape] = {}

    def __getstate__(self) -> dict[str, Any]:
        """Without the kept shapes, which may lie on a card and which a worker can make again."""
        return {**self.__dict__, "_shapes": {}}

    def _left(self, columns: np.ndarray) -> np.ndarray:
        m = self.marginal
        white, held = m.residue(columns)
        return np.asarray((white - m.columns @ cho_solve(m.factor, held)).T * m.white)

    def read(self, residual: np.ndarray) -> Reading:
        """RESIDUAL holds one vector (s) a column."""
        return Reading(self.left_waves @ residual, self.left_sines @ residual)

    def size(self, law: Law) -> np.ndarray:
        """Standard deviation (s) of each wave. A flat part keeps its ratio to the amplitude, so the laws of one shape
        differ by a factor."""
        steep = deviations(self.frequencies, self.span, law[0], law[1])
        if len(law) == 2:
            return steep
        return np.hypot(steep, deviations(self.frequencies, self.span, law[0] + law[2], 0.0))

    def _factor(self, law: Law) -> tuple[np.ndarray, np.ndarray]:
        size = self.size(law)
        whole = np.eye(len(size)) + size[:, None] * self.waves * size
        return size, cho_factor(whole, lower=True)[0]

    def log_likelihood(self, waves: np.ndarray, law: Law) -> float:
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

    def gram(self, sines: np.ndarray, law: Law) -> np.ndarray:
        """Inner products of any columns (arrivals, count) under the whole noise model."""
        size, lower = self._factor(law)
        part = solve_triangular(lower, size[:, None] * (self.left_waves @ sines), lower=True)
        return np.asarray(self.marginal.inner(sines, sines) - part.T @ part)

    def sizes(self, columns: np.ndarray, law: Law) -> np.ndarray:
        """The diagonal of gram, for many columns at the cost of one matrix product."""
        m = self.marginal
        size, lower = self._factor(law)
        white, held = m.residue(columns)
        part = solve_triangular(lower, size[:, None] * (self.left_waves @ columns), lower=True)
        kept = (white**2).sum(axis=0) - (held * cho_solve(m.factor, held)).sum(axis=0)
        return np.asarray(kept - (part**2).sum(axis=0))

    def scan(self, reading: Reading, law: Law) -> np.ndarray:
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

    def noise(self, rng: np.random.Generator, law: Law, count: int) -> np.ndarray:
        """Draws (arrivals, count) of the whole noise model."""
        days = self.marginal.data.days
        waves = np.hstack([quadratures(days, f) for f in self.frequencies])
        size = self.size(law)
        red = waves @ (size[:, None] * rng.standard_normal((len(size), count)))
        return np.asarray(self.marginal.noise(rng, count) + red)

    def laws(self, slopes: int = 29, step: float = 0.075) -> list[Law]:
        """A grid of power laws, and first the one too weak to matter. For each slope the lowest frequency runs from a
        tenth of what the arrivals could show in one wave to 3,000 times that. Strong shallow noise has the narrowest
        likelihood: there the best law of the grid stands up to 0.81 under the best of all in log-likelihood in the
        test, and up to 0.42 on the pulsars of the EPTA release."""
        shown = float(np.median(np.diag(self.waves)) ** -0.5)
        out: list[Law] = [(AMPLITUDES[0], 0.0)]
        for slope in np.linspace(*SLOPES, slopes):
            unit = deviations(self.frequencies[:1], self.span, 0.0, float(slope))[0]
            out += [(float(np.log10(shown / unit) + x), float(slope)) for x in np.arange(-1.0, 3.5, step)]
        return out

    def laws_with_a_flat_part(
        self, slopes: tuple[float, ...] = (1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0), crossings: int = 6, step: float = 0.15
    ) -> list[Law]:
        """Laws whose flat part overtakes the steep one at CROSSINGS places between the first wave and the last, evenly
        spaced in the logarithm of the frequency. The lowest frequency runs over the range of `laws`."""
        shown = float(np.median(np.diag(self.waves)) ** -0.5)
        out: list[Law] = []
        for slope in slopes:
            for place in np.geomspace(self.frequencies[0], self.frequencies[-1], crossings + 2)[1:-1]:
                flat = float(-slope / 2 * np.log10(place * YEAR))
                unit = self.size((0.0, slope, flat))[0]
                out += [(float(np.log10(shown / unit) + x), slope, flat) for x in np.arange(-1.0, 3.5, step)]
        return out

    def _shape(self, shape: Law, top: float, xp: Any) -> Shape:
        """The common eigenbasis of the laws of one shape; kept, since a test calls `joint` many times."""
        key = (shape, top, xp.__name__)
        if key not in self._shapes:
            size = self.size((top, *shape))
            values, vectors = np.linalg.eigh(size[:, None] * (self.waves + self.waves.T) / 2 * size)
            self._shapes[key] = Shape(xp.asarray((vectors * size[:, None]).T), xp.asarray(values.clip(0)))
        return self._shapes[key]

    def _inverse(self, through: Any, weight: Any, xp: Any) -> tuple[Any, Any, Any, Any]:
        """Of each law (rows) at each grid frequency the three entries of the inverse two by two matrix of the
        sinusoid, and -inf where the timing parameters take it up."""
        x, y = through[:, ::2], through[:, 1::2]
        whole = [xp.asarray(self.blocks[:, i, j]) for i, j in ((0, 0), (0, 1), (1, 1))]
        xx, xy, yy = (w - weight @ t for w, t in zip(whole, (x * x, x * y, y * y), strict=True))
        held = (xx + yy) / 2 - xp.sqrt(((xx - yy) / 2) ** 2 + xy**2) > xp.asarray(self.smallest)
        scale = xp.where(held, 1 / xp.where(held, xx * yy - xy**2, 1.0), 0.0)
        return yy * scale, -2 * xy * scale, xx * scale, xp.where(held, 0.0, -xp.inf)

    def together(self, reading: Reading, laws: list[Law], xp: Any = np) -> int:
        """The index of the law with the largest log-likelihood of all vectors taken together."""
        waves, out = xp.asarray(reading.waves), np.empty(len(laws))
        members: dict[Law, list[int]] = {}
        for i, law in enumerate(laws):
            members.setdefault(law[1:], []).append(i)
        for shape, index in members.items():
            amplitudes = np.array([laws[i][0] for i in index])
            turn, values = self._shape(shape, float(amplitudes.max()), xp)
            share = xp.asarray(10 ** (2 * (amplitudes - amplitudes.max())))[:, None]
            power = ((turn @ waves) ** 2).sum(axis=1)
            height = (share / (1 + share * values)) @ power - waves.shape[1] * xp.log1p(share * values).sum(axis=1)
            out[index] = height if xp is np else xp.asnumpy(height)
        return int(out.argmax())

    def joint(self, reading: Reading, laws: list[Law], xp: Any = np) -> tuple[np.ndarray, np.ndarray]:
        """Twice the gain in log-likelihood of a sinusoid and a law fitted together over a law alone, for each grid
        frequency and vector, and the index of the best law alone of each vector. XP is NumPy or CuPy.

        The laws of one shape differ by a factor, so one eigenbasis makes all of them diagonal, and a law costs one
        matrix product for all vectors. With `single` that product is taken in single precision, as the difference from
        one law of each group, which stays in double: strong noise nearly cancels there. On the EPTA pulsars it moves no
        statistic by more than 0.01 for noise up to 1e-13, and by up to 3 for noise a hundred times stronger."""
        kind = xp.float32 if self.single else xp.float64
        waves, sines, cross = (xp.asarray(x) for x in (reading.waves, reading.sines, self.cross))
        both = xp.full((len(self.grid), waves.shape[1]), -xp.inf)
        alone, best = xp.full(waves.shape[1], -xp.inf), xp.zeros(waves.shape[1], dtype=int)
        members: dict[Law, list[int]] = {}
        for i, law in enumerate(laws):
            members.setdefault(law[1:], []).append(i)
        for shape, index in members.items():
            amplitudes = np.array([laws[i][0] for i in index])
            turn, values = self._shape(shape, float(amplitudes.max()), xp)
            seen, through = turn @ waves, turn @ cross
            share = xp.asarray(10 ** (2 * (amplitudes - amplitudes.max())))[:, None]
            weight = share / (1 + share * values)
            value = weight @ seen**2 - xp.log1p(share * values).sum(axis=1)[:, None]
            top = value.argmax(axis=0)
            highest = value[top, xp.arange(len(top))]
            better = highest > alone
            alone, best = xp.where(better, highest, alone), xp.where(better, xp.asarray(index)[top], best)
            inverse, outward = self._inverse(through, weight, xp), through.T.astype(kind)
            for part in groups(amplitudes, max(1, COLUMNS // waves.shape[1])):
                middle = weight[part][(part.stop - part.start) // 2]
                # Strong noise nearly cancels in this difference, so one law of the group is taken whole.
                near = sines - through.T @ (middle[:, None] * seen)
                drawn = ((weight[part] - middle).T[:, :, None] * seen[:, None, :]).astype(kind)
                taken = outward @ drawn.reshape(len(seen), -1)
                both = best_gain(both, near, taken, [x[part].T for x in inverse], value[part], xp)
        both = xp.where(xp.isfinite(both), both, xp.nan) - alone
        return (both, best) if xp is np else (xp.asnumpy(both), xp.asnumpy(best))


def groups(amplitudes: np.ndarray, most: int) -> list[slice]:
    """Runs of ascending AMPLITUDES over at most GROUP_DEX, of at most MOST laws."""
    out, start = [], 0
    for i, a in enumerate(amplitudes):
        if i and a < amplitudes[i - 1]:
            raise ValueError("the amplitudes of a shape must ascend")
        if i - start == most or a - amplitudes[start] > GROUP_DEX:
            out.append(slice(start, i))
            start = i
    return [*out, slice(start, len(amplitudes))]


def best_gain(prior: Any, near: Any, taken: Any, inverse: list[Any], value: Any, xp: Any) -> Any:
    """The larger of PRIOR and the best value of a law with a sinusoid, for each frequency and vector."""
    laws, vectors = value.shape
    if xp is not np:
        (a, b, c, held), call = (xp.ascontiguousarray(x) for x in inverse), _gain_kernel()
        return call(prior, near, taken, a, b, c, held, xp.ascontiguousarray(value), laws, vectors)
    left = near[:, None, :] - taken.reshape(len(near), laws, vectors)
    u, v = left[::2], left[1::2]
    a, b, c, held = (x[:, :, None] for x in inverse)
    return np.maximum(prior, (a * u**2 + b * u * v + c * v**2 + held + value).max(axis=1))


@functools.cache
def _gain_kernel() -> Any:
    """best_gain in one pass: the array form reads and writes every vector and law six times."""
    import cupy

    takes = "float64 prior, raw float64 near, raw T taken, raw float64 a, raw float64 b, raw float64 c, "
    takes += "raw float64 held, raw float64 value, int32 laws, int32 vectors"
    return cupy.ElementwiseKernel(takes, "float64 best", GAIN_KERNEL, "best_gain")
