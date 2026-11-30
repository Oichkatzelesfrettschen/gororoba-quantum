"""The linear map that the slice change induces between the two presentations of the fiber cone of W8 -> N+-.

The header slice (nullity16_basepoints) and the weight slice (weight_slice_fiber_relations) each take 24 generators
among the 126 principal 4-Pfaffians of a Schur form of C(z). The construction is the one of
"../e8-induced-slice-map/induced_slice_map.py" (ledger row A5-598) and "../x-induced-slice-map/x_induced_slice_map.py"
(A5-644) with the closure equations of W8: the header frame's 24 selected Pfaffians, restricted to the weight slice,
are written as constant combinations of the 24 weight-slice generators modulo J + m I over Q(i), in
k[s1..s9, v] / (v u - 1) with u the product of the two pivot Pfaffians on the weight-zero axis. The Singular stages and
the header frame come from the E8-bar module and the Singular runner, the reduction reader and the digest and record
checks from the X module; both keep their bytes. This module keys a cell by its basepoint, since the one source key
"w8" of the weight-slice producer spans both basepoints, and it supplies the N+ header ideal, of which no relation file
is retained, as the image of the N- header ideal under the generator signs of the W8 sign-isomorphism rows of
witnesses.jsonl (A5-025, A5-013).

--emit CELL CHAR ROOT [map|relations|high] writes a Singular script (CELL wm for N- or wp for N+, CHAR 0 for Q(i));
--check OUT.json PRIME ROOT writes to stdout the reduction script of the Q(i) record at (PRIME, ROOT);
--run writes and runs every script of the retained record in this directory: the six Q(i) scripts, then the six
reductions and the six reductions at the other root of -1, each stage through parallel.ordered_map;
--verify reads the retained records, logs and digest list of this directory, runs no Singular, and exits nonzero on
any departure.
"""

from __future__ import annotations

import hashlib
import itertools
import json
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "e8-induced-slice-map"))
sys.path.insert(0, str(HERE.parent / "x-induced-slice-map"))

import induced_slice_map as base  # noqa: E402
import x_induced_slice_map as xmap  # noqa: E402

FIBERS = HERE.parents[2]
SOURCE = "w8"
# Cell key -> the basepoint of its W8 incidence.
CELLS = {"wm": "N-", "wp": "N+"}
MODES = ("map", "relations", "high")
ROOTS = ((32009, 10754), (32029, 9115), (32057, 8059))
# The retained header relation files of W8 -> N-, under a5-exceptional-fibers/: the k2-span sources of witnesses.jsonl
# at 32009 and 32029 and the third-prime relation file at 32057.
HEADERS = {
    32009: "working/runs/w8_a2/w8_k2.rel",
    32029: "working/distribute/out/a5-p2-w8/w8_p2/d2/relations-upto-d2.rel",
    32057: "third-prime/relations/w8-nm/d2/relations-upto-d2.rel",
}
WITNESSES = FIBERS / "witnesses.jsonl"


def incidence(cell: str) -> str:
    import weight_slice_fiber_relations as ws

    return ws.incidence_name(CELLS[cell], SOURCE)


def counts(cell: str) -> tuple[int, int]:
    import weight_slice_fiber_relations as ws

    return ws.EXPECTED_COUNTS[(CELLS[cell], SOURCE)]


def cone(cell: str) -> tuple[int, int]:
    """(affine dimension, multiplicity) of the quadric ring, from the retained nullity-8 import record."""
    import weight_slice_fiber_relations as ws

    fiber = ws.retained_fibers()[incidence(cell)]
    base._require(
        (fiber["generators"], fiber["quadrics"]) == counts(cell), "the import record and the count table disagree"
    )
    return fiber["projective_dimension"] + 1, fiber["degree"]


def header_selected(cell: str) -> list[int]:
    rows = json.loads(base.REES_RECORD.read_text(encoding="utf-8"))["incidences"]
    found = [row for row in rows if row["incidence"] == incidence(cell) and base.HEADER_SELECTED_KEY in row]
    base._require(len(found) == 1, f"no single header selection for {incidence(cell)}")
    selected = [int(value) for value in found[0][base.HEADER_SELECTED_KEY]]
    base._require(len(selected) == counts(cell)[0], "the header record does not list the generators of the cell")
    return selected


