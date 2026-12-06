#!/usr/bin/env python3
"""Column-one restriction comparison (PR 1172): C0..C4, exact over Q(i). Scratch use only.

usage: col1_checks.py SRC OUT COLS     (COLS = 0 for column 1 only, or all)
"""
import sys, os, json, time, resource, subprocess, itertools
from fractions import Fraction
from pathlib import Path

SRC = Path(sys.argv[1]); OUT = Path(sys.argv[2]); COLS = sys.argv[3]
OUT.mkdir(parents=True, exist_ok=True)
ATT = SRC / "docs/evidence/a5-kernel-attachments"
RUNS = SRC / "docs/evidence/a5-exceptional-fibers/working/runs"
CERT = RUNS / "iso-lift-column-certificate"
for p in (RUNS / "w8-nm-real-limits", RUNS / "e8-induced-slice-map", CERT, ATT, SRC / "gororoba_quantum",
          SRC / "docs/evidence/a5-strata-regularity"):
    sys.path.insert(0, str(p))
import sympy as sp
import check_column as cc
import weight_slice_fiber_relations as ws
import nullity16_basepoints as nb

LOG = open(OUT / "run.log", "w")
def say(*a):
    msg = " ".join(str(x) for x in a)
    print(msg, flush=True); LOG.write(msg + "\n"); LOG.flush()

TIMES = {}
class Timer:
    def __init__(self, name): self.name = name
    def __enter__(self): self.t = time.perf_counter(); return self
    def __exit__(self, *e):
        TIMES[self.name] = round(time.perf_counter() - self.t, 2); say(f"[time] {self.name}: {TIMES[self.name]} s")

RES = {"cols": COLS}
data = cc.read_script()
QUADS = list(cc.QUADRUPLES)
HEADERS = data["headers"]
Q1 = HEADERS[0]
assert Q1 == (1, 2, 4, 6), Q1
cols = list(range(len(HEADERS))) if COLS == "all" else [0]
record = json.loads(cc.RECORD.read_text(encoding="utf-8"))
SELECTED = [int(k) for k in record["selected_weight"]]
NAMES9 = [f"s{k}" for k in range(1, 10)]

# ---- ambient builders (c_basis only; the script's C block is not read here) -----------------------------------------
def to_G(expr, names):
    """sympy polynomial in names -> cc.G."""
    poly = sp.Poly(sp.expand(expr), *[sp.Symbol(n) for n in names])
    total = cc.ZERO
    for monom, coef in poly.terms():
        term = cc.from_sympy(coef)
        for idx, e in enumerate(monom):
            for _ in range(e):
                term = term * cc.G(cc.GENS[names[idx]])
        total = total + term
    return total

def sing_gauss(c):
    r_, i_ = sp.Rational(sp.re(c)), sp.Rational(sp.im(c))
    parts = []
    if r_ != 0: parts.append(f"(number({r_.p})/number({r_.q}))")
    if i_ != 0: parts.append(f"(number({i_.p})/number({i_.q}))*i")
    return "(" + "+".join(parts) + ")" if parts else "0"

def sing_poly(expr, names):
    poly = sp.Poly(sp.expand(expr), *[sp.Symbol(n) for n in names])
    out = []
    for monom, coef in poly.terms():
        mon = "*".join(f"{names[i]}^{e}" if e > 1 else names[i] for i, e in enumerate(monom) if e)
        out.append(sing_gauss(coef) + ("*" + mon if mon else ""))
    return "+".join(out) if out else "0"

def ambient_C(zvec, names):
    """C(z) = sum_k z_k C_k over the 15 x 15 c_basis, as sympy matrix of polynomials in names."""
    basis = ws._c_basis()
    return sum((zvec[k] * basis[k] for k in range(15)), sp.zeros(15, 15)).applyfunc(sp.expand)

def matrix_G(cm, names):
    return {(a, b): to_G(cm[a, b], names) for a in range(15) for b in range(15)}

def sing_matrix(name, cm, names):
    lines = [f"matrix {name}[15][15];"]
    for a in range(15):
        for b in range(15):
            if cm[a, b] != 0:
                lines.append(f"{name}[{a+1},{b+1}]={sing_poly(cm[a, b], names)};")
    return "\n".join(lines)

