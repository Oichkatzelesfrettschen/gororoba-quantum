"""Real arcs of W8 into the N- basepoint on the weight slice: two controls and two rejecting arcs (MATH-309).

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

The coordinates s are complex coordinates of real A_5 elements (A5-411: the doubly pure real locus is all of C^15),
so every arc here is a real arc in the physical coordinates (Re z, Im z); the factor i in C(s) is not an obstruction.

Run from the repository root with Singular 4.4 on PATH:
    "$PYTHON" docs/evidence/a5-exceptional-fibers/working/runs/w8-nm-real-limits/w8_nm_real_limits.py [--check]
Without --check it writes result.json; with --check it recomputes and exits 1 when the record differs.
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

RECORD = HERE / "result.json"
SCHEMA = "gororoba.a5.w8-nm-real-limits/1"
SOURCE = HERE.parent / "w8-induced-slice-map" / "map-wm-qi.sing"
TIMEOUT_SECONDS = 1800
SLICE = ("s1", "s2", "s3", "s4", "s5", "s6", "s7", "s8", "s9")
ARCS: dict[str, tuple[str, ...]] = {
    "a": ("r", "2*r", "3*r", "0", "5*r", "7*r", "0", "11*r", "(-197/4)*r"),
    "b": ("r", "2*r", "0", "0", "0", "3*r", "0", "5*r^3", "-10*r^3"),
    "b-flip": ("r", "2*r", "0", "0", "0", "3*r", "0", "5*r^3", "10*r^3"),
    "iso": ("r", "2*r", "3*r", "0", "5*r", "7*r", "0", "0", "(-109/4)*r"),
}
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


def run_arc(name: str) -> dict[str, Any]:
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / f"{name}.sing"
        path.write_text(script(ARCS[name]), encoding="utf-8")
        done = subprocess.run(
            ["Singular", "-q", "--no-rc", str(path)],
            capture_output=True,
            text=True,
            timeout=TIMEOUT_SECONDS,
            check=False,
        )
    _require(done.returncode == 0, f"arc {name}: Singular exit {done.returncode}: {done.stderr[-400:]}")
    _require("error" not in done.stdout, f"arc {name}: Singular reported an error: {done.stdout[-400:]}")
    results: dict[str, str] = {}
    for line in done.stdout.splitlines():
        found = RESULT.match(line)
        if found:
            results[found.group(1)] = found.group(2)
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
    return {
        "schema": SCHEMA,
        "inputs": {
            "producer_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "c_source": str(SOURCE.relative_to(ROOT)),
            "c_source_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        },
        "germs": {"J_W8": J_W8, "J_Iso": J_ISO},
        "arcs": dict(zip(names, rows, strict=True)),
    }


def verdicts(record: dict[str, Any]) -> list[str]:
    """The predictions of predictions.md, checked against a record; an empty list means every one held."""
    out: list[str] = []
    arcs = record["arcs"]
    for name, order in (("a", 2), ("b", 4)):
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
    flip = arcs["b-flip"]
    if all(x == "0" for x in flip["jw_on_arc"]) or flip["minors12_nonzero"] == 0:
        out.append("b-flip: the mutated arc stays in V(J_W8) or keeps rank 10")
    iso = arcs["iso"]
    if any(x != "0" for x in iso["iso_on_arc"]) or iso["rank_at_3_7"] != 10:
        out.append("iso: the Iso control leaves the Iso germ or the rank-10 locus")
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true", help="recompute and compare with result.json")
    a = ap.parse_args()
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
    RECORD.write_text(text, encoding="utf-8")
    print("w8_nm_real_limits: wrote", RECORD.name, "; predictions held" if not failed else f"; failed {failed}")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
