"""Exact check of the W8 special-fiber sub-loci from w8-12h and the minimal mutation test on span_C(e_0, e_3).

Claim. The post-merge analysis of 2026-11-29 states two groups of facts that follow pull requests 1077 (w8-12h, ledger
row A5-713) and 1081 (a5-scalar-mutation-identifiability, ledger row A5-720);
docs/evidence/a5-w8-special-fiber-subloci/predictions.md states each one as W1 to W8 and M1 to M4 with its falsifier,
written before the first run (commit 0fb0b70cb):

- W1 to W8: in the four retained finite-field cells of docs/evidence/a5-weight-slice-unit-cells/w8-12h (W8 -> N- and
  W8 -> N+ at i = 10754 and i = 21255 modulo 32009) and in characteristic 0 over Q(i) at N- and N+, restricting the
  unit-cleared Nakayama Pfaffians G_r[1..24] modulo the slice ideal J_r to two closed coordinate sections
  S_1 = V(J_r + (s_1, s_2, s_4, s_5, s_6)) and S_2 = V(J_r + (s_2, s_4, s_5, s_7, s_8)) = V(s_3 s_6 + s_1 s_9) and
  eliminating the Rees parameter t produces two exact special-fiber ideals L_1 = L(S_1) and L_2 = L(S_2) inside the
  actual special fiber V_+(L) = Proj(F(I)) subseteq V_+(K) = C_20 cup C_30. V_+(L_1) is a Veronese surface v_2(P^2)
  (affine dimension 3, degree 4, 24 minimal generators) in C_20 extending the single-coordinate point witness e_7;
  V_+(L_2) is a rational normal surface scroll S(2, 3) (affine dimension 3, degree 5, 27 minimal generators) in C_30
  whose linear section y_4 = y_8 = y_17 = y_20 = 0 (equivalently the weight-5 quasi-homogeneous arc limit along
  s_1 = u t, s_6 = v t, s_3 = u t^3, s_9 = -v t^3) is a twisted cubic V_+(I_C) = v_3(P^1) (affine dimension 2,
  degree 3, 23 minimal generators) in C_30 extending the single-coordinate point witnesses e_1 and e_24; the
  intersection V_+(L_1 + L_2) = V_+(L(S_1 cap S_2)) = V_+(L_1) cap (C_20 cap C_30) is a smooth conic (affine
  dimension 2, degree 2, 22 minimal generators) on the Veronese surface; the twisted cubic is disjoint from the
  Veronese surface and misses V_+(L_1) cap V_+(L_2) and C_20 cap C_30; and these sub-loci have codimension 3 and 4
  inside V_+(K) = C_20 cup C_30 and do not classify the rest of the fiber.
- M1 to M4: on the two-dimensional quaternion subspace H_03 = span_C(e_0, e_3) under
  x *_t y = (xy + yx)/2 + t(xy - yx)/2 in cd_core, L^(t)_(e_1 + i e_2) acts as the rank-1 operator
  |e_1 + i e_2><e_0 - i t e_3| with right kernel vector t e_0 + i e_3, right coimage vector e_0 - i t e_3 and squared
  Frobenius norm 2(1 + t^2). The commutator-leg and
  kernel-projection ratio p_leg(t) = ||L^(t)_(e_1 + i e_2)(i e_3)||^2 / ||L^(t)_(e_1 + i e_2)|_(H_03)||_F^2 equals
  t^2 / (1 + t^2) (1/2 at |t| = 1, 4/5 at |t| = 2, 1/5 at |t| = 1/2, 9/10 at t = -3 and 0 at t = 0). On the single
  fixed prepared state |0_prep> = (e_0 + i e_3) / sqrt(2), fixed normalization C = 10 gives P_0(t) = (1 - t)^2 / 10
  (colliding at 1/10 for t = 2 and t = 0) while per-t operator renormalization gives (1 - t)^2 / (2(1 + t^2))
  (colliding at 1/10 for t = 2 and t = 1/2); pairing |0_prep> with |1_prep> = (e_0 - i e_3) / sqrt(2) under fixed
  normalization C = 10 gives ((1 - t)^2 / 10, (1 + t)^2 / 10), which separates every t and recovers both t and
  t^2 / (1 + t^2) from fixed-C quantities alone.

Arithmetic. Singular 4.4 in global degree reverse lexicographical order (dp) over Q(i) and F_32009 for W1 to W8; Python
Fraction on cd_core.cd_multiply_exact for M1 to M4. No float and no random draw enter. Independent items map through
parallel.ordered_map in input order.

    "$PYTHON" -B -W error scripts/a5_w8_special_fiber_subloci.py --out PATH
    "$PYTHON" -B -W error scripts/a5_w8_special_fiber_subloci.py --check PATH
    "$PYTHON" -B -W error scripts/a5_w8_special_fiber_subloci.py --self-test
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import subprocess
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
sys.path.insert(0, str(ROOT / "docs" / "evidence" / "a5-kernel-attachments"))

import w8_component_models as wm  # noqa: E402

import cd_core  # noqa: E402
import parallel  # noqa: E402

SCHEMA = "gororoba.a5.w8-special-fiber-subloci/1"
PREDICTIONS_COMMIT = "0fb0b70cb"
W8_12H_DIR = ROOT / "docs" / "evidence" / "a5-weight-slice-unit-cells" / "w8-12h"
W8_12H_SHA256SUMS = W8_12H_DIR / "SHA256SUMS"
DIMENSION = 32
GENERATORS = 24
FIXED_NORMALIZATION_C = Fraction(10)
FIXED_GRID_NORMALIZATION_C = Fraction(20)

W8_CELLS: tuple[tuple[str, int, int], ...] = (
    ("N-", 0, 0),
    ("N-", 32009, 10754),
    ("N-", 32009, 21255),
    ("N+", 0, 0),
    ("N+", 32009, 10754),
    ("N+", 32009, 21255),
)
"""The six W8 cells: characteristic 0 over Q(i) and both modular roots of -1 modulo 32009 at N- and N+."""

SELECTED_PFAFFIANS: list[int] = [
    12,
    15,
    18,
    27,
    28,
    30,
    31,
    33,
    35,
    47,
    49,
    51,
    52,
    54,
    55,
    84,
    102,
    104,
    106,
    109,
    123,
    124,
    125,
    126,
]
GENERATOR_WEIGHTS: list[int] = [5, 4, 5, 6, 7, 5, 8, 6, 7, 5, 3, 4, 4, 5, 5, 3, 6, 4, 5, 6, 3, 3, 4, 5]

LIFT_10754: dict[str, str] = {
    "1": "1",
    "-1": "-1",
    "2": "2",
    "-2": "-2",
    "4": "4",
    "16004": "(-1/2)",
    "10754": "(i)",
    "-10754": "(-i)",
    "5377": "(1/2*i)",
    "-5377": "(-1/2*i)",
    "-10501": "(2*i)",
    "10501": "(-2*i)",
}
"""Exact lift of the 12 modular relation residues at i = 10754 modulo 32009 to (1/2) Z[i] subset Q(i)."""

EXPECTED_CELL_INVARIANTS: dict[str, Any] = {
    "germ_before": [6, 2, 3],
    "germ_after": [6, 2, 3],
    "nakayama_count": 24,
    "selected_pfaffians": SELECTED_PFAFFIANS,
    "generator_weights": GENERATOR_WEIGHTS,
    "unit_identity_bad": 0,
    "all_positive_degree": 1,
    "k_ideal": [6, 50, 144],
    "c20": [6, 20, 45],
    "c30": [6, 30, 94],
    "c20_cap_c30": [5, 10, 31],
    "l1_veronese": [3, 4, 24],
    "l2_scroll": [3, 5, 27],
    "ic_twisted_cubic": [2, 3, 23],
    "iconic_intersection": [2, 2, 22],
    "l1_equals_veronese_matrix": True,
    "l2_equals_scroll_matrix": True,
    "ic_equals_hankel_cubic": True,
    "ic_equals_weight5_arc_limit": True,
    "iconic_equals_s1_cap_s2_rees": True,
    "iconic_equals_l1_cap_c30": True,
    "iconic_equals_l1_cap_c20_cap_c30": True,
    "l1_in_c20": True,
    "l1_in_c30": False,
    "l2_in_c30": True,
    "l2_in_c20": False,
    "ic_in_c30": True,
    "c20_in_l1": False,
    "c30_in_l2": False,
    "c30_in_ic": False,
    "dim_ic_cap_l1": 0,
    "dim_ic_cap_iconic": 0,
    "dim_ic_cap_c20": 0,
    "dim_ic_cap_c20_cap_c30": 0,
    "e7_in_l1": True,
    "e7_in_l2": False,
    "e7_in_c30": False,
    "e1_in_ic": True,
    "e1_in_l1": False,
    "e1_in_c20": False,
    "e24_in_ic": True,
    "e24_in_l1": False,
    "e24_in_c20": False,
    "e4_in_iconic": True,
    "e20_in_iconic": True,
    "e4_in_ic": False,
    "e20_in_ic": False,
}

W8_CONTROLS: tuple[str, ...] = (
    "C-W1_shifted_unit_factor",
    "C-W2_flipped_veronese_y7_sign",
    "C-W3_flipped_scroll_y20_sign",
    "C-W4_reversed_arc_s9_sign",
    "C-W5_flipped_linear30_y8_y17_sign",
    "C-W6_full_scroll_intersects_veronese",
    "C-W7_conic_point_e4_fails_exclusive_witness",
    "C-W8_reversed_component_inclusion",
)

MUTATION_TS: tuple[Fraction, ...] = (
    Fraction(0),
    Fraction(1, 2),
    Fraction(1),
    Fraction(-1),
    Fraction(2),
    Fraction(-2),
    Fraction(-3),
)
EXPECTED_LEG_PROBABILITIES: dict[str, str] = {
    "0": "0",
    "1/2": "1/5",
    "1": "1/2",
    "-1": "1/2",
    "2": "4/5",
    "-2": "4/5",
    "-3": "9/10",
}
EXPECTED_FIXED_P0: dict[str, str] = {
    "0": "1/10",
    "1/2": "1/40",
    "1": "0",
    "-1": "2/5",
    "2": "1/10",
    "-2": "9/10",
    "-3": "8/5",
}
EXPECTED_FIXED_P1: dict[str, str] = {
    "0": "1/10",
    "1/2": "9/40",
    "1": "2/5",
    "-1": "0",
    "2": "9/10",
    "-2": "1/10",
    "-3": "2/5",
}
EXPECTED_FIXED_C20_P0: dict[str, str] = {
    "0": "1/20",
    "1/2": "1/80",
    "1": "0",
    "-1": "1/5",
    "2": "1/20",
    "-2": "9/20",
    "-3": "4/5",
}
EXPECTED_FIXED_C20_P1: dict[str, str] = {
    "0": "1/20",
    "1/2": "9/80",
    "1": "1/5",
    "-1": "0",
    "2": "9/20",
    "-2": "1/20",
    "-3": "1/5",
}
EXPECTED_COIMAGE_OVERLAP_P0: dict[str, str] = {
    "0": "1/2",
    "1/2": "1/10",
    "1": "0",
    "-1": "1",
    "2": "1/10",
    "-2": "9/10",
    "-3": "4/5",
}

TWIST_Q: dict[int, Fraction] = {2: Fraction(7, 5), 3: Fraction(1, 5)}
ComplexVector = list[tuple[Fraction, Fraction]]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(f"a5_w8_special_fiber_subloci: {message}")


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def parse_w8_12h_sha256sums() -> dict[str, str]:
    manifest: dict[str, str] = {}
    for line in W8_12H_SHA256SUMS.read_text(encoding="utf-8").splitlines():
        text = line.strip()
        if text:
            digest, name = text.split()
            manifest[name] = digest
    return manifest


def retained_input_digests() -> dict[str, str]:
    manifest = parse_w8_12h_sha256sums()
    require(len(manifest) == 10, f"expected 10 entries in w8-12h/SHA256SUMS, found {len(manifest)}")
    verified: dict[str, str] = {}
    for name, expected_digest in sorted(manifest.items()):
        actual_digest = sha256_file(W8_12H_DIR / name)
        require(actual_digest == expected_digest, f"w8-12h/{name} digest {actual_digest} != {expected_digest}")
        verified[name] = actual_digest
    return verified


def cell_tag(orbit: str) -> str:
    require(orbit in ("N-", "N+"), f"unknown orbit {orbit!r}")
    return "Nm" if orbit == "N-" else "Np"


def extract_rloc_prefix(orbit: str, characteristic: int, root: int, sing_text: str | None = None) -> str:
    """Extract the retained w8-12h Singular script through rloc unit removal, skipping the 300-product syzygy."""
    tag = cell_tag(orbit)
    file_root = root if characteristic != 0 else 10754
    sing_path = W8_12H_DIR / f"w8-{tag}-{file_root}.sing"
    source_text = sing_text if sing_text is not None else sing_path.read_text(encoding="utf-8")
    out_lines: list[str] = []
    skip_products = False
    found_ow = False
    for line in source_text.splitlines():
        if line.startswith("ring r=") and characteristic == 0:
            out_lines.append(
                "ring r=(0,i),(s1,s2,s3,s4,s5,s6,s7,s8,s9),wp(1,1,3,2,2,1,4,4,3); minpoly=i^2+1; option(redSB);"
            )
            continue
        if line.startswith("ring rloc=") and characteristic == 0:
            out_lines.append(
                "ring rloc=(0,i),(s1,s3,s4,s5,s6,s7,s8,s9,s2),(a(1,3,2,2,1,4,4,3,0),dp); minpoly=i^2+1; option(redSB);"
            )
            continue
        if line.startswith("list IX; ideal P;"):
            skip_products = True
        if line.startswith('"STAGE rees_start"'):
            skip_products = False
        if line.startswith("intvec ow="):
            found_ow = True
            break
        if not skip_products:
            out_lines.append(line)
    require(found_ow, f"{sing_path.name} lacks the intvec ow= marker")
    return "\n".join(out_lines) + "\n"


def k_ideal_polynomials(
    orbit: str,
    characteristic: int,
    root: int,
    out_text: str | None = None,
    expected_count: int = 144,
) -> str:
    """Build the 144 quadrics of K from the retained REL lines of w8-12h (lifted to Q(i) when characteristic == 0)."""
    tag = cell_tag(orbit)
    file_root = root if characteristic != 0 else 10754
    out_path = W8_12H_DIR / f"w8-{tag}-{file_root}.out"
    source_text = out_text if out_text is not None else out_path.read_text(encoding="utf-8")
    polynomials: list[str] = []
    for line in source_text.splitlines():
        if line.startswith("REL "):
            terms: list[str] = []
            for token in line.split()[1:]:
                pair_text, sep, coeff_text = token.partition(":")
                require(sep == ":" and coeff_text != "", f"malformed REL token {token!r}")
                first_str, second_str = pair_text.split(",")
                first, second = int(first_str), int(second_str)
                if characteristic == 0:
                    require(coeff_text in LIFT_10754, f"unmapped residue {coeff_text!r} in {out_path.name}")
                    coeff = LIFT_10754[coeff_text]
                else:
                    coeff = coeff_text
                terms.append(f"({coeff})*y({first})*y({second})")
            polynomials.append("+".join(terms))
    require(
        len(polynomials) == expected_count,
        f"expected {expected_count} REL lines in {out_path.name}, found {len(polynomials)}",
    )
    return ",\n".join(polynomials)


def point_eval_expr(ideal_name: str, active_index: int) -> str:
    substitutions = ",".join(f"y({idx}),{1 if idx == active_index else 0}" for idx in range(1, GENERATORS + 1))
    return f"size(subst({ideal_name},{substitutions}))==0"


def build_w8_cell_script(orbit: str, characteristic: int, root: int) -> str:
    prefix = extract_rloc_prefix(orbit, characteristic, root)
    ring_spec = "(0,i)" if characteristic == 0 else str(characteristic)
    minpoly = "minpoly = i^2 + 1;" if characteristic == 0 else f"number i = {root};"
    s_i = "i" if orbit == "N-" else "(-i)"
    k_str = k_ideal_polynomials(orbit, characteristic, root)
    lin20_str = ",".join(wm.render(f) for f in wm.forms_at(orbit, wm.LINEAR20))
    lin30_str = ",".join(wm.render(f) for f in wm.forms_at(orbit, wm.LINEAR30))
    suffix = f"""
