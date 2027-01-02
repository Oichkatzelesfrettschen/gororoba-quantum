"""Run a digest-pinned program with faster exact arithmetic and the same output.

A retained record that lists the sha256 of its producer fixes that producer's bytes, so a faster form cannot land in the
file. This launcher loads the pinned files as they are, replaces the functions of ROUTES in memory and then runs the
program's own command line, whose check compares the record as before. Each replacement is exact integer or F_p
arithmetic and returns what the pinned function returns; tests/scripts/test_pinned_replay.py compares the two.

    "$PYTHON" scripts/pinned_replay.py PROGRAM ARGUMENT...

- series: `arclib.Series` sums and products keep the flint polynomial, where the pinned class turns each result into a
  Python list and back; `jet_rank.rank` eliminates only the rows added since its last call.
- gram: `cd_gram_fixed_space` packs a sign vector into its mask at once and reduces by leading bit.
- census: `a5_nullity_transitions.sampled_item` takes the six dimensions of a W8 point from flint integer matrices,
  where the pinned route builds the commutant equations as SymPy expressions. The dimensions depend on no basis.
- pairs: `a5_pencil_types_and_loci.census_chunk` restricts the second map to the kernel of the first and screens all
  second points at once modulo a prime; a pair the prime leaves in doubt takes its rank over Z.

A spawned pool worker imports this file as its main module, so the replacement happens at import.
"""

from __future__ import annotations

import importlib
import os
import sys
from collections.abc import Callable
from fractions import Fraction
from functools import cache
from pathlib import Path
from typing import Any

import numpy as np
from flint import fmpz, fmpz_mat, nmod_mat

ROOT = Path(__file__).resolve().parent.parent
ARCS = "docs/evidence/a5-exceptional-fibers"
PROGRAM = "GOROROBA_PINNED_PROGRAM"
SCREEN_PRIME = 2**31 - 1


def install(module: Any, name: str, function: Callable[..., Any]) -> None:
    """Put function in the place of module.name. A pool sends a function by its module and name, so it takes both."""
    function.__module__, function.__qualname__, function.__name__ = module.__name__, name, name
    setattr(module, name, function)


def growing_rank() -> Callable[[list[list[int]], int, int], int]:
    """A rank for a caller that appends rows to one list and asks again.

    The reduced echelon blocks of earlier calls stay, so a call eliminates the new rows alone. Rows are known by
    identity, so a caller must not change a row in place; a list that does not continue the last one starts afresh.
    Entries fit int64. A product sums at most ncols terms below prime^2, which float64 holds exactly under 2^53.
    """
    seen: list[list[int]] = []
    blocks: list[tuple[np.ndarray, np.ndarray]] = []
    shape = (0, 0)

    def rank(rows: list[list[int]], ncols: int, prime: int) -> int:
        nonlocal shape
        if ncols * prime**2 >= 2**53:
            raise ValueError("the products leave the exact range of float64")
        if (
            shape != (ncols, prime)
            or len(rows) < len(seen)
            or any(a is not b for a, b in zip(seen, rows, strict=False))
        ):
            seen.clear()
            blocks.clear()
            shape = (ncols, prime)
        fresh = rows[len(seen) :]
        if fresh:
            work = (np.array(fresh, dtype=np.int64) % prime).astype(np.float64)
            for pivots, block in blocks:
                work = (work - work[:, pivots] @ block) % prime
            entries = work.astype(np.int64).ravel().tolist()
            reduced, added = nmod_mat(len(fresh), ncols, entries, prime).rref()
            if added:
                kept = np.array([int(x) for x in reduced.entries()[: added * ncols]], dtype=np.float64)
                block = kept.reshape(added, ncols)
                blocks.append((np.argmax(block != 0, axis=1), block))
            seen.extend(fresh)
        return sum(len(pivots) for pivots, _ in blocks)

    return rank


def use_series() -> None:
    sys.path[:0] = [str(ROOT / ARCS / "arc-jets"), str(ROOT / ARCS / "arcs")]
    import arclib

    pinned = arclib.Series

    def series(poly: Any, precision: int, prime: int) -> Any:
        out = object.__new__(pinned)
        out.N, out.p, out.c = precision, prime, poly
        return out

    def times(self: Any, other: Any) -> Any:
        if isinstance(other, int):
            return series(self.c * (other % self.p), self.N, self.p)
        return series(self.c.mul_low(other.c, self.N), self.N, self.p)

    def plus(self: Any, other: Any) -> Any:
        return series((self.c + self._coerce(other).c).truncate(self.N), self.N, self.p)

    for name, function in (("__mul__", times), ("__rmul__", times), ("__add__", plus), ("__radd__", plus)):
        setattr(pinned, name, function)

    import jet_rank

    install(jet_rank, "rank", growing_rank())


