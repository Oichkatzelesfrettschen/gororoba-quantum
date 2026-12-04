"""chi_8 transport of the W8 -> N- real-limit statement (A5-741) to the N+ basepoint (ledger A5-742).

D = diag(chi_8(k)), k = 1..15, with chi_8(k) = (-1)^popcount(k & 8), is the grading character of A5-734 that sends the
retained basepoint z_0(N-) to z_0(N+). A5-734 checks the basepoint alone. This producer checks D on everything the
A5-741 argument uses, so that the argument transfers to N+, and states each item in predictions.md first:

- T1: D C_k D = chi_8(k) C_k for the 15 basis matrices of weight_slice_fiber_relations._c_basis(), so
  C(D z) = D C(z) D for every z (rank and kernel transport everywhere, not at one point);
- T2: the image of z_0(N-) under each tested map;
- T3: the global closure ideals of the strata record (split coordinates z'_1..z'_15) under the same signs: W8 and
  Iso onto themselves, N- and N+ exchanged, X+ and X- exchanged, each inclusion by reduction modulo a standard basis
  in Singular over Q, with the boundary points checked against V(N-) and V(N+) without D (a membership check
  of the retained basepoints, identical for every map);
- T10: transversality of the N+ weight slice at z_0(N+): the orbit tangent rank of G_2 and the scaling, and its joint
  rank with the nine normal vectors of build_slice("N+") (written after the local review, so predictions.md does not
  list it);
- T5: whether D carries the N- weight slice onto the N+ weight slice, with the coordinate map s -> P s;
- T6: the retained charts: C_wp(P s) = D C_wm(s) D on the 105 assignments of map-wm-qi.sing and map-wp-qi.sing, and
  map-wp-qi.sing bound to build_slice("N+");
- T7: P^*(J(N+)) = J(N-) for the W8 germs (line 226 of the W8 map scripts) and the Iso germs (line 226 of the Iso map
  scripts), both inclusions, in Singular over Q(i);
- T8, T9: the arcs a, b, c of A5-741 mapped by P, read in the N+ chart: the W8 germ on the arc, the Iso generators,
  rank C at r = 0 and r = 3/7, and the limit of the 24 selected Pfaffians of W(N+) on the 144 relations of K(N+) and
  on the two minimal primes of K(N+) (minAssGTZ over Q(i)).

Controls: chi_4, chi_9 and chi_16 (anti-linear) at T2, a non-character diagonal (chi_8 with the sign of z_3 flipped)
at T1 and T3, arc b read in N+ coordinates without P, and the limit of P a with one coordinate moved.

The minor sweep of w8_nm_real_limits.py is not repeated: T1 carries every rank and kernel statement from N- to N+.

Run from the repository root with Singular 4.4 on PATH:
    "$PYTHON" -B -W error docs/evidence/a5-exceptional-fibers/working/runs/w8-np-chi8-transport/w8_np_chi8_transport.py
Without a flag it writes result.json after every prediction holds; --check recomputes and exits 1 when the record
differs or a prediction fails; --self-test checks that each mutated record is rejected, without Singular; the mutants
alter recorded fields and test the verdict function, and the mathematical controls run inside --check.
"""

from __future__ import annotations

import argparse
import functools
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
sys.path.insert(0, str(ROOT / "docs" / "evidence" / "a5-kernel-attachments"))
sys.path.insert(0, str(ROOT / "docs" / "evidence" / "a5-strata-regularity"))

import parallel  # noqa: E402

