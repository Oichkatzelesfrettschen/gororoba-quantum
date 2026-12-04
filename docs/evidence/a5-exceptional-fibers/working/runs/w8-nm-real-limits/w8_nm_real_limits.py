"""Real arcs of W8 into the N- basepoint on the weight slice: three controls and three rejecting arcs (MATH-309).

The weight slice of A5-421 at the N- basepoint is z_0 + sum_k s_k n_k, s in C^9, with the 15 x 15 skew matrix C(s)
of the retained Iso and W8 slice-map scripts (the C block of map-wm-qi.sing in ../w8-induced-slice-map/, bound here
by sha256). On it the W8 closure germ is J_W8 = (s4, s7, s5^2 + 4 s1 s9 + 4 s2 s8 + 4 s3 s6) and the Iso closure germ
is J_W8 + (s8) (A5-731, A5-733), so s8 measures the distance from Iso on the W8 germ.

For each arc s(r) the producer reports: the generators of J_W8 that stay nonzero on the arc, the Iso generators on the
arc, the rank of C at r = 0 and at r = 3/7, the 3,003 principal 10 x 10 minors of C(s(r)) (each the square of a
ten-Pfaffian) with the count that vanish identically and the histogram of their first nonzero orders in r, and the
count of principal 12 x 12 minors that are not identically zero. A ten-Pfaffian has half the order of its minor.

Arcs (coordinates s1..s9):
- `a`: the line r (1, 2, 3, 0, 5, 7, 0, 11, -197/4), inside V(J_W8) with s8 = 11 r.
- `b`: r (1, 2, 0, 0, 0, 3, 0, 0, 0) + r^3 (0, ..., 0, 5, -10), inside V(J_W8) with s8 = 5 r^3; its tangent lies in
  span(s1, s2, s6), where the first-order kernel block of C has rank at most 2.
- `b-flip`: arc b with s9 reversed, a rejecting control that leaves V(J_W8).
- `iso`: the line r (1, 2, 3, 0, 5, 7, 0, 0, -109/4), inside the Iso germ, a rejecting control for the Iso residual.
- `b-tangent`: the tangent line of arc b alone, r (1, 2, 0, 0, 0, 3, 0, 0, 0), which lies in V(J_W8) at nullity 12.
- `c`: (r, 3/2 r - 11 r^2, r^2, 0, 3 r^2, -5 r - 51/4 r^2 + 77 r^3, 0, 7 r^3, 5 r^2), inside V(J_W8) with
  s8 = 7 r^3; its tangent also lies in span(s1, s2, s6), and its limit lies on C_30 alone (the arc of the agy Neon
  review of PR 1133).

For arcs a, b, c and b-flip, and for arc a with its limit moved, one Singular run takes the leading coefficients of the
24 selected Pfaffians of the Schur form W (the generators G of map-wm-qi.log) and evaluates there the 144 relations of K
(relations-wm-qi.log) and the generators of the two minimal primes of K, computed once: the limit of an arc in W8 lies
on V_+(K), the limit of a on C_20 alone, that of b on C_20 n C_30 and that of c on C_30 alone, and the two mutants
leave V_+(K).

The record also binds the C block to the weight-slice frame of weight_slice_fiber_relations.build_slice("N-") entry by
entry, and checks that the orbit tangent space at z_0 and the nine normal vectors span C^15 (the slice is transverse).

The coordinates s are complex coordinates of real A_5 elements (A5-411: the doubly pure real locus is all of C^15),
so every arc here is a real arc in the physical coordinates (Re z, Im z); the factor i in C(s) is not an obstruction.

Run from the repository root with Singular 4.4 on PATH:
    "$PYTHON" docs/evidence/a5-exceptional-fibers/working/runs/w8-nm-real-limits/w8_nm_real_limits.py [--check]
Without a flag it writes result.json after every prediction holds; --check recomputes and exits 1 when the record
differs or a prediction fails; --self-test checks that each verdict rejects its mutant, without Singular.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[5]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))

import parallel  # noqa: E402

sys.path.insert(0, str(ROOT / "docs" / "evidence" / "a5-kernel-attachments"))

RECORD = HERE / "result.json"
SCHEMA = "gororoba.a5.w8-nm-real-limits/1"
SOURCE = HERE.parent / "w8-induced-slice-map" / "map-wm-qi.sing"
SOURCE_LOG = HERE.parent / "w8-induced-slice-map" / "map-wm-qi.log"
RELATIONS_LOG = HERE.parent / "w8-induced-slice-map" / "relations-wm-qi.log"
# (arc, add 1 to the first limit coordinate): the limit-point test of the selected generators against K, with the
# expected (order of the selected generators, limit on V(K), degrees of the primes of K that hold the limit)
LIMITS: dict[tuple[str, bool], tuple[int, bool, frozenset[int] | None]] = {
    ("a", False): (2, True, frozenset({20})),
    ("b", False): (4, True, frozenset({20, 30})),
    ("c", False): (4, True, frozenset({30})),
    ("b-flip", False): (4, False, None),
    ("a", True): (2, False, None),
}
TIMEOUT_SECONDS = 1800
SLICE = ("s1", "s2", "s3", "s4", "s5", "s6", "s7", "s8", "s9")
ARCS: dict[str, tuple[str, ...]] = {
    "a": ("r", "2*r", "3*r", "0", "5*r", "7*r", "0", "11*r", "(-197/4)*r"),
    "b": ("r", "2*r", "0", "0", "0", "3*r", "0", "5*r^3", "-10*r^3"),
    "b-flip": ("r", "2*r", "0", "0", "0", "3*r", "0", "5*r^3", "10*r^3"),
    "iso": ("r", "2*r", "3*r", "0", "5*r", "7*r", "0", "0", "(-109/4)*r"),
    "b-tangent": ("r", "2*r", "0", "0", "0", "3*r", "0", "0", "0"),
    "c": ("r", "(3/2)*r-11*r^2", "r^2", "0", "3*r^2", "-5*r-(51/4)*r^2+77*r^3", "0", "7*r^3", "5*r^2"),
}
C_MIRROR = re.compile(r"; C\[(\d+),(\d+)\]=-C\[(\d+),(\d+)\];$")
C_ENTRY = re.compile(r"^C\[(\d+),(\d+)\]=(.*?); C\[")
J_W8 = "s4,s7,s5^2+4*s1*s9+4*s2*s8+4*s3*s6"
J_ISO = J_W8 + ",s8"
HISTOGRAM = 40
RESULT = re.compile(r"^RESULT (\S+) (.*)$")


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(message)


def c_block() -> str:
    """The C(s) assignments of the retained W8 slice-map script, in its order."""
    lines = [line for line in SOURCE.read_text(encoding="utf-8").splitlines() if line.startswith("C[")]
    _require(len(lines) == 105, f"{SOURCE.name}: {len(lines)} C lines, expected 105 (the upper triangle of 15 x 15)")
    return "\n".join(lines)


def script(arc: tuple[str, ...]) -> str:
    image = ",".join((*arc, "r"))
    minors = "".join(
        (
            "int k1;int k2;int k3;int k4;int k5;int k6;int k7;int k8;int k9;int k10;int k11;int k12;",
            "intvec v; poly D; int z10=0; int n10=0; int lo=-1; int ld;",
            f"intvec h=0:{HISTOGRAM + 1};",
            "proc lowdeg(poly f){ int k=0; while(jet(f,k)==0){k++;} return(k); }",
            "for(k1=1;k1<=6;k1++){for(k2=k1+1;k2<=7;k2++){for(k3=k2+1;k3<=8;k3++){for(k4=k3+1;k4<=9;k4++){",
            "for(k5=k4+1;k5<=10;k5++){for(k6=k5+1;k6<=11;k6++){for(k7=k6+1;k7<=12;k7++){for(k8=k7+1;k8<=13;k8++){",
            "for(k9=k8+1;k9<=14;k9++){for(k10=k9+1;k10<=15;k10++){",
            " v=k1,k2,k3,k4,k5,k6,k7,k8,k9,k10; D=det(submat(Ca,v,v)); n10++;",
            " if(D==0){z10++;} else { ld=lowdeg(D); if(lo<0 or ld<lo){lo=ld;}",
            f" if(ld<={HISTOGRAM}){{h[ld+1]=h[ld+1]+1;}} else {{h[{HISTOGRAM + 1}]=h[{HISTOGRAM + 1}]+1;}} }}",
            "}}}}}}}}}}",
            "int n12=0; int nz12=0;",
            "for(k1=1;k1<=4;k1++){for(k2=k1+1;k2<=5;k2++){for(k3=k2+1;k3<=6;k3++){for(k4=k3+1;k4<=7;k4++){",
            "for(k5=k4+1;k5<=8;k5++){for(k6=k5+1;k6<=9;k6++){for(k7=k6+1;k7<=10;k7++){for(k8=k7+1;k8<=11;k8++){",
            "for(k9=k8+1;k9<=12;k9++){for(k10=k9+1;k10<=13;k10++){for(k11=k10+1;k11<=14;k11++){",
            "for(k12=k11+1;k12<=15;k12++){",
            " v=k1,k2,k3,k4,k5,k6,k7,k8,k9,k10,k11,k12; n12++; if(det(submat(Ca,v,v))!=0){nz12++;}",
            "}}}}}}}}}}}}",
        )
    )
    return "\n".join(
        (
            'LIB "matrix.lib";',
            f"ring R=(0,i),({','.join(SLICE)},r),dp; minpoly=i^2+1;",
            "matrix C[15][15];",
            c_block(),
            f"ideal JW={J_W8}; ideal JI={J_ISO};",
            f"map phi=R,{image};",
            "matrix Ca=phi(C); ideal ja=phi(JW); ideal ji=phi(JI); int q;",
            'for(q=1;q<=ncols(ja);q++){ print("RESULT jw_"+string(q)+" "+string(ja[q])); }',
            'for(q=1;q<=ncols(ji);q++){ print("RESULT iso_"+string(q)+" "+string(ji[q])); }',
            "map at0=R,0,0,0,0,0,0,0,0,0,0; map at1=R,0,0,0,0,0,0,0,0,0,3/7;",
            'print("RESULT rank_at_0 "+string(rank(at0(Ca)))); print("RESULT rank_at_3_7 "+string(rank(at1(Ca))));',
            minors,
            'print("RESULT minors10 "+string(n10)); print("RESULT minors10_zero "+string(z10));',
            'print("RESULT minor10_order_min "+string(lo)); print("RESULT minor10_orders "+string(h));',
            'print("RESULT minors12 "+string(n12)); print("RESULT minors12_nonzero "+string(nz12));',
            "quit;",
        )
    )


def slice_binding(c_text: str | None = None) -> dict[str, int]:
    """The C block against the weight-slice frame, and the transversality of the slice.

    Each assignment C[a,b] of the retained script must equal entry (a, b) of C(z_0 + sum_k s_k n_k) = sum_j z_j C_j,
    with z_0, the normal vectors n_k and the basis C_j of weight_slice_fiber_relations.build_slice("N-"); and the
    orbit tangent space at z_0 under G_2(C) x C^* (g_2 and the scaling, the group of A5-415's local product)
    together with the nine normal vectors must span C^15.
    """
    import sympy as sp
    import weight_slice_fiber_relations as weight

    piece = weight.build_slice("N-")
    s = sp.symbols("s1:10")
    z = piece.z0 + sum((s[k] * piece.normal[k][1] for k in range(9)), sp.zeros(15, 1))
    frame = sum((z[j] * piece.c_basis[j] for j in range(15)), sp.zeros(15))
    names: dict[str, Any] = {f"s{k + 1}": s[k] for k in range(9)}
    names["i"] = sp.I
    entries = differ = 0
    pairs: set[tuple[int, int]] = set()
    for line in (c_text if c_text is not None else c_block()).splitlines():
        found = C_ENTRY.match(line)
        mirror = C_MIRROR.search(line)
        if found is None or mirror is None:
            raise SystemExit(f"unreadable C line {line[:60]}")
        a, b = int(found.group(1)) - 1, int(found.group(2)) - 1
        _require(a < b, f"C[{a + 1},{b + 1}] is not above the diagonal")
        _require(
            mirror.groups() == (found.group(2), found.group(1), found.group(1), found.group(2)),
            f"C[{a + 1},{b + 1}] lacks its skew mirror",
        )
        pairs.add((a, b))
        entries += 1
        if sp.expand(sp.sympify(found.group(3).replace("^", "**"), locals=names) - frame[a, b]) != 0:
            differ += 1
    phase = weight._phase_matrix()
    derivations = range(len(weight.independent.DERS))
    generators = [phase * weight._derivation_matrix(k) * phase.inv() for k in derivations]
    generators += [sp.eye(15)]
    tangent = sp.Matrix.hstack(*sp.Matrix.hstack(*[g * piece.z0 for g in generators]).columnspace())
    joint = sp.Matrix.hstack(tangent, *[vector for _, vector in piece.normal]).rank()
    _require(len(pairs) == entries == 105, f"{len(pairs)} distinct pairs among {entries} C lines, expected 105")
    return {"c_entries": entries, "c_entries_differ": differ, "tangent_rank": tangent.shape[1], "joint_rank": joint}


def limit_label(item: tuple[str, bool]) -> str:
    name, perturb = item
    return name.replace("-", "") + ("p" if perturb else "")


def limit_script(items: list[tuple[str, bool]]) -> str:
    """Leading coefficients of the 24 selected Pfaffians of W along each arc, tested on K and on its minimal primes.

    W, the frame and the Pfaffian enumeration are the first 149 lines of map-wm-qi.sing; the selection is its log's
    `selected` line; the relations are the RELATION lines of relations-wm-qi.log, each term i,j:c meaning c y_i y_j.
    The minimal primes of K are computed once and evaluated at every limit.
    """
    head = "\n".join(SOURCE.read_text(encoding="utf-8").splitlines()[:149])
    _require(
        head.rstrip().endswith("matrix W=dB*Dm+transpose(X)*aB*X;"), "map-wm-qi.sing no longer builds W at line 149"
    )
    selected = [
        line for line in SOURCE_LOG.read_text(encoding="utf-8").splitlines() if line.startswith("RESULT selected ")
    ]
    _require(len(selected) == 1, "map-wm-qi.log: no single selected line")
    selection = selected[0].removeprefix("RESULT selected ").strip()
    _require(len(selection.split(",")) == 24, "the selection does not have 24 generators")
    relations = []
    for line in RELATIONS_LOG.read_text(encoding="utf-8").splitlines():
        if line.startswith("RELATION "):
            terms = []
            for term in line.removeprefix("RELATION ").split():
                pair, coefficient = term.split(":")
                first, second = pair.split(",")
                terms.append(f"({coefficient})*y({first})*y({second})")
            relations.append("+".join(terms))
    _require(len(relations) == 144, f"relations-wm-qi.log holds {len(relations)} relations, expected 144")
    per_arc = []
    for item in items:
        name, _ = item
        tag = limit_label(item)
        image = ",".join(x.replace("r", "t") for x in ARCS[name])
        per_arc += [
            f"map phi_{tag}=r,{image},0; ideal P_{tag}=phi_{tag}(PF);",
            f"int nu_{tag}=-1; int nuall_{tag}=-1;",
            f"for(j=1;j<=size(sel);j++){{ if(P_{tag}[sel[j]]!=0){{ if(nu_{tag}<0 or lowdeg(P_{tag}[sel[j]])<nu_{tag})"
            f"{{nu_{tag}=lowdeg(P_{tag}[sel[j]]);}} }} }}",
            f"for(j=1;j<=126;j++){{ if(P_{tag}[j]!=0){{ if(nuall_{tag}<0 or lowdeg(P_{tag}[j])<nuall_{tag})"
            f"{{nuall_{tag}=lowdeg(P_{tag}[j]);}} }} }}",
            f'print("RESULT {tag}_order_selected "+string(nu_{tag}));',
            f'print("RESULT {tag}_order_all "+string(nuall_{tag}));',
            f"ideal yl_{tag}; for(j=1;j<=size(sel);j++){{ yl_{tag}[j]=subst(jet(P_{tag}[sel[j]],nu_{tag})"
            f"-jet(P_{tag}[sel[j]],nu_{tag}-1),t,1); }}",
            f"int nz_{tag}=0; for(j=1;j<=size(sel);j++){{ if(yl_{tag}[j]!=0){{nz_{tag}++;}} }}",
            f'print("RESULT {tag}_limit_nonzero "+string(nz_{tag}));',
        ]
    evaluations = []
    for item in items:
        tag = limit_label(item)
        shift = f"y_{tag}[1]=y_{tag}[1]+1;" if item[1] else ""
        evaluations += [
            f"ideal y_{tag}=imap(A,yl_{tag}); {shift} map at_{tag}=Y,0,y_{tag}[1..24];",
            f'print("RESULT {tag}_relations_nonzero_at_limit "+string(size(simplify(at_{tag}(K),2))));',
            "for(q=1;q<=size(Lp);q++){ ideal Pq=std(Lp[q]);",
            f' print("RESULT {tag}_prime_"+string(q)+" "+string(mult(Pq))+","+string(size(jet(Pq,1)))',
            f' +","+string(size(simplify(at_{tag}(Pq),2)))); }}',
        ]
    return "\n".join(
        (
            head,
            "proc pf4(matrix A,int a,int b,int c,int d){ return(A[a,b]*A[c,d]-A[a,c]*A[b,d]+A[a,d]*A[b,c]); }",
            "ideal PF; int a; int b; int c; int d; int n=0;",
            "for(a=1;a<=6;a++){for(b=a+1;b<=7;b++){for(c=b+1;c<=8;c++){for(d=c+1;d<=9;d++){",
            " n++; PF[n]=pf4(W,a,b,c,d); }}}}",
            f"intvec sel={selection};",
            "ring A=(0,i),(t),dp; minpoly=i^2+1;",
            "proc lowdeg(poly f){ int k=0; while(jet(f,k)==0){k++;} return(k); }",
            "int j;",
            *per_arc,
            "ring Y=(0,i),(t,y(1..24)),dp; minpoly=i^2+1;",
            "ideal K=" + ",".join(relations) + ";",
            'print("RESULT relations "+string(ncols(K)));',
            'LIB "primdec.lib"; list Lp=minAssGTZ(K); int q; print("RESULT primes "+string(size(Lp)));',
            *evaluations,
            "quit;",
        )
    )


def _singular(text: str, label: str) -> dict[str, str]:
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / f"{label}.sing"
        path.write_text(text, encoding="utf-8")
        done = subprocess.run(
            ["Singular", "-q", "--no-rc", str(path)],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=TIMEOUT_SECONDS,
            check=False,
        )
    _require(done.returncode == 0, f"{label}: Singular exit {done.returncode}: {done.stderr[-400:]}")
    _require("error" not in done.stdout, f"{label}: Singular reported an error: {done.stdout[-400:]}")
    results: dict[str, str] = {}
    for line in done.stdout.splitlines():
        found = RESULT.match(line)
        if found:
            results[found.group(1)] = found.group(2)
    return results


def run_limits() -> list[dict[str, Any]]:
    items = list(LIMITS)
    results = _singular(limit_script(items), "limits")
    out = []
    for item in items:
        tag = limit_label(item)
        out.append(
            {
                "arc": item[0],
                "perturbed": item[1],
                "order_selected": int(results[f"{tag}_order_selected"]),
                "order_all": int(results[f"{tag}_order_all"]),
                "limit_nonzero": int(results[f"{tag}_limit_nonzero"]),
                "relations": int(results["relations"]),
                "relations_nonzero_at_limit": int(results[f"{tag}_relations_nonzero_at_limit"]),
                # (degree, linear forms in the reduced basis, generators nonzero at the limit) of each prime of K
                "primes": sorted(
                    [int(x) for x in results[f"{tag}_prime_{q}"].split(",")]
                    for q in range(1, int(results["primes"]) + 1)
                ),
            }
        )
    return out


def run_arc(name: str) -> dict[str, Any]:
    results = _singular(script(ARCS[name]), name)
    orders = [int(x) for x in results["minor10_orders"].split(",")]
    histogram = {str(k): n for k, n in enumerate(orders[:HISTOGRAM]) if n}
    if orders[HISTOGRAM]:
        histogram[f">{HISTOGRAM - 1}"] = orders[HISTOGRAM]
    low = int(results["minor10_order_min"])
    return {
        "coordinates": dict(zip(SLICE, ARCS[name], strict=True)),
        "jw_on_arc": [results[f"jw_{q}"] for q in range(1, 4)],
        "iso_on_arc": [results[f"iso_{q}"] for q in range(1, 5)],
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


def build() -> dict[str, Any]:
    names = list(ARCS)
    rows = parallel.ordered_map(run_arc, names, min_items=2)
    limits = run_limits()
    return {
        "limits": limits,
        "schema": SCHEMA,
        "inputs": {
            "producer_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "c_source": str(SOURCE.relative_to(ROOT)),
            "c_source_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
            "selection_log_sha256": hashlib.sha256(SOURCE_LOG.read_bytes()).hexdigest(),
            "relations_log_sha256": hashlib.sha256(RELATIONS_LOG.read_bytes()).hexdigest(),
        },
        "germs": {"J_W8": J_W8, "J_Iso": J_ISO},
        "slice": slice_binding(),
        "arcs": dict(zip(names, rows, strict=True)),
    }


def verdicts(record: dict[str, Any]) -> list[str]:
    """The predictions of predictions.md, checked against a record; an empty list means every one held."""
    out: list[str] = []
    arcs = record["arcs"]
    for name, order in (("a", 2), ("b", 4), ("c", 4)):
        row = arcs[name]
        if any(x != "0" for x in row["jw_on_arc"]):
            out.append(f"{name}: J_W8 does not vanish on the arc")
        if row["iso_on_arc"][3] == "0":
            out.append(f"{name}: the Iso residual s8 vanishes on the arc")
        if row["rank_at_0"] != 6 or row["rank_at_3_7"] != 10:
            out.append(f"{name}: ranks {row['rank_at_0']}, {row['rank_at_3_7']}, expected 6 and 10")
        if row["pfaffian10_order"] != order:
            out.append(f"{name}: ten-Pfaffian order {row['pfaffian10_order']}, expected {order}")
        if row["minors12_nonzero"] != 0:
            out.append(f"{name}: {row['minors12_nonzero']} principal 12 x 12 minors are nonzero")
    binding = record["slice"]
    if binding != {"c_entries": 105, "c_entries_differ": 0, "tangent_rank": 6, "joint_rank": 15}:
        out.append(f"slice: binding {binding}, expected 105 entries equal and tangent 6 + normal 9 of rank 15")
    tangent = arcs["b-tangent"]
    if any(x != "0" for x in tangent["jw_on_arc"]) or tangent["rank_at_3_7"] != 8 or tangent["minors12_nonzero"] != 0:
        out.append("b-tangent: the tangent line of b should lie in V(J_W8) with rank 8 (nullity 12)")
    found = {(limit["arc"], limit["perturbed"]) for limit in record["limits"]}
    if found != set(LIMITS) or len(record["limits"]) != len(LIMITS):
        out.append(f"limits: entries {sorted(found)}, expected {sorted(LIMITS)}")
    for limit in record["limits"]:
        key = (limit["arc"], limit["perturbed"])
        if key not in LIMITS:
            continue
        order, on_k, holding_expected = LIMITS[key]
        label = f"limit {limit['arc']}{' perturbed' if limit['perturbed'] else ''}"
        degrees = [p[0] for p in limit["primes"]]
        if degrees != [20, 30]:
            out.append(f"{label}: minimal primes of degrees {degrees}, expected 20 and 30")
        holding = {p[0] for p in limit["primes"] if p[2] == 0}
        if holding_expected is not None and holding != holding_expected:
            out.append(f"{label}: on the primes of degrees {sorted(holding)}")
        if limit["order_selected"] != order or limit["order_all"] != order or limit["relations"] != 144:
            out.append(f"{label}: orders {limit['order_selected']}, {limit['order_all']}, expected {order}")
        if (limit["relations_nonzero_at_limit"] == 0) != on_k:
            out.append(f"{label}: {limit['relations_nonzero_at_limit']} relations nonzero, on V(K) expected {on_k}")
    flip = arcs["b-flip"]
    if all(x == "0" for x in flip["jw_on_arc"]) or flip["minors12_nonzero"] == 0:
        out.append("b-flip: the mutated arc stays in V(J_W8) or keeps rank 10")
    iso = arcs["iso"]
    if any(x != "0" for x in iso["iso_on_arc"]) or iso["rank_at_3_7"] != 10:
        out.append("iso: the Iso control leaves the Iso germ or the rank-10 locus")
    return out


def self_test() -> list[str]:
    """Each check rejects its mutant: the retained record passes; seven mutated records and two C lines fail."""
    problems: list[str] = []
    record = json.loads(RECORD.read_text(encoding="utf-8"))
    if verdicts(record):
        problems.append(f"the retained record fails: {verdicts(record)}")
    mutants = (
        ("b", "pfaffian10_order", 2),
        ("a", "minors12_nonzero", 1),
        ("iso", "rank_at_3_7", 12),
        ("b-tangent", "rank_at_3_7", 10),
    )
    limit_mutant = json.loads(json.dumps(record))
    limit_mutant["limits"][0]["relations_nonzero_at_limit"] = 3
    if not verdicts(limit_mutant):
        problems.append("a limit of arc a off V(K) passes")
    component_mutant = json.loads(json.dumps(record))
    component_mutant["limits"][1]["primes"][1][2] = 5
    if not verdicts(component_mutant):
        problems.append("a limit of arc b off the degree-30 prime passes")
    empty = json.loads(json.dumps(record))
    empty["limits"] = []
    if not verdicts(empty):
        problems.append("a record without limits passes")
    for name, key, value in mutants:
        mutant = json.loads(json.dumps(record))
        mutant["arcs"][name][key] = value
        if not verdicts(mutant):
            problems.append(f"mutant {name}.{key} = {value} passes")
    lines = c_block().splitlines()
    first = C_ENTRY.match(lines[0])
    if first is None:
        raise SystemExit("unreadable first C line")
    lines[0] = lines[0].replace(first.group(3), f"({first.group(3)})+s9", 1)
    if slice_binding("\n".join(lines))["c_entries_differ"] != 1:
        problems.append("a C line moved by + s9 still matches the frame")
    unmirrored = c_block().splitlines()
    unmirrored[0] = unmirrored[0].replace("=-C[", "=C[", 1)
    try:
        slice_binding("\n".join(unmirrored))
        problems.append("a C line without its skew mirror passes")
    except SystemExit:
        pass
    return problems


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="recompute and compare with result.json")
    mode.add_argument("--self-test", action="store_true", help="each verdict rejects its mutant; no Singular")
    a = ap.parse_args()
    if a.self_test:
        problems = self_test()
        print("w8_nm_real_limits self-test:", "PASS" if not problems else f"FAIL {problems}")
        return 0 if not problems else 1
    record = build()
    failed = verdicts(record)
    record["predictions_held"] = not failed
    record["failed_predictions"] = failed
    text = json.dumps(record, indent=2, sort_keys=True) + "\n"
    if a.check:
        same = RECORD.read_text(encoding="utf-8") == text
        print(
            "w8_nm_real_limits:",
            "record reproduced" if same else "record differs",
            "; predictions held" if not failed else f"; failed {failed}",
        )
        return 0 if same and not failed else 1
    _require(not failed, f"predictions failed, record not written: {failed}")
    RECORD.write_text(text, encoding="utf-8")
    print("w8_nm_real_limits: wrote", RECORD.name, "; predictions held")
    return 0


if __name__ == "__main__":
    sys.exit(main())
