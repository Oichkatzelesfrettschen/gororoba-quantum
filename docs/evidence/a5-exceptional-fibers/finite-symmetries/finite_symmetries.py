"""Action of the finite part S_3 x S_3 of Aut(A_5) on the twelve orbits of nullity at least 8.

Claim. Over Q(sqrt 3) the maps eps_4, psi_4 (the sedenion maps on both halves of A_5) and eps_5, psi_5 (the maps of
the top doubling) are automorphisms of A_5; each pair generates an S_3 and the two groups commute. On the split
coordinates z'_1..z'_15 psi_5 is the scalar e^(-2 pi i/3) and psi_4 is the boost with c = -1/2 and s = i sqrt 3/2
(c^2 - s^2 = 1) fixing z'_8, so both lie in the connected group H = G_2(C) x SO(2, C) x C^* and fix every H-orbit.
The four maps generate a group of order 36. It acts on the orbits through one exchange: eps_4 and eps_5 both exchange
X+ and X-, N+ and N-, and V^a+ and V^a-, and fix W8, E8-bar, Iso, B9, V and VB; so eps_4 eps_5 fixes all twelve.

Method. Every map is a matrix over Z[sqrt 3] divided by 1 or, for psi, by 2. The automorphism property is checked on
all 1,024 basis pairs with cd_core's sign table. On the split coordinates eps_4 is a diagonal matrix of signs and eps_5
is another one after complex conjugation. Conjugation by each sign matrix keeps the span of the 16 generators of the
Lie algebra of H, and those generators are rational, so complex conjugation keeps H. Both maps normalize the connected
group H and carry H-orbits to H-orbits; one representative then decides the image of its orbit. An orbit is recognized
by the closures that hold a point: the twelve membership patterns of the representatives of a5-strata-regularity are
pairwise distinct. The nullity of each image is an exact rank.

Arithmetic. Python integers and python-flint rationals; no float and no random draw enters.

Expected result: the permutation above, which an unretained floating-point run of November 2026 gave and which follows
from the action of eps_4 and eps_5 on u', mu' and v'. This record replays it exactly.
Falsifier: a basis pair on which a map fails to multiply, an image with another membership pattern or another
nullity, an entry of psi outside the stated scalar or boost, or a
sign matrix that leaves the Lie algebra of H.

Usage:
    "$PYTHON" -B -W error docs/evidence/a5-exceptional-fibers/finite-symmetries/finite_symmetries.py --out PATH
    "$PYTHON" -B -W error docs/evidence/a5-exceptional-fibers/finite-symmetries/finite_symmetries.py --check PATH
    "$PYTHON" -B -W error docs/evidence/a5-exceptional-fibers/finite-symmetries/finite_symmetries.py --self-test
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from fractions import Fraction
from math import gcd
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
sys.path.insert(0, str(HERE.parents[1] / "a5-rank-strata-equations"))
sys.path.insert(0, str(HERE.parents[1] / "a5-strata-regularity"))

import rederive_strata_equations as eq  # noqa: E402
import strata_regularity as sr  # noqa: E402

from cd_core import cd_sign  # noqa: E402

DIM = 32
Surd = tuple[int, int]  # a + b sqrt 3
Matrix = list[list[Surd]]  # entry [row][column]
Map = tuple[int, Matrix]  # (d, M): the map M / d
ZERO: Surd = (0, 0)

NULLITY = {**sr.NULLITY, "Np": 16, "Nm": 16}
SWAP = {"Xp": "Xm", "Xm": "Xp", "Np": "Nm", "Nm": "Np", "Vap": "Vam", "Vam": "Vap"}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def add(x: Surd, y: Surd) -> Surd:
    return x[0] + y[0], x[1] + y[1]


def mul(x: Surd, y: Surd) -> Surd:
    return x[0] * y[0] + 3 * x[1] * y[1], x[0] * y[1] + x[1] * y[0]


def reflection(half: int) -> Map:
    """eps: minus one on the upper half of every block of length 2 half."""
    return 1, [[((-1 if k % (2 * half) >= half else 1) if k == j else 0, 0) for j in range(DIM)] for k in range(DIM)]


def rotation(half: int, cosine: Surd = (-1, 0), sine: Surd = (0, 1)) -> Map:
    """2 psi: e_k -> -e_k - sqrt 3 e_(k+half), e_(k+half) -> sqrt 3 e_k - e_(k+half), k nonzero in its block."""
    out: Matrix = [[ZERO] * DIM for _ in range(DIM)]
    for k in range(DIM):
        if k % half == 0:
            out[k][k] = (2, 0)
        elif k % (2 * half) < half:
            out[k][k] = out[k + half][k + half] = cosine
            out[k + half][k] = (-sine[0], -sine[1])
            out[k][k + half] = sine
    return 2, out


def compose(f: Map, g: Map) -> Map:
    rows = [[ZERO] * DIM for _ in range(DIM)]
    for i in range(DIM):
        for k in range(DIM):
            if f[1][i][k] != ZERO:
                for j in range(DIM):
                    if g[1][k][j] != ZERO:
                        rows[i][j] = add(rows[i][j], mul(f[1][i][k], g[1][k][j]))
    return f[0] * g[0], rows


def same(f: Map, g: Map) -> bool:
    return all(
        (g[0] * x[0], g[0] * x[1]) == (f[0] * y[0], f[0] * y[1])
        for row, other in zip(f[1], g[1], strict=True)
        for x, y in zip(row, other, strict=True)
    )


def failed_products(f: Map) -> int:
    """Basis pairs (i, j) with f(e_i) f(e_j) != f(e_i e_j), cleared of the denominator."""
    d, matrix = f
    columns = [{k: matrix[k][j] for k in range(DIM) if matrix[k][j] != ZERO} for j in range(DIM)]
    failures = 0
    for i in range(DIM):
        for j in range(DIM):
            product: dict[int, Surd] = {}
            for p, x in columns[i].items():
                for q, y in columns[j].items():
                    value = mul(x, y)
                    sign = cd_sign(DIM, p, q)
                    product[p ^ q] = add(product.get(p ^ q, ZERO), (sign * value[0], sign * value[1]))
            sign = cd_sign(DIM, i, j)
            expected = {k: (sign * d * v[0], sign * d * v[1]) for k, v in columns[i ^ j].items()}
            failures += {k: v for k, v in product.items() if v != ZERO} != expected
    return failures


def apply(f: Map, y: Sequence[int]) -> list[Surd]:
    out = [ZERO] * DIM
    for i in range(DIM):
        for j, value in enumerate(y):
            out[i] = add(out[i], (f[1][i][j][0] * value, f[1][i][j][1] * value))
    return out


def image_split(f: Map, zp: Sequence[int]) -> list[int]:
    """The split point of the image of a rational split point under an integer map that keeps it rational."""
    image = apply(f, [int(v) for v in eq.y_from_split(list(zp))])
    require(all(v[1] == 0 for v in image), "the image is rational")
    y = [v[0] for v in image]
    out = []
    for k in range(1, 16):
        # z'_k = i^(-popcount k) (y_k + i y_(16+k)); the image keeps it real
        re, im = y[k], y[16 + k]
        for _ in range(eq.popcount(k) % 4):
            re, im = im, -re
        require(im == 0, "the image has real split coordinates")
        out.append(re)
    require([int(v) for v in eq.y_from_split(out)] == y, "the split point returns the image")
    return out


def split_matrix(f: Map) -> list[list[tuple[Surd, Surd]]]:
    """The map on z'_1..z'_15 as (re, im) entries; requires that it is complex linear and fixes e_0 and e_16."""
    d, m = f
    for base in (0, 16):
        unit = [(d, 0) if i == base else ZERO for i in range(DIM)]
        require([m[i][base] for i in range(DIM)] == unit, "e_0 and e_16 are fixed")
        require(m[base] == unit, "the span of the other units is kept")
    out = []
    for a in range(1, 16):
        row = []
        for b in range(1, 16):
            re, im = m[a][b], m[16 + a][b]
            require(m[16 + a][16 + b] == re and m[a][16 + b] == (-im[0], -im[1]), "complex linear")
            for _ in range((eq.popcount(a) - eq.popcount(b)) % 4):  # times i^(popcount b - popcount a)
                re, im = im, (-re[0], -re[1])
            row.append((re, im))
        out.append(row)
    return out


def is_scalar(f: Map) -> bool:
    """psi_5 on z' is (-1 - i sqrt 3)/2."""
    value = ((-1, 0), (0, -1))
    return f[0] == 2 and split_matrix(f) == [[value if a == b else (ZERO, ZERO) for b in range(15)] for a in range(15)]


