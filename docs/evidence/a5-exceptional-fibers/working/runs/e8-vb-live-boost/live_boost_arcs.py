"""Live-boost pilots for E8-bar -> VB: transversality of the boost direction and coupled arcs.

The boost u -> c u + s v, v -> s u + c v (c^2 - s^2 = 1) is the one direction of the VB orbit that G_2(C) x C^* does
not reach (A5-414), and the E8-bar pair is not boost-stable (A5-602, A5-607), so the product argument of A5-603 does not
carry the fiber of the retained slice (V(K2), A5-597) to the ambient one. This producer runs the first two steps of the
owner's order (live-boost-plan.md):

1. transversality at the retained basepoint z0 (w = 1), exact over Q: ranks of the G_2 x C^* tangent space, of it with
   the eight retained slice columns, and of both with the boost vector D z0;
2. coupled arcs: an arc p(x) of the retained germ (the generic and the special family of arcs_vb_qi.py at numeric
   parameter points, slowed to p(x^m)) is moved by the boost b(x) = 1 + a x^k, z(x) = g_b(x) p(x^m). The E8-bar closure
   is boost-invariant (A5-602), so z(x) is an arc of the closure through z0, and the limit of the 21 Schur entries of
   C(z(x)) on the retained pivot (pivot Pfaffian nonzero at z0, A5-738) is a point of the ambient fiber at z0. Each
   arc is one Singular run (through parallel.py); this script evaluates K2, P1 and P2 on the ten selected
   coordinates of the limit, the rank of the limit over the span of the fixed limits (a = 0), and the order at which
   the coupled entries first differ from the fixed ones.

K2 comes from the retained arcs-vb-qi.log (its 21 relations on 55 targets); P1 and P2 from one minAssGTZ run over Q(i)
(primes.log). --write writes live-boost-arcs.json, primes.log and live-boost-arcs.log; --check recomputes and compares
the JSON; both refuse a record whose controls fail (the fixed arcs reproduce A5-597, the fixed span has rank 10 and
two held-out fixed arcs do not raise it, the closure vanishes on every boosted arc and not on either control).
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from collections import Counter
from fractions import Fraction
from pathlib import Path
from typing import Any

import sympy

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE.parents[3]
BOOST = HERE.parent / "e8-vb-boost-family-p32029"
HEADER = EVIDENCE / "a5-char0-transfer" / "arcs-vb-qi.sing"
HEADER_LOG = HEADER.with_suffix(".log")
RESULT = HERE / "live-boost-arcs.json"
PRIMES_LOG = HERE / "primes.log"
ARCS_LOG = HERE / "live-boost-arcs.log"
sys.path.insert(0, str(BOOST))
sys.path.insert(0, str(EVIDENCE / "a5-strata-regularity"))
sys.path.insert(0, str(EVIDENCE.parents[1] / "gororoba_quantum"))

import boost_family as bf  # noqa: E402,F401  (puts the attachments directory on sys.path)
import verify_regularity_independent as independent  # noqa: E402

FIXED_POINTS = (
    (2, 3, 5, 7),
    (13, 4, 9, 6),
    (3, -2, 7, 11),
    (5, 1, -3, 2),
    (7, 6, 1, -4),
    (1, 5, 2, 3),
    (4, -3, 6, 5),
    (-2, 7, 3, 1),
    (6, 2, -5, 9),
    (9, -1, 4, -2),
    (11, 8, -7, 4),
    (-3, 9, 1, 8),
)
HELD_OUT = 2
COUPLED_POINTS = 3
SLOWINGS = (1, 2, 3)
EXPONENTS = (1, 2, 3, 5)
COUPLINGS = ("1", "-2/5")
FIXED_NU = {"generic": 2, "special": 4}
FAMILY = {"generic": 1, "special": 2}
# 1: the boost; 2: the scaling z -> b z (the Schur entries are homogeneous of degree 5, so the difference has order
# exactly k + m nu); 3: a G_2 unipotent exp(beta N), which preserves the pair (A5-414), so its difference has order
# at least k + m nu. 2 and 3 calibrate the threshold of the boost reading.
MODE = {"fixed": 1, "coupled": 1, "mutated_arc": 1, "non_boost": 1, "scaling": 2, "g2": 3}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def retained() -> dict[str, Any]:
    """Ring r, the closure ideal, the slice map, the selection and K2 from the retained Q(i) script and log."""
    text = HEADER.read_text(encoding="utf-8")
    log = HEADER_LOG.read_text(encoding="utf-8")
    ring_r = re.search(r"^ring r=.*$", text, re.MULTILINE)
    closure = re.search(r"^ideal Closure=.*$", text, re.MULTILINE)
    smap = re.search(r"^map sliceMap=r,(.*);$", text, re.MULTILINE)
    if ring_r is None or closure is None or smap is None:
        raise RuntimeError("the header lines changed")
    entries = smap.group(1).split(",")
    require(len(entries) == 15, "the slice map has 15 entries")
    selected = [int(v) for v in re.findall(r"^RESULT selected_\d+ (\d+)$", log, re.MULTILINE)]
    targets = re.findall(r"^RESULT target_\d+ (\S+)$", log, re.MULTILINE)
    rels = re.findall(r"^RESULT rel_\d+ (\S+)$", log, re.MULTILINE)
    require(len(selected) == 10 and len(targets) == 55 and len(rels) == 21, "the retained log changed")
    k2 = []
    for row in rels:
        terms = [f"({c})*{t}" for c, t in zip(row.split(";"), targets, strict=True) if c != "0"]
        k2.append("+".join(terms))
    return {
        "ring_r": ring_r.group(0) + "\nminpoly=I2+1;",
        "closure": closure.group(0),
        "entries": entries,
        "columns": [k for k, entry in enumerate(entries) if "+t" in entry],
        "selected": selected,
        "K2": k2,
    }


def basepoint(entries: list[str]) -> list[Fraction]:
    return [Fraction(re.sub(r"\+t\d", "", entry).strip("()") or "0") for entry in entries]


def transversality() -> dict[str, Any]:
    data = retained()
    z0 = basepoint(data["entries"])
    import boost_e8_vb_quadrics as bq

    task, _d, _c, _g = bq.moved_inputs((Fraction(1), Fraction(0)))
    require([Fraction(v) for v in task.row["boundary_point"]] == z0, "the header basepoint differs from boost_family's")
    tangent = independent.h_tangent(z0)
    group, boost = tangent[:15], tangent[15]
    slice_basis = [[Fraction(int(i == c)) for i in range(15)] for c in data["columns"]]
    rank = independent.c_rank
    return {
        "basepoint": [str(v) for v in z0],
        "slice_columns_zero_based": data["columns"],
        "rank_G2_scaling": rank(group),
        "rank_orbit_with_boost": rank(tangent),
        "rank_G2_scaling_with_slice": rank(group + slice_basis),
        "rank_G2_scaling_with_slice_and_boost": rank(group + slice_basis + [boost]),
        "rank_orbit_with_slice": rank(tangent + slice_basis),
    }


def c_lines() -> tuple[list[str], tuple[int, ...], tuple[int, ...]]:
    """C(z) on the Singular ideal Z of the 15 split coordinates, with the retained pivot, as in boost_family.emit."""
    import boost_e8_vb_quadrics as bq
    import weight_slice_fiber_relations as ws

    task, _d, _c, _g = bq.moved_inputs((Fraction(1), Fraction(0)))
    point = [Fraction(entry) for entry in task.row["boundary_point"]]
    schur = bq.nakayama.resolved
    boundary_c = schur.kernel_lemma._c_matrix(schur.kernel_lemma._original_z_from_split(tuple(point)))
    pivot = tuple(schur._find_principal_pivot(boundary_c, schur.kernel_lemma._rank(boundary_c)))
    free = tuple(index for index in range(15) if index not in pivot)
    basis = ws._c_basis()
    lines = []
    for row in range(15):
        for column in range(row + 1, 15):
            terms = []
            for index in range(15):
                entry = basis[index][row, column]
                if entry != 0:
                    real, imaginary = entry.as_real_imag()
                    phase = ("1", "I", "-1", "-I")[(index + 1).bit_count() % 4]
                    terms.append(f"(({real})+({imaginary})*I)*({phase})*Z[{index + 1}]")
            if terms:
                upper = f"CZ[{row + 1},{column + 1}]"
                lines.append(f"{upper}={'+'.join(terms)}; CZ[{column + 1},{row + 1}]=-{upper};")
    return lines, pivot, free


PROCS = r"""
LIB "matrix.lib";
ring C=(0,I),(x),dp; minpoly=I2+1;
proc sinv(poly f, int dg) { poly cz=jet(f,0); poly gz=1/cz; poly qz=1-f*gz; poly acc=1; poly pw=1; int ii;
  for (ii=1;ii<=dg;ii++) { pw=jet(pw*qz,dg); acc=acc+pw; } return(jet(acc*gz,dg)); }