RECORD = HERE / "result.json"
SCHEMA = "gororoba.a5.w8-np-chi8-transport/1"
RUNS = HERE.parent
W8_MAP = RUNS / "w8-induced-slice-map"
ISO_MAP = RUNS / "iso-induced-slice-map"
SOURCES = {
    "c_minus": W8_MAP / "map-wm-qi.sing",
    "c_plus": W8_MAP / "map-wp-qi.sing",
    "selection_plus": W8_MAP / "map-wp-qi.log",
    "relations_plus": W8_MAP / "relations-wp-qi.log",
    "iso_minus": ISO_MAP / "map-im-qi.sing",
    "iso_plus": ISO_MAP / "map-ip-qi.sing",
}
TIMEOUT_SECONDS = 1800
SLICE = ("s1", "s2", "s3", "s4", "s5", "s6", "s7", "s8", "s9")
GERM_LINE = 226
W_LINE = 149
# The arcs of A5-741 (w8_nm_real_limits.py), in N- weight-slice coordinates.
ARCS: dict[str, tuple[str, ...]] = {
    "a": ("r", "2*r", "3*r", "0", "5*r", "7*r", "0", "11*r", "(-197/4)*r"),
    "b": ("r", "2*r", "0", "0", "0", "3*r", "0", "5*r^3", "-10*r^3"),
    "c": ("r", "(3/2)*r-11*r^2", "r^2", "0", "3*r^2", "-5*r-(51/4)*r^2+77*r^3", "0", "7*r^3", "5*r^2"),
}
# (arc, transported by P, add 1 to the first limit coordinate) -> (order of the selected generators, limit on V(K),
# degrees of the primes of K(N+) that hold the limit)
LIMITS: dict[tuple[str, bool, bool], tuple[int, bool, frozenset[int] | None]] = {
    ("a", True, False): (2, True, frozenset({20})),
    ("b", True, False): (4, True, frozenset({20, 30})),
    ("c", True, False): (4, True, frozenset({30})),
    ("a", True, True): (2, False, None),
}
# Closure pairs (source, target) that chi_8 is predicted to carry onto each other, both directions.
CLOSURE_PAIRS = (("W8", "W8"), ("Iso", "Iso"), ("Nm", "Np"), ("Np", "Nm"), ("Xp", "Xm"), ("Xm", "Xp"))
C_ENTRY = re.compile(r"^C\[(\d+),(\d+)\]=(.*?); C\[(\d+),(\d+)\]=-C\[(\d+),(\d+)\];$")
RESULT = re.compile(r"^RESULT (\S+) (.*)$")


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(message)


def chi(mask: int) -> list[int]:
    """The signs chi_m(k) = (-1)^popcount(k & m) on z_1..z_15."""
    return [-1 if (k & mask).bit_count() % 2 else 1 for k in range(1, 16)]


def broken() -> list[int]:
    """chi_8 with the sign of z_3 flipped: a sign diagonal that is not a character."""
    signs = chi(8)
    signs[2] = -signs[2]
    return signs


MAPS: dict[str, list[int]] = {"chi8": chi(8), "chi4": chi(4), "chi9": chi(9), "broken": broken()}


@functools.cache
def slices() -> dict[str, Any]:
    import weight_slice_fiber_relations as ws

    return {"N-": ws.build_slice("N-"), "N+": ws.build_slice("N+")}


# ---------------------------------------------------------------------------------------------------------------------
# T1, T2: equivariance and the basepoint


def equivariance_failures(signs: list[int]) -> int:
    """Basis matrices C_k with D C_k D != signs[k] C_k."""
    import sympy as sp

    basis = slices()["N-"].c_basis
    d = sp.diag(*signs)
    return sum(1 for k, ck in enumerate(basis) if not (d * ck * d - signs[k] * ck).is_zero_matrix)


def basepoint_image(signs: list[int], anti: bool = False) -> str:
    """Where z -> D z (or D conj(z)) sends z_0(N-)."""
    import sympy as sp

    zm, zp = slices()["N-"].z0, slices()["N+"].z0
    image = sp.diag(*signs) * (zm.conjugate() if anti else zm)
    for label, target in (("z0(N+)", zp), ("-z0(N+)", -zp), ("z0(N-)", zm), ("-z0(N-)", -zm)):
        if sp.expand(image - target).is_zero_matrix:
            return label
    return "other"


# ---------------------------------------------------------------------------------------------------------------------
# Singular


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


# ---------------------------------------------------------------------------------------------------------------------
# T3: the global closure ideals


def closure_script(signs: list[int]) -> str:
    import strata_regularity as strata

    ideals = strata.closure_ideals()
    names = sorted({name for pair in CLOSURE_PAIRS for name in pair})
    lines = ["ring Z=0,(" + ",".join(f"z{k}" for k in range(1, 16)) + "),dp;"]
    for name in names:
        lines.append(f"ideal I_{name}=" + ",".join(str(p).replace(" ", "") for p in ideals[name]) + ";")
        lines.append(f"ideal S_{name}=std(I_{name});")
    lines.append("map phi=Z," + ",".join(f"({s})*z{k}" for k, s in enumerate(signs, start=1)) + ";")
    for source, target in CLOSURE_PAIRS:
        lines.append(f'print("RESULT {source}_to_{target} "+string(size(reduce(phi(I_{source}),S_{target}))));')
    for orbit, name in (("N-", "Nm"), ("N+", "Np")):
        point = ",".join(f"({x})" for x in slices()[orbit].boundary_point)
        lines.append(f"map at_{name}=Z,{point};")
        lines.append(f'print("RESULT point_{name} "+string(size(simplify(at_{name}(I_{name}),2))));')
    lines.append("quit;")
    return "\n".join(lines)