print("RESULT nakayama_count " + string(g));
print("RESULT selected_pfaffians " + string(sel));
print("RESULT generator_weights " + string(gw));
print("RESULT unit_identity_bad " + string(ubadn));
print("RESULT all_positive_degree " + string(upos));

ring R = {ring_spec},(t,s1,s2,s3,s4,s5,s6,s7,s8,s9,uu,vv,y(1..24)),dp;
{minpoly}
option(redSB);
ideal Gr = imap(rloc, Gr);
ideal Jr = imap(rloc, Jr);
print("RESULT jr_gen3 " + string(Jr[3]));

ideal JS1 = Jr + ideal(s1, s2, s4, s5, s6);
ideal B1 = JS1;
for (int k1 = 1; k1 <= 24; k1++) {{ B1[size(B1) + 1] = y(k1) - t * Gr[k1]; }}
ideal Rees1 = eliminate(B1, t);

ideal JS2 = Jr + ideal(s2, s4, s5, s7, s8);
ideal B2 = JS2;
for (int k2 = 1; k2 <= 24; k2++) {{ B2[size(B2) + 1] = y(k2) - t * Gr[k2]; }}
ideal Rees2 = eliminate(B2, t);

ideal JS12 = JS1 + JS2;
ideal B12 = JS12;
for (int k12 = 1; k12 <= 24; k12++) {{ B12[size(B12) + 1] = y(k12) - t * Gr[k12]; }}
ideal Rees12 = eliminate(B12, t);