proc pfj(matrix M, int dg) { int q=nrows(M); if(q==0){return(poly(1));} if(q==2){return(M[1,2]);}
  poly acc=0; int jj; int kk; intvec keep; int sg=1; int cnt;
  for(jj=2;jj<=q;jj++){ keep=0; cnt=0; for(kk=2;kk<=q;kk++){ if(kk!=jj){cnt++; keep[cnt]=kk;} }
    acc=acc+sg*jet(M[1,jj]*pfj(submat(M,keep,keep),dg),dg); sg=-sg; }
  return(jet(acc,dg)); }
proc tarc(int fam, number W0, number Rr, number Ss, number K0, number t7s, int slow, int dg) {
  poly wv; poly kp; if (fam==1) { wv=W0*x; kp=K0; } else { wv=W0*x^2; kp=-9+K0*x; }
  poly rho=Rr*x; poly sig=Ss*x; poly mm=1+wv; poly uu=sinv(mm,dg); poly zi=sinv(mm^2+1,dg); poly vi=sinv(1+kp^2,dg);
  poly aq1=wv^4-6*wv^2-4*wv; poly aq2=wv^4+8*wv^3+18*wv^2+12*wv;
  poly T1=jet((kp^2*aq1-aq2)*(uu^2)*vi/4,dg); poly T2=jet((T1*wv*(wv+2)+2*wv^2)*zi,dg);
  poly T7=jet(kp*wv*(wv+2)*uu*vi,dg); poly T8=jet(-(wv^2)*uu/2,dg);
  ideal TT=T1,T2,jet(-(mm*rho+sig)/2,dg),jet((mm*sig+rho)/2,dg),jet((mm*rho-sig)/2,dg),jet((rho-mm*sig)/2,dg),t7s*T7,T8;
  int jj; for (jj=1;jj<=8;jj++) { TT[jj]=jet(subst(TT[jj],x,x^slow),dg); }
  return(TT); }