def run_closures(signs: list[int]) -> dict[str, int]:
    return {key: int(value) for key, value in _singular(closure_script(signs), "closures").items()}


# ---------------------------------------------------------------------------------------------------------------------
# T10: transversality of the N+ slice


def transversality() -> dict[str, int]:
    """Orbit tangent rank and joint ranks at z_0(N+) under G_2(C) x C^* (g_2 derivations and the scaling).

    The tangent space is the column space of the generators applied to z_0(N+); the joint rank adjoins the nine normal
    vectors of build_slice("N+"). A joint rank below 15 is the failure. No control is paired with it: fifteen columns
    with one of them repeated have rank at most 14 by counting, so that replacement tests nothing.
    """
    import sympy as sp
    import weight_slice_fiber_relations as weight

    piece = slices()["N+"]
    phase = weight._phase_matrix()
    generators = [phase * weight._derivation_matrix(k) * phase.inv() for k in range(len(weight.independent.DERS))]
    generators.append(sp.eye(15))
    tangent = sp.Matrix.hstack(*sp.Matrix.hstack(*[g * piece.z0 for g in generators]).columnspace())
    normals = [vector for _, vector in piece.normal]
    return {
        "generators": len(generators),
        "tangent_rank": tangent.shape[1],
        "joint_rank": sp.Matrix.hstack(tangent, *normals).rank(),
    }


# ---------------------------------------------------------------------------------------------------------------------
# T5: the slice map


def slice_map(signs: list[int]) -> dict[str, Any]:
    """Coordinates of D n_k(N-) in the N+ normal basis, when every image lies in its span."""
    import sympy as sp

    minus, plus = slices()["N-"], slices()["N+"]
    d = sp.diag(*signs)
    basis = sp.Matrix.hstack(*[vector for _, vector in plus.normal])
    gram = (basis.H * basis).inv()
    columns, outside = [], 0
    for _, vector in minus.normal:
        image = d * vector
        x = sp.simplify(gram * basis.H * image)
        if not sp.expand(basis * x - image).is_zero_matrix:
            outside += 1
        columns.append(x)
    matrix = sp.Matrix.hstack(*columns)
    support = [[r for r in range(9) if sp.simplify(matrix[r, c]) != 0] for c in range(9)]
    monomial = all(len(rows) == 1 for rows in support) and sorted(rows[0] for rows in support) == list(range(9))
    return {
        "outside_span": outside,
        "monomial": monomial,
        "image_of": [rows[0] + 1 if len(rows) == 1 else None for rows in support],
        "matrix": [[_gaussian_text(matrix[r, c]) for c in range(9)] for r in range(9)],
    }


def _gaussian_text(value: Any) -> str:
    import sympy as sp

    value = sp.nsimplify(sp.expand(value))
    re_part, im_part = sp.Rational(sp.re(value)), sp.Rational(sp.im(value))
    return f"({re_part})+({im_part})*i"


def _gaussian_value(text: str) -> Any:
    import sympy as sp

    found = re.fullmatch(r"\((.*)\)\+\((.*)\)\*i", text)
    if found is None:
        raise SystemExit(f"unreadable Gaussian rational {text}")
    return sp.Rational(found.group(1)) + sp.I * sp.Rational(found.group(2))


def p_images(slice_record: dict[str, Any]) -> list[str]:
    """(P s)_l as Singular text in s1..s9."""
    out = []
    for row in slice_record["matrix"]:
        terms = [f"({entry})*s{c + 1}" for c, entry in enumerate(row) if entry != "(0)+(0)*i"]
        out.append("+".join(terms) if terms else "0")
    return out


# ---------------------------------------------------------------------------------------------------------------------
# T6: the retained charts


def c_lines(path: Path) -> list[str]:
    lines = [line for line in path.read_text(encoding="utf-8").splitlines() if line.startswith("C[")]
    _require(len(lines) == 105, f"{path.name}: {len(lines)} C lines, expected 105")
    return lines


def c_entries(path: Path) -> dict[tuple[int, int], Any]:
    import sympy as sp

    s = sp.symbols("s1:10")
    names: dict[str, Any] = {f"s{k + 1}": s[k] for k in range(9)}
    names["i"] = sp.I
    out: dict[tuple[int, int], Any] = {}
    for line in c_lines(path):
        found = C_ENTRY.match(line)
        if found is None:
            raise SystemExit(f"{path.name}: unreadable C line {line[:60]}")
        a, b = int(found.group(1)), int(found.group(2))
        _require(a < b and found.groups()[3:] == (str(b), str(a), str(a), str(b)), f"{path.name}: C[{a},{b}] mirror")
        out[(a - 1, b - 1)] = sp.sympify(found.group(3).replace("^", "**"), locals=names)
    _require(len(out) == 105, f"{path.name}: {len(out)} distinct C entries")
    return out


