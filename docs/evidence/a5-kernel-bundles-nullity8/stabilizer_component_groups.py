"""Component groups of S and K cap S on the five nullity-eight orbits: exact inputs of the written argument.

S is the stabilizer in G_2(C) x SO(2,C) x C^* of an orbit representative and K is the compact form
G_2 x S^1_boost x S^1_phase. The record holds the exact inputs of the argument that pi_0(S) is Z/2 on W8 and trivial
on E8-bar, Iso, X+ and X-, a Groebner basis of the (phase, boost) image of K cap S at the recorded representative and
at the core point of each orbit, and a count of the orbit of each pair (s, d) mod 3 under the rational root unipotents
of G_2.

Arithmetic: Fraction and Python int; the finite-field orbit count uses int64 residues modulo p = 3. No random draw
enters. The representatives, the cross product and the compact fixtures are imported read-only.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections.abc import Callable, Sequence
from fractions import Fraction
from pathlib import Path
from typing import Any

import numpy as np
import sympy as sp

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[2] / "gororoba_quantum"))

import unit_section_topology as ust  # noqa: E402

import parallel  # noqa: E402

independent = ust.independent

RESULT = HERE / "stabilizer-component-groups-result.json"
TOPOLOGY = HERE / "unit-section-topology-result.json"
SCHEMA = "a5-kernel-bundles-nullity8-stabilizer-component-groups-v1"
SOURCE_PATHS = (*ust.SOURCE_PATHS, TOPOLOGY, Path(__file__).resolve())
PRIME = 3
ORBIT_LIMIT = 6_000_000
FRONT_CHUNK = 8_192

# Expected values as the README states them, written apart from the functions that fill the record. Phase and boost
# are lambda = a + i b and sigma = c + i d, each on the unit circle.
PHASE_REAL, PHASE_IMAG, BOOST_REAL, BOOST_IMAG = sp.symbols("a b c d", real=True)
TORUS = (PHASE_REAL, PHASE_IMAG, BOOST_REAL, BOOST_IMAG)
CIRCLES = (PHASE_REAL**2 + PHASE_IMAG**2 - 1, BOOST_REAL**2 + BOOST_IMAG**2 - 1)
CORE_RELATIONS = {
    "W8": (PHASE_REAL**2 - 1, PHASE_IMAG),
    "E8bar": (PHASE_REAL - 1, PHASE_IMAG, BOOST_REAL - 1, BOOST_IMAG),
    "Iso": (),
    "X+": (BOOST_REAL - PHASE_REAL, BOOST_IMAG + PHASE_IMAG),
    "X-": (BOOST_REAL - PHASE_REAL, BOOST_IMAG - PHASE_IMAG),
}
NOT_ADAPTED = (PHASE_REAL - BOOST_REAL, PHASE_IMAG, BOOST_REAL**2 - 1, BOOST_IMAG)
REPRESENTATIVE_RELATIONS = {
    "W8": CORE_RELATIONS["W8"],
    "E8bar": CORE_RELATIONS["E8bar"],
    "Iso": NOT_ADAPTED,
    "X+": NOT_ADAPTED,
    "X-": NOT_ADAPTED,
}
PI0 = {"W8": "Z/2", "E8bar": "0", "Iso": "0", "X+": "0", "X-": "0"}
# Orbit: dim S, external torus rank, dim of a maximal compact of S, dim of K cap S at the representative, F_3 orbit.
DIMENSIONS = {
    "W8": (4, 1, 4, 4, 176904),
    "E8bar": (5, 0, 3, 3, 19656),
    "Iso": (5, 2, 2, 0, 157248),
    "X+": (6, 1, 4, 3, 19656),
    "X-": (6, 1, 4, 3, 19656),
}
PAIR_DATA = {
    "W8": {"mu": "0", "eta_ss": "0", "eta_sd": "-2", "eta_dd": "0"},
    "E8bar": {"mu": "4", "eta_ss": "-64", "eta_dd": "-4"},
    "Iso": {"mu": "0", "eta_ss": "0", "eta_sd": "0", "eta_dd": "0"},
    "X+": {"mu": "0", "eta_ss": "-4", "eta_dd": "0", "cross_over_d": "2"},
    "X-": {"mu": "0", "eta_ss": "0", "eta_dd": "-4", "cross_over_s": "-2"},
}
ISO_FLAG = {
    "dims": [3, 4, 6],
    "flag": [True, True, True],
    "form_rank_on_F6": 2,
    "f4_in_radical": True,
    "v_in_F6": True,
    "v_outside_F4": True,
    "n_cross_F6_in_F3": True,
    "n_cross_F4_in_F1": True,
    "image_rank_F6_mod_F1": 2,
}


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def _split(z: Sequence[Any]) -> tuple[list[Any], list[Any], Any]:
    """(s, d, mu) with s = u + v and d = u - v."""
    u, mu, v = independent.split_z(z)
    return [a + b for a, b in zip(u, v, strict=True)], [a - b for a, b in zip(u, v, strict=True)], mu


def _ratio(x: Sequence[Any], y: Sequence[Any]) -> Any:
    """c with x = c*y, or None when x is not a multiple of nonzero y."""
    k = next(i for i, t in enumerate(y) if t != 0)
    c = x[k] / y[k]
    return c if all(a == c * b for a, b in zip(x, y, strict=True)) else None


def _pointwise_dim(vectors: Sequence[Sequence[Any]]) -> int:
    """Dimension of the subalgebra of g_2 that kills every vector."""
    rows = [[t for v in vectors for t in independent.apply7(d, v)] for d in independent.DERS]
    return 14 - int(independent.q_rank(rows))


def _pair_row(z: Sequence[Any]) -> dict[str, Any]:
    """Scalar data that bound the image of S in the torus (lambda, sigma).

    s has weight lambda*sigma and d has weight lambda/sigma.
    """
    s, d, mu = _split(z)
    x = independent.cross(s, d)
    return {
        "mu": str(mu),
        "eta_ss": str(independent.eta2(s, s)),
        "eta_sd": str(independent.eta2(s, d)),
        "eta_dd": str(independent.eta2(d, d)),
        "cross_nonzero": any(x),
        "cross_over_s": str(_ratio(x, s)),
        "cross_over_d": str(_ratio(x, d)),
        "rank_s_d_cross": independent.q_rank([s, d, x]),
        "pointwise_dim": _pointwise_dim([s, d]),
    }


def _sl3_facts(vector: Sequence[Any] | None = None) -> dict[str, Any]:
    """L_e on e'_1-perp has two 3-dimensional eigenspaces, dual under eta, with a nonzero cubic form on each."""
    e = independent.e(1) if vector is None else vector
    left = [[independent.cross(e, independent.e(j))[i] for j in range(1, 8)] for i in range(7)]
    matrix = sp.Matrix(7, 7, lambda i, j: sp.Rational(left[i][j].numerator, left[i][j].denominator))
    out: dict[str, Any] = {"square_eigen": [], "stabilizer_dim": _pointwise_dim([e])}
    spaces: dict[Any, list[list[Fraction]]] = {}
    for value, multiplicity, vectors in matrix.eigenvects():
        out["square_eigen"].append([str(value), multiplicity])
        spaces[value] = [[Fraction(int(t.p), int(t.q)) for t in v] for v in vectors]
    nonzero = [value for value in spaces if value != 0]
    _require(len(nonzero) == 2 and all(len(spaces[value]) == 3 for value in nonzero), "eigenspaces")
    for value in nonzero:
        a, b, c = spaces[value]
        cubic = independent.eta2(independent.cross(a, b), c)
        out[f"cubic_{value}"] = str(cubic)
        _require(cubic != 0, "cubic form vanishes")
        _require(all(independent.eta2(x, y) == 0 for x in spaces[value] for y in spaces[value]), "not isotropic")
        _require(all(independent.eta2(x, e) == 0 for x in spaces[value]), "not in e-perp")
    pairing = [[independent.eta2(x, y) for y in spaces[nonzero[1]]] for x in spaces[nonzero[0]]]
    _require(independent.q_rank(pairing) == 3, "pairing")
    eigenvalue = _ratio(independent.cross(e, independent.A_VEC), independent.A_VEC)
    out["A_eigenvalue"] = str(eigenvalue)
    _require(
        eigenvalue in (1, -1)
        and independent.eta2(independent.A_VEC, independent.A_VEC) == 0
        and out["stabilizer_dim"] == 8,
        "A or stabilizer dimension",
    )
    # W8: s and d span the plane of e'_1 and e'_3; e'_3 in e'_1-perp has V+ and V- parts x, xi with xi(x) != 0.
    e3 = independent.e(3)
    x = independent.cross(e, e3)
    plus = [(a + b) / Fraction(2) for a, b in zip(e3, x, strict=True)]
    minus = [(a - b) / Fraction(2) for a, b in zip(e3, x, strict=True)]
    _require(
        _ratio(independent.cross(e, plus), plus) == 1 and _ratio(independent.cross(e, minus), minus) == -1,
        "e3 parts",
    )
    out["W8_pairing"] = str(independent.eta2(plus, minus))
    _require(independent.eta2(plus, minus) != 0, "W8 pairing")
    return out


