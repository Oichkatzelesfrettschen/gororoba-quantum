"""Recover pure symmetric entries from the signed XOR Gram map."""

from collections.abc import Iterable, Mapping
from itertools import combinations, islice

from parallel import ordered_map
from tensor_arithmetic import basis_residues, paired_coefficient

Pair = tuple[int, int]
Entries = dict[Pair, int]


def _lift(job: tuple[int, int, int, Entries]) -> Entries:
    dim, label, bits, target = job
    rows: dict[Pair, Entries] = {}
    for c, d in target:
        row = {(c, d): -1}
        for a, b in target:
            if a != c:
                # w=d XOR a gives H[a,b]. Its partner contributes to the same entry.
                row[a, b] = paired_coefficient(dim, c, d, d ^ a)
        rows[c, d] = row
    return _solve(rows, target, bits, label)


def _solve(rows: dict[Pair, Entries], target: Entries, bits: int, label: int) -> Entries:
    for p, row in rows.items():
        if any(row.get(q, 0) % 2 != int(p == q) for q in target):
            raise ValueError("expected mixed block identity modulo two")
    x = dict.fromkeys(target, 0)

    def residual() -> Entries:
        return {p: target[p] - sum(v * x[q] for q, v in row.items()) for p, row in rows.items()}

    delta = target
    for bit in range(bits):
        # B is the identity modulo two. Each correction uses the previous full residual.
        for p in x:
            x[p] += delta[p] & (1 << bit)
        delta = residual()
        if any(v % (2 << bit) for v in delta.values()):
            raise ArithmeticError(f"Gram block {label} fails at bit {bit}")
    return x


def recover(dim: int, gram: Mapping[Pair, int], bits: int, *, trace_residue: int, coordinates: str) -> Entries:
    """Invert Phi modulo 2**bits. Supply the trace modulo 2**(bits+1).

    Supply the upper triangle, including explicit zeros. The coordinate tag
    declares the convention because doubled mixed values can also occur in
    a genuine Gram matrix. The scalar term of the twist is already removed.
    """
    if coordinates != "symmetric-entry":
        raise ValueError("expected symmetric-entry coordinates")
    if type(dim) is not int or dim < 4 or dim & (dim - 1):
        raise ValueError("expected power of two dimension at least four")
    if type(bits) is not int or bits < 1:
        raise ValueError("expected positive integer precision")
    if len(gram) != dim * (dim - 1) // 2 or any(
        not isinstance(p, tuple)
        or len(p) != 2
        or any(type(i) is not int for i in p)
        or not 1 <= p[0] <= p[1] < dim
        or type(v) is not int
        for p, v in gram.items()
    ):
        raise ValueError("expected a complete integer upper triangle")
    modulus = 1 << bits
    if type(trace_residue) is not int or not 0 <= trace_residue < 2 * modulus:
        raise ValueError("expected canonical trace residue with one extra bit")
    trace = trace_residue
    if trace % 2:
        raise ValueError("odd trace outside the image")
    if (trace - sum(gram[i, i] for i in range(1, dim))) % modulus:
        raise ValueError("trace disagrees with diagonal")
    total = trace // 2 * pow((dim - 2) // 2, -1, modulus) % modulus
    x = {(i, i): (total - gram[i, i]) % modulus for i in range(1, dim)}
    actual = sum(x.values())
    if any((actual - x[p] - gram[p]) % modulus for p in x):
        raise ArithmeticError("diagonal residual")
    blocks: dict[int, Entries] = {}
    for c, d in combinations(range(1, dim), 2):
        blocks.setdefault(c ^ d, {})[c, d] = gram[c, d] % modulus
    for block in ordered_map(_lift, [(dim, t, bits, y) for t, y in blocks.items()], min_items=8):
        x.update(block)
    return x


Triple = tuple[str, int, int, int]
Histogram = dict[str, dict[int, int]]


def _count_batch(job: tuple[int, tuple[Triple, ...]]) -> Histogram:
    dim, triples = job
    counts: dict[str, dict[int, int]] = {}
    for name, i, j, k in triples:
        code = basis_residues(dim, i, j, k).oriented
        counts.setdefault(name, {0: 0, 2: 0, 6: 0})[code] += 1
    return counts


def oriented_classes(dim: int, triples: Iterable[Triple]) -> Histogram:
    """Reduce signed counts in bounded windows, including a partial final batch."""
    counts: Histogram = {}
    source = iter(triples)
    while window := list(islice(source, 8192)):
        jobs = [(dim, tuple(window[start : start + 128])) for start in range(0, len(window), 128)]
        for partial in ordered_map(_count_batch, jobs, min_items=2):
            for name, hist in partial.items():
                cell = counts.setdefault(name, {0: 0, 2: 0, 6: 0})
                for code, count in hist.items():
                    cell[code] += count
    return counts