proc zarc(ideal T, int ke, number av, number sfac, int dg, int mode) {
  ideal P=@PMAP@; ideal Z; int jj;
  if (mode==2) { for (jj=1;jj<=15;jj++) { Z[jj]=jet((1+av*x^ke)*P[jj],dg); } return(Z); }
  if (mode==3) {
    matrix NG[7][7]=@NILPOTENT@; poly be=av*x^ke; matrix EG=unitmat(7); matrix TG=unitmat(7);
    for (jj=1;jj<=6;jj++) { TG=TG*NG*be/jj; EG=EG+TG; }
    matrix PU[7][1]; matrix PV[7][1]; for (jj=1;jj<=7;jj++) { PU[jj,1]=P[jj]; PV[jj,1]=P[jj+8]; }
    PU=EG*PU; PV=EG*PV; for (jj=1;jj<=7;jj++) { Z[jj]=jet(PU[jj,1],dg); Z[jj+8]=jet(PV[jj,1],dg); }
    Z[8]=P[8]; return(Z); }
  poly bb=1+av*x^ke; poly bi=sinv(bb,dg); poly cb=jet((bb+bi)/2,dg); poly sb=jet(sfac*(bb-bi)/2,dg);
  for (jj=1;jj<=7;jj++) { Z[jj]=jet(cb*P[jj]+sb*P[jj+8],dg); Z[jj+8]=jet(sb*P[jj]+cb*P[jj+8],dg); }
  Z[8]=P[8]; return(Z); }
proc schur21(ideal Z, int dg) {
  matrix CZ[15][15];
@CLINES@
  intvec vp=@PIVOT@; intvec vf=@FREE@; int np=size(vp); int nf=size(vf);
  matrix BH=submat(CZ,vp,vp); matrix XH=submat(CZ,vp,vf); matrix DH=submat(CZ,vf,vf);
  poly pB=pfj(BH,dg);
  matrix AH[np][np]; int h1; int h2; int h3; intvec hkeep; int hcnt; poly hcof;
  for(h1=1;h1<=np;h1++){for(h2=h1+1;h2<=np;h2++){ hcnt=0; hkeep=0;
    for(h3=1;h3<=np;h3++){ if(h3!=h1 and h3!=h2){hcnt++; hkeep[hcnt]=h3;} }
    hcof=pfj(submat(BH,hkeep,hkeep),dg); if((h1+h2) mod 2==1){hcof=-hcof;}
    AH[h1,h2]=hcof; AH[h2,h1]=-hcof; }}
  matrix QH=transpose(XH)*AH*XH; ideal FF; int hq=0;
  for(h1=1;h1<=nf;h1++){for(h2=h1+1;h2<=nf;h2++){ hq++; FF[hq]=jet(pB*DH[h1,h2]+QH[h1,h2],dg); }}
  return(FF); }