def header_signs() -> list[int]:
    """The generator signs c of the W8 sign isomorphism N- -> N+, equal in every retained row."""
    rows = [json.loads(line) for line in WITNESSES.read_text(encoding="utf-8").splitlines() if line.strip()]
    found = [
        row["G_signs"]
        for row in rows
        if row.get("kind") == "sign-isomorphism"
        and row.get("from") == "W8 -> N-"
        and row.get("to") == "W8 -> N+"
        and row.get("ok") is True
    ]
    base._require(len(found) >= 2 and all(signs == found[0] for signs in found), "the W8 sign rows disagree")
    signs = [int(value) for value in found[0]]
    base._require(len(signs) == counts("wp")[0] and set(signs) <= {-1, 1}, "the W8 sign vector has another shape")
    return signs


def emit(cell: str, characteristic: int, root: int, mode: str = "map") -> str:
    """mode map: the induced map; relations: the weight-slice producer's own script; high: the map script stopped
    after a membership test of the high-weight components of the header Pfaffians. The text is that of the X module's
    emit with the cell resolved by basepoint."""
    import weight_slice_fiber_relations as ws

    piece = ws.orbit_task(CELLS[cell])
    base._require(mode in MODES, f"unknown mode {mode}")
    if mode == "relations":
        return ws.fiber_script(piece, SOURCE, characteristic, root)
    positive = tuple(position + 1 for position, weight in enumerate(piece.grading) if weight > 0)
    base._require(positive == base.POSITIVE, "the weight-zero axis is not s2")
    _pivot, frame = base.header_frame(piece.boundary_point)
    entries = "\n".join(
        f"FH[{row + 1},{column + 1}]={base._gaussian_text(frame[row][column])};"
        for row in range(15)
        for column in range(15)
        if frame[row][column] != (0, 0)
    )
    axis = "\n".join(f"pBH0=subst(pBH0,s{k},0); pBW0=subst(pBW0,s{k},0);" for k in positive)
    quadruples = list(itertools.combinations(range(1, 10), 4))
    pfaffians = "\n".join(
        "hq++; HP[hq]=reduce(pf4(NHm,{},{},{},{}),J);".format(*quadruples[index - 1]) for index in header_selected(cell)
    )
    ordering = ",".join(str(max(weight, 1)) for weight in piece.grading) + ",1"
    variables = ",".join(f"s{position}" for position in range(1, 10)) + ",v"
    stage = ws.PFAFFIAN_STAGE.replace(
        "ideal m=maxideal(1);", "ideal m=" + ",".join(f"s{k}" for k in range(1, 10)) + ";"
    )
    base._require("ideal m=s1" in stage, "the maximal ideal line of the Pfaffian stage changed")
    return ws.SCRIPT.substitute(
        ring=ws._ring(characteristic, root, variables, f"wp({ordering})"),
        matrix_lines=piece.matrix_lines + "\n" + base.FRAME_LINES.substitute(entries=entries, axis=axis),
        weights=",".join(str(weight) for weight in piece.grading),
        procedures=ws.PROCEDURES,
        equations=",".join(piece.equations[SOURCE]),
        component_step=ws.COMPONENT_STEP + "J=std(J+ideal(v*u0-1));\n",
        pfaffian_stage=stage,
        tail=ws.SELECTION_STAGE
        + base.HEADER_TAIL.substitute(header_pfaffians=pfaffians, high_test=base.HIGH_TEST if mode == "high" else ""),
    )


def collect(log: Path, relation_log: Path, cell: str) -> dict[str, Any]:
    generators, quadrics = counts(cell)
    values, lines = base._read(log)
    relation_values, relation_lines = base._read(relation_log)
    rows = [line.removeprefix("MAPROW ").split(" ") for line in lines if line.startswith("MAPROW ")]
    relations = sorted(line for line in relation_lines if line.startswith("RELATION "))
    retained = json.loads(base.WEIGHT_RECORD.read_text(encoding="utf-8"))
    found = [c for c in retained["cells"] if c["incidence"] == incidence(cell) and c["field"] == "Q(i)"]
    base._require(len(found) == 1, f"no single retained Q(i) weight-slice cell for {incidence(cell)}")
    record = {
        "schema": "a5-w8-induced-slice-map-v1",
        "source": cell,
        "incidence": incidence(cell),
        "values": {key: value for key, value in values.items() if key != "component"},
        "selected_weight": [int(token) for token in values["selected"][0].split(",")],
        "selected_weight_retained": found[0]["selected_pfaffians_one_based"],
        "selected_header": header_selected(cell),
        "map": rows,
        "relations": relations,
        "relations_sha256": hashlib.sha256(("\n".join(relations) + "\n").encode("utf-8")).hexdigest(),
        "relations_sha256_retained": found[0]["relations_sha256"],
    }
    problems: list[str] = []
    expected = {
        "header_adjugate_identity": "1",
        "weight_pivot_square": "1",
        "weight_pivot_on_axis": "1",
        "pivot_units_at_origin": "1 1",
        "coefficient_split": "0",
        "header_outside_span": "0",
        "lift_residual": "0",
        "lift_shape": f"{generators} {generators} 0",
        "lift_determinant_nonzero": "1",
        "generators": str(generators),
    }
    if relation_values.get("relations") != [str(quadrics)] or relation_values.get("selected") != values.get("selected"):
        problems.append("the relation run differs from the map run in selection or relation count")
    for key, value in expected.items():
        if values.get(key) != [value]:
            problems.append(f"{key} reads {values.get(key)}, expected {value}")
    if values.get("control_nonmember_residual") in (None, ["0"]):
        problems.append("the non-member control was accepted")
    if record["selected_weight"] != record["selected_weight_retained"]:
        problems.append("the weight-slice selection differs from the retained record")
    if record["relations_sha256"] != record["relations_sha256_retained"]:
        problems.append("the weight-slice relation digest differs from the retained record")
    if len(rows) != generators or any(len(row) != generators for row in rows):
        problems.append(f"the map is not {generators} x {generators}")
    record["problems"] = problems
    record["pass"] = problems == []
    return record