def chart_binding(signs: list[int], slice_record: dict[str, Any]) -> dict[str, int]:
    """C_wp(P s) against D C_wm(s) D entry by entry, and C_wp against build_slice("N+")."""
    import sympy as sp

    s = sp.symbols("s1:10")
    minus, plus = c_entries(SOURCES["c_minus"]), c_entries(SOURCES["c_plus"])
    images = [
        sum((_gaussian_value(entry) * s[c] for c, entry in enumerate(row)), sp.Integer(0))
        for row in slice_record["matrix"]
    ]
    swap = dict(zip(s, images, strict=True))
    differ = sum(
        1
        for (a, b), entry in plus.items()
        if sp.expand(entry.subs(swap, simultaneous=True) - signs[a] * signs[b] * minus[(a, b)]) != 0
    )
    piece = slices()["N+"]
    z = piece.z0 + sum((s[k] * piece.normal[k][1] for k in range(9)), sp.zeros(15, 1))
    frame = sum((z[j] * piece.c_basis[j] for j in range(15)), sp.zeros(15))
    unbound = sum(1 for (a, b), entry in plus.items() if sp.expand(entry - frame[a, b]) != 0)
    return {"c_entries": len(plus), "transport_differ": differ, "np_frame_differ": unbound}


# ---------------------------------------------------------------------------------------------------------------------
# T7: the germs


def germ_text(path: Path) -> str:
    line = path.read_text(encoding="utf-8").splitlines()[GERM_LINE - 1]
    found = re.fullmatch(r"ideal J=(.*); J=std\(J\);", line)
    if found is None:
        raise SystemExit(f"{path.name}: line {GERM_LINE} is not the germ ideal")
    return found.group(1)


def germ_script(images: list[str]) -> str:
    return "\n".join(
        (
            "ring Rs=(0,i),(" + ",".join(SLICE) + "),dp; minpoly=i^2+1;",
            "map phi=Rs," + ",".join(images) + ";",
            f"ideal Wm={germ_text(SOURCES['c_minus'])}; ideal Wp={germ_text(SOURCES['c_plus'])};",
            f"ideal Im={germ_text(SOURCES['iso_minus'])}; ideal Ip={germ_text(SOURCES['iso_plus'])};",
            "ideal Wpb=phi(Wp); ideal Ipb=phi(Ip);",
            'print("RESULT w8_plus_in_minus "+string(size(reduce(Wpb,std(Wm)))));',
            'print("RESULT w8_minus_in_plus "+string(size(reduce(Wm,std(Wpb)))));',
            'print("RESULT iso_plus_in_minus "+string(size(reduce(Ipb,std(Im)))));',
            'print("RESULT iso_minus_in_plus "+string(size(reduce(Im,std(Ipb)))));',
            'print("RESULT w8_plus_raw_in_minus "+string(size(reduce(Wp,std(Wm)))));',
            "quit;",
        )
    )


def run_germs(slice_record: dict[str, Any]) -> dict[str, int]:
    return {key: int(value) for key, value in _singular(germ_script(p_images(slice_record)), "germs").items()}


# ---------------------------------------------------------------------------------------------------------------------
# T8, T9: the arcs in the N+ chart


def transported(name: str, slice_record: dict[str, Any]) -> list[str]:
    """The arc 'name' mapped by P, in N+ coordinates, as Singular text in t."""
    import sympy as sp

    r = sp.Symbol("r")
    arc = [sp.sympify(x.replace("^", "**"), locals={"r": r}) for x in ARCS[name]]
    out = []
    for row in slice_record["matrix"]:
        total = sp.expand(sum((_gaussian_value(entry) * arc[c] for c, entry in enumerate(row)), sp.Integer(0)))
        # Each term as (coefficient)*t^k: Singular reads t^2/4 as t^(2/4).
        terms = [f"({_gaussian_text(c)})*t^{k}" for (k,), c in sp.Poly(total, r).terms()] if total != 0 else []
        out.append("+".join(terms) if terms else "0")
    return out


def raw(name: str) -> list[str]:
    return [x.replace("r", "t") for x in ARCS[name]]


def arc_items(slice_record: dict[str, Any]) -> dict[str, list[str]]:
    items = {f"{name}-np": transported(name, slice_record) for name in ARCS}
    items["b-identity"] = raw("b")
    return items