proc lowest21(matrix G, int dg) { int jj; int kk; for (kk=0;kk<=dg;kk++) { for (jj=1;jj<=ncols(G);jj++) {
  if (jet(G[1,jj],kk)!=0) { return(kk); } } } return(-1); }
"""


def arc_script(
    data: dict[str, Any], lines: list[str], pivot: tuple[int, ...], free: tuple[int, ...], item: dict[str, Any]
) -> str:
    pmap = ",".join(re.sub(r"t(\d)", r"T[\1]", entry) for entry in data["entries"])
    procs = (
        PROCS.replace("@PMAP@", "ideal(" + pmap + ")")
        .replace("@CLINES@", "\n".join("  " + line for line in lines))
        .replace("@PIVOT@", ",".join(str(i + 1) for i in pivot))
        .replace("@FREE@", ",".join(str(i + 1) for i in free))
        .replace("@NILPOTENT@", ",".join(str(v) for row in nilpotent() for v in row))
    )
    w0, rr, ss, k0 = item["point"]
    fam = FAMILY[item["family"]]
    dg = item["order"]
    return "\n".join(
        [
            data["ring_r"],
            data["closure"],
            procs,
            f"int dg={dg}; ideal Ta=tarc({fam},{w0},{rr},{ss},{k0},{item['t7']},{item['slow']},dg);",
            f"ideal Za=zarc(Ta,{item['k']},number({item['a_num']})/{item['a_den']},{item['sfac']},dg,"
            f"{MODE[item['kind']]});",
            "matrix FA=matrix(schur21(Za,dg)); map zm=r,Za;",
            '"RESULT closure_nonzero", size(simplify(jet(zm(Closure),dg),2));',
            "int nu=lowest21(FA,dg); int jj;",
            '"RESULT nu", nu;',
            'for (jj=1;jj<=21;jj++) { "RESULT limit_"+string(jj)+" "'
            "+string(subst(jet(FA[1,jj],nu)-jet(FA[1,jj],nu-1),x,1)); }",
            "matrix FX=matrix(schur21(zarc(Ta,1,0,1,dg,1),dg));",
            '"RESULT difference_order", lowest21(FA-FX,dg);',
            '"RESULT done 1";',
            "quit;",
            "",
        ]
    )


def nilpotent() -> list[list[Fraction]]:
    """The first nilpotent G_2 derivation of verify_regularity_independent (N^7 = 0)."""
    return independent.nilpotent_derivations()[0]


def items() -> list[dict[str, Any]]:
    out = []

    def add(
        kind: str,
        family: str,
        index: int,
        point: tuple[int, ...],
        slow: int,
        k: int,
        a: str,
        t7: str = "1",
        sfac: str = "1",
    ) -> None:
        num, _, den = a.partition("/")
        out.append(
            {
                "kind": kind,
                "family": family,
                "index": index,
                "point": point,
                "slow": slow,
                "k": k,
                "a": a,
                "a_num": num,
                "a_den": den or "1",
                "t7": t7,
                "sfac": sfac,
                "order": FIXED_NU[family] * slow + 4,
            }
        )

    for family in FAMILY:
        for index, point in enumerate(FIXED_POINTS):
            add("fixed", family, index, point, 1, 1, "0")
        for index, point in enumerate(FIXED_POINTS[:COUPLED_POINTS]):
            for slow in SLOWINGS:
                for k in EXPONENTS:
                    for a in COUPLINGS:
                        add("coupled", family, index, point, slow, k, a)
            add("mutated_arc", family, index, point, 1, 1, "1", t7="2")
            if family == "special":
                for slow in (1, 2):
                    for k in (1, 2):
                        add("scaling", family, index, point, slow, k, "1")
                        add("g2", family, index, point, slow, k, "1")
            add("non_boost", family, index, point, 1, 1, "1", sfac="2")
    return out


def run_item(task: tuple[str, dict[str, Any]]) -> str:
    script_text, item = task
    with tempfile.TemporaryDirectory() as tmp:
        script = Path(tmp) / "arc.sing"
        script.write_text(script_text, encoding="utf-8")
        done = subprocess.run(
            ["Singular", "-q", "--no-warn", "--no-rc", str(script)],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            check=False,
        )
    head = "ARC " + json.dumps({k: item[k] for k in ("kind", "family", "index", "slow", "k", "a")}, sort_keys=True)
    return head + "\n" + done.stdout


PRIMES = """{ring}
ring Y=(0,I),(y(1..10)),dp; minpoly=I2+1; LIB "primdec.lib";
ideal K2={k2};
ideal sK=std(K2); "RESULT K2 dimension", dim(sK), "multiplicity", mult(sK);
list L=minAssGTZ(K2); "RESULT minimal primes", size(L); int ii; int jj;
for (ii=1;ii<=size(L);ii++) {{ ideal Pi=std(L[ii]);
  "RESULT prime "+string(ii)+" dim "+string(dim(Pi))+" mult "+string(mult(Pi));
  for (jj=1;jj<=size(L[ii]);jj++) {{ "RESULT gen "+string(ii)+" "+string(L[ii][jj]); }} kill Pi; }}