def check_script(record: dict[str, Any], prime: int, root: int) -> str:
    """The reduction of the Q(i) record at (prime, root) against the header ideal of its cell: the retained N- file,
    or at N+ its image under y_j -> c_j y_j."""
    import weight_slice_fiber_relations as ws

    cell = record["source"]
    generators, quadrics = counts(cell)
    dimension, multiplicity = cone(cell)
    base._require(pow(root, 2, prime) == prime - 1, "the root is not a square root of -1")
    polynomials = [
        "+".join(
            f"{base._reduce(coefficient, prime, root)}*y({key[0]})*y({key[1]})"
            for key, coefficient in ws.parse_relation(line)
        )
        for line in record["relations"]
    ]
    images = [
        "+".join(f"{base._reduce(entry, prime, root)}*y({column + 1})" for column, entry in enumerate(row))
        for row in record["map"]
    ]
    header = (FIBERS / HEADERS[prime]).read_text(encoding="utf-8").strip()
    if header.startswith("ideal"):
        header = header.split("=", 1)[1].rstrip().rstrip(";")
    signs = header_signs() if CELLS[cell] == "N+" else [1] * generators
    transport = ",".join(f"{sign}*y({index + 1})" for index, sign in enumerate(signs))
    lines = [
        f"ring r={prime},(y(1..{generators})),dp; option(redSB);",
        "ideal KW=" + ",\n".join(polynomials) + ";",
        "ideal KH0=" + header.rstrip(",") + ";",
        f"map hs=r,{transport}; ideal KH=hs(KH0);",
        "map f=r," + ",\n".join(images) + ";",
        "ideal mx=maxideal(1); ideal img=f(mx); matrix Jf=jacob(img); poly dt=det(Jf);",
        "ideal fK=f(KW); ideal sF=std(fK); ideal sH=std(KH); ideal sW=std(KW);",
        "int a1=size(reduce(fK,sH)); int a2=size(reduce(KH,sF));",
        "int c1=size(reduce(KW,sH)); int c2=size(reduce(KH,sW));",
        "ideal img2=img; img2[1]=img2[1]+y(1); map g=r,img2; ideal gK=g(KW); ideal sG=std(gK);",
        "int d1=size(reduce(gK,sH)); int d2=size(reduce(KH,sG));",
        "ideal swp=mx; swp[1]=y(2); swp[2]=y(1); map sw=r,swp; ideal wK=sw(fK); ideal sS=std(wK);",
        "int s1=size(reduce(wK,sH)); int s2=size(reduce(KH,sS));",
        '"RESULT transported modulo header",a1,"header modulo transported",a2;',
        '"RESULT generators",size(minbase(fK)),"dim",dim(sF),"mult",mult(sF),"det nonzero",dt!=0;',
        '"RESULT header generators",size(minbase(KH)),"dim",dim(sH),"mult",mult(sH);',
        '"RESULT control identity",c1,c2,"control perturbed",d1,d2,"control header generators 1 and 2 swapped",s1,s2;',
        f"int good=(a1==0 and a2==0 and size(minbase(fK))=={quadrics} and dim(sF)=={dimension}"
        f" and mult(sF)=={multiplicity} and dt!=0 and (c1>0 or c2>0) and (d1>0 or d2>0) and (s1>0 or s2>0));",
        f'string hv="INDUCED VERDICT p {prime} root {root} ";',
        'if(good){hv+"PASS";}else{hv+"FAIL";}',
        '"EXIT 0"; quit;',
    ]
    return "\n".join(lines) + "\n"


