"""Label-swap and schedule check of the scalar-mutation successor: predictions L1 to L7.

Claim. An outside follow-up to the identifiability record (docs/evidence/a5-scalar-mutation-identifiability/) states
that a fixed-scale encoding of J_t = L^(t)_(e_1), fed equally often with a reference input e_0 and a perpendicular
input e_k (k >= 2), gives 50 percent against 80 percent perpendicular labels among heralded shots at |t| = 1 and
|t| = 2; that swapping physical labels cancels separable multiplicative gains but not additive offsets; and that the
pair-A twins of the pathion complex kernel map do not share a compiled schedule on ibm_fez (136 against 117 CZ).
docs/evidence/a5-mutation-label-swap/predictions.md states L1 to L7 with their falsifiers, written before the first
run.

Arithmetic. Python Fraction on cd_core.cd_multiply_exact for L1 to L4 and L6; SymPy rational functions for the
identity of L5; the retained ISA circuits of the three jobs of PR 1077 read through qiskit.qpy for L7, each CZ
assigned to the replica whose physical qubits hold both its qubits. No random draw enters. Independent items map
through parallel.ordered_map in input order.

    "$PYTHON" -B -W error scripts/a5_mutation_label_swap.py --out PATH
    "$PYTHON" -B -W error scripts/a5_mutation_label_swap.py --check PATH
    "$PYTHON" -B -W error scripts/a5_mutation_label_swap.py --self-test
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

import sympy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

import cd_core  # noqa: E402
import parallel  # noqa: E402

DIMENSION = 32
TS: tuple[Fraction, ...] = (Fraction(1), Fraction(2), Fraction(-2), Fraction(1, 2), Fraction(19, 20), Fraction(21, 20))
SCALES: tuple[str, ...] = ("2", "3", "max(1,|t|)")
OFFSET_EXAMPLE = {"C": Fraction(2), "t": Fraction(2), "d_a": Fraction(1, 50), "d_b": Fraction(0)}
RUNS: dict[str, str] = {
    "ibm_fez": "results/live/2026-11-29T184307.452373Z",
    "ibm_kingston": "results/live/2026-11-29T184443.771480Z",
    "ibm_marrakesh": "results/live/2026-11-29T184621.210235Z",
}
"""The three hardware runs of PR 1077 (record.json, isa.qpy)."""
TWINS: dict[str, tuple[str, ...]] = {
    "pair A": ("ckmap_e1pie3_minus", "ckmap_e1pie3_plus", "ckmap_e1pe3_minus", "ckmap_e1pe3_plus"),
    "pair B": (
        "ckmap_e1pie26_minus",
        "ckmap_e1pie26_plus",
        "ckmap_e1mie26_minus",
        "ckmap_e1mie26_plus",
        "ckmap_e1pe26_minus",
        "ckmap_e1pe26_plus",
    ),
}
"""Each pair lists its complex members, then its real twin, with both selector signs."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def label(value: Fraction) -> str:
    return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"


def unit(index: int) -> list[Fraction]:
    return [Fraction(int(k == index)) for k in range(DIMENSION)]


def mutated(t: Fraction, x: list[Fraction], y: list[Fraction]) -> list[Fraction]:
    """x *_t y = (xy + yx)/2 + t (xy - yx)/2."""
    xy = cd_core.cd_multiply_exact(DIMENSION, x, y)
    yx = cd_core.cd_multiply_exact(DIMENSION, y, x)
    return [(p + q) / 2 + t * (p - q) / 2 for p, q in zip(xy, yx, strict=True)]


def column_norms(t: Fraction) -> list[Fraction]:
    e1 = unit(1)
    return [sum((c * c for c in mutated(t, e1, unit(k))), Fraction(0)) for k in range(DIMENSION)]


def scale(name: str, t: Fraction) -> Fraction:
    return max(Fraction(1), abs(t)) if name == "max(1,|t|)" else Fraction(int(name))