"RESULT done 1";
quit;
"""


def primes(data: dict[str, Any]) -> tuple[str, dict[str, list[sympy.Expr]]]:
    text = PRIMES.format(ring="", k2=",".join(data["K2"]))
    with tempfile.TemporaryDirectory() as tmp:
        script = Path(tmp) / "primes.sing"
        script.write_text(text, encoding="utf-8")
        done = subprocess.run(
            ["Singular", "-q", "--no-warn", "--no-rc", str(script)],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            check=False,
        )
    log = done.stdout
    require(log.rstrip().endswith("RESULT done 1"), "the primes run did not finish:\n" + log[-2000:])
    mults = {int(i): int(m) for i, m in re.findall(r"^RESULT prime (\d+) dim 4 mult (\d+)$", log, re.MULTILINE)}
    require(sorted(mults.values()) == [3, 4], f"K2 has primes of degrees {sorted(mults.values())}")
    gens: dict[str, list[sympy.Expr]] = {"P1": [], "P2": []}
    for i, g in re.findall(r"^RESULT gen (\d+) (.*)$", log, re.MULTILINE):
        gens["P1" if mults[int(i)] == 3 else "P2"].append(poly_expr(g))
    gens["K2"] = [poly_expr(g) for g in data["K2"]]
    return log, gens


Y = sympy.symbols("y1:11")


def poly_expr(text: str) -> sympy.Expr:
    text = re.sub(r"y\((\d+)\)", r"y\1", text).replace("^", "**")
    return sympy.sympify(text, locals={"I": sympy.I, **{f"y{i + 1}": Y[i] for i in range(10)}})


def number(text: str) -> sympy.Expr:
    """A Singular number of Q(i), printed with I directly after its coefficient (3/5I+2)."""
    text = re.sub(r"(\d)I", r"\1*I", text.replace("^", "**"))
    return sympy.nsimplify(sympy.sympify(text, locals={"I": sympy.I}))


def parse_arc(block: str) -> dict[str, Any]:
    head, _, body = block.partition("\n")
    item = json.loads(head.removeprefix("ARC "))
    values = dict(re.findall(r"^RESULT (closure_nonzero|nu|difference_order) (-?\d+)$", body, re.MULTILINE))
    limits = dict(re.findall(r"^RESULT limit_(\d+) (.*)$", body, re.MULTILINE))
    require("RESULT done 1" in body and len(limits) == 21, f"arc {head} did not finish:\n{body[-1500:]}")
    item.update({key: int(value) for key, value in values.items()})
    item["limit"] = [number(limits[str(j + 1)]) for j in range(21)]
    return item


def evaluate(item: dict[str, Any], gens: dict[str, list[sympy.Expr]], selected: list[int]) -> dict[str, int]:
    point = dict(zip(Y, [item["limit"][j - 1] for j in selected], strict=True))
    return {name: sum(1 for g in gens[name] if sympy.expand(g.subs(point)) != 0) for name in ("K2", "P1", "P2")}


def rank(rows: list[list[sympy.Expr]]) -> int:
    return sympy.Matrix(rows).rank(simplify=True) if rows else 0


def summarize(
    task: tuple[dict[str, Any], dict[str, list[sympy.Expr]], list[int], list[list[sympy.Expr]], int],
) -> dict[str, Any]:
    """One arc's row: K2, P1, P2 on its selected limit coordinates and its rank over the fixed span."""
    arc, gens, selected, span_rows, base = task
    keys = ("kind", "family", "index", "slow", "k", "a", "closure_nonzero", "nu", "difference_order")
    row = {k: arc[k] for k in keys}
    row.update(evaluate(arc, gens, selected))
    row["nonzero_entries"] = sum(1 for v in arc["limit"] if v != 0)
    row["rank_increase"] = rank(span_rows + [arc["limit"]]) - base
    return row