def stage(item: tuple[str, str]) -> bool:
    """One Q(i) script of (cell, mode); the high mode must find no high-weight part outside J + m I."""
    cell, mode = item
    script = HERE / f"{mode}-{cell}-qi.sing"
    script.write_text(emit(cell, 0, 0, mode), encoding="utf-8")
    lines = xmap._singular(script)
    return mode != "high" or "RESULT header_high_weight_outside 0" in lines


def reduction(item: tuple[str, str, int, int]) -> bool:
    """Write and run one reduction of (kind, cell, prime, root)."""
    kind, cell, prime, root = item
    record = json.loads((HERE / f"induced-{cell}.json").read_text(encoding="utf-8"))
    script = HERE / f"{kind}-{cell}-p{prime}-r{root}.sing"
    script.write_text(check_script(record, prime, root), encoding="utf-8")
    return xmap.reduction_good(kind, prime, root, xmap._singular(script))


def reductions() -> list[tuple[str, str, int, int]]:
    items = [("check", cell, prime, root) for cell in CELLS for prime, root in ROOTS]
    return items + [("control", cell, prime, prime - root) for cell in CELLS for prime, root in ROOTS]


def verify() -> list[str]:
    """Every departure of the retained files of this directory from the finding; no Singular runs."""
    found = xmap.digest_problems(HERE)
    for cell in CELLS:
        generators, quadrics = counts(cell)
        dimension, multiplicity = cone(cell)
        record = json.loads((HERE / f"induced-{cell}.json").read_text(encoding="utf-8"))
        found += [
            f"induced-{cell}.json: {message}"
            for message in xmap.record_problems(record, generators, quadrics, header_selected(cell))
        ]
        high = (HERE / f"high-{cell}-qi.log").read_text(encoding="utf-8").splitlines()
        if "RESULT header_high_weight_outside 0" not in high or "RESULT done 1" not in high:
            found.append(f"high-{cell}-qi.log: a high-weight part outside J + m I, or an unfinished run")
        invariants = f"RESULT generators {quadrics} dim {dimension} mult {multiplicity} det nonzero 1"
        for kind, _cell, prime, root in (item for item in reductions() if item[1] == cell):
            lines = (HERE / f"{kind}-{cell}-p{prime}-r{root}.log").read_text(encoding="utf-8").splitlines()
            if not xmap.reduction_good(kind, prime, root, lines) or (kind == "check" and invariants not in lines):
                found.append(f"{kind}-{cell}-p{prime}-r{root}.log: not the {kind} the record states")
    return found


def run() -> int:
    import weight_slice_fiber_relations as ws

    stages = [(cell, mode) for cell in CELLS for mode in MODES]
    done = ws.parallel.ordered_map(stage, stages, min_items=1)
    failed: list[tuple[Any, ...]] = [item for item, good in zip(stages, done, strict=True) if not good]
    for cell in CELLS:
        record = collect(HERE / f"map-{cell}-qi.log", HERE / f"relations-{cell}-qi.log", cell)
        (HERE / f"induced-{cell}.json").write_text(
            json.dumps(record, indent=1, sort_keys=True) + "\n", encoding="utf-8"
        )
        print("COLLECT", cell, "PASS" if record["pass"] else f"FAIL {record['problems']}")
        if not record["pass"]:
            failed.append((cell, "collect"))
    if not failed:
        items = reductions()
        results = ws.parallel.ordered_map(reduction, items, min_items=1)
        failed += [item for item, good in zip(items, results, strict=True) if not good]
    for item in failed:
        print("FAILED", *item, file=sys.stderr)
    print("run_w8_induced:", "FAIL" if failed else "PASS")
    return 1 if failed else 0


def main() -> None:
    arguments = sys.argv[1:]
    if arguments == ["--run"]:
        raise SystemExit(run())
    if arguments == ["--verify"]:
        found = verify()
        for line in found:
            print("PROBLEM", line, file=sys.stderr)
        print("verify_w8_induced:", "FAIL" if found else "PASS")
        raise SystemExit(1 if found else 0)
    if arguments[:1] == ["--emit"] and len(arguments) >= 4 and arguments[1] in CELLS:
        mode = arguments[4] if len(arguments) > 4 else "map"
        sys.stdout.write(emit(arguments[1], int(arguments[2]), int(arguments[3]), mode))
    elif arguments[:1] == ["--check"] and len(arguments) == 4:
        record = json.loads(Path(arguments[1]).read_text(encoding="utf-8"))
        sys.stdout.write(check_script(record, int(arguments[2]), int(arguments[3])))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
