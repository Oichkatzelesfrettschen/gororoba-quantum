"""chi_8 transport of the Iso -> N- identification (A5-743, A5-744) to Iso -> N+.

D = diag(chi_8(k)) and the slice map P of A5-742 carry the N- weight slice onto the N+ weight slice. Every item of
predictions.md is checked exactly over Q(i) from retained files, with no Singular run:

- N1: C_ip(P s) = D C_im(s) D on the 105 assignments of the two retained Iso scripts.
- N2: Q = F_im^-1 D F_ip is diagonal with entries +1 and -1, and PF_q(N+)(P s) = w_q PF_q(N-)(s) for the 126
  quadruples, the sign w_q read from the polynomial identity and compared with the product of the four signs of Q.
- N3: the same for the header frame FH and the 17 header quadruples; the two cells share their selections.
- N4: the germ generators of the two scripts and the generators of J0 correspond under P up to units.
- N5: Lm(N+)[k, j] = w_(sel k) Lm_im[k, j] u_j equals the inverse transpose of the retained N+ map, and the two sign
  vectors equal those of ../iso-induced-slice-map/transport.json up to one common sign.

--check recomputes and compares with result.json; --self-test requires each verdict to reject its mutant.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import re
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
RUNS = HERE.parent
ROOT = HERE.parents[5]
ISO_MAP = RUNS / "iso-induced-slice-map"
for _extra in (RUNS / "iso-nm-induced-map", RUNS / "iso-lift-column-certificate", ROOT / "gororoba_quantum"):
    sys.path.insert(0, str(_extra))

import check_column as cc  # noqa: E402
import iso_nm_induced_map as base  # noqa: E402

RECORD = HERE / "result.json"
SCHEMA = "a5-iso-np-chi8-transport-v1"
SOURCES = {
    "script_minus": ISO_MAP / "map-im-qi.sing",
    "script_plus": ISO_MAP / "map-ip-qi.sing",
    "induced_minus": ISO_MAP / "induced-im.json",
    "induced_plus": ISO_MAP / "induced-ip.json",
    "retained_signs": ISO_MAP / "transport.json",
    "slice_map": RUNS / "w8-np-chi8-transport" / "result.json",
}
SLICE = cc.NAMES[:9]
UNITS = ("1", "-1", "i", "-i")
J0_MINUS = ("s4", "s7", "s8", "s5^2+4*s3*s6+4*s1*s9")
J0_PLUS = ("s5", "s8", "s7", "s4^2+4*s3*s6+4*s1*s9")
ENTRY = re.compile(r"\((-?\d+(?:/\d+)?)\)\+\((-?\d+(?:/\d+)?)\)\*i")


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(message)


def chi(mask: int) -> list[int]:
    """The grading character chi_mask on z_1..z_15."""
    return [-1 if bin(k & mask).count("1") % 2 else 1 for k in range(1, 16)]


def read_cell(script: Path) -> dict[str, Any]:
    """check_column.read_script on one of the two retained scripts."""
    saved = cc.SCRIPT
    cc.SCRIPT = script
    try:
        data: dict[str, Any] = cc.read_script()
    finally:
        cc.SCRIPT = saved
    return data


def lift_of(record: Path) -> tuple[list[list[base.Gq]], list[int], list[int]]:
    """Lm = G^-T of one retained induced record, with its selected weight and header indices."""
    saved = cc.RECORD
    cc.RECORD = record
    try:
        lm, _g, selected = base.retained_lift()
    finally:
        cc.RECORD = saved
    headers = json.loads(record.read_text(encoding="utf-8"))["selected_header"]
    return lm, selected, [int(k) for k in headers]


def slice_matrix() -> list[list[Fraction]]:
    """The 9 x 9 matrix of P from the A5-742 record: N+ coordinate r is sum_c P[r][c] s_c."""
    record = json.loads(SOURCES["slice_map"].read_text(encoding="utf-8"))["slice_map"]
    _require(record["monomial"] and record["outside_span"] == 0, "the retained slice map is not monomial")
    rows = []
    for row in record["matrix"]:
        values = []
        for text in row:
            found = ENTRY.fullmatch(text)
            if found is None or Fraction(found.group(2)) != 0:
                raise SystemExit(f"slice map entry {text!r} is not rational")
            values.append(Fraction(found.group(1)))
        rows.append(values)
    return rows


def images(p: list[list[Fraction]]) -> list[Any]:
    """The substitution s_r -> sum_c P[r][c] s_c as polynomials, with v fixed."""
    out = []
    for row in p:
        total = cc.ZERO
        for c, value in enumerate(row):
            if value != 0:
                total = total + cc.constant(value) * cc.G(cc.GENS[SLICE[c]])
        out.append(total.re)
    out.append(cc.GENS["v"])
    return out


def compose(value: Any, subst: list[Any]) -> Any:
    return cc.G(value.re.compose(*subst), value.im.compose(*subst))


def signed(value: Any, sign: int) -> Any:
    return value if sign == 1 else -value


def chart_differ(minus: dict[str, Any], plus: dict[str, Any], signs: list[int], subst: list[Any]) -> int:
    """Entries a < b with C_ip(P s)[a, b] != signs[a] signs[b] C_im(s)[a, b]."""
    count = 0
    for a in range(15):
        for b in range(a + 1, 15):
            left = compose(plus["C"][(a, b)], subst)
            if not (left - signed(minus["C"][(a, b)], signs[a] * signs[b])).is_zero():
                count += 1
    return count


def frame_signs(minus: dict[str, Any], plus: dict[str, Any], name: str, signs: list[int]) -> dict[str, Any]:
    """Q = F_im^-1 D F_ip: its off-diagonal support and, when diagonal with entries +-1, its signs."""
    fm, fp = base.at0(cc.matrix(minus[name], 15)), base.at0(cc.matrix(plus[name], 15))
    dfp = [[base.gmul((Fraction(signs[r]), Fraction(0)), x) for x in row] for r, row in enumerate(fp)]
    q = base.gmm(base.ginvm(fm), dfp)
    off = sum(1 for r in range(15) for c in range(15) if r != c and q[r][c] != base.ZQ)
    diagonal = [q[k][k] for k in range(15)]
    plus_one, minus_one = (Fraction(1), Fraction(0)), (Fraction(-1), Fraction(0))
    unit = all(x in (plus_one, minus_one) for x in diagonal)
    return {
        "off_diagonal_nonzero": off,
        "diagonal_units": unit,
        "signs": [1 if x == plus_one else -1 for x in diagonal] if unit else None,
    }


def identity_sign(left: Any, right: Any) -> int | None:
    """The sign e with left = e right as polynomials; None when neither sign holds."""
    if (left - right).is_zero():
        return 1
    if (left + right).is_zero():
        return -1
    return None


def pfaffian_signs(
    mm: list[list[Any]], mp: list[list[Any]], quads: list[tuple[int, ...]], subst: list[Any]
) -> list[int | None]:
    return [identity_sign(compose(cc.pf4(mp, q), subst), cc.pf4(mm, q)) for q in quads]


def products(signs: list[int], quads: list[tuple[int, ...]]) -> list[int]:
    """The product of the four frame signs on the kernel indices of each quadruple."""
    out = []
    for q in quads:
        value = 1
        for index in q:
            value *= signs[5 + index]
        out.append(value)
    return out


def matched(left: list[Any], right: list[Any]) -> int:
    """Generators of left equal to a unit times a generator of right, each right generator used once."""
    free = list(range(len(right)))
    count = 0
    for g in left:
        for k in free:
            candidates = (right[k], -right[k], cc.IMAG * right[k], -(cc.IMAG * right[k]))
            if any((g - c).is_zero() for c in candidates):
                free.remove(k)
                count += 1
                break
    return count


def germ(minus: dict[str, Any], plus: dict[str, Any], subst: list[Any]) -> dict[str, int]:
    j0m = [cc.parse(text) for text in J0_MINUS]
    j0p = [compose(cc.parse(text), subst) for text in J0_PLUS]
    wrong = [compose(cc.parse(text), subst) for text in J0_MINUS]
    script_plus = [compose(g, subst) for g in plus["J0"]]
    return {
        "generators": len(j0m),
        "j0_matched": matched(j0p, j0m),
        "script_generators": len(plus["J0"]),
        "script_matched": matched(script_plus, minus["J0"]),
        "k6_matched": matched(wrong, j0m),
    }


def lift(w_selected: list[int], u: list[int], lm_minus: list[list[base.Gq]], lm_plus: list[list[base.Gq]]) -> int:
    """Entries with w_k Lm_im[k][j] u_j != Lm_ip[k][j]."""
    count = 0
    for k, row in enumerate(lm_minus):
        for j, value in enumerate(row):
            sign = (Fraction(w_selected[k] * u[j]), Fraction(0))
            if base.gmul(sign, value) != lm_plus[k][j]:
                count += 1
    return count


def common_sign(w: list[int], u: list[int], rows: list[int], header: list[int]) -> int | None:
    for e in (1, -1):
        if rows == [e * x for x in w] and header == [e * x for x in u]:
            return e
    return None


def build() -> dict[str, Any]:
    minus, plus = read_cell(SOURCES["script_minus"]), read_cell(SOURCES["script_plus"])
    p = slice_matrix()
    subst = images(p)
    identity = images([[Fraction(int(r == c)) for c in range(9)] for r in range(9)])
    untwisted = copy.deepcopy(p)
    untwisted[6], untwisted[7] = untwisted[7], untwisted[6]
    d = chi(8)
    chart = {
        "entries": 105,
        "differ": chart_differ(minus, plus, d, subst),
        "k1_identity_differ": chart_differ(minus, plus, d, identity),
        "k2_chi4_differ": chart_differ(minus, plus, chi(4), subst),
        "k3_no_transposition_differ": chart_differ(minus, plus, d, images(untwisted)),
    }
    forms_minus, forms_plus = cc.schur_forms(minus), cc.schur_forms(plus)
    quads = [tuple(q) for q in cc.QUADRUPLES]
    weight = frame_signs(minus, plus, "F", d)
    header = frame_signs(minus, plus, "FH", d)
    w = pfaffian_signs(forms_minus["W"], forms_plus["W"], quads, subst)
    u = pfaffian_signs(forms_minus["NH"], forms_plus["NH"], list(plus["headers"]), subst)
    _require(weight["signs"] is not None and header["signs"] is not None, "a frame change is not a sign matrix")
    _require(None not in w and None not in u, "a Pfaffian identity holds with neither sign")
    w_int, u_int = [int(x) for x in w if x is not None], [int(x) for x in u if x is not None]
    from_q = products(weight["signs"], quads)
    flipped = list(weight["signs"])
    flipped[6] = -flipped[6]
    from_flipped = products(flipped, quads)
    weight.update(
        identities=len(quads),
        identity_signs=w_int,
        differ_from_frame=sum(1 for a, b in zip(w_int, from_q, strict=True) if a != b),
        k4_differ_from_frame=sum(1 for a, b in zip(w_int, from_flipped, strict=True) if a != b),
    )
    header.update(
        identities=len(u_int),
        identity_signs=u_int,
        differ_from_frame=sum(
            1 for a, b in zip(u_int, products(header["signs"], list(plus["headers"])), strict=True) if a != b
        ),
    )
    lm_minus, selected_minus, header_minus = lift_of(SOURCES["induced_minus"])
    lm_plus, selected_plus, header_plus = lift_of(SOURCES["induced_plus"])
    w_selected = [w_int[k - 1] for k in selected_minus]
    k4_selected = [from_flipped[k - 1] for k in selected_minus]
    k5 = list(w_selected)
    k5[0] = -k5[0]
    retained = json.loads(SOURCES["retained_signs"].read_text(encoding="utf-8"))
    return {
        "schema": SCHEMA,
        "inputs": {
            "producer_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            **{f"{key}_sha256": hashlib.sha256(path.read_bytes()).hexdigest() for key, path in sorted(SOURCES.items())},
        },
        "slice_map": [[str(x) for x in row] for row in p],
        "chart": chart,
        "weight_frame": weight,
        "header_frame": header,
        "selections": {
            "header_quadruples_equal": list(minus["headers"]) == list(plus["headers"]),
            "selected_weight_equal": selected_minus == selected_plus,
            "selected_header_equal": header_minus == header_plus,
            "selected_weight": selected_minus,
        },
        "germ": germ(minus, plus, subst),
        "lift": {
            "entries": len(lm_minus) * len(lm_minus[0]),
            "nonzero": sum(1 for row in lm_plus for x in row if x != base.ZQ),
            "differ": lift(w_selected, u_int, lm_minus, lm_plus),
            "row_signs": w_selected,
            "header_signs": u_int,
            "common_sign_with_retained": common_sign(w_selected, u_int, retained["rows"], retained["header_signs"]),
            "k4_differ": lift(k4_selected, u_int, lm_minus, lm_plus),
            "k5_differ": lift(k5, u_int, lm_minus, lm_plus),
            "first_row_nonzero": sum(1 for x in lm_plus[0] if x != base.ZQ),
        },
    }


def verdicts(record: dict[str, Any]) -> list[str]:
    """The predictions of predictions.md, checked against a record; an empty list means every one held."""
    failed = []
    chart, weight, header = record["chart"], record["weight_frame"], record["header_frame"]
    selections, germ_record, lift_record = record["selections"], record["germ"], record["lift"]
    if not (chart["entries"] == 105 and chart["differ"] == 0):
        failed.append("N1")
    for name, frame, count in (("N2", weight, 126), ("N3", header, 17)):
        if not (
            frame["off_diagonal_nonzero"] == 0
            and frame["diagonal_units"] is True
            and frame["identities"] == count
            and len(frame["identity_signs"]) == count
            and all(x in (1, -1) for x in frame["identity_signs"])
            and frame["differ_from_frame"] == 0
        ):
            failed.append(name)
    equal = ("header_quadruples_equal", "selected_weight_equal", "selected_header_equal")
    if not all(selections[key] is True for key in equal):
        failed.append("N3-selections")
    if not (
        germ_record["j0_matched"] == germ_record["generators"] == 4
        and germ_record["script_matched"] == germ_record["script_generators"] == 4
    ):
        failed.append("N4")
    if not (lift_record["entries"] == 289 and lift_record["differ"] == 0 and lift_record["nonzero"] > 0):
        failed.append("N5")
    if lift_record["common_sign_with_retained"] not in (1, -1):
        failed.append("N5-signs")
    controls = (
        ("K1", chart["k1_identity_differ"] > 0),
        ("K2", chart["k2_chi4_differ"] > 0),
        ("K3", chart["k3_no_transposition_differ"] > 0),
        ("K4", weight["k4_differ_from_frame"] > 0 and lift_record["k4_differ"] > 0),
        ("K5", lift_record["k5_differ"] == lift_record["first_row_nonzero"] > 0),
        ("K6", germ_record["k6_matched"] < germ_record["generators"]),
    )
    failed.extend(name for name, held in controls if not held)
    return failed


def self_test() -> list[str]:
    """Each verdict rejects its mutant: the retained record passes, and each mutated record fails."""
    record = json.loads(RECORD.read_text(encoding="utf-8"))
    problems = []
    if verdicts(record):
        problems.append(f"the retained record fails {verdicts(record)}")
    mutants: list[tuple[str, tuple[str, ...], Any]] = [
        ("N1", ("chart", "differ"), 1),
        ("N1", ("chart", "entries"), 104),
        ("N2", ("weight_frame", "off_diagonal_nonzero"), 2),
        ("N2", ("weight_frame", "diagonal_units"), False),
        ("N2", ("weight_frame", "differ_from_frame"), 1),
        ("N2", ("weight_frame", "identities"), 125),
        ("N3", ("header_frame", "off_diagonal_nonzero"), 1),
        ("N3", ("header_frame", "differ_from_frame"), 1),
        ("N3", ("header_frame", "identities"), 16),
        ("N3-selections", ("selections", "selected_weight_equal"), False),
        ("N3-selections", ("selections", "header_quadruples_equal"), False),
        ("N4", ("germ", "j0_matched"), 3),
        ("N4", ("germ", "script_matched"), 3),
        ("N5", ("lift", "differ"), 1),
        ("N5", ("lift", "entries"), 288),
        ("N5", ("lift", "nonzero"), 0),
        ("N5-signs", ("lift", "common_sign_with_retained"), None),
        ("K1", ("chart", "k1_identity_differ"), 0),
        ("K2", ("chart", "k2_chi4_differ"), 0),
        ("K3", ("chart", "k3_no_transposition_differ"), 0),
        ("K4", ("weight_frame", "k4_differ_from_frame"), 0),
        ("K4", ("lift", "k4_differ"), 0),
        ("K5", ("lift", "k5_differ"), 0),
        ("K6", ("germ", "k6_matched"), 4),
    ]
    for name, path, value in mutants:
        mutant = copy.deepcopy(record)
        node = mutant
        for key in path[:-1]:
            node = node[key]
        node[path[-1]] = value
        if name not in verdicts(mutant):
            problems.append(f"{name} accepts {'.'.join(path)} = {value!r}")
    signs = copy.deepcopy(record)
    signs["weight_frame"]["identity_signs"][0] = 0
    if "N2" not in verdicts(signs):
        problems.append("N2 accepts a zero sign")
    return problems


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="recompute and compare with result.json")
    mode.add_argument("--self-test", action="store_true", help="each verdict rejects its mutant")
    a = ap.parse_args()
    if a.self_test:
        problems = self_test()
        print("iso_np_chi8_transport self-test:", "PASS" if not problems else f"FAIL {problems}")
        return 0 if not problems else 1
    record = build()
    failed = verdicts(record)
    record["predictions_held"] = not failed
    record["failed_predictions"] = failed
    text = json.dumps(record, indent=2, sort_keys=True) + "\n"
    if a.check:
        same = RECORD.read_text(encoding="utf-8") == text
        print(
            "iso_np_chi8_transport:",
            "record reproduced" if same else "record differs",
            "; predictions held" if not failed else f"; failed {failed}",
        )
        return 0 if same and not failed else 1
    if failed:
        (HERE / "result-failed.json").write_text(text, encoding="utf-8")
        print("iso_np_chi8_transport: predictions failed, wrote result-failed.json:", failed)
        return 1
    RECORD.write_text(text, encoding="utf-8")
    print("iso_np_chi8_transport: wrote result.json ; predictions held")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