def sign_mask(sign: np.ndarray) -> int:
    """The set {u : s(u) = -1} as an integer bit mask."""
    return int.from_bytes(np.packbits(sign < 0, bitorder="little").tobytes(), "little")


def reduce_by_lead(basis: dict[int, int], value: int) -> int:
    """value reduced by a GF(2) basis keyed by leading bit; a nonzero remainder joins the basis.

    The pinned loop also clears the basis bits below the remainder's lead. The span, the key set and the vanishing of
    the remainder agree, and group_route reads nothing else: its rows enter through equality of their columns.
    """
    while value:
        lead = value.bit_length() - 1
        row = basis.get(lead)
        if row is None:
            basis[lead] = value
            return value
        value ^= row
    return 0


def use_gram() -> None:
    sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
    import cd_gram_fixed_space as pinned

    pinned.mask = sign_mask
    pinned.reduce_into = reduce_by_lead


def columns(matrix: fmpz_mat, count: int) -> fmpz_mat:
    return fmpz_mat([row[:count] for row in matrix.tolist()])


def kernel(matrix: fmpz_mat) -> fmpz_mat:
    """A basis of the kernel over Q as the columns of an integer matrix."""
    basis, nullity = matrix.nullspace()
    return columns(basis, int(nullity))


def span(rows: list[list[Any]]) -> list[list[Any]]:
    """Primitive integer rows with the rational span of rows, from the reduced echelon form."""
    reduced, _, rank = fmpz_mat(rows).rref()
    out = []
    for row in reduced.tolist()[: int(rank)]:
        content = fmpz(0)
        for value in row:
            content = content.gcd(value)
        out.append([value // content for value in row])
    return out


def compression_type(units: tuple[fmpz_mat, ...], base: tuple[tuple[int, int], ...]) -> list[Any]:
    """The six numbers of sampled_item's type, for left multiplications units[w] and the base point sum c e_w."""
    dimension = units[0].nrows()
    point = fmpz_mat(dimension, dimension)
    for index, value in base:
        point += units[index] * value
    frame = kernel(point)
    size, half = frame.ncols(), dimension // 2
    rows = frame.tolist()
    lower, upper = fmpz_mat(rows[:half]), fmpz_mat(rows[half:])
    in_lower, in_upper = size - upper.rank(), size - lower.rank()
    equal = False
    if in_lower and in_lower == in_upper:
        first, second = lower * kernel(upper), upper * kernel(lower)
        joined = [a + b for a, b in zip(first.tolist(), second.tolist(), strict=True)]
        equal = fmpz_mat(joined).rank() == in_lower
    # A common factor of every compression changes none of the dimensions, so the inverse Gram matrix enters
    # without its denominator.
    inverse, _ = (frame.transpose() * frame).inv().numer_denom()  # type: ignore[attr-defined]
    left = inverse * frame.transpose()
    pencil = span([(left * unit * frame).entries() for unit in units[1:]])
    operators = [fmpz_mat(size, size, row) for row in pencil]
    equations = []
    for m in operators:
        entry = m.tolist()
        for i in range(size):
            for j in range(size):
                # The (i, j) entry of c m - m c in the unknowns c_(a, b), row by row.
                row = [fmpz(0)] * (size * size)
                for k in range(size):
                    row[i * size + k] += entry[k][j]
                    row[k * size + j] -= entry[i][k]
                equations.append(row)
    commutant = size * size - fmpz_mat(equations).rank()
    closure = pencil
    while True:
        elements = [fmpz_mat(size, size, row) for row in closure]
        brackets = [(a * b - b * a).entries() for i, a in enumerate(elements) for b in elements[:i]]
        larger = span(closure + brackets)
        if len(larger) == len(closure):
            break
        closure = larger
    return [int(in_lower), int(in_upper), bool(equal), len(pencil), int(commutant), len(closure)]


def may_drop_rank(batch: np.ndarray) -> np.ndarray:
    """Whether each matrix of batch, shape (count, rows, columns), has dependent columns modulo SCREEN_PRIME.

    Independence modulo a prime implies it over Q, so False is exact; True needs an exact rank. A product of two
    residues stays below 2^62.
    """
    work = batch.astype(np.int64) % SCREEN_PRIME
    count, height, width = work.shape
    if height < width:
        return np.ones(count, dtype=bool)
    at = np.arange(count)
    dropped = np.zeros(count, dtype=bool)
    for k in range(width):
        pivot = k + np.argmax(work[:, k:, k] != 0, axis=1)
        top = work[at, pivot].copy()
        work[at, pivot] = work[:, k]
        dropped |= top[:, k] == 0
        scaled = work[:, k + 1 :] * top[:, None, k, None] % SCREEN_PRIME
        work[:, k + 1 :] = (scaled - work[:, k + 1 :, k, None] * top[:, None] % SCREEN_PRIME) % SCREEN_PRIME
    return dropped


def use_pairs() -> None:
    sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
    import a5_nullity_transitions
    import a5_pencil_types_and_loci as pinned

    certificates = pinned.certificates

    def census_chunk(job: tuple[int, tuple[tuple[int, ...], ...]]) -> list[tuple[int, int, int]]:
        """The pinned function's rows: dim(ker L_p n ker L_q) is the nullity of L_q on a basis of ker L_p."""
        chunk, points = job
        table = certificates.sign_table(16)
        units = np.array([certificates.left(16, table, {k: 1}) for k in range(16)])
        maps = np.einsum("pk,kij->pij", np.array(points, dtype=np.int64), units)
        out: list[tuple[int, int, int]] = []
        for i in range(chunk, len(points), pinned.CENSUS_CHUNKS):
            common = kernel(fmpz_mat(maps[i].tolist()))
            frame = np.array([[int(x) for x in row] for row in common.tolist()], dtype=np.int64)
            restricted = maps[i + 1 :: certificates.CENSUS_STRIDE] @ frame
            for step, suspect in enumerate(may_drop_rank(restricted).tolist()):
                j = i + 1 + step * certificates.CENSUS_STRIDE
                dim = frame.shape[1] - int(fmpz_mat(restricted[step].tolist()).rank()) if suspect else 0
                if dim or (131 * i + j) % pinned.SAMPLE_MODULUS == 0:
                    out.append((i, j, dim))
        return out

    def structure_item(job: tuple[int, tuple[tuple[int, int], ...]]) -> dict[str, int]:
        """The two entries of the pinned record that type_item reads."""
        numbers = compression_type(left_units(job[0]), job[1])
        return {"commutant_dimension": numbers[4], "lie_closure_dimension": numbers[5]}

    install(pinned, "census_chunk", census_chunk)
    install(a5_nullity_transitions, "structure_item", structure_item)


@cache
def left_units(size: int) -> tuple[fmpz_mat, ...]:
    """Left multiplication by each basis unit of the algebra of that dimension."""
    import a5_nullity_transitions

    matrices = (a5_nullity_transitions.left_matrix(size, {w: 1}).tolist() for w in range(size))
    return tuple(fmpz_mat([[int(x) for x in row] for row in matrix]) for matrix in matrices)


def use_census() -> None:
    sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "gororoba_quantum")]
    import a5_nullity_transitions as pinned
    import hardware_orbits

    def sampled_item(point: tuple[tuple[int, int], ...]) -> dict[str, Any]:
        row = hardware_orbits.classify({index: Fraction(value) for index, value in point})
        out: dict[str, Any] = {"base": [list(term) for term in point], "orbit": row["orbit"]}
        if row["orbit"] == "W8":
            out["type"] = compression_type(left_units(pinned.DIMENSION), point)
        return out

    install(pinned, "sampled_item", sampled_item)