def _iso_flag(z: Sequence[Any]) -> dict[str, Any]:
    """Flag F1 < F3 < F4 < F6 of n: the 2-form (n x a, b) on F6/F4 is nondegenerate and v is nonzero there."""
    n, v, _mu = _split(z)
    basis = [independent.e(j) for j in range(1, 8)]
    left = [[independent.cross(n, b)[i] for b in basis] for i in range(7)]
    f3 = independent.q_nullspace(left, 7)
    f4 = independent.q_nullspace([[independent.eta2(a, b) for b in basis] for a in f3], 7)
    f6 = independent.q_nullspace([[independent.eta2(n, b) for b in basis]], 7)
    rank = independent.q_rank
    form = [[independent.eta2(independent.cross(n, a), b) for b in f6] for a in f6]
    out = {
        "dims": [len(f3), len(f4), len(f6)],
        "flag": [rank(f3 + [n]) == 3, rank(f4 + f3) == 4, rank(f6 + f4) == 6],
        "form_rank_on_F6": rank(form),
        "f4_in_radical": all(independent.eta2(independent.cross(n, a), b) == 0 for a in f4 for b in f6),
        "v_in_F6": independent.eta2(n, v) == 0,
        "v_outside_F4": rank(f4 + [v]) == 5,
        "n_cross_F6_in_F3": rank(f3 + [independent.cross(n, a) for a in f6]) == 3,
        "n_cross_F4_in_F1": rank([n] + [independent.cross(n, a) for a in f4]) == 1,
        "image_rank_F6_mod_F1": rank([n] + [independent.cross(n, a) for a in f6]) - 1,
    }
    _require(
        out["dims"] == [3, 4, 6]
        and out["flag"] == [True, True, True]
        and out["form_rank_on_F6"] == 2
        and out["f4_in_radical"]
        and out["v_in_F6"]
        and out["v_outside_F4"]
        and out["n_cross_F6_in_F3"]
        and out["n_cross_F4_in_F1"]
        and out["image_rank_F6_mod_F1"] == 2,
        f"flag {out}",
    )
    return out


