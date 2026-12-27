"""Record of the fixed-space dimension mu of the Gram-moment sampler: a group formula, the bound and its equality case.

Claim. docs/evidence/cd-gram-fixed-space/predictions.md states F1 to F5 with their falsifiers, committed before this
producer and before the ANU draws of its random supports. For a support S of basis units, the letters L_p^T L_q of
scripts/cd_gram_moment_levels.py are signed translations e_u -> s(u) e_(u xor p xor q). The group route computes, from
the group G they generate, its diagonal subgroup N and the classes of indices that N cannot separate, the predicted
fixed dimension of every block d of T = (1 / M_1) sum l (x) l; the block route computes it as the nullity of
M_1 T_d - M_1 over Z (block_item of the moment-levels producer at n <= 6, a rank-only copy at n = 7 and 8). F1 to F4
compare the two routes on every support; F5 runs three mutants that must fail.

Arithmetic. Exact throughout: GF(2) elimination on Python integers, integer ranks (python-flint), integer counts. The
families E4 (every nonempty support at n = 4) and E5 (every support of size 1 to 4 at n = 5) are enumerated; R5 to R8
come from two ANU draws read in stamp order by the cursor of the moment-levels producer (DRAWS). Independent items map
through parallel.ordered_map; results do not depend on the worker count.

    "$PYTHON" -B -W error scripts/cd_gram_fixed_space.py --out PATH
    "$PYTHON" -B -W error scripts/cd_gram_fixed_space.py --check PATH
    "$PYTHON" -B -W error scripts/cd_gram_fixed_space.py --self-test
"""

from __future__ import annotations

import argparse
import functools
import hashlib
import itertools
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
from flint import fmpz_mat

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
sys.path.insert(0, str(ROOT / "scripts"))

import cd_gram_chebyshev_moments as gram_record  # noqa: E402
import cd_gram_moment_levels as levels  # noqa: E402

import cd_core  # noqa: E402
import parallel  # noqa: E402

DRAWS = (
    "docs/evidence/anu_qrng/draw-2026-12-24T050823Z.json",
    "docs/evidence/anu_qrng/draw-2026-12-24T050826Z.json",
)
SOURCES = (
    "gororoba_quantum/cd_core.py",
    "gororoba_quantum/parallel.py",
    "scripts/cd_gram_chebyshev_moments.py",
    "scripts/cd_gram_moment_levels.py",
    "scripts/cd_gram_fixed_space.py",
    *DRAWS,
)
RANDOM_FAMILIES = (
    ("R5", 5, tuple(size for size in range(5, 13) for _ in range(8))),
    ("R6", 6, tuple(size for size in (6, 8, 10, 12, 14, 16) for _ in range(5))),
    ("R7", 7, (14,) * 12),
    ("R8", 8, (16,) * 8),
)
BLOCK_ITEM_TOP = 6
"""Levels at or below this one use block_item of the moment-levels producer; above it the rank-only copy."""
KINDS = ("equal", "rank_only", "classes_only", "both")
"""Equality, or the reason it fails: rho' < rho alone, a class larger than 2 alone, or both."""