ROUTES: dict[str, Callable[[], None]] = {
    f"{ARCS}/arc-jets/jet_rank.py": use_series,
    f"{ARCS}/arc-jets/jet_rank_v2.py": use_series,
    "docs/evidence/a5-char0-transfer/arc_jets_qi.py": use_series,
    "scripts/cd_gram_fixed_space.py": use_gram,
    "scripts/a5_nullity_transitions.py": use_census,
    "scripts/a5_pencil_types_and_loci.py": use_pairs,
}


def program() -> str:
    """The pinned program of this command line, which the parent process leaves in the environment for its workers."""
    given = os.environ[PROGRAM] if __name__ == "__mp_main__" else sys.argv[1] if len(sys.argv) > 1 else ""
    path = Path(given).resolve()
    name = path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else str(path)
    if name not in ROUTES:
        raise SystemExit(f"usage: pinned_replay.py PROGRAM ARGUMENT...; the programs are {', '.join(ROUTES)}")
    return name


def main() -> None:
    path = ROOT / program()
    os.environ[PROGRAM] = str(path)
    sys.argv = [str(path), *sys.argv[2:]]
    sys.path.insert(0, str(path.parent))
    # Imported under its own name, so a pool worker finds its functions in the module this file has patched there.
    sys.exit(importlib.import_module(path.stem).main())


if __name__ in ("__main__", "__mp_main__"):
    ROUTES[program()]()
if __name__ == "__main__":
    main()