with Timer("build ambient C(z_W(s)) and C(z_H(t))"):
    piece = ws.build_slice("N-")
    s = sp.symbols("s1:10")
    MUT = os.environ.get("COL1_MUTATE") == "1"   # known-bad control: first weight normal and first header coordinate negated
    zW = piece.z0 + sum(((-1 if (MUT and k == 0) else 1) * s[k] * piece.normal[k][1] for k in range(9)), sp.zeros(15, 1))
    CW = ambient_C(zW, NAMES9)
    census = nb._load_json(nb.CENSUS_RESULT)
    row = next(r for r in census["incidences"] if r["incidence"] == "Iso->N-")
    points = dict(filter(None, (nb._point_candidate(p) for p in census["points"])))
    task = nb._row_task(row, points=points, closures={str(row["source_orbit"]): ()})
    produced = nb._schur_coordinates(task)
    columns = list(produced.slice_columns)
    phases = [ws._phase(k) for k in range(15)]
    point = [sp.Rational(v.numerator, v.denominator) for v in task.boundary_point]
    zH = sp.Matrix([phases[k] * (point[k] + ((-1 if (MUT and columns.index(k) == 0) else 1) * sp.Symbol(f"s{columns.index(k)+1}") if k in columns else 0)) for k in range(15)])
    CH = ambient_C(zH, NAMES9)
    CW_G, CH_G = matrix_G(CW, NAMES9), matrix_G(CH, NAMES9)
    RES["header_slice_columns"] = columns

# ---- C0: ambient C(z_W(s)) against the script's C block ---------------------------------------------------------------
with Timer("C0"):
    ret = {(a, b): v for a, row_ in enumerate(cc.matrix(data["C"], 15)) for b, v in enumerate(row_)}
    c0 = sum(1 for k in CW_G if not (CW_G[k] - ret[k]).is_zero())
    RES["C0_entries_differ_of_225"] = c0
    say("C0: ambient C(z_W(s)) vs script C block, entries differing of 225:", c0)

# ---- Schur forms ----------------------------------------------------------------------------------------------------
with Timer("Schur forms (ambient W, ambient H, script)"):
    fW = cc.schur_forms({"C": CW_G, "F": data["F"], "FH": data["FH"]})
    fH = cc.schur_forms({"C": CH_G, "F": data["F"], "FH": data["FH"]})
    fR = cc.schur_forms(data)
g_amb = {j: cc.pf4(fW["NH"], HEADERS[j]) for j in cols}
g_head = {j: cc.pf4(fH["NH"], HEADERS[j]) for j in cols}
H_raw = {j: cc.pf4(fR["NH"], HEADERS[j]) for j in cols}
def nterms(g): return len(g.re.to_dict()) + len(g.im.to_dict())

