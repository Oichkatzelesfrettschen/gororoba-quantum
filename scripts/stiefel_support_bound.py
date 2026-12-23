"""Stiefel elements of A_n on few coordinates: which supports force a zero divisor, in every dimension.

Conventions of scripts/stiefel_pfaffian_higher.py: h = 2^(n-1), z = p + i q in C^(h-1) for a doubly pure y = (p, q) of
A_n, Q = z.z, C_z the Im-block of left multiplication by z, f_n the cofactor polynomial, s = h/2 the doubling unit of
A_(n-1). docs/evidence/stiefel-pfaffian-higher/README.md ("Supports of four coordinates") proves: a Stiefel element
whose support, together with s, lies in an index group of order 16 is a zero divisor. It rests on two finite facts:

- Orientations. A group K of eight indices gives seven quaternion triples, so the product on K is one of 2^7
  orientations of the Fano plane; sign changes of the units and collineations leave two classes.
- Identities. For one K of each class, f = Q G over Z[z] on the double of the double of span(K). For the octonion class
  G = Q^2 - 4 (U V - W^2) with U = u.u, V = v.v, W = u.v, u and v the coordinates on K and on s + K; for the other class
  G is another quartic of 141 terms, and the record states that the form fails there.

Controls: of the 31 index groups of order 16 in A_6, the 15 that contain s = 16 and the group {0, .., 15} pass; Q does
  not divide f on the other 15.

Witnesses with five terms and full exact integer rank at n = 6, 7, 8 show that the bound of four terms is sharp there.

Usage:
    "$PYTHON" scripts/stiefel_support_bound.py --out docs/evidence/stiefel-pfaffian-higher/support.json
    "$PYTHON" scripts/stiefel_support_bound.py --check docs/evidence/stiefel-pfaffian-higher/support.json
    "$PYTHON" scripts/stiefel_support_bound.py --self-test
"""

from __future__ import annotations

import argparse
import itertools
import json
import sys
from collections import Counter
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

import flint

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

from cd_core import cd_sign  # noqa: E402

SCHEMA = "stiefel-support-bound-v1"
# Five coordinates of C^(h-1) for each n; the last value stands on the imaginary half, so y has five integer terms.
WITNESSES = {6: (12, 15, 16, 23, 2), 7: (1, 30, 32, 46, 58), 8: (7, 62, 64, 108, 118)}


def require(ok: bool, message: str) -> None:
    if not ok:
        raise RuntimeError(message)


def group(generators: Sequence[int]) -> tuple[int, ...]:
    found = {0}
    for g in generators:
        found |= {g ^ x for x in found}
    return tuple(sorted(found))


def lines(points: Sequence[int]) -> list[tuple[int, int, int]]:
    """The seven triples {p, q, p ^ q} of an index group of order eight."""
    return sorted({(a, b, a ^ b) for a, b in itertools.combinations(sorted(points), 2) if a < b < a ^ b})


def orientation(dim: int, frame: Sequence[int]) -> tuple[int, ...]:
    """The sign of e_p e_q = +-e_(p ^ q) on each line p < q < p ^ q of 1..7, read on the units of the group that three
    independent indices of A_n span; the product of the span is determined by these seven signs."""
    index = [0] * 8
    for bits in range(8):
        for k, unit in enumerate(frame):
            if bits >> k & 1:
                index[bits] ^= unit
    for a, b in itertools.permutations(range(1, 8), 2):
        p, q = index[a], index[b]
        require(cd_sign(dim, p, q) == -cd_sign(dim, q, p), "two imaginary units commute")
        require(cd_sign(dim, p, q) * cd_sign(dim, p, p ^ q) == -1, "e_p (e_p e_q) is not -e_q")
        require(cd_sign(dim, p, q) * cd_sign(dim, p ^ q, q) == -1, "(e_p e_q) e_q is not -e_p")
    return tuple(cd_sign(dim, index[a], index[b]) for a, b, _ in lines(range(1, 8)))


def collineations() -> list[tuple[int, ...]]:
    """The 168 permutations of 0..7 that preserve XOR."""
    found = []
    for images in itertools.permutations(range(1, 8), 3):
        table = [0] * 8
        for bits in range(8):
            for k, unit in enumerate(images):
                if bits >> k & 1:
                    table[bits] ^= unit
        if len(set(table)) == 8:
            found.append(tuple(table))
    return found


def cyclic_sign(a: int, b: int, c: int) -> int:
    """1 when (a, b, c) is a rotation of its increasing order, -1 otherwise."""
    return 1 if sorted((a, b, c)) in ([a, b, c], [b, c, a], [c, a, b]) else -1