def boost_sine(f: Map) -> int:
    """psi_4 on z' is the boost with 2c = -1 and 2s = sign * i sqrt 3, fixing z'_8; returns the sign, 0 otherwise."""
    if f[0] != 2:
        return 0
    m = split_matrix(f)
    for sign in (1, -1):
        target = [[(ZERO, ZERO)] * 15 for _ in range(15)]
        target[7][7] = ((2, 0), ZERO)
        for j in range(7):
            target[j][j] = target[8 + j][8 + j] = ((-1, 0), ZERO)
            target[j][8 + j] = target[8 + j][j] = (ZERO, (0, sign))
        if m == target:
            return sign
    return 0


def split_signs(f: Map) -> tuple[list[int], str]:
    """The diagonal of f on z'_1..z'_15 and whether f is complex linear or antilinear there."""
    signs, kinds = [], set()
    for k in range(1, 16):
        point = [int(j == k) for j in range(1, 16)]
        image = image_split(f, point)
        require(image in (point, [-x for x in point]), "the map is diagonal on the split coordinates")
        signs.append(image[k - 1])
        y = [int(v) for v in eq.y_from_split(point)]
        rotated = [-v for v in y[16:]] + y[:16]  # i z
        target = [v[0] for v in apply(f, y)]
        target = [-v for v in target[16:]] + target[:16]  # i times the image of z
        turned = [v[0] for v in apply(f, rotated)]
        require(turned in (target, [-v for v in target]), "the map respects the complex lines")
        kinds.add("linear" if turned == target else "antilinear")
    require(len(kinds) == 1, "one kind on all coordinates")
    return signs, kinds.pop()