def chart_script(items: dict[str, list[str]], limits: list[tuple[str, bool, bool]]) -> str:
    """Arcs and limits in the retained N+ chart: the first 149 lines of map-wp-qi.sing build W."""
    head = "\n".join(SOURCES["c_plus"].read_text(encoding="utf-8").splitlines()[:W_LINE])
    _require(head.rstrip().endswith("matrix W=dB*Dm+transpose(X)*aB*X;"), "map-wp-qi.sing no longer builds W at 149")
    selected = [
        line
        for line in SOURCES["selection_plus"].read_text(encoding="utf-8").splitlines()
        if line.startswith("RESULT selected ")
    ]
    _require(len(selected) == 1, "map-wp-qi.log: no single selected line")
    selection = selected[0].removeprefix("RESULT selected ").strip()
    _require(len(selection.split(",")) == 24, "the N+ selection does not have 24 generators")
    relations = []
    for line in SOURCES["relations_plus"].read_text(encoding="utf-8").splitlines():
        if line.startswith("RELATION "):
            terms = []
            for term in line.removeprefix("RELATION ").split():
                pair, coefficient = term.split(":")
                first, second = pair.split(",")
                terms.append(f"({coefficient})*y({first})*y({second})")
            relations.append("+".join(terms))
    _require(len(relations) == 144, f"relations-wp-qi.log holds {len(relations)} relations, expected 144")
    body = [
        head,
        "proc pf4(matrix A,int a,int b,int c,int d){ return(A[a,b]*A[c,d]-A[a,c]*A[b,d]+A[a,d]*A[b,c]); }",
        "ideal PF; int a; int b; int c; int d; int n=0;",
        "for(a=1;a<=6;a++){for(b=a+1;b<=7;b++){for(c=b+1;c<=8;c++){for(d=c+1;d<=9;d++){",
        " n++; PF[n]=pf4(W,a,b,c,d); }}}}",
        f"intvec sel={selection};",
        f"ideal JW={germ_text(SOURCES['c_plus'])}; ideal JI={germ_text(SOURCES['iso_plus'])};",
        "ring A=(0,i),(t),dp; minpoly=i^2+1;",
        "proc lowdeg(poly f){ int k=0; while(jet(f,k)==0){k++;} return(k); }",
        "int j; int q;",
    ]
    for tag, image in items.items():
        label = tag.replace("-", "")
        body += [
            f"map phi_{label}=r,{','.join(image)},0;",
            f"ideal jw_{label}=phi_{label}(JW); ideal ji_{label}=phi_{label}(JI);",
            f'print("RESULT {label}_jw_nonzero "+string(size(jw_{label})));',
            f'print("RESULT {label}_iso_nonzero "+string(size(ji_{label})));',
            f"matrix Ca_{label}=phi_{label}(C);",
            f"matrix C0_{label}=subst(Ca_{label},t,0); matrix C1_{label}=subst(Ca_{label},t,3/7);",
            f'print("RESULT {label}_rank_at_0 "+string(rank(C0_{label})));',
            f'print("RESULT {label}_rank_at_3_7 "+string(rank(C1_{label})));',
        ]
    for name, _moved, perturb in limits:
        label = f"{name}np" + ("p" if perturb else "")
        source = f"{name}np"
        body += [
            f"ideal P_{label}=phi_{source}(PF);",
            f"int nu_{label}=-1; int nuall_{label}=-1;",
            f"for(j=1;j<=size(sel);j++){{ if(P_{label}[sel[j]]!=0){{ if(nu_{label}<0 or lowdeg(P_{label}[sel[j]])"
            f"<nu_{label}){{nu_{label}=lowdeg(P_{label}[sel[j]]);}} }} }}",
            f"for(j=1;j<=126;j++){{ if(P_{label}[j]!=0){{ if(nuall_{label}<0 or lowdeg(P_{label}[j])<nuall_{label})"
            f"{{nuall_{label}=lowdeg(P_{label}[j]);}} }} }}",
            f'print("RESULT {label}_order_selected "+string(nu_{label}));',
            f'print("RESULT {label}_order_all "+string(nuall_{label}));',
            f"ideal yl_{label}; for(j=1;j<=size(sel);j++){{ yl_{label}[j]=subst(jet(P_{label}[sel[j]],nu_{label})"
            f"-jet(P_{label}[sel[j]],nu_{label}-1),t,1); }}",
            f"int nz_{label}=0; for(j=1;j<=size(sel);j++){{ if(yl_{label}[j]!=0){{nz_{label}++;}} }}",
            f'print("RESULT {label}_limit_nonzero "+string(nz_{label}));',
        ]
    body += [
        "ring Y=(0,i),(t,y(1..24)),dp; minpoly=i^2+1;",
        "ideal K=" + ",".join(relations) + ";",
        'print("RESULT relations "+string(ncols(K)));',
        'LIB "primdec.lib"; list Lp=minAssGTZ(K); int q; print("RESULT primes "+string(size(Lp)));',
    ]
    for name, _moved, perturb in limits:
        label = f"{name}np" + ("p" if perturb else "")
        shift = f"y_{label}[1]=y_{label}[1]+1;" if perturb else ""
        body += [
            f"ideal y_{label}=imap(A,yl_{label}); {shift} map at_{label}=Y,0,y_{label}[1..24];",
            f'print("RESULT {label}_relations_nonzero_at_limit "+string(size(simplify(at_{label}(K),2))));',
            "for(q=1;q<=size(Lp);q++){ ideal Pq=std(Lp[q]);",
            f' print("RESULT {label}_prime_"+string(q)+" "+string(mult(Pq))+","+string(size(jet(Pq,1)))',
            f' +","+string(size(simplify(at_{label}(Pq),2)))); }}',
        ]
    body.append("quit;")
    return "\n".join(body)