def classes() -> dict[tuple[int, ...], int]:
    """Orbit number of each of the 128 orientations under sign changes of the units and collineations."""
    plane = lines(range(1, 8))
    place = {frozenset(line): k for k, line in enumerate(plane)}
    moves: list[Callable[[tuple[int, ...]], tuple[int, ...]]] = []
    for unit in range(1, 8):

        def flip(o: tuple[int, ...], unit: int = unit) -> tuple[int, ...]:
            return tuple(-x if unit in line else x for x, line in zip(o, plane, strict=True))

        moves.append(flip)
    for table in collineations():

        def move(o: tuple[int, ...], table: tuple[int, ...] = table) -> tuple[int, ...]:
            image = [0] * 7
            for x, (a, b, c) in zip(o, plane, strict=True):
                moved = (table[a], table[b], table[c])
                image[place[frozenset(moved)]] = x * cyclic_sign(*moved)
            return tuple(image)

        moves.append(move)
    orbit: dict[tuple[int, ...], int] = {}
    count = 0
    for start in itertools.product((1, -1), repeat=7):
        if start in orbit:
            continue
        orbit[start], queue = count, [start]
        while queue:
            o = queue.pop()
            for apply in moves:
                image = apply(o)
                if image not in orbit:
                    orbit[image] = count
                    queue.append(image)
        count += 1
    return orbit


def slice_identity(dim: int, indices: Sequence[int], doubling: int) -> dict[str, Any]:
    """On the coordinates of an index group of order 16 in A_(n-1) (dim = 2^(n-1)): the maximal Pfaffian P_1 of C_z over
    Z[z], its quotient f = P_1 / z_1, whether Q divides f, and whether the quotient is Q^2 - 4 (U V - W^2)."""
    pure = [k for k in indices if k]
    ctx = flint.fmpz_mpoly_ctx.get([f"z{k}" for k in pure], flint.Ordering.lex)
    z = dict(zip(pure, ctx.gens(), strict=True))
    zero, first, rest = ctx.constant(0), pure[0], pure[1:]
    memo: dict[tuple[int, ...], Any] = {(): ctx.constant(1)}

    def pfaffian(rows: tuple[int, ...]) -> Any:
        if rows not in memo:
            total, a = zero, rows[0]
            for m in range(1, len(rows)):
                b = rows[m]
                term = z[a ^ b] * cd_sign(dim, a ^ b, b) * pfaffian(rows[1:m] + rows[m + 1 :])
                total = total + term if m % 2 else total - term
            memo[rows] = total
        return memo[rows]

    minor = pfaffian(tuple(rest))
    cofactor, left = divmod(minor, z[first])
    require(left == 0, "z_1 does not divide the maximal Pfaffian")
    q = sum((x * x for x in z.values()), zero)
    quotient, remainder = divmod(cofactor, q)
    record: dict[str, Any] = {"cofactor_terms": len(cofactor.to_dict()), "q_divides": remainder == 0}
    if remainder == 0 and doubling in indices:
        low = [k for k in indices if k < doubling and k]
        u, v = [z[k] for k in low], [z[doubling ^ k] for k in low]
        gram = sum((x * x for x in u), zero) * sum((x * x for x in v), zero)
        gram -= sum((x * y for x, y in zip(u, v, strict=True)), zero) ** 2
        record |= {
            "quotient_terms": len(quotient.to_dict()),
            "quotient_is_gram_form": quotient in (q * q - 4 * gram, 4 * gram - q * q),
        }
    return record


def left_rank(dim: int, terms: dict[int, int]) -> int:
    """Exact integer rank of left multiplication by sum c e_k in A_n, dim = 2^n."""
    rows = [[0] * dim for _ in range(dim)]
    for k, c in terms.items():
        for column in range(dim):
            rows[k ^ column][column] += c * cd_sign(dim, k, column)
    return int(flint.fmpz_mat(rows).rank())