def keeps_lie_algebra(signs: Sequence[int]) -> bool:
    """Conjugation by the sign matrix keeps the span of the 16 generators of the Lie algebra of H."""
    images = [sr.h_generators([int(j == k) for j in range(15)]) for k in range(15)]  # images[k][g]: column k of g
    entries = [x for image in images for row in image for x in row]
    require(
        all(isinstance(x, int | Fraction) for x in entries), "the generators are rational, so conjugation fixes each"
    )
    algebra = [[images[k][g][row] for row in range(15) for k in range(15)] for g in range(16)]
    moved = [[signs[row] * images[k][g][row] * signs[k] for row in range(15) for k in range(15)] for g in range(16)]
    return bool(eq.qrank(algebra) == eq.qrank([*algebra, *moved]) == 16)


def normalizer_kind(f: Map) -> str | None:
    signs, kind = split_signs(f)
    return kind if keeps_lie_algebra(signs) else None


def generators() -> dict[str, Map]:
    return {"eps_4": reflection(8), "eps_5": reflection(16), "psi_4": rotation(8), "psi_5": rotation(16)}


def relations(g: dict[str, Map]) -> dict[str, bool]:
    one = (1, [[(int(i == j), 0) for j in range(DIM)] for i in range(DIM)])
    out = {}
    for level in ("4", "5"):
        e, p = g[f"eps_{level}"], g[f"psi_{level}"]
        out[f"eps_{level}^2 = 1"] = same(compose(e, e), one)
        out[f"psi_{level}^3 = 1"] = same(compose(p, compose(p, p)), one)
        out[f"eps_{level} psi_{level} = psi_{level}^2 eps_{level}"] = same(compose(e, p), compose(compose(p, p), e))
    for x in ("eps_4", "psi_4"):
        for y in ("eps_5", "psi_5"):
            out[f"{x} {y} = {y} {x}"] = same(compose(g[x], g[y]), compose(g[y], g[x]))
    return out