Element = tuple[int, np.ndarray]
"""(h, s): e_u -> s(u) e_(u xor h)."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def compose(a: Element, b: Element) -> Element:
    """a after b: e_u -> s_b(u) s_a(u xor h_b) e_(u xor h_b xor h_a)."""
    u = np.arange(len(b[1]))
    return a[0] ^ b[0], b[1] * a[1][u ^ b[0]]


def generators(n: int, support: tuple[int, ...], flip: bool = False) -> list[Element]:
    """One order of each defect pair; the other order is its inverse. flip negates one sign of the first (mutant c)."""
    out: list[Element] = []
    for p, q in levels.letters(n, support):
        if p < q:
            _, sign = levels.letter_map(n, p, q)
            out.append((p ^ q, sign.astype(np.int64)))
    if flip and out:
        sign = out[0][1].copy()
        sign[0] = -sign[0]
        out[0] = (out[0][0], sign)
    return out


def reduce_into(basis: dict[int, int], value: int) -> int:
    """Reduces value by a GF(2) basis keyed by leading bit, adds the remainder when nonzero, and returns it."""
    for lead in sorted(basis, reverse=True):
        if value >> lead & 1:
            value ^= basis[lead]
    if value:
        basis[value.bit_length() - 1] = value
    return value


def mask(sign: np.ndarray) -> int:
    """The set {u : s(u) = -1} as an integer bit mask."""
    return sum(1 << int(u) for u in np.nonzero(sign < 0)[0])


def group_route(n: int, support: tuple[int, ...], flip: bool = False) -> dict[str, Any]:
    """rho', the class sizes and the predicted fixed dimension of each block, from G, N and the characters chi(u).

    N is the normal closure of the relators of the elementary abelian translation group H' evaluated in G: squares,
    commutators and the products that a linear relation among the translations gives. Conjugation by an element of
    translation h moves a diagonal element by h, so N is the span of those relators and their translates by H'.
    """
    dim = 1 << n
    gens = generators(n, support, flip)
    relators: list[np.ndarray] = []
    for g in gens:
        square = compose(g, g)
        require(square[0] == 0, "a square of a letter has translation 0")
        relators.append(square[1])
    u = np.arange(dim)
    for a, b in itertools.combinations(gens, 2):
        ab, ba = compose(a, b), compose(b, a)
        h = ab[0]
        relators.append((ab[1] * ba[1])[u ^ h])
    pivots: list[Element] = []
    for g in gens:
        element = g
        for pivot in pivots:
            if element[0] ^ pivot[0] < element[0]:
                element = compose(element, pivot)
        if element[0] == 0:
            relators.append(element[1])
        else:
            pivots.append(element)
    rho_defect = len(pivots)
    translations = [0]
    for pivot in pivots:
        translations += [t ^ pivot[0] for t in translations]
    basis: dict[int, int] = {}
    for sign in relators:
        for t in translations:
            reduce_into(basis, mask(sign[u ^ t]))
    rows = np.array([[(b >> x) & 1 for x in range(dim)] for b in basis.values()], dtype=np.uint8).reshape(-1, dim)
    _, ids = np.unique(rows.T, axis=0, return_inverse=True)
    ids = ids.reshape(-1)
    same = ids[:, None] == ids[None, :]
    counts = [int(same[u, u ^ d].sum()) for d in range(dim)]
    require(all(c % (1 << rho_defect) == 0 for c in counts), "each block count is a multiple of |H'|")
    sizes = np.bincount(ids)
    return {
        "rho_defect": rho_defect,
        "n_rank": len(basis),
        "class_sizes": sorted({int(s) for s in sizes}),
        "class_square_sum": int((sizes * sizes).sum()),
        "blocks": [c >> rho_defect for c in counts],
    }


def matrix_letters(n: int, support: tuple[int, ...]) -> list[fmpz_mat]:
    """The non-identity letters from products of cd_core left-multiplication matrices, with defects read from them."""
    left = {p: gram_record.left_matrix(n, ((p, 1),)) for p in support}
    zero = fmpz_mat(1 << n, 1 << n)
    out = []
    for p, q in itertools.permutations(support, 2):
        if left[p].transpose() * left[q] + left[q].transpose() * left[p] != zero:
            out.append(left[p].transpose() * left[q])
    return out


def commutant_dimension(n: int, support: tuple[int, ...]) -> int:
    """dim {X : l X = X l for every letter}, solved over Z from matrix_letters: a route that reads no letter_map."""
    dim = 1 << n
    letters_ = [np.array(m.tolist(), dtype=np.int64) for m in matrix_letters(n, support)]
    if not letters_:
        return dim * dim
    eye = np.eye(dim, dtype=np.int64)
    rows = np.vstack([np.kron(eye, m) - np.kron(m.T, eye) for m in letters_])
    return dim * dim - int(fmpz_mat(rows.tolist()).rank())


def block_rank(n: int, word_letters: tuple[tuple[int, int], ...], d: int) -> int:
    """The nullity of M_1 T_d - M_1 over Z: block_item of the moment-levels producer without its power sums."""
    dim = 1 << n
    u = np.arange(dim)
    block = np.zeros((dim, dim), dtype=np.int64)
    for p, q in word_letters:
        w, s = levels.letter_map(n, p, q)
        np.add.at(block, (w, u), s * s[u ^ d])
    block -= len(word_letters) * np.eye(dim, dtype=np.int64)
    return dim - int(fmpz_mat(block.tolist()).rank())


def block_route(n: int, support: tuple[int, ...]) -> list[int]:
    word_letters = tuple(levels.letters(n, support))
    if n <= BLOCK_ITEM_TOP:
        return [levels.block_item((n, word_letters, d, 1))[1] for d in range(1 << n)]
    return [block_rank(n, word_letters, d) for d in range(1 << n)]


def kind(rho_equal: bool, pairs: bool) -> str:
    return {(True, True): "equal", (False, True): "rank_only", (True, False): "classes_only"}.get(
        (rho_equal, pairs), "both"
    )


def support_item(item: tuple[int, tuple[int, ...]]) -> dict[str, Any]:
    """Both routes on one support, and the mutants (b) and (c)."""
    n, support = item
    group = group_route(n, support)
    blocks = block_route(n, support)
    rho = levels.difference_rank(support)
    top = 1 << (n - 1)
    mu = sum(blocks)
    bound = 1 << (1 + n - rho)
    pairs = group["class_sizes"] == [2]
    outside = mu - blocks[0] - blocks[top]
    flipped = group_route(n, support, flip=True)
    rho_scaled = group["class_square_sum"] >> rho if group["class_square_sum"] % (1 << rho) == 0 else -1
    return {
        "n": n,
        "support": list(support),
        "rho": rho,
        "rho_defect": group["rho_defect"],
        "class_sizes": group["class_sizes"],
        "mu": mu,
        "bound": bound,
        "kind": kind(group["rho_defect"] == rho, pairs),
        "f1": blocks == group["blocks"],
        "f2": blocks[0] == blocks[top] == 1 << (n - group["rho_defect"]),
        "f3": (mu == bound) == (group["rho_defect"] == rho and pairs),
        "f4": (outside == 0) if pairs else (outside > 0),
        "fixed_outside_0_and_top": outside,
        "mutant_rank_only_wrong": (mu == bound) != (group["rho_defect"] == rho),
        "mutant_rho_wrong": group["rho_defect"] < rho and rho_scaled != mu,
        "mutant_flip_wrong": sum(flipped["blocks"]) != mu,
    }


def enumerated_items() -> dict[str, list[tuple[int, tuple[int, ...]]]]:
    e4 = [(4, tuple(i for i in range(16) if m >> i & 1)) for m in range(1, 1 << 16)]
    e5 = [(5, s) for size in range(1, 5) for s in itertools.combinations(range(32), size)]
    return {"E4": e4, "E5": e5}


@functools.cache
def draw_values() -> list[int]:
    values: list[int] = []
    for path in DRAWS:
        record = json.loads((ROOT / path).read_text(encoding="utf-8"))
        values.extend(int(value) for value in record["values"])
    return values


def drawn_items() -> dict[str, Any]:
    cursor = levels.Cursor(draw_values())
    families = {name: [(n, cursor.support(n, size)) for size in sizes] for name, n, sizes in RANDOM_FAMILIES}
    return {
        "families": families,
        "values_read": cursor.position,
        "repeats_skipped": cursor.skipped,
        "bytes_dropped": cursor.dropped_bytes,
    }


def summarize(entries: list[dict[str, Any]]) -> dict[str, Any]:
    tally = {k: sum(e["kind"] == k for e in entries) for k in KINDS}
    return {
        "supports": len(entries),
        "kinds": tally,
        "below_bound": sum(e["mu"] < e["bound"] for e in entries),
        "f1_failures": sum(not e["f1"] for e in entries),
        "f2_failures": sum(not e["f2"] for e in entries),
        "f3_failures": sum(not e["f3"] for e in entries),
        "f4_failures": sum(not e["f4"] for e in entries),
        "mutant_rank_only_wrong": sum(e["mutant_rank_only_wrong"] for e in entries),
        "mutant_rho_wrong": sum(e["mutant_rho_wrong"] for e in entries),
        "mutant_flip_wrong": sum(e["mutant_flip_wrong"] for e in entries),
        "first_of_kind": {k: next((e["support"] for e in entries if e["kind"] == k), None) for k in KINDS},
    }


def digest(entries: list[dict[str, Any]]) -> str:
    """sha256 of the per-support lines of an enumerated family, which the record keeps in place of the lines."""
    text = "".join(json.dumps(e, sort_keys=True, separators=(",", ":")) + "\n" for e in entries)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sources() -> dict[str, str]:
    return {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest() for path in SOURCES}


def build_result() -> dict[str, Any]:
    enumerated = enumerated_items()
    drawn = drawn_items()
    names = list(enumerated) + list(drawn["families"])
    items = [x for name in enumerated for x in enumerated[name]] + [
        x for name in drawn["families"] for x in drawn["families"][name]
    ]
    # The costly high-level items start first so the pool stays full; the order of the results is restored.
    order = sorted(range(len(items)), key=lambda i: (-items[i][0], i))
    results = parallel.ordered_map(support_item, [items[i] for i in order], 1)
    mapped: list[Any] = [None] * len(items)
    for i, value in zip(order, results, strict=True):
        mapped[i] = value
    families: dict[str, Any] = {}
    start = 0
    for name in names:
        count = len(enumerated[name]) if name in enumerated else len(drawn["families"][name])
        entries = mapped[start : start + count]
        start += count
        family: dict[str, Any] = {"summary": summarize(entries)}
        if name in enumerated:
            family["entries_sha256"] = digest(entries)
        else:
            family["entries"] = entries
        families[name] = family
    return {
        "schema": "cd-gram-fixed-space-v1",
        "sources": sources(),
        "draws": {
            "records": list(DRAWS),
            "values_read": drawn["values_read"],
            "repeats_skipped": drawn["repeats_skipped"],
            "bytes_dropped": drawn["bytes_dropped"],
        },
        "families": families,
    }


def verdicts(result: dict[str, Any]) -> dict[str, bool]:
    summaries = [f["summary"] for f in result["families"].values()]
    return {
        "F1": all(s["f1_failures"] == 0 for s in summaries),
        "F2": all(s["f2_failures"] == 0 for s in summaries),
        "F3": all(s["f3_failures"] == 0 for s in summaries),
        "F4": all(s["f4_failures"] == 0 for s in summaries),
        "F5a": result["families"]["E4"]["summary"]["mutant_rank_only_wrong"] > 0,
        "F5b": sum(s["mutant_rho_wrong"] for s in summaries) > 0,
        "F5c": sum(s["mutant_flip_wrong"] for s in summaries) > 0,
    }


def validate(result: dict[str, Any]) -> None:
    """Structure, the supports against the draws, the summaries against the stored entries, and the verdicts."""
    require(result["schema"] == "cd-gram-fixed-space-v1", "schema")
    require(result["sources"] == sources(), "source digests")
    drawn = drawn_items()
    for key in ("values_read", "repeats_skipped", "bytes_dropped"):
        require(result["draws"][key] == drawn[key], f"draw count {key}")
    enumerated = enumerated_items()
    for name, family in result["families"].items():
        if name in enumerated:
            require(family["summary"]["supports"] == len(enumerated[name]), f"{name} count")
            continue
        entries = family["entries"]
        require([(e["n"], tuple(e["support"])) for e in entries] == drawn["families"][name], f"{name} supports")
        require(summarize(entries) == family["summary"], f"{name} summary")
        for e in entries:
            require(e["bound"] == 1 << (1 + e["n"] - e["rho"]), "bound")
            require(e["rho"] == levels.difference_rank(tuple(e["support"])), "rho")
    require(result["verdicts"] == verdicts(result), "verdicts")


def serialize(result: dict[str, Any]) -> str:
    return json.dumps(result, indent=1, sort_keys=True, allow_nan=False) + "\n"


def tie_indices(n: int) -> tuple[int, ...]:
    """Six indices whose 30 ordered pairs have p != q and spread p xor q over low, middle and top bits."""
    dim = 1 << n
    return (1, 3, 6, 11, dim // 4 + 5, dim - 3)


def letter_map_tie(n: int) -> None:
    """letter_map against L_p^T L_q e_u = cd_sign(q, u) cd_sign(p, p xor q xor u) e_(p xor q xor u), from cd_core."""
    dim = 1 << n
    for p, q in itertools.permutations(tie_indices(n), 2):
        w, sign = levels.letter_map(n, p, q)
        target = [p ^ q ^ x for x in range(dim)]
        direct = [cd_core.cd_sign(dim, q, x) * cd_core.cd_sign(dim, p, p ^ q ^ x) for x in range(dim)]
        require(w.tolist() == target and sign.tolist() == direct, f"letter_map against cd_sign at n = {n}")


def self_test_item(item: tuple[str, Any]) -> bool:
    """One independent self-test check; self_test maps them over the process pool."""
    name, arg = item
    if name == "left":
        n = arg
        dim = 1 << n
        left = [gram_record.left_matrix(n, ((p, 1),)) for p in range(dim)]
        for p, q in itertools.product(range(dim), repeat=2):
            product = left[p].transpose() * left[q]
            w, s = levels.letter_map(n, p, q)
            require(all(int(product[int(w[x]), x]) == int(s[x]) for x in range(dim)), "letter_map is L_p^T L_q")
    elif name == "tie":
        letter_map_tie(arg)
    elif name == "letters":
        n = arg
        dim = 1 << n
        listed = set(levels.letters(n, tuple(range(dim))))
        left = [gram_record.left_matrix(n, ((p, 1),)) for p in range(dim)]
        zero = fmpz_mat(dim, dim)
        for p, q in itertools.product(range(dim), repeat=2):
            defect = left[p].transpose() * left[q] + left[q].transpose() * left[p] != zero
            require(((p, q) in listed) == (p == q or defect), "letters lists exactly the pairs with a nonzero defect")
    elif name == "letters6":
        pairs6 = {(p, q) for p, q in levels.letters(6, arg) if p != q}
        left6 = {p: gram_record.left_matrix(6, ((p, 1),)) for p in arg}
        zero6 = fmpz_mat(64, 64)
        direct6 = {
            (p, q)
            for p, q in itertools.permutations(arg, 2)
            if left6[p].transpose() * left6[q] + left6[q].transpose() * left6[p] != zero6
        }
        require(pairs6 == direct6, "letters at n = 6 against matrix defects")
    elif name == "commutant":
        mu = commutant_dimension(4, arg)
        require(sum(group_route(4, arg)["blocks"]) == mu, f"group route against the commutant at {arg}")
        require(sum(block_route(4, arg)) == mu, f"block route against the commutant at {arg}")
    elif name == "known":
        n, support, mu = arg
        group = group_route(n, support)
        require(sum(group["blocks"]) == mu, f"group route mu at {support}")
        require(block_route(n, support) == group["blocks"], f"block route at {support}")
    elif name == "rank_copy":
        word_letters = tuple(levels.letters(5, arg))
        require(
            [block_rank(5, word_letters, d) for d in range(32)]
            == [levels.block_item((5, word_letters, d, 1))[1] for d in range(32)],
            "the rank-only copy equals block_item",
        )
        require(sum(group_route(5, arg, flip=True)["blocks"]) != 4, "a flipped sign changes the group route")
    else:
        raise RuntimeError(f"unknown self-test item {name}")
    return True


def self_test() -> None:
    """Each detector reads a known input and rejects a changed one; the independent checks run through the pool."""
    support = (14, 19, 20, 23, 25, 26, 29, 30)
    known = {(2, (1,)): 16, (4, (1, 10)): 64, (5, (0, 1, 15, 17)): 96, (5, support): 4}
    items: list[tuple[str, Any]] = [("left", n) for n in (3, 4)] + [("tie", n) for n in (5, 6, 7, 8)]
    items += [("letters", n) for n in (3, 4)] + [("letters6", (1, 6, 11, 12, 13, 40, 33, 50, 27, 58, 7, 62))]
    items += [("commutant", c) for size in (1, 2, 3) for c in itertools.combinations(range(16), size)]
    items += [("known", (n, s, mu)) for (n, s), mu in known.items()] + [("rank_copy", support)]
    require(all(parallel.ordered_map(self_test_item, items, 1)), "self-test items")
    require(
        kind(True, True) == "equal" and kind(False, True) == "rank_only" and kind(True, False) == "classes_only",
        "kinds",
    )
    require(kind(False, False) == "both", "kinds")
    basis: dict[int, int] = {}
    require(
        reduce_into(basis, 0b110) == 0b110 and reduce_into(basis, 0b011) != 0 and reduce_into(basis, 0b101) == 0,
        "GF(2)",
    )
    print("self-test passed")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    mode.add_argument("--self-test", action="store_true")
    arguments = parser.parse_args()
    if arguments.self_test:
        self_test()
        return
    result = build_result()
    result["verdicts"] = verdicts(result)
    validate(result)
    text = serialize(result)
    if arguments.out is not None:
        arguments.out.write_text(text, encoding="utf-8")
        return
    require(arguments.check.read_text(encoding="utf-8") == text, "the recomputed record differs from the file")
    print("record reproduced")


if __name__ == "__main__":
    main()