def heralded_fraction(reference: Fraction, perpendicular: Fraction, c_ref: Fraction, c_perp: Fraction) -> Fraction:
    """Perpendicular share of heralded shots for equally frequent inputs, each heralded with norm^2 / C^2."""
    p_ref, p_perp = reference / c_ref**2, perpendicular / c_perp**2
    return p_perp / (p_ref + p_perp)


def norm_item(t: Fraction) -> dict[str, Any]:
    norms = column_norms(t)
    shared = {name: label(heralded_fraction(norms[0], norms[2], scale(name, t), scale(name, t))) for name in SCALES}
    # Per-input normalization: each column scaled by its own norm before the herald.
    per_input = heralded_fraction(norms[0] / norms[0], norms[2] / norms[2], Fraction(1), Fraction(1))
    r = t
    return {
        "t": label(t),
        "reference_norms": [label(norms[0]), label(norms[1])],
        "perpendicular_norms": sorted({label(n) for n in norms[2:]}),
        "fraction_shared_scale": shared,
        "fraction_per_input_normalized": label(per_input),
        "selector_law_q1": label(r * r / (1 + r * r)),
        "shift_from_half": label(heralded_fraction(norms[0], norms[2], Fraction(1), Fraction(1)) - Fraction(1, 2)),
    }


def label_swap() -> dict[str, Any]:
    t, ga, gb, da, db, c = sympy.symbols("t g_a g_b d_a d_b C", positive=True)
    # Assignment 1: reference on path a, perpendicular on path b; assignment 2 swaps them.
    rate = {"ref": 1 / c**2, "perp": t**2 / c**2}
    gains = sympy.simplify((gb * rate["perp"]) / (ga * rate["ref"]) * (ga * rate["perp"]) / (gb * rate["ref"]))
    offsets = ((rate["perp"] + db) / (rate["ref"] + da)) * ((rate["perp"] + da) / (rate["ref"] + db))
    residual = sympy.factor(sympy.together(offsets - t**4))
    numerator = sympy.expand(sympy.fraction(residual)[0])
    example = offsets.subs({c: 2, t: 2, da: sympy.Rational(1, 50), db: 0})
    # At t = 1 the two inputs herald at one rate, so each assignment's odds is the reciprocal of the other's for any
    # path-attached response; an offset attached to the input label instead of the path does not swap with it.
    er, ep = sympy.symbols("e_ref e_perp", positive=True)
    input_attached = ((rate["perp"] + ep) / (rate["ref"] + er)) ** 2
    return {
        "gain_product": str(gains),
        "gain_product_is_t4": bool(sympy.simplify(gains - t**4) == 0),
        "offset_residual_numerator": str(numerator),
        "offset_residual_vanishes_at_zero_offsets": bool(numerator.subs({da: 0, db: 0}) == 0),
        "offset_residual_identically_zero": bool(numerator == 0),
        "offset_residual_vanishes_at_t1": bool(sympy.expand(numerator.subs({t: 1})) == 0),
        "input_attached_offset_product_at_t1_is_one": bool(sympy.simplify(input_attached.subs({t: 1}) - 1) == 0),
        "offset_example": {key: label(value) for key, value in OFFSET_EXAMPLE.items()},
        "offset_example_product": str(sympy.nsimplify(example)),
    }