def _compact_image(name: str, real_point: Sequence[Fraction]) -> dict[str, Any]:
    """Groebner basis of the ideal of the (phase a+ib, boost c+id) fixing every complete compact invariant."""
    differences = ust._external_invariant_differences(real_point, name)
    a, b, c, d = sp.symbols("a b c d", real=True)
    basis = sp.groebner([a**2 + b**2 - 1, c**2 + d**2 - 1, *[x for x in differences.values() if x != 0]], a, b, c, d)
    points = None
    if basis.is_zero_dimensional:
        points = [
            [sp.sstr(solution.get(t, t)) for t in (a, b, c, d)]
            for solution in sp.solve(basis.exprs, [a, b, c, d], dict=True)
        ]
    return {
        "basis": [sp.sstr(g) for g in basis.exprs],
        "zero_dimensional": basis.is_zero_dimensional,
        "points": points,
    }


def _compact_dim(real_point: Sequence[Fraction], split_point: ust.GaussianPoint, boost: bool = True) -> int:
    """Dimension of the stabilizer of a point in Lie(K). boost=False drops the boost column as a mutation."""
    columns = [ust.stabilizer._matrix_vector(t[0], real_point) for _name, t in ust.stabilizer._compact_triples()]
    if boost:
        columns.append(ust._compact_boost_tangent(split_point))
    return 16 - int(ust.symmetry._rank(columns))