# ---- Singular side (second program): raw HR, stored HP, ambient N_H, residuals, arc coefficients --------------------
exp_text = (CERT / "export_column.sing").read_text(encoding="utf-8")
marker = "J=std(J+ideal(v*u0-1));"
prefix = exp_text[: exp_text.index(marker) + len(marker)]
ARC = (Fraction(1), Fraction(2), Fraction(3), Fraction(0), Fraction(5), Fraction(7), Fraction(0), Fraction(0), Fraction(-109, 4))
q33 = QUADS[SELECTED[5] - 1]
sing = [prefix, 'print("RESULT prefix_done");']
sing.append("proc pf4(matrix A,int a,int b,int c,int d){ return(A[a,b]*A[c,d]-A[a,c]*A[b,d]+A[a,d]*A[b,c]); }")
sing.append("""proc nhof(matrix Cm, matrix Fh)
{
  intvec ra=1..6; intvec rb=7..15;
  matrix TH2=transpose(Fh)*Cm*Fh;
  matrix BH2[6][6]=submat(TH2,ra,ra); matrix XH2[6][9]=submat(TH2,ra,rb); matrix DH2[9][9]=submat(TH2,rb,rb);
  poly pB=pfn(BH2);
  matrix AH2[6][6]; int h1; int h2; int h3; intvec hkeep; int hcnt; poly hcof;
  for(h1=1;h1<=6;h1++){for(h2=h1+1;h2<=6;h2++){ hcnt=0; hkeep=0;
    for(h3=1;h3<=6;h3++){ if(h3!=h1 and h3!=h2){hcnt++; hkeep[hcnt]=h3;} }
    hcof=pfn(submat(BH2,hkeep,hkeep)); if((h1+h2) mod 2==1){hcof=-hcof;}
    AH2[h1,h2]=hcof; AH2[h2,h1]=-hcof; }}
  return(pB*DH2+transpose(XH2)*AH2*XH2);
}""")
sing.append(sing_matrix("Cw", CW, NAMES9)); sing.append(sing_matrix("Ch", CH, NAMES9))
sing.append("matrix NHw=nhof(Cw,FH); matrix NHh=nhof(Ch,FH);")
sing.append("ideal J0s=std(J0); poly R; poly HRj; poly HPj; poly gw; poly gh; poly Sg;")
qs = [HEADERS[j] for j in cols]
for n, j in enumerate(cols):
    a, b, c, d = HEADERS[j]
    sing.append(f"HRj=pf4(NHm,{a},{b},{c},{d}); HPj=reduce(HRj,J); gw=pf4(NHw,{a},{b},{c},{d}); gh=pf4(NHh,{a},{b},{c},{d});")
    sing.append(f'print("RESULT col {j+1} sizes HR "+string(size(HRj))+" HP "+string(size(HPj))+" gW "+string(size(gw))+" C1_residual "+string(size(gw-HRj)));')
    sing.append(f'print("RESULT col {j+1} C2a_nf_J0 "+string(size(reduce(gw-HRj,J0s)))+" C2b_raw_residual "+string(size(gw-HPj))+" C2b_nf_J "+string(size(reduce(gw-HPj,J)))+" C2b_nf_J0 "+string(size(reduce(gw-HPj,J0s))));')
    sing.append(f'print("RESULT col {j+1} sign_control_size(gW+HR) "+string(size(gw+HRj))+" nf_J0 "+string(size(reduce(gw+HRj,J0s))));')
    if j == 0:
        sing.append('write(":w sing_HR1.txt",string(HRj)); write(":w sing_HP1.txt",string(HPj)); write(":w sing_gW1.txt",string(gw)); write(":w sing_gH1.txt",string(gh));')
a, b, c, d = q33
sing.append(f"poly RAW33=pf4(W,{a},{b},{c},{d}); write(\":w sing_PF33.txt\",string(RAW33));")
arc_img = ",".join(f"(number({x.numerator})/number({x.denominator}))*v" if x != 0 else "0" for x in ARC) + ",0"
sing.append(f"map phi=r,{arc_img};")
sing.append("""proc showarc(string nm, poly P, map ph)
{
  poly Q=ph(P); matrix cf=coeffs(Q,v); int kk;
  for(kk=1;kk<=nrows(cf) and kk<=6;kk++){ print("RESULT arc "+nm+" v^"+string(kk-1)+" "+string(cf[kk,1])); }
}""")
sing.append('showarc("HR1",pf4(NHm,1,2,4,6),phi); showarc("gW1",pf4(NHw,1,2,4,6),phi); showarc("PF33",RAW33,phi);')
sing.append('for(kk=1;kk<=ncols(J0);kk++){ print("RESULT arc J0gen "+string(kk)+" size "+string(size(phi(J0[kk])))); }')
sing.append("quit;")
(OUT / "col1.sing").write_text("\n".join(sing))
with Timer("Singular run"):
    r0 = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    proc = subprocess.run(["Singular", "-q", "col1.sing"], cwd=OUT, capture_output=True, text=True, timeout=1800)
    (OUT / "sing.log").write_text(proc.stdout + proc.stderr)
    RES["singular_exit"] = proc.returncode
    RES["singular_children_maxrss_MB"] = round(resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 1024)