def build() -> tuple[dict[str, Any], str, str]:
    import parallel

    data = retained()
    lines, pivot, free = c_lines()
    primes_log, gens = primes(data)
    tasks = [(arc_script(data, lines, pivot, free, item), item) for item in items()]
    blocks = parallel.ordered_map(run_item, tasks, min_items=2)
    arcs = [parse_arc(block) for block in blocks]
    fixed = [a for a in arcs if a["kind"] == "fixed"]
    span_rows = [a["limit"] for a in fixed if a["index"] < len(FIXED_POINTS) - HELD_OUT]
    base = rank(span_rows)
    summary = parallel.ordered_map(
        summarize, [(arc, gens, data["selected"], span_rows, base) for arc in arcs], min_items=2
    )
    record = {
        "schema": "a5-e8-vb-live-boost-arcs-v1",
        "transversality": transversality(),
        "fixed_span_rank": base,
        "arcs": summary,
    }
    record["controls"] = controls(record)
    return record, primes_log, "".join(blocks)


def controls(record: dict[str, Any]) -> dict[str, bool]:
    arcs = record["arcs"]
    fixed = [a for a in arcs if a["kind"] == "fixed"]
    generic = [a for a in fixed if a["family"] == "generic"]
    special = [a for a in fixed if a["family"] == "special"]
    real = [a for a in arcs if a["kind"] in ("fixed", "coupled")]
    expected = Counter(item["kind"] for item in items())
    return {
        "manifest_complete": Counter(a["kind"] for a in arcs) == expected and len(arcs) == sum(expected.values()),
        "L0_generic": all(a["nu"] == 2 and a["K2"] == 0 and a["P2"] == 0 and a["P1"] > 0 for a in generic),
        "L0_special": all(a["nu"] == 4 and a["K2"] == 0 and a["P1"] == 0 and a["P2"] > 0 for a in special),
        "fixed_span_rank_10": record["fixed_span_rank"] == 10,
        "held_out_inside": all(a["rank_increase"] == 0 for a in fixed),
        "closure_zero_on_boosted_arcs": all(a["closure_nonzero"] == 0 for a in real),
        "mutated_arc_leaves": all(a["closure_nonzero"] > 0 for a in arcs if a["kind"] == "mutated_arc"),
        "non_boost_leaves": all(a["closure_nonzero"] > 0 for a in arcs if a["kind"] == "non_boost"),
        "scaling_at_threshold": all(
            a["closure_nonzero"] == 0 and a["difference_order"] == a["k"] + FIXED_NU[a["family"]] * a["slow"]
            for a in arcs
            if a["kind"] == "scaling"
        ),
        "g2_at_or_above_threshold": all(
            a["closure_nonzero"] == 0 and a["difference_order"] >= a["k"] + FIXED_NU[a["family"]] * a["slow"]
            for a in arcs
            if a["kind"] == "g2"
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--transversality", action="store_true")
    mode.add_argument("--smoke", action="store_true", help="run the first fixed arc of each family and print its log")
    args = parser.parse_args()
    if args.transversality:
        print(json.dumps(transversality(), indent=1))
        return 0
    if args.smoke:
        data = retained()
        lines, pivot, free = c_lines()
        chosen = [i for i in items() if i["kind"] == "fixed" and i["index"] == 0]
        chosen += [i for i in items() if i["kind"] == "non_boost" and i["index"] == 0][:1]
        for item in chosen:
            print(run_item((arc_script(data, lines, pivot, free, item), item)))
        return 0
    record, primes_log, arcs_log = build()
    text = json.dumps(record, indent=1, sort_keys=True) + "\n"
    if args.write:
        PRIMES_LOG.write_text(primes_log, encoding="utf-8")
        ARCS_LOG.write_text(arcs_log, encoding="utf-8")
    failed = [name for name, ok in record["controls"].items() if not ok]
    if failed:
        print("the record fails its controls:", failed, file=sys.stderr)
        print(text)
        return 1
    if args.write:
        RESULT.write_text(text, encoding="utf-8")
        print(text)
        return 0
    if RESULT.read_text(encoding="utf-8") != text:
        print("live-boost-arcs.json differs from the recomputed record", file=sys.stderr)
        return 1
    print("live-boost-arcs.json reproduced")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