ideal Crel;
for (int ka = 1; ka <= 24; ka++) {{
  poly pc = subst(Gr[ka], s2, 0, s4, 0, s5, 0, s7, 0, s8, 0);
  pc = subst(pc, s1, uu * t, s6, vv * t, s3, uu * t^3, s9, -vv * t^3);
  poly plead = subst(jet(pc, 8) / t^5, t, 0);
  Crel[ka] = y(ka) - plead;
}}
ideal IC0 = elim(Crel, s1 * s2 * s3 * s4 * s5 * s6 * s7 * s8 * s9 * uu * vv * t);

ring Ry = {ring_spec},(y(1..24)),dp;
{minpoly}
option(redSB);
map fib = R, 0, 0,0,0,0,0,0,0,0,0, 0,0, y(1..24);
ideal L1 = std(simplify(fib(Rees1), 2));
ideal L2 = std(simplify(fib(Rees2), 2));
ideal L12 = std(simplify(fib(Rees12), 2));
ideal IC = std(L2 + ideal(y(4), y(8), y(17), y(20)));
ideal IC_arc = std(imap(R, IC0));
ideal ICONIC = std(L1 + L2);

ideal K = std(ideal({k_str}));
ideal LIN20 = {lin20_str};
ideal LIN30 = {lin30_str};
ideal C30 = std(K + LIN30);
ideal C20 = std(quotient(std(K + LIN20), ideal(y(7))));
ideal CAP = std(C20 + C30);

matrix MV[3][3] =
  y(20), ({s_i}) * y(9), y(8),
  ({s_i}) * y(9), 2 * ({s_i}) * y(7), ({s_i}) * y(5),
  y(8), ({s_i}) * y(5), y(4);
ideal Ver1 = minor(MV, 2), y(1), y(2), y(3), y(6), y(8) + y(17), y(10), y(11), y(12), y(13),
  y(14), y(15), y(16), y(18), y(19), y(21), y(22), y(23), y(24);
Ver1 = std(Ver1);

matrix M2[2][5] =
  y(1), y(3), y(15), y(4), y(8),
  -y(3), y(15), y(24), -y(8), -y(20);
ideal Scroll2 = minor(M2, 2), y(2), y(5), y(6), y(7), y(8) + y(17), y(9), y(10), y(11), y(12),
  y(13), y(14), y(16), y(18), y(19), y(21), y(22), y(23);
Scroll2 = std(Scroll2);
ideal Cubic3 = std(Scroll2 + ideal(y(4), y(8), y(17), y(20)));

ideal L1_cap_C30 = std(L1 + C30);
ideal L1_cap_CAP = std(L1 + CAP);