def _mod(value: Any, p: int) -> int:
    fraction = Fraction(value)
    return fraction.numerator * pow(fraction.denominator, -1, p) % p


def _reduced_unipotent(task: tuple[Any, int]) -> np.ndarray | None:
    """One root unipotent reduced mod p, or None when a denominator is divisible by p."""
    nilpotent, p = task
    g = independent.expm_nilpotent(nilpotent)
    if any(Fraction(x).denominator % p == 0 for row in g for x in row):
        return None
    return np.array([[_mod(x, p) for x in row] for row in g], dtype=np.int64)


def _unipotent_generators(p: int) -> np.ndarray:
    """The rational root unipotents of G_2 that reduce mod p, as one (count, 7, 7) array."""
    tasks = [(nilpotent, p) for nilpotent in independent.nilpotent_derivations()]
    reduced = parallel.ordered_map(_reduced_unipotent, tasks, min_items=1)
    return np.stack([g for g in reduced if g is not None])


def _orbit_count(z: Sequence[Any], generators: np.ndarray, p: int, limit: int) -> dict[str, Any]:
    """Size of the orbit of (s, d) mod p under the generators, and the torus weights that keep it."""
    s, d, _mu = _split(z)
    vector = np.array([_mod(x, p) for x in (*s, *d)], dtype=np.int64)
    weights = p ** np.arange(14, dtype=np.int64)
    seen = vector[None, :] @ weights
    front = seen
    while front.size:
        images = []
        # Every generator acts on a chunk of the front at once; the chunk bounds the (count, chunk, 14) array.
        for start in range(0, front.size, FRONT_CHUNK):
            states = (front[start : start + FRONT_CHUNK, None] // weights) % p
            transposed = generators.transpose(0, 2, 1)
            moved = np.concatenate([states[:, :7] @ transposed, states[:, 7:] @ transposed], axis=2) % p
            images.append(np.unique(moved @ weights))
        candidates = np.unique(np.concatenate(images))
        index = np.searchsorted(seen, candidates)
        index[index == seen.size] = seen.size - 1
        front = candidates[seen[index] != candidates]
        seen = np.union1d(seen, front)
        _require(seen.size <= limit, f"the orbit exceeds {limit} points")
    keep = []
    for alpha in range(1, p):
        for beta in range(1, p):
            key = np.concatenate([vector[:7] * alpha % p, vector[7:] * beta % p]) @ weights
            position = np.searchsorted(seen, key)
            if position < seen.size and seen[position] == key:
                keep.append([alpha, beta])
    order = p**6 * (p**6 - 1) * (p**2 - 1)
    return {
        "p": p,
        "generators": len(generators),
        "orbit": int(seen.size),
        "pointwise_order_bound": str(Fraction(order, int(seen.size))),
        "torus_weights_s_d": keep,
    }


def _connected_order(name: str, q: int) -> int:
    """Order over F_q of the connected pointwise stabilizer: SL_2, unipotent of dimension 3, or SL_2 with q^2."""
    if name == "W8":
        return q * (q * q - 1)
    if name == "Iso":
        return q**3
    return q**3 * (q * q - 1)


def _orbit_row(task: ust.CompactFixture) -> dict[str, Any]:
    name, core_real, core_split, _label = task
    z = independent.REPS[name]
    rational = tuple(Fraction(x) for x in z)
    real = tuple(ust.symmetry.equations.y_from_split(rational))
    row = _pair_row(z)
    complex_row = ust._complex_stabilizer_row(name)
    row.update(
        S_dim=complex_row["complex_stabilizer_dimension"],
        torus_rank=complex_row["external_torus_projection_rank"],
        rep_pattern=independent.pattern(z),
        core_pattern=independent.pattern(core_split),
        compact_dim_rep=_compact_dim(real, ust._gaussian_split_from_rational(rational)),
        compact_dim_core=_compact_dim(core_real, core_split),
    )
    row["compact_dim_core_without_boost"] = _compact_dim(core_real, core_split, boost=False)
    row["compact_image_rep"] = _compact_image(name, real)
    row["compact_image_core"] = _compact_image(name, core_real)
    return row


def _orbit_count_row(task: tuple[str, np.ndarray]) -> dict[str, Any]:
    name, generators = task
    row = _orbit_count(independent.REPS[name], generators, PRIME, ORBIT_LIMIT)
    row["connected_prediction"] = _connected_order(name, PRIME)
    _require(row["pointwise_order_bound"] == str(row["connected_prediction"]), f"{name} {row}")
    return row


def _boost_deletion(dims: dict[str, int]) -> dict[str, Any]:
    """Mutation control: without the boost column the dimensions of K cap S at the core points change."""
    return {"compact_dim_core": dims, "detected": any(dims[name] != DIMENSIONS[name][2] for name in dims)}


def build_record() -> dict[str, Any]:
    fixtures = ust._compact_fixtures()
    names = [name for name, *_rest in fixtures]
    _require(tuple(names) == ust.ORBIT_NAMES, "the compact fixtures do not list the five orbits")
    rows = parallel.ordered_map(_orbit_row, fixtures, min_items=1)
    generators = _unipotent_generators(PRIME)
    counts = parallel.ordered_map(_orbit_count_row, [(name, generators) for name in names], min_items=1)
    orbits = {}
    for name, row, count in zip(names, rows, counts, strict=True):
        row[f"orbit_mod_{PRIME}"] = count
        orbits[name] = row
    control = _boost_deletion({name: orbits[name].pop("compact_dim_core_without_boost") for name in names})
    return {
        "schema": SCHEMA,
        "inputs": {
            str(path.relative_to(ust.ROOT)): hashlib.sha256(path.read_bytes()).hexdigest() for path in SOURCE_PATHS
        },
        "sl3": _sl3_facts(),
        "iso_flag": _iso_flag(independent.REPS["Iso"]),
        "orbits": orbits,
        "mutation_control": {"delete_boost": control},
        "pass": control["detected"],
    }


def _ideal(generators: Sequence[Any]) -> list[str]:
    return sorted(sp.sstr(g) for g in sp.groebner([*CIRCLES, *generators], *TORUS).exprs)


def _image_ideal(image: dict[str, Any]) -> list[str]:
    names = {str(symbol): symbol for symbol in TORUS}
    return _ideal([sp.sympify(g, locals=names) for g in image["basis"]])


def _check_sl3(facts: dict[str, Any]) -> None:
    _require(facts["stabilizer_dim"] == 8, "sl3: stabilizer dimension")
    _require(facts["square_eigen"] == [["-1", 3], ["0", 1], ["1", 3]], "sl3: eigenvalues")
    _require(facts["A_eigenvalue"] in ("1", "-1"), "sl3: A")
    _require(all(Fraction(facts[key]) != 0 for key in ("cubic_1", "cubic_-1", "W8_pairing")), "sl3: a form vanishes")


def _check_pair(name: str, row: dict[str, Any]) -> None:
    dim_s, torus_rank, *_rest = DIMENSIONS[name]
    for key, value in PAIR_DATA[name].items():
        _require(row[key] == value, f"{name}: {key} is {row[key]}, expected {value}")
    _require(row["pointwise_dim"] == dim_s - torus_rank, f"{name}: pointwise stabilizer dimension")


def validate(record: dict[str, Any]) -> None:
    """Compare a record with the expected values above and with the committed unit-section topology record."""
    models = {row["orbit"]: row for row in json.loads(TOPOLOGY.read_text())["orbit_models"]}
    _require(record["schema"] == SCHEMA and record["pass"] is True, "schema or pass")
    _require(record["mutation_control"]["delete_boost"]["detected"] is True, "boost deletion survived")
    _check_sl3(record["sl3"])
    _require(record["iso_flag"] == ISO_FLAG, "iso_flag")
    _require(sorted(record["orbits"]) == sorted(DIMENSIONS), "orbit names")
    for name, (dim_s, torus_rank, maximal, at_representative, orbit) in DIMENSIONS.items():
        row = record["orbits"][name]
        _check_pair(name, row)
        _require((row["S_dim"], row["torus_rank"]) == (dim_s, torus_rank), f"{name}: dim S or torus rank")
        _require(
            maximal == models[name]["maximal_compact_stabilizer_dimension"] == row["compact_dim_core"],
            f"{name}: maximal compact dimension",
        )
        _require(row["compact_dim_rep"] == at_representative, f"{name}: dimension at the representative")
        core = _image_ideal(row["compact_image_core"])
        _require(core == _ideal(CORE_RELATIONS[name]), f"{name}: torus image at the core point")
        _require(
            _image_ideal(row["compact_image_rep"]) == _ideal(REPRESENTATIVE_RELATIONS[name]),
            f"{name}: torus image at the representative",
        )
        # S_pt is connected, so pi_0 is read from the torus image: two sheets when lambda^2 = 1 and lambda is free.
        two_sheets = core == _ideal((PHASE_REAL**2 - 1, PHASE_IMAG))
        _require(PI0[name] == ("Z/2" if two_sheets else "0"), f"{name}: pi_0 from the torus image")
        _require(PI0[name] == models[name]["compact_stabilizer_component_group"], f"{name}: pi_0")
        count = row[f"orbit_mod_{PRIME}"]
        _require(count["orbit"] == orbit and count["generators"] == 60, f"{name}: F_3 orbit")


def _rejects(call: Callable[[], object]) -> bool:
    try:
        call()
    except RuntimeError:
        return True
    return False


def self_test() -> None:
    """Controls that can fail: each record function on its expected value, and on an input that changes the verdict."""
    reps = independent.REPS
    _check_sl3(_sl3_facts())
    _require(_rejects(lambda: _sl3_facts(independent.A_VEC)), "sl3: a null vector passes")
    _require(_iso_flag(reps["Iso"]) == ISO_FLAG, "iso_flag")
    _require(_rejects(lambda: _iso_flag(reps["W8"])), "iso_flag: the W8 representative passes")
    for name in DIMENSIONS:
        _check_pair(name, _pair_row(reps[name]))
    _require(_rejects(lambda: _check_pair("W8", _pair_row(reps["E8bar"]))), "the E8bar pair passes as W8")

    rational = tuple(Fraction(x) for x in reps["X+"])
    real = tuple(ust.symmetry.equations.y_from_split(rational))
    core_real, core_split, _label = ust._compact_point("X+")
    _require(
        _image_ideal(_compact_image("X+", real)) == _ideal(REPRESENTATIVE_RELATIONS["X+"]),
        "compact image at the X+ representative",
    )
    _require(
        _image_ideal(_compact_image("X+", core_real)) == _ideal(CORE_RELATIONS["X+"]),
        "compact image at the X+ core point",
    )
    _require(_compact_dim(real, ust._gaussian_split_from_rational(rational)) == 3, "X+ representative dimension")
    _require(_compact_dim(core_real, core_split) == 4, "X+ core dimension")
    e8_real, e8_split, _label = ust._compact_point("E8bar")
    _require(_compact_dim(e8_real, e8_split) == 3, "E8bar dimension")
    _require(_compact_dim(e8_real, e8_split, boost=False) == 4, "E8bar: dropping the boost column is not seen")

    _require(not _boost_deletion({"E8bar": DIMENSIONS["E8bar"][2]})["detected"], "an unchanged dimension is detected")

    generators = _unipotent_generators(PRIME)
    _require(_orbit_count_row(("E8bar", generators))["orbit"] == DIMENSIONS["E8bar"][4], "E8bar orbit")
    _require(_rejects(lambda: _orbit_count_row(("E8bar", generators[:1]))), "one generator gives the same verdict")

    record = json.loads(RESULT.read_text())
    validate(record)
    record["orbits"]["E8bar"]["compact_dim_core"] = 4
    _require(_rejects(lambda: validate(record)), "a wrong maximal compact dimension passes")


def _record_bytes(record: dict[str, Any]) -> bytes:
    return (json.dumps(record, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--out", type=Path)
    output.add_argument("--check", type=Path)
    parser.add_argument("--self-test", action="store_true")
    arguments = parser.parse_args()
    if arguments.self_test:
        self_test()
    if arguments.out is not None:
        record = build_record()
        validate(record)
        arguments.out.write_bytes(_record_bytes(record))
    if arguments.check is not None:
        expected = arguments.check.read_bytes()
        validate(json.loads(expected))
        _require(_record_bytes(build_record()) == expected, f"record differs from {arguments.check}")
    if not arguments.self_test and arguments.out is None and arguments.check is None:
        parser.error("select --out, --check, or --self-test")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
