"""E8-bar -> VB with the boost as a ninth slice coordinate: degree-2 relations of the fiber cone at w = 1.

Chart (beta, t) -> g_b(z0 + t), b = 1 + beta (live-boost-plan.md, step D). The E8-bar closure is boost-invariant
(A5-602), so in this chart the source ideal is the retained J of the eight slice coordinates with beta free, and the
germ needs no new primary decomposition. The 21 Schur entries are homogeneous of degree 5 in z, so the generators are
taken as F_j(2b g_b(z0 + t)) = (2b)^5 F_j(g_b(z0 + t)), polynomials in (t, beta) generating the same ideal near the
origin. The script is boost_family.emit("1") (the retained point modulo 32029, i = 9115) with ring s extended by t9 =
beta, the Schur block rebuilt on the boosted point, and t9 added to the maximal ideal in the selection and in the
relation stage {q : q(G) in J + m I^2}.

Setting beta = 0 maps this fiber cone onto the retained one, so its relation ideal lies in K2; the run decides whether
the ten selected generators still generate modulo m I and whether every quadric of K2 survives. The control run
replaces the boost by a G_2 one-parameter subgroup exp(beta N), which preserves the pair (A5-414) and must reproduce
K2.

--write runs both scripts through parallel.py and writes nine.json with the logs beside it; --check reruns and compares.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from fractions import Fraction
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE.parents[3]
BOOST = HERE.parent / "e8-vb-boost-family-p32029"
RESULT = HERE / "nine.json"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(BOOST))
sys.path.insert(0, str(EVIDENCE.parents[1] / "gororoba_quantum"))

import boost_family as bf  # noqa: E402
import live_boost_arcs as lb  # noqa: E402

CASES = ("boost", "g2")
LOCAL_CASES = ("fixed", "boost", "g2")
LOCAL_ORDER = 8
TIMEOUT_SECONDS = 2700


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def point_expressions(case: str) -> list[str]:
    """The 15 split coordinates of the moved point as Singular expressions in t1..t9 (t9 = beta)."""
    entries = lb.retained()["entries"]
    p = [f"({entry})" for entry in entries]
    if case == "boost":
        b = "(1+t9)"
        plus, minus = f"({b}^2+1)", f"({b}^2-1)"
        out = [f"({plus}*{p[k]}+{minus}*{p[k + 8]})" for k in range(7)]
        out.append(f"(2*{b}*{p[7]})")
        out += [f"({minus}*{p[k]}+{plus}*{p[k + 8]})" for k in range(7)]
        return out
    n = lb.nilpotent()
    # exp(t9 N) has polynomial entries: sum over order of (t9^order / order!) N^order.
    entries7: list[list[str]] = [["0"] * 7 for _ in range(7)]
    power = [[Fraction(int(i == j)) for j in range(7)] for i in range(7)]
    terms: list[list[list[str]]] = [[[] for _ in range(7)] for _ in range(7)]
    factorial = 1
    for order in range(0, 7):
        if order:
            power = [[sum((power[i][m] * n[m][j] for m in range(7)), Fraction(0)) for j in range(7)] for i in range(7)]
            factorial *= order
        for i in range(7):
            for j in range(7):
                if power[i][j]:
                    terms[i][j].append(f"({power[i][j] / factorial})*t9^{order}")
    for i in range(7):
        for j in range(7):
            entries7[i][j] = "+".join(terms[i][j]) or "0"
    u = [p[k] for k in range(7)]
    v = [p[k + 8] for k in range(7)]
    out = ["(" + "+".join(f"({entries7[i][j]})*{u[j]}" for j in range(7)) + ")" for i in range(7)]
    out.append(p[7])
    out += ["(" + "+".join(f"({entries7[i][j]})*{v[j]}" for j in range(7)) + ")" for i in range(7)]
    return out


def script(case: str) -> str:
    text = bf.emit("1")
    lines, pivot, free = lb.c_lines()
    zdef = "ideal Z=" + ",".join(point_expressions(case)) + ";"
    block = (
        bf.SCHUR.replace("matrix CZ[15][15];", zdef + "\nmatrix CZ[15][15];")
        .replace("@CLINES@", "\n".join(lines))
        .replace("@PIVOT@", ",".join(str(i + 1) for i in pivot))
        .replace("@FREE@", ",".join(str(i + 1) for i in free))
    )
    start, end = text.index("proc pfn("), text.index("ideal FullR=")
    text = text[:start] + block + text[end:]
    scale = "32" if case == "boost" else "1"
    old = '"RESULT schur_matches_retained",size(ideal(matrix(FullF)-matrix(FullR)))==0;'
    require(text.count(old) == 1, "the retained comparison line changed")
    text = text.replace(
        old, f'"RESULT beta0_matches_retained",size(ideal(matrix(subst(FullF,t9,0))-{scale}*matrix(FullR)))==0;'
    )
    ring = re.search(r"^ring s=32029,\(t1,t2,t3,t4,t5,t6,t7,t8\),dp;", text, re.MULTILINE)
    require(ring is not None, "ring s changed")
    text = text.replace(
        "ring s=32029,(t1,t2,t3,t4,t5,t6,t7,t8),dp;", "ring s=32029,(t1,t2,t3,t4,t5,t6,t7,t8,t9),dp;", 1
    )
    for old_text, new_text in (
        ("coef(CandidateForms,t1*t2*t3*t4*t5*t6*t7*t8)", "coef(CandidateForms,t1*t2*t3*t4*t5*t6*t7*t8*t9)"),
        ("ideal SliceM=t1,t2,t3,t4,t5,t6,t7,t8;", "ideal SliceM=t1,t2,t3,t4,t5,t6,t7,t8,t9;"),
    ):
        require(text.count(old_text) == 1, f"missing {old_text}")
        text = text.replace(old_text, new_text)
    return text


LOCAL_STAGE = """ring RL=32029,(@VARS@),ds; ideal QL=imap(R0,Q); ideal PL=imap(R0,P); int NN=@NN@;
ideal sQ=std(QL+maxideal(NN)); ideal sQ1=std(QL+maxideal(NN+1));
"RESULT nakayama_mN_in_Q_plus_mN1",size(reduce(maxideal(NN),sQ1))==0;
"RESULT sq_size",size(sQ);"STAGE std_Q_done "+string(rtimer);ideal N=reduce(PL,sQ);"""


def local_script(case: str, order: int) -> str:
    """The global relation stage replaced by local normal forms modulo J + m I^2 + m^N, with the Nakayama check."""
    text = bf.emit("1") if case == "fixed" else script(case)
    variables = ",".join(f"t{i}" for i in range(1, 9 if case == "fixed" else 10))
    old = 'ideal sQ=std(Q);"RESULT sq_size",size(sQ);"STAGE std_Q_done "+string(rtimer);ideal N=reduce(P,sQ);'
    require(text.count(old) == 1, "the relation stage changed")
    text = text.replace(old, LOCAL_STAGE.replace("@VARS@", variables).replace("@NN@", str(order)))
    require(text.count("module SY=imap(R0,S);") == 1, "the relation transfer changed")
    return text.replace("module SY=imap(R0,S);", "module SY=imap(RL,S);")


def run_local(item: tuple[str, int]) -> str:
    case, order = item
    path = HERE / f"local-{case}.sing"
    path.write_text(local_script(case, order), encoding="utf-8")
    with path.with_suffix(".log").open("w", encoding="utf-8") as handle:
        done = subprocess.run(
            ["timeout", "-k", "10", str(TIMEOUT_SECONDS), "Singular", "-q", "--no-warn", "--no-rc", str(path)],
            stdin=subprocess.DEVNULL,
            stdout=handle,
            stderr=subprocess.STDOUT,
            check=False,
        )
    return f"{case} {done.returncode}"


def read_local(case: str) -> dict[str, Any]:
    log = (HERE / f"local-{case}.log").read_text(encoding="utf-8")
    keys = (
        "beta0_matches_retained|schur_matches_retained|selected_count|relations|k_generators|nakayama_mN_in_Q_plus_mN1"
    )
    result = dict(re.findall(rf"^RESULT ({keys}) (.*)$", log, re.MULTILINE))
    kbasis = re.findall(r"^KBASIS (.*)$", log, re.MULTILINE)
    retained = re.findall(r"^KBASIS (.*)$", (BOOST / "bf-w1.log").read_text(encoding="utf-8"), re.MULTILINE)
    return {
        **result,
        "done": "RESULT done 1" in log,
        "kbasis_equals_retained": bool(kbasis) and kbasis == retained,
        "errors": len(re.findall(r"^\s*\? ", log, re.MULTILINE)),
    }


def axis_script() -> str:
    """The nine-coordinate boost input cut after its generators, with t1..t8 = 0 and beta = t9 live."""
    text = script("boost")
    cut = text.index("intvec CandidateOriginal")
    zero = ",".join(f"t{i},0" for i in range(1, 9))
    return text[:cut] + (
        f"ideal JA=subst(J,{zero}); ideal FA=subst(F,{zero});\n"
        '"RESULT axis_J_nonzero",size(simplify(JA,2));\n'
        '"RESULT axis_F_nonzero",size(simplify(FA,2));\n'
        '"RESULT axis_F_at_beta1_nonzero",size(simplify(subst(FA,t9,1),2));\n'
        '"RESULT germ_ideal_J_has_t9",size(ideal(matrix(J)-matrix(subst(J,t9,0))));\n'
        '"RESULT done 1";\nquit;\n'
    )


def run_case(case: str) -> str:
    path = HERE / f"nine-{case}.sing"
    path.write_text(script(case), encoding="utf-8")
    log = path.with_suffix(".log")
    with log.open("w", encoding="utf-8") as handle:
        done = subprocess.run(
            ["timeout", "-k", "10", str(TIMEOUT_SECONDS), "Singular", "-q", "--no-warn", "--no-rc", str(path)],
            stdin=subprocess.DEVNULL,
            stdout=handle,
            stderr=subprocess.STDOUT,
            check=False,
        )
    return f"{case} {done.returncode}"


def read(case: str) -> dict[str, Any]:
    log = (HERE / f"nine-{case}.log").read_text(encoding="utf-8")
    result = dict(
        re.findall(r"^RESULT (beta0_matches_retained|selected_count|relations|k_generators) (.*)$", log, re.MULTILINE)
    )
    kbasis = re.findall(r"^KBASIS (.*)$", log, re.MULTILINE)
    retained = re.findall(r"^KBASIS (.*)$", (BOOST / "bf-w1.log").read_text(encoding="utf-8"), re.MULTILINE)
    selected = re.findall(r"^RESULT selected_\d+ (\d+)$", log, re.MULTILINE)
    return {
        **result,
        "selected": selected,
        "done": "RESULT done 1" in log,
        "kbasis_equals_retained": bool(kbasis) and kbasis == retained,
        "stages": re.findall(r"^STAGE (std_Q_start.*|std_Q_done.*|syzygies_done.*)$", log, re.MULTILINE),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--emit", choices=CASES)
    mode.add_argument("--axis", action="store_true", help="J and the Schur entries on the boost axis t1..t8 = 0")
    mode.add_argument("--local", action="store_true", help="the local-ring relation stage for fixed, boost and g2")
    parser.add_argument("--order", type=int, default=LOCAL_ORDER)
    args = parser.parse_args()
    if args.emit:
        sys.stdout.write(script(args.emit))
        return 0
    if args.axis:
        path = HERE / "axis-boost.sing"
        path.write_text(axis_script(), encoding="utf-8")
        done = subprocess.run(
            ["Singular", "-q", "--no-warn", "--no-rc", str(path)],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            check=False,
        )
        path.with_suffix(".log").write_text(done.stdout, encoding="utf-8")
        print("\n".join(line for line in done.stdout.splitlines() if line.startswith("RESULT") or "?" in line))
        return 0
    import parallel

    if args.local:
        print(parallel.ordered_map(run_local, [(case, args.order) for case in LOCAL_CASES], min_items=2))
        local = {
            "schema": "a5-e8-vb-nine-coordinate-local-v1",
            "order": args.order,
            **{case: read_local(case) for case in LOCAL_CASES},
        }
        local_text = json.dumps(local, indent=1, sort_keys=True) + "\n"
        (HERE / "nine-local.json").write_text(local_text, encoding="utf-8")
        print(local_text)
        return 0
    print(parallel.ordered_map(run_case, list(CASES), min_items=2))
    record = {"schema": "a5-e8-vb-nine-coordinate-v1", "prime": bf.PRIME, **{case: read(case) for case in CASES}}
    text = json.dumps(record, indent=1, sort_keys=True) + "\n"
    RESULT.write_text(text, encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