print("RESULT k_ideal " + string(dim(K)) + "," + string(mult(K)) + "," + string(size(minbase(K))));
print("RESULT c20 " + string(dim(C20)) + "," + string(mult(C20)) + "," + string(size(minbase(C20))));
print("RESULT c30 " + string(dim(C30)) + "," + string(mult(C30)) + "," + string(size(minbase(C30))));
print("RESULT c20_cap_c30 " + string(dim(CAP)) + "," + string(mult(CAP)) + "," + string(size(minbase(CAP))));
print("RESULT l1_veronese " + string(dim(L1)) + "," + string(mult(L1)) + "," + string(size(minbase(L1))));
print("RESULT l2_scroll " + string(dim(L2)) + "," + string(mult(L2)) + "," + string(size(minbase(L2))));
print("RESULT ic_twisted_cubic " + string(dim(IC)) + "," + string(mult(IC)) + "," + string(size(minbase(IC))));
print(
  "RESULT iconic_intersection "
  + string(dim(ICONIC)) + "," + string(mult(ICONIC)) + "," + string(size(minbase(ICONIC)))
);
print("RESULT l1_equals_veronese_matrix " + string(size(NF(L1, Ver1)) == 0 and size(NF(Ver1, L1)) == 0));
print("RESULT l2_equals_scroll_matrix " + string(size(NF(L2, Scroll2)) == 0 and size(NF(Scroll2, L2)) == 0));
print("RESULT ic_equals_hankel_cubic " + string(size(NF(IC, Cubic3)) == 0 and size(NF(Cubic3, IC)) == 0));
print("RESULT ic_equals_weight5_arc_limit " + string(size(NF(IC, IC_arc)) == 0 and size(NF(IC_arc, IC)) == 0));
print("RESULT iconic_equals_s1_cap_s2_rees " + string(size(NF(ICONIC, L12)) == 0 and size(NF(L12, ICONIC)) == 0));
print(
  "RESULT iconic_equals_l1_cap_c30 "
  + string(size(NF(ICONIC, L1_cap_C30)) == 0 and size(NF(L1_cap_C30, ICONIC)) == 0)
);
print(
  "RESULT iconic_equals_l1_cap_c20_cap_c30 "
  + string(size(NF(ICONIC, L1_cap_CAP)) == 0 and size(NF(L1_cap_CAP, ICONIC)) == 0)
);
print("RESULT l1_in_c20 " + string(size(NF(C20, L1)) == 0));
print("RESULT l1_in_c30 " + string(size(NF(C30, L1)) == 0));
print("RESULT l2_in_c30 " + string(size(NF(C30, L2)) == 0));
print("RESULT l2_in_c20 " + string(size(NF(C20, L2)) == 0));
print("RESULT ic_in_c30 " + string(size(NF(C30, IC)) == 0));
print("RESULT c20_in_l1 " + string(size(NF(L1, C20)) == 0));
print("RESULT c30_in_l2 " + string(size(NF(L2, C30)) == 0));
print("RESULT c30_in_ic " + string(size(NF(IC, C30)) == 0));
print("RESULT dim_ic_cap_l1 " + string(dim(std(IC + L1))));
print("RESULT dim_ic_cap_iconic " + string(dim(std(IC + ICONIC))));
print("RESULT dim_ic_cap_c20 " + string(dim(std(IC + C20))));
print("RESULT dim_ic_cap_c20_cap_c30 " + string(dim(std(IC + CAP))));
print("RESULT e7_in_l1 " + string({point_eval_expr("L1", 7)}));
print("RESULT e7_in_l2 " + string({point_eval_expr("L2", 7)}));
print("RESULT e7_in_c30 " + string({point_eval_expr("C30", 7)}));
print("RESULT e1_in_ic " + string({point_eval_expr("IC", 1)}));
print("RESULT e1_in_l1 " + string({point_eval_expr("L1", 1)}));
print("RESULT e1_in_c20 " + string({point_eval_expr("C20", 1)}));
print("RESULT e24_in_ic " + string({point_eval_expr("IC", 24)}));
print("RESULT e24_in_l1 " + string({point_eval_expr("L1", 24)}));
print("RESULT e24_in_c20 " + string({point_eval_expr("C20", 24)}));
print("RESULT e4_in_iconic " + string({point_eval_expr("ICONIC", 4)}));
print("RESULT e20_in_iconic " + string({point_eval_expr("ICONIC", 20)}));
print("RESULT e4_in_ic " + string({point_eval_expr("IC", 4)}));
print("RESULT e20_in_ic " + string({point_eval_expr("IC", 20)}));
quit;
"""
    return prefix + suffix


def run_singular_script(script: str) -> str:
    completed = subprocess.run(
        ["Singular", "-q", "--no-warn", "--no-rc"],
        input=script,
        text=True,
        capture_output=True,
        check=False,
    )
    require(completed.returncode == 0, f"Singular exited with {completed.returncode}: {completed.stderr}")
    require("?" not in completed.stdout, f"Singular reported an error:\n{completed.stdout}")
    return completed.stdout


def parse_int_list(text: str) -> list[int]:
    return [int(part) for part in text.replace(" ", ",").split(",") if part]


def parse_w8_cell_output(orbit: str, characteristic: int, root: int, stdout: str) -> dict[str, Any]:
    raw: dict[str, str] = {}
    germ_before: list[int] | None = None
    germ_after: list[int] | None = None
    for line in stdout.splitlines():
        stripped = line.strip()
        if stripped.startswith("J dim mult size "):
            germ_before = [int(tok) for tok in stripped.removeprefix("J dim mult size ").split()]
        elif stripped.startswith("J local dim mult size "):
            germ_after = [int(tok) for tok in stripped.removeprefix("J local dim mult size ").split()]
        elif stripped.startswith("RESULT "):
            parts = stripped.split(maxsplit=2)
            require(len(parts) == 3, f"malformed RESULT line {stripped!r}")
            raw[parts[1]] = parts[2]
    require(germ_before is not None and germ_after is not None, "missing J or J local dim mult size lines")
    field_label = "Q(i)" if characteristic == 0 else f"F_{characteristic} (i={root})"
    expected_jr3 = "s5^2+4*s3*s6+4*s2*s8+4*s1*s9" if orbit == "N-" else "s4^2+4*s3*s6+4*s2*s7+4*s1*s9"
    require(
        raw.get("jr_gen3") == expected_jr3, f"{orbit} {field_label}: Jr[3] = {raw.get('jr_gen3')!r} != {expected_jr3!r}"
    )
    triple_keys = (
        "k_ideal",
        "c20",
        "c30",
        "c20_cap_c30",
        "l1_veronese",
        "l2_scroll",
        "ic_twisted_cubic",
        "iconic_intersection",
    )
    bool_keys = (
        "l1_equals_veronese_matrix",
        "l2_equals_scroll_matrix",
        "ic_equals_hankel_cubic",
        "ic_equals_weight5_arc_limit",
        "iconic_equals_s1_cap_s2_rees",
        "iconic_equals_l1_cap_c30",
        "iconic_equals_l1_cap_c20_cap_c30",
        "l1_in_c20",
        "l1_in_c30",
        "l2_in_c30",
        "l2_in_c20",
        "ic_in_c30",
        "c20_in_l1",
        "c30_in_l2",
        "c30_in_ic",
        "e7_in_l1",
        "e7_in_l2",
        "e7_in_c30",
        "e1_in_ic",
        "e1_in_l1",
        "e1_in_c20",
        "e24_in_ic",
        "e24_in_l1",
        "e24_in_c20",
        "e4_in_iconic",
        "e20_in_iconic",
        "e4_in_ic",
        "e20_in_ic",
    )
    int_keys = (
        "nakayama_count",
        "unit_identity_bad",
        "all_positive_degree",
        "dim_ic_cap_l1",
        "dim_ic_cap_iconic",
        "dim_ic_cap_c20",
        "dim_ic_cap_c20_cap_c30",
    )
    cell: dict[str, Any] = {
        "orbit": orbit,
        "characteristic": characteristic,
        "root": root,
        "field": field_label,
        "jr_quadric": raw["jr_gen3"],
        "germ_before": germ_before,
        "germ_after": germ_after,
        "selected_pfaffians": parse_int_list(raw["selected_pfaffians"]),
        "generator_weights": parse_int_list(raw["generator_weights"]),
    }
    for key in int_keys:
        cell[key] = int(raw[key])
    for key in triple_keys:
        cell[key] = parse_int_list(raw[key])
    for key in bool_keys:
        require(raw.get(key) in ("0", "1"), f"missing or non-boolean RESULT {key}: {raw.get(key)!r}")
        cell[key] = raw[key] == "1"
    return cell


def certify_w8_cell(spec: tuple[str, int, int]) -> dict[str, Any]:
    orbit, characteristic, root = spec
    script = build_w8_cell_script(orbit, characteristic, root)
    stdout = run_singular_script(script)
    return parse_w8_cell_output(orbit, characteristic, root, stdout)


# ---------------------------------------------------------------------------------------------------------------------
# Exact minimal mutation operator checks on H_03 = span_C(e_0, e_3) at e_1 + i e_2 (predictions M1 to M4)
# ---------------------------------------------------------------------------------------------------------------------


def real_unit(index: int) -> list[Fraction]:
    return [Fraction(int(k == index)) for k in range(DIMENSION)]


def cd_mul(x: list[Fraction], y: list[Fraction]) -> list[Fraction]:
    return list(cd_core.cd_multiply_exact(DIMENSION, x, y))


def real_mutated_product(kind: str, t: Fraction, x: list[Fraction], y: list[Fraction]) -> list[Fraction]:
    """x *_t y for kind == 'mut', opposite-convention right product y *_t x for 'right', and twist Q for 'twist'."""
    xy, yx = (cd_mul(y, x), cd_mul(x, y)) if kind == "right" else (cd_mul(x, y), cd_mul(y, x))
    sym = [(a + b) / 2 for a, b in zip(xy, yx, strict=True)]
    anti = [(a - b) / 2 for a, b in zip(xy, yx, strict=True)]
    if kind == "twist":
        anti = [anti[0], *(TWIST_Q.get(k, Fraction(1)) * anti[k] for k in range(1, DIMENSION))]
    else:
        anti = [t * val for val in anti]
    return [s + a for s, a in zip(sym, anti, strict=True)]


def complex_unit(index: int, re: Fraction = Fraction(1), im: Fraction = Fraction(0)) -> ComplexVector:
    return [(re if k == index else Fraction(0), im if k == index else Fraction(0)) for k in range(DIMENSION)]


def complex_add(u: ComplexVector, v: ComplexVector) -> ComplexVector:
    return [(ur + vr, ui + vi) for (ur, ui), (vr, vi) in zip(u, v, strict=True)]


def complex_scale(re: Fraction, im: Fraction, u: ComplexVector) -> ComplexVector:
    return [(re * ur - im * ui, re * ui + im * ur) for ur, ui in u]


def complex_norm_sq(u: ComplexVector) -> Fraction:
    return sum((ur * ur + ui * ui for ur, ui in u), Fraction(0))


def complex_hermitian_inner(bra: ComplexVector, ket: ComplexVector) -> tuple[Fraction, Fraction]:
    """<bra | ket> = sum_k conj(bra_k) ket_k."""
    re = sum((br * kr + bi * ki for (br, bi), (kr, ki) in zip(bra, ket, strict=True)), Fraction(0))
    im = sum((br * ki - bi * kr for (br, bi), (kr, ki) in zip(bra, ket, strict=True)), Fraction(0))
    return re, im


def apply_e1_plus_i_e2(kind: str, t: Fraction, psi: ComplexVector) -> ComplexVector:
    """Apply L^(t)_(e_1 + i e_2) to a complex vector psi = psi_re + i psi_im in C^32."""
    psi_re = [ur for ur, _ in psi]
    psi_im = [ui for _, ui in psi]
    e1, e2 = real_unit(1), real_unit(2)
    e1_re = real_mutated_product(kind, t, e1, psi_re)
    e1_im = real_mutated_product(kind, t, e1, psi_im)
    e2_re = real_mutated_product(kind, t, e2, psi_re)
    e2_im = real_mutated_product(kind, t, e2, psi_im)
    # (e_1 + i e_2)(psi_re + i psi_im) = (e_1 psi_re - e_2 psi_im) + i (e_1 psi_im + e_2 psi_re)
    return [(r1 - i2, i1 + r2) for r1, i1, r2, i2 in zip(e1_re, e1_im, e2_re, e2_im, strict=True)]


def mutation_h03_item(job: tuple[str, Fraction]) -> dict[str, Any]:
    """Evaluate M1 to M4 on H_03 = span_C(e_0, e_3) at one (kind, t) pair."""
    kind, t = job
    e0_c = complex_unit(0)
    e3_c = complex_unit(3)
    ie3_c = complex_unit(3, Fraction(0), Fraction(1))
    target_u = complex_add(complex_unit(1), complex_unit(2, Fraction(0), Fraction(1)))

    img_e0 = apply_e1_plus_i_e2(kind, t, e0_c)
    img_e3 = apply_e1_plus_i_e2(kind, t, e3_c)
    img_ie3 = apply_e1_plus_i_e2(kind, t, ie3_c)
    expected_img_e3 = complex_scale(Fraction(0), t, target_u)

    ker_vec = complex_add(complex_unit(0, t, Fraction(0)), ie3_c)
    coim_vec = complex_add(e0_c, complex_unit(3, Fraction(0), -t))
    img_ker = apply_e1_plus_i_e2(kind, t, ker_vec)
    inner_re, inner_im = complex_hermitian_inner(coim_vec, ker_vec)

    norm_e0 = complex_norm_sq(img_e0)
    norm_ie3 = complex_norm_sq(img_ie3)
    frob_sq = norm_e0 + norm_ie3
    leg_prob = norm_ie3 / frob_sq

    # Unnormalized prep vectors sqrt(2)|0_prep> = e_0 + i e_3 and sqrt(2)|1_prep> = e_0 - i e_3; halve squared norms.
    prep0_twice = complex_add(e0_c, ie3_c)
    prep1_twice = complex_add(e0_c, complex_unit(3, Fraction(0), Fraction(-1)))
    norm_prep0 = complex_norm_sq(apply_e1_plus_i_e2(kind, t, prep0_twice)) / 2
    norm_prep1 = complex_norm_sq(apply_e1_plus_i_e2(kind, t, prep1_twice)) / 2

    fixed_p0 = norm_prep0 / FIXED_NORMALIZATION_C
    fixed_p1 = norm_prep1 / FIXED_NORMALIZATION_C
    fixed_c20_p0 = norm_prep0 / FIXED_GRID_NORMALIZATION_C
    fixed_c20_p1 = norm_prep1 / FIXED_GRID_NORMALIZATION_C
    coim_p0 = norm_prep0 / frob_sq
    coim_p1 = norm_prep1 / frob_sq

    # Recovery of t and p_leg(t) from fixed-normalization pair (P_0(t), P_1(t)) using reference P_0(0) = 1/10
    # (and identically from (P_(0,20)(t), P_(1,20)(t)) using reference P_(0,20)(0) = 1/20).
    p0_at_zero = Fraction(1, 10)
    recovered_t = (fixed_p1 - fixed_p0) / (4 * p0_at_zero)
    recovered_leg = (fixed_p0 + fixed_p1 - 2 * p0_at_zero) / (fixed_p0 + fixed_p1)
    p0_c20_at_zero = Fraction(1, 20)
    recovered_t_c20 = (fixed_c20_p1 - fixed_c20_p0) / (4 * p0_c20_at_zero)
    recovered_leg_c20 = (fixed_c20_p0 + fixed_c20_p1 - 2 * p0_c20_at_zero) / (fixed_c20_p0 + fixed_c20_p1)

    return {
        "t": str(t),
        "e0_image_matches": img_e0 == target_u,
        "e3_image_matches": img_e3 == expected_img_e3,
        "kernel_residual": str(complex_norm_sq(img_ker)),
        "coimage_orthogonality": str(inner_re * inner_re + inner_im * inner_im),
        "norm_e0_squared": str(norm_e0),
        "norm_ie3_squared": str(norm_ie3),
        "frobenius_norm_squared": str(frob_sq),
        "leg_probability": str(leg_prob),
        "prep0_norm_squared": str(norm_prep0),
        "prep1_norm_squared": str(norm_prep1),
        "fixed_c_p0": str(fixed_p0),
        "fixed_c_p1": str(fixed_p1),
        "fixed_c20_p0": str(fixed_c20_p0),
        "fixed_c20_p1": str(fixed_c20_p1),
        "coimage_overlap_p0": str(coim_p0),
        "coimage_overlap_p1": str(coim_p1),
        "recovered_t_from_fixed_pair": str(recovered_t),
        "recovered_leg_from_fixed_pair": str(recovered_leg),
        "recovered_t_from_fixed_c20_pair": str(recovered_t_c20),
        "recovered_leg_from_fixed_c20_pair": str(recovered_leg_c20),
    }


def assemble_minimal_mutation_section(mutation_rows: list[dict[str, Any]]) -> dict[str, Any]:
    by_t = {row["t"]: row for row in mutation_rows}
    campaign_ts = ("0", "1/2", "1", "-1", "2", "-2")
    return {
        "fixed_normalization_c": str(FIXED_NORMALIZATION_C),
        "fixed_grid_normalization_c": str(FIXED_GRID_NORMALIZATION_C),
        "rows": mutation_rows,
        "probabilities_bounded_on_campaign_c10": (
            all(
                Fraction(0) <= Fraction(by_t[k]["fixed_c_p0"]) <= Fraction(1)
                and Fraction(0) <= Fraction(by_t[k]["fixed_c_p1"]) <= Fraction(1)
                for k in campaign_ts
            )
            and Fraction(by_t["-3"]["fixed_c_p0"]) == Fraction(8, 5) > Fraction(1)
        ),
        "probabilities_bounded_on_full_grid_c20": all(
            Fraction(0) <= Fraction(row["fixed_c20_p0"]) <= Fraction(1)
            and Fraction(0) <= Fraction(row["fixed_c20_p1"]) <= Fraction(1)
            for row in mutation_rows
        ),
        "single_state_fixed_c_collision_t2_t0": by_t["2"]["fixed_c_p0"] == by_t["0"]["fixed_c_p0"] == "1/10",
        "single_state_fixed_c20_collision_t2_t0": by_t["2"]["fixed_c20_p0"] == by_t["0"]["fixed_c20_p0"] == "1/20",
        "single_state_renormalized_collision_t2_thalf": (
            by_t["2"]["coimage_overlap_p0"] == by_t["1/2"]["coimage_overlap_p0"] == "1/10"
        ),
        "two_state_fixed_c_pairs_distinct": (
            len({(row["fixed_c_p0"], row["fixed_c_p1"]) for row in mutation_rows}) == len(MUTATION_TS)
        ),
        "two_state_fixed_c20_pairs_distinct": (
            len({(row["fixed_c20_p0"], row["fixed_c20_p1"]) for row in mutation_rows}) == len(MUTATION_TS)
        ),
        "conjugation_swaps_p0_p1_at_pm1": (
            by_t["1"]["fixed_c_p0"] == by_t["-1"]["fixed_c_p1"] == "0"
            and by_t["1"]["fixed_c_p1"] == by_t["-1"]["fixed_c_p0"] == "2/5"
        ),
        "conjugation_swaps_p0_p1_at_pm2": (
            by_t["2"]["fixed_c_p0"] == by_t["-2"]["fixed_c_p1"] == "1/10"
            and by_t["2"]["fixed_c_p1"] == by_t["-2"]["fixed_c_p0"] == "9/10"
        ),
    }


def synthetic_result() -> tuple[dict[str, Any], dict[str, str]]:
    """Build a bounded in-memory synthetic record and manifest for validator unit tests without reading disk records."""
    manifest = {"synthetic.sing": "0" * 64}
    cells: list[dict[str, Any]] = []
    for orbit, characteristic, root in W8_CELLS:
        field_label = "Q(i)" if characteristic == 0 else f"F_{characteristic} (i={root})"
        jr_quadric = "s5^2+4*s3*s6+4*s2*s8+4*s1*s9" if orbit == "N-" else "s4^2+4*s3*s6+4*s2*s7+4*s1*s9"
        cells.append(
            {
                "orbit": orbit,
                "characteristic": characteristic,
                "root": root,
                "field": field_label,
                "jr_quadric": jr_quadric,
                **copy.deepcopy(EXPECTED_CELL_INVARIANTS),
            }
        )
    mutation_rows = parallel.ordered_map(
        mutation_h03_item,
        [("mut", t) for t in MUTATION_TS],
        min_items=1,
    )
    return (
        {
            "schema": SCHEMA,
            "predictions_commit": PREDICTIONS_COMMIT,
            "w8_12h_inputs": copy.deepcopy(manifest),
            "w8_cells": cells,
            "minimal_mutation_h03": assemble_minimal_mutation_section(mutation_rows),
        },
        manifest,
    )


def build_result() -> dict[str, Any]:
    input_digests = retained_input_digests()
    cells = parallel.ordered_map(certify_w8_cell, list(W8_CELLS), min_items=1)
    mutation_rows = parallel.ordered_map(
        mutation_h03_item,
        [("mut", t) for t in MUTATION_TS],
        min_items=1,
    )
    result: dict[str, Any] = {
        "schema": SCHEMA,
        "predictions_commit": PREDICTIONS_COMMIT,
        "w8_12h_inputs": input_digests,
        "w8_cells": cells,
        "minimal_mutation_h03": assemble_minimal_mutation_section(mutation_rows),
    }
    validate(result)
    return result


def validate(result: dict[str, Any], manifest: dict[str, str] | None = None) -> None:
    expected_top_keys = {
        "schema",
        "predictions_commit",
        "w8_12h_inputs",
        "w8_cells",
        "minimal_mutation_h03",
    }
    require(set(result.keys()) == expected_top_keys, f"top-level keys {set(result.keys())} != {expected_top_keys}")
    require(result["schema"] == SCHEMA, f"schema {result['schema']!r} != {SCHEMA!r}")
    require(
        result["predictions_commit"] == PREDICTIONS_COMMIT,
        f"predictions_commit {result['predictions_commit']!r} != {PREDICTIONS_COMMIT!r}",
    )

    expected_manifest = manifest if manifest is not None else parse_w8_12h_sha256sums()
    require(result["w8_12h_inputs"] == expected_manifest, "w8_12h_inputs differ from w8-12h/SHA256SUMS")

    cells = result["w8_cells"]
    require(isinstance(cells, list) and len(cells) == len(W8_CELLS), "w8_cells count mismatch")
    actual_specs = [(c.get("orbit"), c.get("characteristic"), c.get("root")) for c in cells]
    require(actual_specs == list(W8_CELLS), f"w8_cells specs {actual_specs} != {list(W8_CELLS)}")

    expected_cell_keys = {
        "orbit",
        "characteristic",
        "root",
        "field",
        "jr_quadric",
        *EXPECTED_CELL_INVARIANTS.keys(),
    }
    for cell in cells:
        require(set(cell.keys()) == expected_cell_keys, f"cell keys {set(cell.keys())} != {expected_cell_keys}")
        orbit = cell["orbit"]
        expected_jr = "s5^2+4*s3*s6+4*s2*s8+4*s1*s9" if orbit == "N-" else "s4^2+4*s3*s6+4*s2*s7+4*s1*s9"
        require(cell["jr_quadric"] == expected_jr, f"W1: {orbit} jr_quadric {cell['jr_quadric']!r} != {expected_jr!r}")
        for key, expected_val in EXPECTED_CELL_INVARIANTS.items():
            cell_id = f"({orbit}, {cell['characteristic']}, {cell['root']})"
            require(
                cell[key] == expected_val,
                f"W1-W8: cell {cell_id} {key} = {cell[key]!r} != {expected_val!r}",
            )

    mut = result["minimal_mutation_h03"]
    expected_mut_keys = {
        "fixed_normalization_c",
        "fixed_grid_normalization_c",
        "rows",
        "probabilities_bounded_on_campaign_c10",
        "probabilities_bounded_on_full_grid_c20",
        "single_state_fixed_c_collision_t2_t0",
        "single_state_fixed_c20_collision_t2_t0",
        "single_state_renormalized_collision_t2_thalf",
        "two_state_fixed_c_pairs_distinct",
        "two_state_fixed_c20_pairs_distinct",
        "conjugation_swaps_p0_p1_at_pm1",
        "conjugation_swaps_p0_p1_at_pm2",
    }
    require(isinstance(mut, dict) and set(mut.keys()) == expected_mut_keys, "minimal_mutation_h03 keys mismatch")
    require(mut["fixed_normalization_c"] == str(FIXED_NORMALIZATION_C), "M3: fixed_normalization_c != 10")
    require(
        mut["fixed_grid_normalization_c"] == str(FIXED_GRID_NORMALIZATION_C),
        "M4: fixed_grid_normalization_c != 20",
    )
    require(
        mut["probabilities_bounded_on_campaign_c10"] is True,
        "M3: campaign |t|<=2 probabilities must stay in [0, 1] under C=10 while t=-3 exceeds 1",
    )
    require(
        mut["probabilities_bounded_on_full_grid_c20"] is True,
        "M4: full-grid probabilities must stay in [0, 1] under C_grid=20",
    )
    require(mut["single_state_fixed_c_collision_t2_t0"] is True, "M3: expected fixed-C collision at t=2 and t=0")
    require(
        mut["single_state_fixed_c20_collision_t2_t0"] is True,
        "M3: expected fixed-C20 collision at t=2 and t=0",
    )
    require(
        mut["single_state_renormalized_collision_t2_thalf"] is True,
        "M3: expected renormalized collision at t=2 and t=1/2",
    )
    require(mut["two_state_fixed_c_pairs_distinct"] is True, "M4: two-state fixed-C pairs are not distinct")
    require(mut["two_state_fixed_c20_pairs_distinct"] is True, "M4: two-state fixed-C20 pairs are not distinct")
    require(mut["conjugation_swaps_p0_p1_at_pm1"] is True, "M4: conjugation swap at +-1 failed")
    require(mut["conjugation_swaps_p0_p1_at_pm2"] is True, "M4: conjugation swap at +-2 failed")

    rows = mut["rows"]
    require(isinstance(rows, list) and len(rows) == len(MUTATION_TS), "M1-M4: row count mismatch")
    expected_t_labels = [str(t) for t in MUTATION_TS]
    require([r.get("t") for r in rows] == expected_t_labels, "M1-M4: row t order mismatch")

    expected_row_keys = {
        "t",
        "e0_image_matches",
        "e3_image_matches",
        "kernel_residual",
        "coimage_orthogonality",
        "norm_e0_squared",
        "norm_ie3_squared",
        "frobenius_norm_squared",
        "leg_probability",
        "prep0_norm_squared",
        "prep1_norm_squared",
        "fixed_c_p0",
        "fixed_c_p1",
        "fixed_c20_p0",
        "fixed_c20_p1",
        "coimage_overlap_p0",
        "coimage_overlap_p1",
        "recovered_t_from_fixed_pair",
        "recovered_leg_from_fixed_pair",
        "recovered_t_from_fixed_c20_pair",
        "recovered_leg_from_fixed_c20_pair",
    }
    for row, t in zip(rows, MUTATION_TS, strict=True):
        require(set(row.keys()) == expected_row_keys, f"M1-M4: row keys mismatch at t={t}")
        t_str = str(t)
        require(row["e0_image_matches"] is True, f"M1: e_0 image mismatch at t={t_str}")
        require(row["e3_image_matches"] is True, f"M1: e_3 image mismatch at t={t_str}")
        require(row["kernel_residual"] == "0", f"M1: kernel residual {row['kernel_residual']} != 0 at t={t_str}")
        require(
            row["coimage_orthogonality"] == "0",
            f"M1: coimage orthogonality {row['coimage_orthogonality']} != 0 at t={t_str}",
        )
        require(row["norm_e0_squared"] == "2", f"M1: ||L(e_0)||^2 != 2 at t={t_str}")
        require(row["norm_ie3_squared"] == str(2 * t * t), f"M1: ||L(i e_3)||^2 != 2 t^2 at t={t_str}")
        require(row["frobenius_norm_squared"] == str(2 * (1 + t * t)), f"M1: Frobenius norm != 2(1+t^2) at t={t_str}")
        require(
            row["leg_probability"] == EXPECTED_LEG_PROBABILITIES[t_str],
            f"M2: leg_probability {row['leg_probability']} != {EXPECTED_LEG_PROBABILITIES[t_str]} at t={t_str}",
        )
        require(
            row["fixed_c_p0"] == EXPECTED_FIXED_P0[t_str],
            f"M3: fixed_c_p0 {row['fixed_c_p0']} != {EXPECTED_FIXED_P0[t_str]} at t={t_str}",
        )
        require(
            row["fixed_c_p1"] == EXPECTED_FIXED_P1[t_str],
            f"M4: fixed_c_p1 {row['fixed_c_p1']} != {EXPECTED_FIXED_P1[t_str]} at t={t_str}",
        )
        require(
            row["fixed_c20_p0"] == EXPECTED_FIXED_C20_P0[t_str],
            f"M4: fixed_c20_p0 {row['fixed_c20_p0']} != {EXPECTED_FIXED_C20_P0[t_str]} at t={t_str}",
        )
        require(
            row["fixed_c20_p1"] == EXPECTED_FIXED_C20_P1[t_str],
            f"M4: fixed_c20_p1 {row['fixed_c20_p1']} != {EXPECTED_FIXED_C20_P1[t_str]} at t={t_str}",
        )
        require(
            row["coimage_overlap_p0"] == EXPECTED_COIMAGE_OVERLAP_P0[t_str],
            f"M3: coimage_overlap_p0 {row['coimage_overlap_p0']} != {EXPECTED_COIMAGE_OVERLAP_P0[t_str]} at t={t_str}",
        )
        require(
            row["recovered_t_from_fixed_pair"] == t_str,
            f"M4: recovered_t_from_fixed_pair {row['recovered_t_from_fixed_pair']} != {t_str}",
        )
        require(
            row["recovered_leg_from_fixed_pair"] == EXPECTED_LEG_PROBABILITIES[t_str],
            f"M4: recovered_leg_from_fixed_pair != {EXPECTED_LEG_PROBABILITIES[t_str]} at t={t_str}",
        )
        require(
            row["recovered_t_from_fixed_c20_pair"] == t_str,
            f"M4: recovered_t_from_fixed_c20_pair {row['recovered_t_from_fixed_c20_pair']} != {t_str}",
        )
        require(
            row["recovered_leg_from_fixed_c20_pair"] == EXPECTED_LEG_PROBABILITIES[t_str],
            f"M4: recovered_leg_from_fixed_c20_pair != {EXPECTED_LEG_PROBABILITIES[t_str]} at t={t_str}",
        )


def run_w8_control(name: str) -> tuple[str, bool]:
    """Run one Singular mutant control on (N-, 32009, 10754); return (name, mutant_rejected)."""
    base = build_w8_cell_script("N-", 32009, 10754)
    if name == "C-W1_shifted_unit_factor":
        mutated = base.replace("UCr[a]=ul[ub];", "UCr[a]=ul[ub];")
        mutated = mutated.replace(
            "if(reduce(subst(UCr[a],s2,0)*Gold[a]-UCr[a]*G[a],J)!=0",
            "if(reduce(subst(UCr[a]+s2+1,s2,0)*Gold[a]-(UCr[a]+s2+1)*G[a],J)!=0",
        )
        # Keep the script running past the unit check by disabling the early quit on ubadn > 0.
        mutated = mutated.replace('if(ubadn>0 or !upos){ "CERT FAIL unit"; quit; }', "")
        cell = parse_w8_cell_output("N-", 32009, 10754, run_singular_script(mutated))
        return name, cell["unit_identity_bad"] > 0
    if name == "C-W2_flipped_veronese_y7_sign":
        mutated = base.replace("2 * (i) * y(7)", "-2 * (i) * y(7)")
        cell = parse_w8_cell_output("N-", 32009, 10754, run_singular_script(mutated))
        return name, cell["l1_equals_veronese_matrix"] is False
    if name == "C-W3_flipped_scroll_y20_sign":
        mutated = base.replace("-y(3), y(15), y(24), -y(8), -y(20);", "-y(3), y(15), y(24), -y(8), y(20);")
        cell = parse_w8_cell_output("N-", 32009, 10754, run_singular_script(mutated))
        return name, cell["l2_equals_scroll_matrix"] is False
    if name == "C-W4_reversed_arc_s9_sign":
        mutated = base.replace("s3, uu * t^3, s9, -vv * t^3", "s3, uu * t^3, s9, vv * t^3")
        cell = parse_w8_cell_output("N-", 32009, 10754, run_singular_script(mutated))
        return name, cell["ic_equals_weight5_arc_limit"] is False
    if name == "C-W5_flipped_linear30_y8_y17_sign":
        mutated = base.replace("(1+0*i)*y(8)+(1+0*i)*y(17)", "(1+0*i)*y(8)+(-1+0*i)*y(17)")
        cell = parse_w8_cell_output("N-", 32009, 10754, run_singular_script(mutated))
        return name, cell["iconic_equals_l1_cap_c30"] is False
    if name == "C-W6_full_scroll_intersects_veronese":
        mutated = base.replace("dim(std(IC + L1))", "dim(std(L2 + L1))")
        cell = parse_w8_cell_output("N-", 32009, 10754, run_singular_script(mutated))
        return name, cell["dim_ic_cap_l1"] == 2
    if name == "C-W7_conic_point_e4_fails_exclusive_witness":
        cell = parse_w8_cell_output("N-", 32009, 10754, run_singular_script(base))
        return name, (cell["e4_in_iconic"] is True and cell["e4_in_ic"] is False)
    if name == "C-W8_reversed_component_inclusion":
        cell = parse_w8_cell_output("N-", 32009, 10754, run_singular_script(base))
        return name, (cell["c20_in_l1"] is False and cell["c30_in_l2"] is False and cell["c30_in_ic"] is False)
    raise ValueError(f"unknown W8 control {name!r}")


def self_test() -> None:
    baseline = build_result()
    validate(baseline)

    w8_outcomes = parallel.ordered_map(run_w8_control, list(W8_CONTROLS), min_items=1)
    for name, rejected in w8_outcomes:
        require(rejected is True, f"self-test {name} failed to reject its mutant")

    # C-M1: opposite-convention product y *_t x breaks the right kernel vector t e_0 + i e_3 at t = 2 (residual 32).
    right_item = mutation_h03_item(("right", Fraction(2)))
    require(
        right_item["kernel_residual"] == "32" and right_item["e3_image_matches"] is False,
        f"self-test C-M1: opposite-convention product gave kernel_residual = {right_item['kernel_residual']}",
    )

    # C-M2: definite twist Q = diag(7/5, 1/5) on (e_2, e_3) moves p_leg(1) from 1/2 to 37/62.
    twist_item = mutation_h03_item(("twist", Fraction(1)))
    require(
        twist_item["leg_probability"] == "37/62" and twist_item["leg_probability"] != "1/2",
        f"self-test C-M2: twist leg_probability = {twist_item['leg_probability']}",
    )

    # C-M3: single-state fixed-C P_0 collides on {0, 2}, and renormalized coimage overlap collides on {1/2, 2}.
    row_0 = mutation_h03_item(("mut", Fraction(0)))
    row_half = mutation_h03_item(("mut", Fraction(1, 2)))
    row_2 = mutation_h03_item(("mut", Fraction(2)))
    require(row_0["fixed_c_p0"] == row_2["fixed_c_p0"] == "1/10", "self-test C-M3: expected fixed-C collision")
    require(
        row_half["coimage_overlap_p0"] == row_2["coimage_overlap_p0"] == "1/10",
        "self-test C-M3: expected renormalized collision",
    )

    # C-M4: per-t renormalization on the two-state pair collides at t = 2 and t = 1/2.
    renorm_pair_half = (row_half["coimage_overlap_p0"], row_half["coimage_overlap_p1"])
    renorm_pair_2 = (row_2["coimage_overlap_p0"], row_2["coimage_overlap_p1"])
    require(
        renorm_pair_half == renorm_pair_2 == ("1/10", "9/10"),
        "self-test C-M4: per-t renormalized two-state pair did not collide at t=1/2 and t=2",
    )

    # Three tamper controls on validate(result).
    tampered_w8 = copy.deepcopy(baseline)
    tampered_w8["w8_cells"][0]["dim_ic_cap_l1"] = 1
    try:
        validate(tampered_w8)
    except SystemExit:
        pass
    else:
        require(False, "self-test tamper 1: validate accepted dim_ic_cap_l1 = 1")

    tampered_mut = copy.deepcopy(baseline)
    tampered_mut["minimal_mutation_h03"]["rows"][4]["leg_probability"] = "1/2"
    try:
        validate(tampered_mut)
    except SystemExit:
        pass
    else:
        require(False, "self-test tamper 2: validate accepted wrong leg_probability at t=2")

    tampered_keys = copy.deepcopy(baseline)
    del tampered_keys["minimal_mutation_h03"]["conjugation_swaps_p0_p1_at_pm1"]
    try:
        validate(tampered_keys)
    except SystemExit:
        pass
    else:
        require(False, "self-test tamper 3: validate accepted a missing key in minimal_mutation_h03")


def serialize(result: dict[str, Any]) -> str:
    return json.dumps(result, indent=1, sort_keys=True) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--out", type=Path, help="Compute, validate and write the JSON record.")
    group.add_argument("--check", type=Path, help="Recompute and compare byte for byte with the retained JSON record.")
    group.add_argument("--self-test", action="store_true", help="Run the 15 baseline-and-mutant controls.")
    args = parser.parse_args(argv)

    if args.self_test:
        self_test()
        print("a5_w8_special_fiber_subloci: 15 self-test controls passed")
        return 0

    result = build_result()
    rendered = serialize(result)
    if args.out is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(rendered, encoding="utf-8")
        return 0

    retained_text = args.check.read_text(encoding="utf-8")
    validate(json.loads(retained_text))
    require(retained_text == rendered, f"{args.check} differs from the recomputed record")
    print(f"{args.check}: pass")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