def schedule_item(device: str) -> dict[str, Any]:
    from qiskit import qpy

    run = ROOT / RUNS[device]
    record = json.loads((run / "record.json").read_text(encoding="utf-8"))
    require(record["groups"][0]["backend"] == device, f"{run} is not a {device} run")
    replica_rows = record["groups"][0]["replicas"]
    replicas = [set(r["physical_qubits"]) for r in replica_rows]
    virtual = [{physical: index for index, physical in enumerate(r["initial_layout"])} for r in replica_rows]
    pubs = record["submission"]["jobs"][0]["pubs"]
    with (run / "isa.qpy").open("rb") as handle:
        circuits = qpy.load(handle)
    require(len(circuits) == len(pubs), f"{device}: pub and circuit counts differ")
    members: dict[str, list[int]] = {}
    skeletons: dict[str, list[list[tuple[int, int]]]] = {}
    for pub, circuit in zip(pubs, circuits, strict=True):
        require(circuit.name == pub["name"], f"{device}: circuit {circuit.name} is not pub {pub['name']}")
        require(len(pub["components"]) == 1, f"{device}: {pub['name']} holds more than one member")
        component = pub["components"][0]
        counts = [0] * len(replicas)
        sequence: list[list[tuple[int, int]]] = [[] for _ in replicas]
        outside = 0
        for instruction in circuit.data:
            if instruction.operation.name != "cz":
                continue
            qubits = {circuit.find_bit(q).index for q in instruction.qubits}
            hits = [i for i, s in enumerate(replicas) if qubits <= s]
            if len(hits) == 1:
                counts[hits[0]] += 1
                ends = sorted(virtual[hits[0]][q] for q in qubits)
                sequence[hits[0]].append((ends[0], ends[1]))
            else:
                outside += 1
        require(outside == 0, f"{device}: {pub['name']} has a CZ outside every replica")
        used = [count for count in counts if count]
        require(len(used) == len(component["registers_by_replica"]), f"{device}: {pub['name']} replica count")
        members[component["member"]] = used
        skeletons[component["member"]] = [s for s in sequence if s]
    per_member: dict[str, dict[str, Any]] = {}
    members_cz: dict[str, list[int]] = {}
    for member_name, replica_counts in sorted(members.items()):
        members_cz[member_name] = sorted(set(replica_counts))
        per_member[member_name] = {
            "replicas": len(replica_counts),
            "cz_values": members_cz[member_name],
            "ordered_skeleton_sha256": sorted(
                {hashlib.sha256(json.dumps(s).encode("ascii")).hexdigest()[:16] for s in skeletons[member_name]}
            ),
        }
    twins: dict[str, dict[str, Any]] = {}
    for pair, names in TWINS.items():
        values: dict[str, list[int]] = {name: list(members_cz[name]) for name in names}
        orders = {tuple(tuple(map(tuple, s)) for s in skeletons[name]) for name in names}
        twins[pair] = {
            "cz": values,
            "count_equal": len({tuple(v) for v in values.values()}) == 1,
            "ordered_skeleton_equal": len(orders) == 1,
            "replicas_with_one_skeleton": all(len({tuple(s) for s in skeletons[name]}) == 1 for name in names),
        }
    return {"device": device, "members": per_member, "twins": twins}


def run_item(job: tuple[str, Any]) -> Any:
    kind, value = job
    if kind == "norm":
        return norm_item(value)
    if kind == "swap":
        return label_swap()
    return schedule_item(value)


def build_result() -> dict[str, Any]:
    jobs: list[tuple[str, Any]] = [("norm", t) for t in TS] + [("swap", None)] + [("schedule", d) for d in RUNS]
    outputs = parallel.ordered_map(run_item, jobs, min_items=2)
    result = {
        "schema": "a5-mutation-label-swap-v1",
        "norms": outputs[: len(TS)],
        "label_swap": outputs[len(TS)],
        "schedules": outputs[len(TS) + 1 :],
    }
    validate(result)
    return result