def run_chart(slice_record: dict[str, Any]) -> dict[str, Any]:
    items = arc_items(slice_record)
    limits = list(LIMITS)
    results = _singular(chart_script(items, limits), "chart")
    arcs = {}
    for tag, image in items.items():
        label = tag.replace("-", "")
        arcs[tag] = {
            "coordinates": dict(zip(SLICE, image, strict=True)),
            "jw_nonzero": int(results[f"{label}_jw_nonzero"]),
            "iso_nonzero": int(results[f"{label}_iso_nonzero"]),
            "rank_at_0": int(results[f"{label}_rank_at_0"]),
            "rank_at_3_7": int(results[f"{label}_rank_at_3_7"]),
        }
    out = []
    for name, moved, perturb in limits:
        label = f"{name}np" + ("p" if perturb else "")
        out.append(
            {
                "arc": name,
                "transported": moved,
                "perturbed": perturb,
                "order_selected": int(results[f"{label}_order_selected"]),
                "order_all": int(results[f"{label}_order_all"]),
                "limit_nonzero": int(results[f"{label}_limit_nonzero"]),
                "relations": int(results["relations"]),
                "relations_nonzero_at_limit": int(results[f"{label}_relations_nonzero_at_limit"]),
                # (degree, linear forms in the reduced basis, generators nonzero at the limit) of each prime of K(N+)
                "primes": sorted(
                    [int(x) for x in results[f"{label}_prime_{q}"].split(",")]
                    for q in range(1, int(results["primes"]) + 1)
                ),
            }
        )
    return {"arcs": arcs, "limits": out}


# ---------------------------------------------------------------------------------------------------------------------
# The record


def map_item(name: str) -> dict[str, Any]:
    signs = MAPS[name]
    return {
        "signs": signs,
        "equivariance_failures": equivariance_failures(signs),
        "basepoint": basepoint_image(signs),
        "closures": run_closures(signs),
    }


def build() -> dict[str, Any]:
    names = list(MAPS)
    rows = parallel.ordered_map(map_item, names, min_items=2)
    maps = dict(zip(names, rows, strict=True))
    maps["chi16"] = {"anti_linear": True, "basepoint": basepoint_image([1] * 15, anti=True)}
    record_slice = slice_map(MAPS["chi8"])
    record: dict[str, Any] = {
        "schema": SCHEMA,
        "inputs": {
            "producer_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            **{f"{key}_sha256": hashlib.sha256(path.read_bytes()).hexdigest() for key, path in sorted(SOURCES.items())},
        },
        "maps": maps,
        "transversality": transversality(),
        "slice_map": record_slice,
    }
    if record_slice["outside_span"] == 0:
        record["chart"] = chart_binding(MAPS["chi8"], record_slice)
        record["germs"] = run_germs(record_slice)
        record.update(run_chart(record_slice))
    return record