sing_results = [l for l in proc.stdout.splitlines() if l.startswith("RESULT")]
for l in sing_results: say(l[:240])
RES["singular_results"] = [l[:400] for l in sing_results]

# ---- C1 ---------------------------------------------------------------------------------------------------------------
with Timer("C1"):
    c1 = {}
    for j in cols:
        c1[j + 1] = {"py_residual_terms": nterms(g_amb[j] - H_raw[j]), "terms_g": nterms(g_amb[j]), "terms_H_raw": nterms(H_raw[j]),
                     "sign_control_2H_nonzero": not (g_amb[j] + H_raw[j]).is_zero()}
    HR1 = cc.parse((OUT / "sing_HR1.txt").read_text().strip())
    HP1 = cc.parse((OUT / "sing_HP1.txt").read_text().strip())
    gW1s = cc.parse((OUT / "sing_gW1.txt").read_text().strip())
    gH1s = cc.parse((OUT / "sing_gH1.txt").read_text().strip())
    c1[1]["py_ambient_minus_singular_HR1_terms"] = nterms(g_amb[0] - HR1)
    c1[1]["py_ambient_minus_singular_gW1_terms"] = nterms(g_amb[0] - gW1s)
    c1[1]["py_scriptC_minus_singular_HR1_terms"] = nterms(H_raw[0] - HR1)
    RES["C1"] = c1
    say("C1:", json.dumps(c1[1]))

# ---- C2 ---------------------------------------------------------------------------------------------------------------
with Timer("C2"):
    r2 = g_amb[0] - HP1
    RES["C2"] = {"a_C1_residual_terms": c1[1]["py_residual_terms"],
                 "b_raw_residual_g_minus_HP1_terms_py": nterms(r2), "HR1_terms": nterms(HR1), "HP1_terms": nterms(HP1),
                 "HR1_equals_HP1": nterms(HR1 - HP1) == 0}
    say("C2:", json.dumps(RES["C2"]))

# ---- C3 ---------------------------------------------------------------------------------------------------------------
def lam_parts(g, arc):
    out = {}
    for idx, part in enumerate((g.re, g.im)):
        for exp, coef in part.to_dict().items():
            exp = tuple(int(x) for x in exp)
            assert exp[9] == 0
            d = sum(exp[:9]); val = Fraction(int(coef.p), int(coef.q))
            for k in range(9):
                if exp[k]:
                    if arc[k] == 0: val = Fraction(0); break
                    val *= arc[k] ** exp[k]
            out.setdefault(d, [Fraction(0), Fraction(0)])[idx] += val
    return out
def gz(x): return (Fraction(0), Fraction(0)) if x is None else (x[0], x[1])
def gmul(a, b): return (a[0]*b[0]-a[1]*b[1], a[0]*b[1]+a[1]*b[0])
def gtxt(a): return f"{a[0]}+({a[1]})*i"
def lam_at(parts, d): return tuple(parts.get(d, [Fraction(0), Fraction(0)]))