def validate(result: dict[str, Any]) -> None:
    """The predictions L1 to L7 as checks of a record."""
    for row in result["norms"]:
        t = Fraction(row["t"])
        square = label(t * t)
        require(row["reference_norms"] == ["1", "1"], f"L1 reference norms at t = {row['t']}")
        require(row["perpendicular_norms"] == [square], f"L1 perpendicular norms at t = {row['t']}")
        expected = label(t * t / (1 + t * t))
        require(set(row["fraction_shared_scale"].values()) == {expected}, f"L2 fraction moves with C at {row['t']}")
        require(row["fraction_per_input_normalized"] == "1/2", f"L3 per-input control at {row['t']}")
        require(row["selector_law_q1"] == expected, f"L4 selector law at {row['t']}")
    fractions = {row["t"]: row["fraction_shared_scale"]["2"] for row in result["norms"]}
    require(fractions["1"] == "1/2" and fractions["2"] == "4/5" and fractions["-2"] == "4/5", "L2 headline values")
    require(fractions["19/20"] == "361/761" and fractions["21/20"] == "441/841", "L6 resolution arms")
    swap = result["label_swap"]
    require(swap["gain_product_is_t4"], "L5 gains do not cancel")
    require(swap["offset_residual_vanishes_at_zero_offsets"], "L5 offset residual at zero offsets")
    require(not swap["offset_residual_identically_zero"], "L5 offsets cancel")
    require(swap["offset_example_product"] == "136/9", "L5 offset example")
    require(not swap["input_attached_offset_product_at_t1_is_one"], "an input-attached offset cancels at t = 1")
    # Post hoc (not among the predictions): the offset residual carries the factor t^2 - 1, so at |t| = 1 the swapped
    # odds product equals t^4 whatever the offsets.
    require(swap["offset_residual_vanishes_at_t1"], "post hoc: offset residual at t = 1")
    fez = next(row for row in result["schedules"] if row["device"] == "ibm_fez")
    for row in result["schedules"]:
        for member, data in row["members"].items():
            require(len(data["cz_values"]) == 1, f"L7 {row['device']} {member} replicas differ")
    pair_a = fez["twins"]["pair A"]["cz"]
    require(pair_a["ckmap_e1pie3_minus"] == [136] and pair_a["ckmap_e1pe3_minus"] == [117], "L7 fez pair A")
    isolated = fez["members"]["ckmap_e1pie3_minus_isolated"]
    require((isolated["replicas"], isolated["cz_values"]) == (1, [136]), "L7 fez isolated")
    require(fez["twins"]["pair B"]["count_equal"], "L7 fez pair B")
    require(not fez["twins"]["pair A"]["count_equal"], "L7 fez pair A counts agree")
    require(not fez["twins"]["pair A"]["ordered_skeleton_equal"], "L7 fez pair A skeletons agree")


def self_test() -> None:
    """Each control pairs the record's input with a mutant on which one prediction fails."""
    passed = 0
    # L1: the product with the commutator term dropped (t = 0) leaves every perpendicular norm 0.
    zero = column_norms(Fraction(0))
    require(zero[0] == 1 and all(n == 0 for n in zero[2:]), "control L1: t = 0 keeps perpendicular norms")
    passed += 1
    # L2: unequal scales for the two inputs move the fraction with C.
    norms = column_norms(Fraction(2))
    require(heralded_fraction(norms[0], norms[2], Fraction(1), Fraction(2)) != Fraction(4, 5), "control L2")
    passed += 1
    # L3 is definitional (each normalized column has norm 1) and has no control.
    # validate rejects tampered records.
    good = build_result()
    for path, value in (
        (("norms", 1, "fraction_shared_scale", "2"), "1/2"),
        (("label_swap", "offset_example_product"), "16"),
        (("schedules", 0, "twins", "pair B", "count_equal"), False),
        (("schedules", 0, "twins", "pair A", "ordered_skeleton_equal"), True),
        (("label_swap", "input_attached_offset_product_at_t1_is_one"), True),
    ):
        bad = json.loads(json.dumps(good))
        target = bad
        for key in path[:-1]:
            target = target[key]
        target[path[-1]] = value
        try:
            validate(bad)
        except RuntimeError:
            passed += 1
        else:
            raise RuntimeError(f"validate accepted a record with {path} = {value}")
    print(f"self-test: {passed} controls passed")


def serialize(result: dict[str, Any]) -> str:
    return json.dumps(result, indent=1, sort_keys=True) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path)
    mode.add_argument("--check", type=Path)
    mode.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    text = serialize(build_result())
    if args.out:
        args.out.write_text(text)
        print(f"wrote {args.out}")
    else:
        require(args.check.read_text() == text, f"{args.check} differs from the recomputed record")
        print(f"{args.check} matches")


if __name__ == "__main__":
    main()