def verdicts(record: dict[str, Any]) -> list[str]:
    """The predictions of predictions.md, checked against a record; an empty list means every one held."""
    out: list[str] = []
    maps = record["maps"]
    chi8 = maps["chi8"]
    if chi8["equivariance_failures"] != 0:
        out.append(f"T1: chi_8 fails equivariance on {chi8['equivariance_failures']} basis matrices")
    if chi8["basepoint"] != "z0(N+)":
        out.append(f"T2: chi_8 sends z0(N-) to {chi8['basepoint']}")
    closures = chi8["closures"]
    for source, target in CLOSURE_PAIRS:
        if closures.get(f"{source}_to_{target}") != 0:
            out.append(f"T3: chi_8 does not carry {source} into {target}")
    if closures.get("point_Nm") != 0 or closures.get("point_Np") != 0:
        out.append("T3: a boundary point leaves its closure")
    if maps["chi4"]["equivariance_failures"] != 0 or maps["chi4"]["basepoint"] != "z0(N-)":
        out.append(f"control chi_4: equivariance {maps['chi4']['equivariance_failures']}, {maps['chi4']['basepoint']}")
    if maps["chi9"]["basepoint"] != "-z0(N+)":
        out.append(f"chi_9: basepoint {maps['chi9']['basepoint']}, expected -z0(N+)")
    if maps["chi16"]["basepoint"] in ("z0(N+)", "-z0(N+)"):
        out.append("control chi_16: the conjugation sends z0(N-) to +-z0(N+)")
    if maps["broken"]["equivariance_failures"] == 0:
        out.append("control broken: a non-character diagonal passes T1")
    for exchange in ("Nm_to_Np", "Np_to_Nm"):
        if maps["chi4"]["closures"].get(exchange, 0) == 0:
            out.append(f"control chi_4: the image of {exchange[:2]} stays in the closure of {exchange[-2:]}")
    stale = [f"{a}_to_{b}" for a, b in CLOSURE_PAIRS if maps["broken"]["closures"].get(f"{a}_to_{b}", 0) == 0]
    if stale:
        out.append(f"control broken: closure pairs {stale} pass with a non-character diagonal")
    t10 = record["transversality"]
    if t10["tangent_rank"] != 6 or t10["joint_rank"] != 15:
        out.append(f"T10: tangent rank {t10['tangent_rank']}, joint rank {t10['joint_rank']}, expected 6 and 15")
    slice_record = record["slice_map"]
    if slice_record["outside_span"] != 0 or not slice_record["monomial"]:
        out.append(f"T5: slice map outside {slice_record['outside_span']}, monomial {slice_record['monomial']}")
        return out
    if slice_record["image_of"] != [1, 2, 3, 5, 4, 6, 8, 7, 9]:
        out.append(f"T5: slice permutation {slice_record['image_of']}, expected (4 5)(7 8)")
    entries = sorted({x for row in slice_record["matrix"] for x in row})
    if entries != ["(-1)+(0)*i", "(0)+(0)*i"]:
        out.append(f"T5: slice matrix entries {entries}, expected 0 and -1")
    support = [[c for c, x in enumerate(row) if x != "(0)+(0)*i"] for row in slice_record["matrix"]]
    if any(len(cols) != 1 for cols in support) or sorted(c for cols in support for c in cols) != list(range(9)):
        out.append("T5: the slice matrix is not a signed permutation")
    if record["chart"] != {"c_entries": 105, "transport_differ": 0, "np_frame_differ": 0}:
        out.append(f"T6: chart {record['chart']}")
    germs = record["germs"]
    for key in ("w8_plus_in_minus", "w8_minus_in_plus", "iso_plus_in_minus", "iso_minus_in_plus"):
        if germs.get(key) != 0:
            out.append(f"T7: {key} = {germs.get(key)}")
    if germs.get("w8_plus_raw_in_minus", 0) == 0:
        out.append("control germs: the N+ W8 germ without P lies in the N- germ")
    arcs = record["arcs"]
    for name in ARCS:
        row = arcs[f"{name}-np"]
        if row["jw_nonzero"] != 0 or row["iso_nonzero"] == 0:
            out.append(f"T8: arc {name} at N+: J_W8 {row['jw_nonzero']} nonzero, Iso {row['iso_nonzero']} nonzero")
        if row["rank_at_0"] != 6 or row["rank_at_3_7"] != 10:
            out.append(f"T8: arc {name} at N+: ranks {row['rank_at_0']}, {row['rank_at_3_7']}")
    if arcs["b-identity"]["jw_nonzero"] == 0:
        out.append("control identity chart: arc b without P stays in V(J_W8(N+))")
    if arcs["b-identity"]["rank_at_3_7"] == 10:
        out.append("control identity chart: arc b without P keeps rank 10 at r = 3/7")
    found = {(x["arc"], x["transported"], x["perturbed"]) for x in record["limits"]}
    if found != set(LIMITS) or len(record["limits"]) != len(LIMITS):
        out.append(f"T9: limit entries {sorted(found)}")
    for limit in record["limits"]:
        limit_key = (limit["arc"], limit["transported"], limit["perturbed"])
        if limit_key not in LIMITS:
            continue
        order, on_k, holding_expected = LIMITS[limit_key]
        label = f"T9: limit of P {limit['arc']}{' moved' if limit['perturbed'] else ''}"
        if limit["limit_nonzero"] <= 0:
            out.append(f"{label}: the limit vector is zero")
        if [p[0] for p in limit["primes"]] != [20, 30]:
            out.append(f"{label}: primes of degrees {[p[0] for p in limit['primes']]}")
        holding = {p[0] for p in limit["primes"] if p[2] == 0}
        if holding_expected is not None and holding != holding_expected:
            out.append(f"{label}: on the primes of degrees {sorted(holding)}")
        if limit["order_selected"] != order or limit["order_all"] != order or limit["relations"] != 144:
            out.append(f"{label}: orders {limit['order_selected']}, {limit['order_all']}")
        if (limit["relations_nonzero_at_limit"] == 0) != on_k:
            out.append(f"{label}: {limit['relations_nonzero_at_limit']} relations nonzero, on V(K) {on_k}")
    return out