def witness(n: int, coordinates: Sequence[int]) -> dict[str, Any]:
    """The element with entry 1 on four coordinates and 2 on the imaginary half of the last: |p|^2 = |q|^2 = 4."""
    half = 1 << (n - 1)
    terms = {**dict.fromkeys(coordinates[:4], 1), half + coordinates[4]: 2}
    require(len(set(coordinates)) == 5 and all(0 < k < half for k in coordinates), "five distinct pure coordinates")
    return {
        "terms": {str(k): c for k, c in sorted(terms.items())},
        "index_group_order": len(group([*coordinates, half // 2])),
        "holds_the_doubling_coordinate": half // 2 in coordinates,
        "rank": left_rank(2 * half, terms),
        "dimension": 2 * half,
    }


def measure() -> dict[str, Any]:
    orbit = classes()
    sizes = sorted(Counter(orbit.values()).values())
    require(sizes == [16, 112], f"the orientation classes have sizes {sizes}")
    octonion = orbit[orientation(8, (1, 2, 4))]
    names = {octonion: "octonion", 1 - octonion: "quasi-octonion"}
    census = {}
    for m in (3, 4, 5, 6):
        seen: Counter[str] = Counter()
        done: set[tuple[int, ...]] = set()
        for frame in itertools.combinations(range(1, 1 << m), 3):
            points = group(frame)
            if len(points) == 8 and points not in done:
                done.add(points)
                seen[names[orbit[orientation(1 << m, frame)]]] += 1
        census[f"A_{m}"] = dict(sorted(seen.items()))
    identities = {}
    for frame in ((1, 2, 4), (1, 2, 12)):
        name = names[orbit[orientation(16, frame)]]
        identities[name] = {"units": list(group(frame)[1:]), **slice_identity(32, group([*frame, 16]), 16)}
    require(sorted(identities) == ["octonion", "quasi-octonion"], "the two representatives lie in one class")
    require(all(r["q_divides"] for r in identities.values()), "Q does not divide f for one of the classes")
    require(identities["octonion"]["quotient_is_gram_form"], "the octonion class departs from the A_5 factor G")
    divides = {}
    for character in range(1, 32):
        kept = tuple(k for k in range(32) if (k & character).bit_count() % 2 == 0)
        divides[character] = slice_identity(32, kept, 16)["q_divides"]
    require([c for c, ok in divides.items() if ok] == list(range(1, 17)), f"divisibility by Q on the groups: {divides}")
    witnesses = {f"A_{n}": witness(n, coordinates) for n, coordinates in WITNESSES.items()}
    require(all(w["rank"] == w["dimension"] for w in witnesses.values()), "a witness is a zero divisor")
    require(all(w["index_group_order"] == 32 for w in witnesses.values()), "a witness lies in a covered group")
    return {
        "schema": SCHEMA,
        "orientation_class_sizes": {names[k]: v for k, v in sorted(Counter(orbit.values()).items())},
        "index_groups_of_order_8": census,
        "identities": identities,
        "groups_of_order_16_in_A_6": {
            "q_divides": [c for c, ok in divides.items() if ok],
            "q_does_not_divide": [c for c, ok in divides.items() if not ok],
        },
        "five_term_witnesses": witnesses,
    }


def self_test() -> str:
    """Broken inputs are refused: a flipped product sign, a group without the doubling index, an unbalanced element."""
    broken = list(orientation(8, (1, 2, 4)))
    broken[0] = -broken[0]
    orbit = classes()
    require(orbit[tuple(broken)] != orbit[orientation(8, (1, 2, 4))], "one flipped triple keeps the octonion class")
    require(not slice_identity(32, group([1, 2, 4, 24]), 16)["q_divides"], "a group without 16 passes")
    four = {1: 1, 2: 1, 16: 1, 32 + 8: 1}
    norms = (sum(c * c for k, c in four.items() if k < 32), sum(c * c for k, c in four.items() if k > 32))
    require(norms == (3, 1) and left_rank(64, four) == 64, "the unbalanced element is a zero divisor")
    balanced = {12: 1, 16: 2, 32 + 23: 1, 32 + 2: 2}
    require(left_rank(64, balanced) < 64, "a balanced four-term element is invertible")
    try:
        witness(6, (1, 1, 2, 4, 16))
    except RuntimeError:
        return (
            "self-test: a flipped triple, a group without 16, an unbalanced element and a repeated index are told apart"
        )
    raise RuntimeError("a repeated coordinate passes")


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    mode.add_argument("--self-test", action="store_true")
    arguments = parser.parse_args()
    if arguments.self_test:
        print(self_test())
        return 0
    text = json.dumps(measure(), indent=1) + "\n"
    if arguments.out:
        arguments.out.write_text(text, encoding="utf-8")
        return 0
    if arguments.check.read_text(encoding="utf-8") != text:
        print(f"{arguments.check} differs from the recomputation")
        return 1
    print(f"{arguments.check}: recomputed, equal")
    return 0


if __name__ == "__main__":
    sys.exit(main())