def group_order(g: dict[str, Map]) -> int:
    """The number of distinct maps eps_4^a psi_4^b eps_5^c psi_5^d, the whole group once the relations hold."""
    elements = {(1, tuple(tuple((int(i == j), 0) for j in range(DIM)) for i in range(DIM)))}
    for name, order in (("eps_4", 2), ("psi_4", 3), ("eps_5", 2), ("psi_5", 3)):
        found = set()
        for d, rows in elements:
            f: Map = (d, [list(row) for row in rows])
            for _ in range(order):
                divisor = gcd(f[0], *(x for row in f[1] for entry in row for x in entry))
                scaled = tuple(tuple((a // divisor, b // divisor) for a, b in row) for row in f[1])
                found.add((f[0] // divisor, scaled))
                f = compose(f, g[name])
        elements = found
    return len(elements)


def signature(ideals: dict[str, list[Any]], zp: Sequence[int]) -> list[str]:
    return [name for name in sr.REPS if sr.member(ideals[name], zp)]


def orbit_action(f: Map) -> dict[str, dict[str, Any]]:
    """For each representative: the orbit of its image, read from the closures that hold it, and its nullity."""
    ideals = sr.closure_ideals()
    patterns = {name: signature(ideals, zp) for name, zp in sr.REPS.items()}
    require(len({tuple(p) for p in patterns.values()}) == len(sr.REPS), "the twelve patterns are distinct")
    out = {}
    for name, zp in sr.REPS.items():
        image = image_split(f, zp)
        pattern = signature(ideals, image)
        matches = [other for other, p in patterns.items() if p == pattern]
        out[name] = {
            "image": matches[0] if matches else None,
            "nullity": eq.point_nullity(zp),
            "image_nullity": eq.point_nullity(image),
        }
    return out


def validate(result: dict[str, Any]) -> None:
    require(result["failed_basis_products"] == dict.fromkeys(generators(), 0), "four automorphisms")
    require(len(result["relations"]) == 10 and all(result["relations"].values()), "S_3 x S_3")
    require(result["group_order"] == 36, "the four maps generate a group of order 36")
    require(result["psi_5_is_the_scalar"] and result["psi_4_boost_sign"] == 1, "psi_4 and psi_5 lie in H")
    require(result["normalizes_h"] == {"eps_4": "linear", "eps_5": "antilinear"}, "eps_4 and eps_5 normalize H")
    for name, rows in result["orbit_action"].items():
        for orbit, row in rows.items():
            target = orbit if name == "eps_4 eps_5" else SWAP.get(orbit, orbit)
            require(row["image"] == target, f"{name} carries {orbit} to {target}")
            require(row["nullity"] == row["image_nullity"] == NULLITY[orbit], f"{name}: {orbit} nullity")


def build_result() -> dict[str, Any]:
    g = generators()
    acting = {"eps_4": g["eps_4"], "eps_5": g["eps_5"], "eps_4 eps_5": compose(g["eps_4"], g["eps_5"])}
    result: dict[str, Any] = {
        "schema": "a5-finite-symmetries/1",
        "failed_basis_products": {name: failed_products(f) for name, f in g.items()},
        "relations": relations(g),
        "group_order": group_order(g),
        "psi_5_is_the_scalar": is_scalar(g["psi_5"]),
        "psi_4_boost_sign": boost_sine(g["psi_4"]),
        "normalizes_h": {name: normalizer_kind(g[name]) for name in ("eps_4", "eps_5")},
        "orbit_action": {name: orbit_action(f) for name, f in acting.items()},
    }
    validate(result)
    return result


def self_test() -> None:
    """Each control holds for the map of the record and fails for a mutant."""
    g = generators()
    quarter = rotation(16, cosine=(0, 0), sine=(2, 0))
    require(failed_products(g["psi_5"]) == 0, "psi_5 is multiplicative")
    require(failed_products(quarter) > 0, "a quarter turn is not")
    wrong = (1, [[(-v[0], 0) if i == j == 9 else v for j, v in enumerate(row)] for i, row in enumerate(g["eps_4"][1])])
    require(failed_products(g["eps_4"]) == 0 < failed_products(wrong), "one flipped sign of eps_4 breaks a product")
    require(is_scalar(g["psi_5"]) and not is_scalar(quarter), "a quarter turn is another scalar")
    require(boost_sine(g["psi_4"]) != 0 and boost_sine(g["psi_5"]) == 0, "psi_5 is no boost")
    broken = {**g, "psi_4": quarter}
    require(all(relations(g).values()) and not all(relations(broken).values()), "a quarter turn breaks a relation")
    signs, _ = split_signs(g["eps_5"])
    require(keeps_lie_algebra(signs), "eps_5 normalizes H")
    require(not keeps_lie_algebra([-signs[0], *signs[1:]]), "one changed sign leaves the Lie algebra")
    turned = [
        [(-v[0], 0) if i == j and i in (1, 17) else v for j, v in enumerate(r)] for i, r in enumerate(g["eps_5"][1])
    ]
    require(normalizer_kind(g["eps_5"]) == "antilinear", "eps_5 is reported as normalizing H")
    require(normalizer_kind((1, turned)) is None, "a map with one changed split sign is not")
    require(
        group_order({**g, "psi_4": (1, compose(g["eps_4"], g["eps_4"])[1])}) == 12, "a trivial psi_4 loses a factor 3"
    )
    identity = compose(g["eps_5"], g["eps_5"])
    require(orbit_action(g["eps_5"])["Xp"]["image"] == "Xm", "eps_5 exchanges X+ and X-")
    require(orbit_action(identity)["Xp"]["image"] == "Xp", "the identity does not")
    print("self-test passed: 9 controls")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path, help="write the record")
    mode.add_argument("--check", type=Path, help="recompute and compare with a written record")
    mode.add_argument("--self-test", action="store_true", help="run the paired controls")
    arguments = parser.parse_args()
    if arguments.self_test:
        self_test()
        return 0
    text = json.dumps(build_result(), indent=1, sort_keys=True, allow_nan=False) + "\n"
    if arguments.out:
        arguments.out.write_text(text, encoding="utf-8")
        return 0
    require(arguments.check.read_text(encoding="utf-8") == text, "the record differs from its recomputation")
    print("record matches its recomputation")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