def self_test() -> list[str]:
    """The retained record passes, and each of the twenty-six mutated records is rejected.

    A mutant alters one recorded field, so the test covers the verdict function; the mathematical controls run inside
    --check.
    """
    problems: list[str] = []
    record = json.loads(RECORD.read_text(encoding="utf-8"))
    if verdicts(record):
        problems.append(f"the retained record fails: {verdicts(record)}")
    mutants: list[tuple[str, Any]] = [
        ("maps.chi8.equivariance_failures", 1),
        ("maps.chi8.basepoint", "-z0(N+)"),
        ("maps.chi8.closures.W8_to_W8", 1),
        ("maps.chi8.closures.Iso_to_Iso", 1),
        ("maps.chi4.basepoint", "z0(N+)"),
        ("maps.chi16.basepoint", "z0(N+)"),
        ("maps.broken.equivariance_failures", 0),
        ("slice_map.outside_span", 1),
        ("slice_map.image_of", [1, 2, 3, 4, 5, 6, 7, 8, 9]),
        ("slice_map.matrix.0.0", "(1)+(0)*i"),
        ("slice_map.matrix.0.1", "(-1)+(0)*i"),
        ("limits.1.limit_nonzero", 0),
        ("chart.transport_differ", 1),
        ("germs.iso_minus_in_plus", 1),
        ("arcs.b-np.jw_nonzero", 1),
        ("arcs.c-np.rank_at_3_7", 12),
        ("arcs.b-identity.jw_nonzero", 0),
        ("limits.0.relations_nonzero_at_limit", 3),
        ("limits.1.primes.1.2", 5),
        ("limits.3.relations_nonzero_at_limit", 0),
        ("transversality.joint_rank", 14),
        ("transversality.tangent_rank", 5),
        ("maps.broken.closures.W8_to_W8", 0),
        ("arcs.b-identity.rank_at_3_7", 10),
        ("maps.chi4.closures.Nm_to_Np", 0),
        ("germs.w8_plus_raw_in_minus", 0),
    ]
    for path, value in mutants:
        mutant = json.loads(json.dumps(record))
        node: Any = mutant
        keys = path.split(".")
        for key in keys[:-1]:
            node = node[int(key)] if isinstance(node, list) else node[key]
        last = keys[-1]
        if isinstance(node, list):
            node[int(last)] = value
        else:
            node[last] = value
        if not verdicts(mutant):
            problems.append(f"mutant {path} = {value!r} passes")
    if chi(8) == broken() or sorted(set(broken())) != [-1, 1]:
        problems.append("the broken diagonal equals chi_8")
    return problems


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="recompute and compare with result.json")
    mode.add_argument("--self-test", action="store_true", help="each mutated record is rejected; no Singular")
    a = ap.parse_args()
    if a.self_test:
        problems = self_test()
        print("w8_np_chi8_transport self-test:", "PASS" if not problems else f"FAIL {problems}")
        return 0 if not problems else 1
    record = build()
    failed = verdicts(record)
    record["predictions_held"] = not failed
    record["failed_predictions"] = failed
    text = json.dumps(record, indent=2, sort_keys=True) + "\n"
    if a.check:
        same = RECORD.read_text(encoding="utf-8") == text
        print(
            "w8_np_chi8_transport:",
            "record reproduced" if same else "record differs",
            "; predictions held" if not failed else f"; failed {failed}",
        )
        return 0 if same and not failed else 1
    if failed:
        scratch = HERE / "result-failed.json"
        scratch.write_text(text, encoding="utf-8")
        print("w8_np_chi8_transport: predictions failed, wrote", scratch.name, failed)
        return 1
    RECORD.write_text(text, encoding="utf-8")
    print("w8_np_chi8_transport: wrote", RECORD.name, "; predictions held")
    return 0


if __name__ == "__main__":
    sys.exit(main())