with Timer("C3"):
    pf_amb = {a: cc.pf4(fW["W"], QUADS[a - 1]) for a in SELECTED}
    lam_pf = {a: lam_parts(pf_amb[a], ARC) for a in SELECTED}
    lm_cols = {j: [cc.from_sympy(x).at_origin() for x in cc.lift_column(j)] for j in cols}
    exported_lm1 = [l for l in (CERT / "column-1.txt").read_text().splitlines() if l.startswith("LM 6 ")]
    c3 = {}
    j0_on_arc = [sum(1 for dd, v in lam_parts(g, ARC).items() if v != [0, 0]) for g in data["J0"]]
    c3["J0_generators_nonvanishing_degree_parts_on_arc"] = j0_on_arc
    for j in cols:
        lg = lam_parts(g_amb[j], ARC)
        expect = (Fraction(0), Fraction(0))
        for k, a in enumerate(SELECTED):
            t = gmul(lm_cols[j][k], lam_at(lam_pf[a], 2))
            expect = (expect[0] + t[0], expect[1] + t[1])
        got = lam_at(lg, 2)
        neg = (-expect[0], -expect[1])
        c3[j + 1] = {"orders_g_lam0_lam1": [gtxt(lam_at(lg, 0)), gtxt(lam_at(lg, 1))], "lam2_g": gtxt(got),
                     "lam2_sum_Lm_PF": gtxt(expect), "plus_matches": got == expect, "minus_matches": got == neg and got != (0, 0),
                     "lam2_nonzero": got != (0, 0), "lam3_g": gtxt(lam_at(lg, 3))}
    lg1 = lam_parts(g_amb[0], ARC)
    l33 = lam_at(lam_pf[SELECTED[5]], 2)
    c = lm_cols[0][5]
    ratio = None
    if l33 != (0, 0):
        n = l33[0]**2 + l33[1]**2
        num = gmul(lam_at(lg1, 2), (l33[0], -l33[1]))
        ratio = (num[0] / n, num[1] / n)
    c3["col1_detail"] = {"PF33_quad": list(q33), "selected_weight_index_6": SELECTED[5], "Lm_6_1": gtxt(c), "column1_txt_LM6": exported_lm1,
                         "lam0_PF33": gtxt(lam_at(lam_pf[SELECTED[5]], 0)), "lam1_PF33": gtxt(lam_at(lam_pf[SELECTED[5]], 1)),
                         "lam2_PF33": gtxt(l33), "lam2_g1": gtxt(lam_at(lg1, 2)), "ratio_g1_over_PF33": None if ratio is None else gtxt(ratio),
                         "lam2_2H1_sign_control": gtxt((2*lam_at(lg1, 2)[0], 2*lam_at(lg1, 2)[1]))}
    # cross-check with the Singular-parsed polynomials (second program) on the arc
    lh = lam_parts(HR1, ARC); lp = lam_parts(cc.parse((OUT / "sing_PF33.txt").read_text().strip()), ARC)
    c3["col1_detail"]["singular_parsed_lam2_HR1"] = gtxt(lam_at(lh, 2)); c3["col1_detail"]["singular_parsed_lam2_PF33"] = gtxt(lam_at(lp, 2))
    RES["C3"] = c3
    say("C3 col1:", json.dumps(c3["col1_detail"]))
    say("C3 J0 on arc:", j0_on_arc)
    if COLS == "all":
        say("C3 all columns plus_matches:", sum(1 for j in cols if c3[j + 1]["plus_matches"]), "minus_matches:", sum(1 for j in cols if c3[j + 1]["minus_matches"]),
            "lam2 nonzero:", sum(1 for j in cols if c3[j + 1]["lam2_nonzero"]))

# ---- C4 ---------------------------------------------------------------------------------------------------------------
def tdict(part, producer_side):
    d = part.to_dict()
    if producer_side:
        return {tuple(k): v for k, v in d.items()}
    return {tuple(k[:9]): v for k, v in d.items()}
def diff_terms(mine, theirs):
    n = 0
    for ours, other in ((mine.re, theirs[0]), (mine.im, theirs[1])):
        a, b = tdict(ours, False), tdict(other, True)
        n += sum(1 for k in set(a) | set(b) if a.get(k, 0) != b.get(k, 0))
    return n
with Timer("C4"):
    c4 = {}
    for j in cols:
        h = produced.coordinates[QUADS.index(HEADERS[j])]
        c4[j + 1] = {"residual_terms_vs_producer": diff_terms(g_head[j], h), "terms_g": nterms(g_head[j])}
    c4[1]["singular_gH1_minus_python_terms"] = nterms(gH1s - g_head[0])
    RES["C4"] = c4
    say("C4 col1:", json.dumps(c4[1]))
    if COLS == "all":
        say("C4 all columns nonzero residuals:", [j for j in c4 if isinstance(j, int) and c4[j]["residual_terms_vs_producer"]])

