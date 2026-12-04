"""Real arcs of Iso into the N- basepoint on the weight slice: the two-sided real-limit record (ledger row A5-750).

The weight slice of A5-421 at the N- basepoint is z_0 + sum_k s_k n_k, s in C^9, with the 15 x 15 skew matrix C(s) of
the retained slice-map scripts. The Iso closure germ on it is J0 = (s4, s7, s8, s5^2 + 4 s3 s6 + 4 s1 s9) (A5-744),
the W8 closure germ is J_W8 = (s4, s7, s5^2 + 4 s1 s9 + 4 s2 s8 + 4 s3 s6), and J0 = J_W8 + (s8).

The producer imports w8_nm_real_limits (A5-741) without editing it and reuses its C block, its transversality check
and its Singular driver. It reports, in this order:

- the byte identity of the Iso and W8 slice scripts (the first 149 lines and the 105 C lines), the inclusion of the 17
  Iso selected Pfaffians in the 24 of W8, and a Singular replay of line 226 of map-im-qi.sing against J0;
- the slice binding and the transversality check of A5-741 on the C lines of the Iso script;
- for each arc: the generators of J_W8 and of J0 on the arc, the rank of C at r = 0 and r = 3/7, the 3,003 principal
  10 x 10 minors with the count that vanish and the histogram of their first nonzero orders, and the count of the
  455 principal 12 x 12 minors that are not identically zero;
- for each limit: the leading coefficients of the 17 selected Pfaffians of the Schur form W along the arc, tested on
  the 68 relations of K_Iso and on its minimal primes, and the leading coefficients of the 24 selected Pfaffians,
  tested on the 144 relations of K_W8 and on its two minimal primes;
- the X+ and X- exclusion of each arc, in sympy.

Arcs (coordinates s1..s9):
- iso-line: the line r (1, 2, 3, 0, 5, 7, 0, 0, -109/4), the arc iso of A5-741;
- iso-c: (r, 3/2 r - 11 r^2, r^2, 0, 3 r^2, -5 r - 9/4 r^2, 0, 0, 5 r^2), arc c of A5-741 without its s8 term;
- iso-flip: iso-line with s9 reversed, a rejecting control that leaves V(J0);
- b-tangent: the tangent line of arc b of A5-741, in V(J0) at rank 8, a rejecting control for the orbit;
- w8-a: arc a of A5-741, a W8 arc with s8 = 11 r, a rejecting control for Iso.

The coordinates s are complex coordinates of real A_5 elements (A5-411), so each arc is a real arc in the physical
coordinates (Re z, Im z).

Run from the repository root with Singular 4.4 on PATH:
    "$PYTHON" docs/evidence/a5-exceptional-fibers/working/runs/iso-nm-real-limits/iso_nm_real_limits.py --check
--out [PATH] writes the record (default result.json) after every prediction holds; --check recomputes and exits 1 when
the record differs or a prediction fails; --self-test checks that each verdict rejects its mutant, without Singular.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
RUNS = HERE.parent
ROOT = HERE.parents[5]
sys.path.insert(0, str(RUNS / "w8-nm-real-limits"))

import w8_nm_real_limits as w8  # noqa: E402

parallel = w8.parallel

RECORD = HERE / "result.json"
SCHEMA = "gororoba.a5.iso-nm-real-limits/1"
ISO_DIR = RUNS / "iso-induced-slice-map"
SOURCE = ISO_DIR / "map-im-qi.sing"
SOURCE_LOG = ISO_DIR / "map-im-qi.log"
RELATIONS_LOG = ISO_DIR / "relations-im-qi.log"
XM_SOURCE = RUNS / "x-induced-slice-map" / "map-xm-qi.sing"
J_ISO = "s4,s7,s8,s5^2+4*s3*s6+4*s1*s9"
SLICE = w8.SLICE
ARCS: dict[str, tuple[str, ...]] = {
    "iso-line": w8.ARCS["iso"],
    "iso-c": ("r", "(3/2)*r-11*r^2", "r^2", "0", "3*r^2", "-5*r-(9/4)*r^2", "0", "0", "5*r^2"),
    "iso-flip": ("r", "2*r", "3*r", "0", "5*r", "7*r", "0", "0", "(109/4)*r"),
    "b-tangent": w8.ARCS["b-tangent"],
    "w8-a": w8.ARCS["a"],
}
# arcs that lie in V(J0) (the Iso closure germ), and those that do not
IN_ISO = ("iso-line", "iso-c", "b-tangent")
OFF_ISO = ("iso-flip", "w8-a")
# (arc, add 1 to the first limit coordinate): expected order of the 17 selected Pfaffians, and whether the limit lies on
# V(K_Iso), on the degree-30 prime of K_W8 and on its degree-20 prime (None: not gated; the False of iso-c is the
# retained observation of the first run, which predictions.md left open)
LIMITS: dict[tuple[str, bool], tuple[int | None, bool, bool | None, bool | None]] = {
    ("iso-line", False): (2, True, True, True),
    ("iso-c", False): (4, True, True, False),
    ("iso-flip", False): (None, False, None, None),
    ("w8-a", False): (None, False, False, None),
    ("iso-line", True): (None, False, False, None),
    ("iso-c", True): (None, False, False, None),
}
SHARED_EXACT = (("iso-line", False), ("iso-c", False))
ISO_EXTRA = (28, 31, 35, 47, 102, 104, 106)
SELECTED = re.compile(r"^RESULT selected (\S+)$")
IDEAL_LINE = re.compile(r"^ideal J=(.*); J=std\(J\);$")
RELATION_LINES = 68
W8_RELATION_LINES = 144
X_EXPECTED = {"iso-line": "120*r**2", "iso-c": "24*r**4"}


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(message)


def _lines(path: Path) -> list[str]:
    return path.read_text(encoding="utf-8").splitlines()


def c_block_of(lines: list[str]) -> list[str]:
    block = [line for line in lines if line.startswith("C[")]
    _require(len(block) == 105, f"{len(block)} C lines, expected 105 (the upper triangle of 15 x 15)")
    return block


def script_identity(iso_lines: list[str], w8_lines: list[str]) -> dict[str, int | bool]:
    """The Iso and W8 slice scripts agree on the slice, the Schur form W and the C block, byte for byte."""
    head_equal = iso_lines[:149] == w8_lines[:149]
    c_iso, c_w8 = c_block_of(iso_lines), c_block_of(w8_lines)
    return {
        "head_lines": 149,
        "head_equal": head_equal,
        "c_lines": len(c_iso),
        "c_lines_equal": sum(a == b for a, b in zip(c_iso, c_w8, strict=True)),
    }


def selection_of(log: Path) -> list[int]:
    found = [m.group(1) for line in _lines(log) if (m := SELECTED.match(line))]
    _require(len(found) == 1, f"{log.name}: no single selected line")
    return [int(x) for x in found[0].split(",")]


def selection_check(iso: list[int], wm: list[int]) -> dict[str, Any]:
    """The Iso selection is a subset of the W8 selection; the seven others are the extras."""
    return {
        "iso": iso,
        "w8": wm,
        "iso_in_w8": set(iso) <= set(wm),
        "extra": sorted(set(wm) - set(iso)),
        "positions": [wm.index(k) + 1 if k in wm else 0 for k in iso],
    }


def ideal_line(lines: list[str]) -> str:
    found = [m.group(1) for line in lines if (m := IDEAL_LINE.match(line))]
    _require(len(found) == 1, f"{len(found)} germ ideal lines, expected one")
    return found[0]


def germ_script() -> str:
    """Line 226 of map-im-qi.sing against J0 in both directions, and the W8 germ of map-wm-qi.sing as a control."""
    iso = ideal_line(_lines(SOURCE))
    wm = ideal_line(_lines(w8.SOURCE))
    return "\n".join(
        (
            "ring Rg=(0,i),(s1,s2,s3,s4,s5,s6,s7,s8,s9),dp; minpoly=i^2+1;",
            f"ideal G={iso}; ideal Gw={wm}; ideal J0={J_ISO};",
            "ideal SG=std(G); ideal SJ=std(J0); ideal SW=std(Gw); ideal S8=s8;",
            'print("RESULT germ_line_in_j0 "+string(size(reduce(G,SJ))));',
            'print("RESULT germ_j0_in_line "+string(size(reduce(J0,SG))));',
            'print("RESULT germ_w8_in_j0 "+string(size(reduce(Gw,SJ))));',
            'print("RESULT germ_j0_in_w8 "+string(size(reduce(J0,SW))));',
            'print("RESULT germ_s8_in_w8 "+string(size(reduce(S8,SW))));',
            'print("RESULT germ_dim "+string(dim(SJ))+" "+string(mult(SJ)));',
            "quit;",
        )
    )


def run_germ() -> dict[str, Any]:
    results = w8._singular(germ_script(), "germ")
    return {key.removeprefix("germ_"): [int(x) for x in value.split()] for key, value in results.items()}


def limit_label(item: tuple[str, bool]) -> str:
    name, perturb = item
    return name.replace("-", "") + ("p" if perturb else "")


def _relation_terms(path: Path, expected: int) -> list[str]:
    relations = []
    for line in _lines(path):
        if line.startswith("RELATION "):
            terms = []
            for term in line.removeprefix("RELATION ").split():
                pair, coefficient = term.split(":")
                first, second = pair.split(",")
                terms.append(f"({coefficient})*y({first})*y({second})")
            relations.append("+".join(terms))
    _require(len(relations) == expected, f"{path.name} holds {len(relations)} relations, expected {expected}")
    return relations


def limit_script(items: list[tuple[str, bool]]) -> str:
    """Leading coefficients of the 17 and the 24 selected Pfaffians of W along each arc, tested on K_Iso and K_W8.

    W, the frame and the Pfaffian enumeration are the first 149 lines of map-im-qi.sing, which equal those of
    map-wm-qi.sing; the selections are the selected lines of the two logs; the relations are the RELATION lines of
    relations-im-qi.log (68 on 17 coordinates) and relations-wm-qi.log (144 on 24), each term i,j:c meaning c y_i y_j.
    The minimal primes of each K are computed once and evaluated at every limit.
    """
    head = "\n".join(_lines(SOURCE)[:149])
    _require(head.rstrip().endswith("matrix W=dB*Dm+transpose(X)*aB*X;"), "map-im-qi.sing no longer builds W at 149")
    sel17 = selection_of(SOURCE_LOG)
    sel24 = selection_of(w8.SOURCE_LOG)
    _require(len(sel17) == 17 and len(sel24) == 24, "the selections do not have 17 and 24 generators")
    positions = selection_check(sel17, sel24)["positions"]
    _require(all(p > 0 for p in positions), "an Iso selected Pfaffian is not selected for W8")
    k17 = _relation_terms(RELATIONS_LOG, RELATION_LINES)
    k24 = _relation_terms(w8.RELATIONS_LOG, W8_RELATION_LINES)
    per_arc = []
    for item in items:
        tag = limit_label(item)
        image = ",".join(x.replace("r", "t") for x in ARCS[item[0]])
        per_arc += [f"map phi_{tag}=r,{image},0; ideal P_{tag}=phi_{tag}(PF);"]
        for width, sel in ((17, "sel17"), (24, "sel24")):
            per_arc += [
                f"int nu{width}_{tag}=-1;",
                f"for(j=1;j<=size({sel});j++){{ if(P_{tag}[{sel}[j]]!=0){{ if(nu{width}_{tag}<0 or "
                f"lowdeg(P_{tag}[{sel}[j]])<nu{width}_{tag}){{nu{width}_{tag}=lowdeg(P_{tag}[{sel}[j]]);}} }} }}",
                f'print("RESULT {tag}_order{width}_selected "+string(nu{width}_{tag}));',
                f"ideal yl{width}_{tag}; for(j=1;j<=size({sel});j++){{ yl{width}_{tag}[j]=subst("
                f"jet(P_{tag}[{sel}[j]],nu{width}_{tag})-jet(P_{tag}[{sel}[j]],nu{width}_{tag}-1),t,1); }}",
                f"int nz{width}_{tag}=0; for(j=1;j<=size({sel});j++){{ "
                f"if(yl{width}_{tag}[j]!=0){{nz{width}_{tag}++;}} }}",
                f'print("RESULT {tag}_limit_nonzero{width} "+string(nz{width}_{tag}));',
            ]
        per_arc += [
            f"int nuall_{tag}=-1; for(j=1;j<=126;j++){{ if(P_{tag}[j]!=0){{ if(nuall_{tag}<0 or "
            f"lowdeg(P_{tag}[j])<nuall_{tag}){{nuall_{tag}=lowdeg(P_{tag}[j]);}} }} }}",
            f'print("RESULT {tag}_order_all "+string(nuall_{tag}));',
            f'string zp_{tag}=""; for(j=1;j<=17;j++){{ if(yl17_{tag}[j]==0){{ zp_{tag}=zp_{tag}+string(j)+";"; }} }}',
            f'print("RESULT {tag}_zero_positions "+zp_{tag});',
            f"int mm_{tag}=0;",
            f"for(j=1;j<=17;j++){{ if(yl17_{tag}[j]!=yl24_{tag}[pos[j]]){{mm_{tag}++;}} }}",
            f'print("RESULT {tag}_shared_mismatch "+string(mm_{tag}));',
        ]

    def tests(width: int, ring: str) -> list[str]:
        out = []
        for item in items:
            tag = limit_label(item)
            shift = f"y{width}_{tag}[1]=y{width}_{tag}[1]+1;" if item[1] else ""
            out += [
                f"ideal y{width}_{tag}=imap(A,yl{width}_{tag}); {shift} "
                f"map at{width}_{tag}={ring},0,y{width}_{tag}[1..{width}];",
                f'print("RESULT {tag}_relations{width}_nonzero "+string(size(simplify(at{width}_{tag}(K{width}),2))));',
                f"for(q=1;q<=size(Lp{width});q++){{ ideal Pq{width}=std(Lp{width}[q]);",
                f' print("RESULT {tag}_prime{width}_"+string(q)+" "+string(mult(Pq{width}))+","'
                f'+string(size(jet(Pq{width},1)))+","+string(size(simplify(at{width}_{tag}(Pq{width}),2)))); }}',
            ]
        return out

    return "\n".join(
        (
            head,
            "proc pf4(matrix A,int a,int b,int c,int d){ return(A[a,b]*A[c,d]-A[a,c]*A[b,d]+A[a,d]*A[b,c]); }",
            "ideal PF; int a; int b; int c; int d; int n=0;",
            "for(a=1;a<=6;a++){for(b=a+1;b<=7;b++){for(c=b+1;c<=8;c++){for(d=c+1;d<=9;d++){",
            " n++; PF[n]=pf4(W,a,b,c,d); }}}}",
            f"intvec sel17={','.join(map(str, sel17))};",
            f"intvec sel24={','.join(map(str, sel24))};",
            "ring A=(0,i),(t),dp; minpoly=i^2+1;",
            "proc lowdeg(poly f){ int k=0; while(jet(f,k)==0){k++;} return(k); }",
            "int j; int q; intvec pos=" + ",".join(str(p) for p in positions) + ";",
            *per_arc,
            'LIB "primdec.lib";',
            "ring Y17=(0,i),(t,y(1..17)),dp; minpoly=i^2+1;",
            "ideal K17=" + ",".join(k17) + ";",
            'print("RESULT relations17 "+string(ncols(K17)));',
            'list Lp17=minAssGTZ(K17); print("RESULT primes17 "+string(size(Lp17)));',
            *tests(17, "Y17"),
            "ring Y24=(0,i),(t,y(1..24)),dp; minpoly=i^2+1;",
            "ideal K24=" + ",".join(k24) + ";",
            'print("RESULT relations24 "+string(ncols(K24)));',
            'list Lp24=minAssGTZ(K24); print("RESULT primes24 "+string(size(Lp24)));',
            *tests(24, "Y24"),
            "quit;",
        )
    )


def run_limits() -> list[dict[str, Any]]:
    items = list(LIMITS)
    results = w8._singular(limit_script(items), "limits")
    out = []
    for item in items:
        tag = limit_label(item)
        row: dict[str, Any] = {"arc": item[0], "perturbed": item[1]}
        for width in (17, 24):
            row[f"order{width}_selected"] = int(results[f"{tag}_order{width}_selected"])
            row[f"limit_nonzero{width}"] = int(results[f"{tag}_limit_nonzero{width}"])
            row[f"relations{width}"] = int(results[f"relations{width}"])
            row[f"relations{width}_nonzero"] = int(results[f"{tag}_relations{width}_nonzero"])
            # (degree, linear forms in the reduced basis, generators nonzero at the limit) of each prime of K
            row[f"primes{width}"] = sorted(
                [int(x) for x in results[f"{tag}_prime{width}_{q}"].split(",")]
                for q in range(1, int(results[f"primes{width}"]) + 1)
            )
        row["order_all"] = int(results[f"{tag}_order_all"])
        row["zero_positions17"] = [int(x) for x in results[f"{tag}_zero_positions"].split(";") if x]
        row["shared_mismatch"] = int(results[f"{tag}_shared_mismatch"])
        out.append(row)
    return out


def run_arc(name: str) -> dict[str, Any]:
    """The rank, minor and germ sweep of w8.run_arc on an arc of this record."""
    results = w8._singular(w8.script(ARCS[name]), name)
    orders = [int(x) for x in results["minor10_orders"].split(",")]
    histogram = {str(k): n for k, n in enumerate(orders[: w8.HISTOGRAM]) if n}
    if orders[w8.HISTOGRAM]:
        histogram[f">{w8.HISTOGRAM - 1}"] = orders[w8.HISTOGRAM]
    low = int(results["minor10_order_min"])
    return {
        "coordinates": dict(zip(SLICE, ARCS[name], strict=True)),
        "jw_on_arc": [results[f"jw_{q}"] for q in range(1, 4)],
        "iso_on_arc": {g: results[f"iso_{q}"] for q, g in enumerate(w8.J_ISO.split(","), 1)},
        "rank_at_0": int(results["rank_at_0"]),
        "rank_at_3_7": int(results["rank_at_3_7"]),
        "minors10": int(results["minors10"]),
        "minors10_zero": int(results["minors10_zero"]),
        "minor10_order_min": low,
        "pfaffian10_order": low // 2 if low >= 0 and low % 2 == 0 else None,
        "minor10_order_histogram": histogram,
        "minors12": int(results["minors12"]),
        "minors12_nonzero": int(results["minors12_nonzero"]),
    }


def run_stage(stage: str) -> Any:
    """One independent unit of the run: an arc sweep, the limit stage, the germ replay or an X exclusion row."""
    if stage == "limits":
        return run_limits()
    if stage == "germ":
        return run_germ()
    if stage.startswith("x:"):
        return x_exclusion_row(stage[2:])
    return run_arc(stage)


def _on_arc(arcs: dict[str, tuple[str, ...]], name: str, germ: str) -> list[Any]:
    import sympy as sp

    r = sp.Symbol("r")
    values = {
        sp.Symbol(s): sp.sympify(x.replace("^", "**"), locals={"r": r}) for s, x in zip(SLICE, arcs[name], strict=True)
    }
    return [sp.expand(sp.sympify(g.replace("^", "**")).subs(values)) for g in germ.split(",")]


def check_arcs(arcs: dict[str, tuple[str, ...]] | None = None, germ: str = J_ISO) -> list[str]:
    """Exact membership of each arc in V(J0), independent of Singular: the in-Iso arcs vanish, the others do not."""
    chosen = ARCS if arcs is None else arcs
    out = []
    for name in IN_ISO:
        if any(_on_arc(chosen, name, germ)):
            out.append(f"{name}: J0 does not vanish on the arc")
    for name in OFF_ISO:
        if not any(_on_arc(chosen, name, germ)):
            out.append(f"{name}: J0 vanishes on the arc")
    return out


def x_exclusion_row(name: str) -> dict[str, Any]:
    """Generators of the X+ and X- closure ideals nonzero on one Iso arc, and generator 4 of map-xm-qi.sing."""
    import sympy as sp
    import weight_slice_fiber_relations as weight

    piece = weight.build_slice("N-")
    r = sp.Symbol("r")
    names: dict[str, Any] = {f"s{k + 1}": sp.Symbol(f"s{k + 1}") for k in range(9)}
    names["i"] = sp.I
    xm_line = ideal_line(_lines(XM_SOURCE))
    groups = re.split(r"\),\(", xm_line.strip()[1:-1])
    _require(len(groups) >= 4, "map-xm-qi.sing has fewer than four germ generators")
    values = {
        names[s]: sp.sympify(x.replace("^", "**"), locals={"r": r}) for s, x in zip(SLICE, ARCS[name], strict=True)
    }
    row: dict[str, Any] = {}
    for source in ("xp", "xm"):
        generators = weight.source_equations(piece, source)
        vals = [sp.expand(sp.sympify(g.replace("^", "**"), locals=names).subs(values)) for g in generators]
        row[f"{source}_generators"] = len(generators)
        row[f"{source}_nonzero_on_arc"] = sum(1 for v in vals if v != 0)
    gen4 = sp.sympify(groups[3].replace("^", "**"), locals=names)
    row["xm_line_generator4"] = str(sp.expand(gen4.subs(values)))
    return row


def build() -> dict[str, Any]:
    iso_lines, w8_lines = _lines(SOURCE), _lines(w8.SOURCE)
    stages = [*ARCS, "limits", "germ", *(f"x:{name}" for name in X_EXPECTED)]
    rows = parallel.ordered_map(run_stage, stages, min_items=2)
    by_stage = dict(zip(stages, rows, strict=True))
    return {
        "schema": SCHEMA,
        "inputs": {
            "producer_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "w8_producer_sha256": hashlib.sha256(Path(w8.__file__).read_bytes()).hexdigest(),
            "iso_source": str(SOURCE.relative_to(ROOT)),
            "iso_source_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
            "w8_source_sha256": hashlib.sha256(w8.SOURCE.read_bytes()).hexdigest(),
            "iso_selection_log_sha256": hashlib.sha256(SOURCE_LOG.read_bytes()).hexdigest(),
            "iso_relations_log_sha256": hashlib.sha256(RELATIONS_LOG.read_bytes()).hexdigest(),
            "w8_selection_log_sha256": hashlib.sha256(w8.SOURCE_LOG.read_bytes()).hexdigest(),
            "w8_relations_log_sha256": hashlib.sha256(w8.RELATIONS_LOG.read_bytes()).hexdigest(),
        },
        "germs": {"J_Iso": J_ISO, "J_W8": w8.J_W8},
        "identity": script_identity(iso_lines, w8_lines),
        "selection": selection_check(selection_of(SOURCE_LOG), selection_of(w8.SOURCE_LOG)),
        "germ_replay": by_stage["germ"],
        "slice": w8.slice_binding("\n".join(c_block_of(iso_lines))),
        "x_exclusion": {name: by_stage[f"x:{name}"] for name in X_EXPECTED},
        "arcs": {name: by_stage[name] for name in ARCS},
        "limits": by_stage["limits"],
    }


def verdicts(record: dict[str, Any]) -> list[str]:
    """The predictions of predictions.md, checked against a record; an empty list means every one held."""
    out: list[str] = []
    arcs = record["arcs"]
    if set(arcs) != set(ARCS):
        out.append(f"arcs: {sorted(arcs)}, expected {sorted(ARCS)}")
        return out
    germ = record["germ_replay"]
    if germ.get("line_in_j0") != [0] or germ.get("j0_in_line") != [0]:
        out.append(f"L1: line 226 and J0 do not reduce to zero both ways: {germ}")
    if germ.get("w8_in_j0") != [0] or not germ.get("j0_in_w8", [0])[0] or not germ.get("s8_in_w8", [0])[0]:
        out.append(f"L1 control: the W8 germ should lie in J0 and omit s8: {germ}")
    if germ.get("dim") != [5, 2]:
        out.append(f"L1: dimension and multiplicity of J0 are {germ.get('dim')}, expected 5 and 2")
    ident = record["identity"]
    if not ident["head_equal"] or ident["c_lines"] != 105 or ident["c_lines_equal"] != 105:
        out.append(f"L2: the Iso and W8 slice scripts differ: {ident}")
    binding = record["slice"]
    if binding != {"c_entries": 105, "c_entries_differ": 0, "tangent_rank": 6, "joint_rank": 15}:
        out.append(f"L2: binding {binding}, expected 105 entries equal and tangent 6 + normal 9 of rank 15")
    sel = record["selection"]
    if not sel["iso_in_w8"] or sel["extra"] != list(ISO_EXTRA) or len(sel["iso"]) != 17 or len(sel["w8"]) != 24:
        out.append(f"L3: selections {sel}")
    for name in ("iso-line", "iso-c"):
        row = arcs[name]
        if any(x != "0" for x in row["iso_on_arc"].values()):
            out.append(f"{name}: J0 does not vanish on the arc")
        if row["rank_at_0"] != 6 or row["rank_at_3_7"] != 10:
            out.append(f"{name}: ranks {row['rank_at_0']}, {row['rank_at_3_7']}, expected 6 and 10")
        if row["minors12_nonzero"] != 0:
            out.append(f"{name}: {row['minors12_nonzero']} principal 12 x 12 minors are nonzero")
    for name, pfaffian_order in (("iso-line", 2), ("iso-c", 4)):
        if arcs[name]["pfaffian10_order"] != pfaffian_order:
            out.append(f"{name}: ten-Pfaffian order {arcs[name]['pfaffian10_order']}, expected {pfaffian_order}")
    flip = arcs["iso-flip"]
    if flip["jw_on_arc"][2] == "0" or all(x == "0" for x in flip["iso_on_arc"].values()):
        out.append("iso-flip: the mutated arc stays in V(J0): the quadric should be nonzero")
    tangent = arcs["b-tangent"]
    if (
        any(x != "0" for x in tangent["iso_on_arc"].values())
        or tangent["rank_at_0"] != 6
        or tangent["rank_at_3_7"] != 8
        or tangent["minors10_zero"] != tangent["minors10"]
        or tangent["minors12_nonzero"] != 0
    ):
        out.append("b-tangent: the tangent line of b should lie in V(J0) at rank 8, every 10 x 10 minor zero")
    wa = arcs["w8-a"]
    if wa["iso_on_arc"]["s8"] == "0" or any(x != "0" for x in wa["jw_on_arc"]) or wa["rank_at_3_7"] != 10:
        out.append("w8-a: a W8 arc should satisfy J_W8 with s8 != 0 at rank 10")
    found = {(limit["arc"], limit["perturbed"]) for limit in record["limits"]}
    if found != set(LIMITS) or len(record["limits"]) != len(LIMITS):
        out.append(f"limits: entries {sorted(found)}, expected {sorted(LIMITS)}")
    for limit in record["limits"]:
        key = (limit["arc"], limit["perturbed"])
        if key not in LIMITS:
            continue
        order, on_k17, on_c30, on_c20 = LIMITS[key]
        label = f"limit {limit['arc']}{' perturbed' if limit['perturbed'] else ''}"
        degrees17 = [p[0] for p in limit["primes17"]]
        degrees24 = [p[0] for p in limit["primes24"]]
        if degrees17 != [23] or any(p[1] != 0 for p in limit["primes17"]):
            out.append(f"{label}: primes of K_Iso {limit['primes17']}, expected one of degree 23 with no linear form")
        if degrees24 != [20, 30] or limit["relations24"] != W8_RELATION_LINES or limit["relations17"] != RELATION_LINES:
            out.append(f"{label}: primes of K_W8 of degrees {degrees24}, expected 20 and 30")
        if order is not None and (limit["order17_selected"] != order or limit["order_all"] != order):
            out.append(f"{label}: orders {limit['order17_selected']}, {limit['order_all']}, expected {order}")
        if (limit["relations17_nonzero"] == 0) != on_k17:
            out.append(
                f"{label}: {limit['relations17_nonzero']} relations of K_Iso nonzero, on V(K_Iso) expected {on_k17}"
            )
        holding = {p[0] for p in limit["primes24"] if p[2] == 0}
        if on_c30 is not None and (30 in holding) != on_c30:
            out.append(f"{label}: on the primes of degrees {sorted(holding)} of K_W8, degree 30 expected {on_c30}")
        if on_c20 is not None and (20 in holding) != on_c20:
            out.append(f"{label}: on the primes of degrees {sorted(holding)} of K_W8, degree 20 expected {on_c20}")
        if key in SHARED_EXACT:
            if limit["shared_mismatch"] != 0:
                out.append(f"{label}: {limit['shared_mismatch']} of the 17 shared coordinates differ from the 24-limit")
            if limit["order17_selected"] != limit["order24_selected"]:
                out.append(f"{label}: orders {limit['order17_selected']} and {limit['order24_selected']} differ")
            if limit["relations24_nonzero"] != 0:
                out.append(f"{label}: {limit['relations24_nonzero']} relations of K_W8 nonzero at the 24-limit")
            if key == ("iso-line", False):
                needed = {1, 2, 3, 16, 17}
                if not needed <= set(limit["zero_positions17"]) or limit["limit_nonzero17"] > 12:
                    out.append(
                        f"{label}: zero coordinates {limit['zero_positions17']}, expected 1, 2, 3, 16, 17 among them"
                    )
    x = record["x_exclusion"]
    for name, value in X_EXPECTED.items():
        row = x.get(name, {})
        if (
            row.get("xm_line_generator4") != value
            or not row.get("xp_nonzero_on_arc")
            or not row.get("xm_nonzero_on_arc")
        ):
            out.append(
                f"L10: {name}: X exclusion row {row}, expected generator 4 = {value} and nonzero X+ and X- generators"
            )
    return out


def self_test() -> list[str]:
    """Each check rejects its mutant: the retained record passes; mutated arcs, germs, scripts and records fail."""
    problems: list[str] = []
    record = json.loads(RECORD.read_text(encoding="utf-8"))
    if verdicts(record):
        problems.append(f"the retained record fails: {verdicts(record)}")
    if not record.get("predictions_held"):
        problems.append("the retained record does not carry predictions_held")
    if check_arcs():
        problems.append(f"the arcs fail their own membership check: {check_arcs()}")
    # mutants of the computation: an arc, a germ, a script identity and a selection
    flipped = dict(ARCS, **{"iso-line": ARCS["iso-flip"]})
    if not check_arcs(flipped):
        problems.append("iso-line with s9 reversed still lies in V(J0)")
    moved = dict(ARCS, **{"iso-c": ("r", "(3/2)*r-11*r^2", "r^2", "0", "3*r^2", "-5*r-(7/4)*r^2", "0", "0", "5*r^2")})
    if not check_arcs(moved):
        problems.append("iso-c with a moved s6 coefficient still lies in V(J0)")
    if not check_arcs(germ=J_ISO.replace("+4*s1*s9", "-4*s1*s9")):
        problems.append("a germ with a reversed s1 s9 term still holds on the arcs")
    if not check_arcs(dict(ARCS, **{"w8-a": ARCS["iso-line"]})):
        problems.append("a W8 arc with s8 = 0 still passes as off Iso")
    iso_lines, w8_lines = _lines(SOURCE), _lines(w8.SOURCE)
    base = script_identity(iso_lines, w8_lines)
    if base != {"head_lines": 149, "head_equal": True, "c_lines": 105, "c_lines_equal": 105}:
        problems.append(f"the retained scripts disagree: {base}")
    tampered = list(iso_lines)
    tampered[10] = tampered[10] + " "
    if script_identity(tampered, w8_lines)["head_equal"]:
        problems.append("a changed byte in line 11 of the Iso script passes the identity")
    first_c = next(k for k, line in enumerate(iso_lines) if line.startswith("C["))
    tampered = list(iso_lines)
    tampered[first_c] = tampered[first_c].replace("=", "=s9+", 1)
    if script_identity(tampered, w8_lines)["c_lines_equal"] != 104:
        problems.append("a changed C line passes the identity")
    sel = selection_check(selection_of(SOURCE_LOG), selection_of(w8.SOURCE_LOG))
    shifted = selection_check([*sel["iso"][:-1], 127], sel["w8"])
    if shifted["iso_in_w8"]:
        problems.append("an Iso selection with a foreign Pfaffian passes the inclusion")
    try:
        ideal_line([*iso_lines, iso_lines[225]])
        problems.append("two germ ideal lines pass")
    except SystemExit:
        pass
    if f"ideal J0={J_ISO};" not in germ_script():
        problems.append("the germ script does not carry J0")
    mutations = (
        lambda r: r["arcs"]["iso-c"].update(rank_at_3_7=8),
        lambda r: r["arcs"]["iso-line"].update(pfaffian10_order=4),
        lambda r: r["arcs"]["iso-c"].update(minors12_nonzero=1),
        lambda r: r["arcs"]["b-tangent"].update(rank_at_3_7=10),
        lambda r: r["arcs"]["w8-a"].update(iso_on_arc=dict.fromkeys(w8.J_ISO.split(","), "0")),
        lambda r: r["arcs"]["b-tangent"].update(minors10_zero=r["arcs"]["b-tangent"]["minors10"] - 1),
        lambda r: r["limits"][1]["primes24"][0].__setitem__(2, 0),
        lambda r: r["limits"][0].update(relations17_nonzero=3),
        lambda r: r["limits"][1]["primes24"][1].__setitem__(2, 5),
        lambda r: r["limits"][0]["primes17"].append([20, 0, 0]),
        lambda r: r["limits"][0].update(shared_mismatch=1),
        lambda r: r["limits"].pop(),
        lambda r: r["limits"][2].update(relations17_nonzero=0),
        lambda r: r["limits"][4].update(relations17_nonzero=0),
        lambda r: r["germ_replay"].update(line_in_j0=[1]),
        lambda r: r["germ_replay"].update(j0_in_w8=[0]),
        lambda r: r["slice"].update(joint_rank=14),
        lambda r: r["identity"].update(head_equal=False),
        lambda r: r["selection"].update(extra=[28]),
        lambda r: r["x_exclusion"]["iso-line"].update(xm_line_generator4="0"),
        lambda r: r["x_exclusion"]["iso-c"].update(xp_nonzero_on_arc=0),
    )
    for number, mutate in enumerate(mutations):
        mutant = json.loads(json.dumps(record))
        mutate(mutant)
        if not verdicts(mutant):
            problems.append(f"record mutant {number} passes")
    lines = c_block_of(iso_lines)
    first = w8.C_ENTRY.match(lines[0])
    if first is None:
        raise SystemExit("unreadable first C line")
    lines[0] = lines[0].replace(first.group(3), f"({first.group(3)})+s9", 1)
    if w8.slice_binding("\n".join(lines))["c_entries_differ"] != 1:
        problems.append("a C line moved by + s9 still matches the frame")
    unmirrored = c_block_of(iso_lines)
    unmirrored[0] = unmirrored[0].replace("=-C[", "=C[", 1)
    try:
        w8.slice_binding("\n".join(unmirrored))
        problems.append("a C line without its skew mirror passes")
    except SystemExit:
        pass
    return problems


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument(
        "--out", nargs="?", const=str(RECORD), metavar="PATH", help="write the record (default result.json)"
    )
    mode.add_argument("--check", action="store_true", help="recompute and compare with result.json")
    mode.add_argument("--self-test", action="store_true", help="each verdict rejects its mutant; no Singular")
    a = ap.parse_args()
    if a.self_test:
        problems = self_test()
        print("iso_nm_real_limits self-test:", "PASS" if not problems else f"FAIL {problems}")
        return 0 if not problems else 1
    record = build()
    failed = [*verdicts(record), *check_arcs()]
    record["predictions_held"] = not failed
    record["failed_predictions"] = failed
    text = json.dumps(record, indent=2, sort_keys=True) + "\n"
    if a.check:
        same = RECORD.read_text(encoding="utf-8") == text
        print(
            "iso_nm_real_limits:",
            "record reproduced" if same else "record differs",
            "; predictions held" if not failed else f"; failed {failed}",
        )
        return 0 if same and not failed else 1
    if a.out is None:
        ap.error("pass --out, --check or --self-test")
    target = Path(a.out)
    if failed:
        # a failed prediction is a finding: the record is written beside the target for inspection, and the run fails
        target.with_suffix(".failed.json").write_text(text, encoding="utf-8")
        print("iso_nm_real_limits: predictions failed:", failed)
        return 1
    target.write_text(text, encoding="utf-8")
    print("iso_nm_real_limits: wrote", target.name, "; predictions held")
    return 0


if __name__ == "__main__":
    sys.exit(main())