# ---- C3x: extra arcs (series evaluation), all columns; iso-flip leaves V(J0) and is a rejecting control --------------------
if os.environ.get("EXTRA_ARCS") == "1" and COLS == "all":
    NSER = 8
    F = Fraction
    ARCS = {
        "iso-line": [{1: F(1)}, {1: F(2)}, {1: F(3)}, {}, {1: F(5)}, {1: F(7)}, {}, {}, {1: F(-109, 4)}],
        "iso-c": [{1: F(1)}, {1: F(3, 2), 2: F(-11)}, {2: F(1)}, {}, {2: F(3)}, {1: F(-5), 2: F(-9, 4)}, {}, {}, {2: F(5)}],
        "iso-flip": [{1: F(1)}, {1: F(2)}, {1: F(3)}, {}, {1: F(5)}, {1: F(7)}, {}, {}, {1: F(109, 4)}],
    }
    def smul(a, b):
        out = {}
        for i, x in a.items():
            for j, y in b.items():
                if i + j < NSER:
                    out[i + j] = out.get(i + j, 0) + x * y
        return out
    def sadd(a, b, scale=1):
        out = dict(a)
        for i, x in b.items(): out[i] = out.get(i, 0) + scale * x
        return {i: x for i, x in out.items() if x != 0}
    def series_of(g, arc):
        pw = {}
        def power(k, e):
            if (k, e) not in pw:
                pw[(k, e)] = {0: F(1)} if e == 0 else smul(power(k, e - 1), arc[k])
            return pw[(k, e)]
        res = [{}, {}]
        for idx, part in enumerate((g.re, g.im)):
            for exp, coef in part.to_dict().items():
                exp = tuple(int(x) for x in exp)
                term = {0: F(int(coef.p), int(coef.q))}
                for k in range(9):
                    if exp[k]:
                        term = smul(term, power(k, exp[k]))
                        if not term: break
                if term: res[idx] = sadd(res[idx], term)
        return res   # [real series, imaginary series]
    def gser_mul(c, ser):  # Gaussian constant (re, im) times [re_series, im_series]
        return [sadd({o: c[0] * x for o, x in ser[0].items()}, {o: -c[1] * x for o, x in ser[1].items()}),
                sadd({o: c[0] * x for o, x in ser[1].items()}, {o: c[1] * x for o, x in ser[0].items()})]
    c3x = {}
    for name, arc in ARCS.items():
        j0_orders = []
        for gj in data["J0"]:
            sr = series_of(gj, arc)
            nz = [o for ser_ in sr for o in ser_]
            j0_orders.append(min(nz) if nz else None)
        pf_ser = {a: series_of(pf_amb[a], arc) for a in SELECTED}
        lead = min(o for a in SELECTED for ser_ in pf_ser[a] for o in ser_)
        rows = []
        for j in cols:
            lhs = series_of(g_amb[j], arc)
            rhs = [{}, {}]
            for k, a in enumerate(SELECTED):
                t = gser_mul(lm_cols[j][k], pf_ser[a])
                rhs = [sadd(rhs[0], t[0]), sadd(rhs[1], t[1])]
            lo = (lhs[0].get(lead, F(0)), lhs[1].get(lead, F(0))); ro = (rhs[0].get(lead, F(0)), rhs[1].get(lead, F(0)))
            low = min([o for ser_ in lhs + rhs for o in ser_] or [99])
            rows.append({"col": j + 1, "lead_g": gtxt(lo), "lead_sumLmPF": gtxt(ro), "plus": lo == ro, "minus": lo == (-ro[0], -ro[1]) and lo != (0, 0),
                         "nonzero": lo != (0, 0) or ro != (0, 0), "lowest_order_seen": low})
        c3x[name] = {"J0_generator_lowest_orders_on_arc(None=zero)": j0_orders, "leading_order_of_17_PF": lead,
                     "plus_match": sum(r["plus"] for r in rows), "minus_match": sum(r["minus"] for r in rows),
                     "nonzero_columns": sum(r["nonzero"] for r in rows), "of": len(rows),
                     "mismatching_columns": [r["col"] for r in rows if not r["plus"]], "rows": rows}
        say("C3x", name, json.dumps({k: v for k, v in c3x[name].items() if k != "rows"}))
    RES["C3x"] = c3x
RES["times_s"] = TIMES
RES["python_maxrss_MB"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024)
(OUT / "result.json").write_text(json.dumps(RES, indent=1, default=str))
say("done", TIMES, "python maxrss MB", RES["python_maxrss_MB"])
