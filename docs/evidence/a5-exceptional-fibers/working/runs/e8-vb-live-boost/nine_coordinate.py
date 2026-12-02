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

--write runs both global scripts through parallel.py (each capped at 45 min, so no replay gate) and writes nine.json
with the logs beside it. --local writes the local-ring stage at N = 8 (nine-local.json) and --check-local reruns it,
requires its controls and compares the record; --axis and --check-axis do the same for the boost-axis substitution.
Scripts run from temporary files.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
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
RETAINED_SELECTION = ["7", "8", "10", "11", "12", "14", "15", "17", "18", "21"]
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


def singular(script_text: str, log: Path, timeout: int = TIMEOUT_SECONDS) -> int:
    """Run one Singular script from a temporary file; the log goes to the named path."""
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "run.sing"
        path.write_text(script_text, encoding="utf-8")
        with log.open("w", encoding="utf-8") as handle:
            done = subprocess.run(
                ["timeout", "-k", "10", str(timeout), "Singular", "-q", "--no-warn", "--no-rc", str(path)],
                stdin=subprocess.DEVNULL,
                stdout=handle,
                stderr=subprocess.STDOUT,
                check=False,
            )
        # Singular names the script path in its diagnostics; the retained log carries the bare file name.
        log.write_text(log.read_text(encoding="utf-8").replace(str(path), path.name), encoding="utf-8")
    return done.returncode


def run_local(item: tuple[str, int, str]) -> str:
    case, order, directory = item
    code = singular(local_script(case, order), Path(directory) / f"local-{case}.log")
    return f"{case} {code}"


def read_local(case: str, directory: Path = HERE) -> dict[str, Any]:
    log = (directory / f"local-{case}.log").read_text(encoding="utf-8")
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
        "selected": re.findall(r"^RESULT selected_\d+ (\d+)$", log, re.MULTILINE),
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
    return f"{case} {singular(script(case), HERE / f'nine-{case}.log')}"


def local_record(order: int, directory: Path) -> dict[str, Any]:
    import parallel

    print(parallel.ordered_map(run_local, [(case, order, str(directory)) for case in LOCAL_CASES], min_items=2))
    return {
        "schema": "a5-e8-vb-nine-coordinate-local-v1",
        "order": order,
        **{case: read_local(case, directory) for case in LOCAL_CASES},
    }


def local_controls(record: dict[str, Any]) -> list[str]:
    """At N = 8: every case finished with 21 relations and the retained basis; the generators match at beta = 0."""
    failed = [case for case in LOCAL_CASES if not record[case]["done"]]
    failed += [case for case in LOCAL_CASES if record[case].get("relations") != "21"]
    failed += [case for case in LOCAL_CASES if not record[case]["kbasis_equals_retained"]]
    failed += [case for case in ("boost", "g2") if record[case].get("beta0_matches_retained") != "1"]
    failed += [f"{case} selection" for case in LOCAL_CASES if record[case]["selected"] != RETAINED_SELECTION]
    if record["fixed"].get("schur_matches_retained") != "1":
        failed.append("fixed schur")
    return failed


AXIS_EXPECTED = (
    "RESULT axis_J_nonzero 0",
    "RESULT axis_F_nonzero 0",
    "RESULT axis_F_at_beta1_nonzero 0",
    "RESULT germ_ideal_J_has_t9 0",
    "RESULT done 1",
)


def axis(log: Path) -> list[str]:
    """Run the axis check into the log and return the expected lines it lacks (empty on a pass)."""
    code = singular(axis_script(), log, timeout=600)
    lines = log.read_text(encoding="utf-8").splitlines()
    missing = [line for line in AXIS_EXPECTED if line not in lines]
    return missing + ([f"exit {code}"] if code != 0 else [])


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
    mode.add_argument("--write", action="store_true", help="the capped global runs (no replay gate)")
    mode.add_argument("--emit", choices=CASES)
    mode.add_argument("--axis", action="store_true", help="write axis-boost.log")
    mode.add_argument("--check-axis", action="store_true", help="rerun the axis check and require its results")
    mode.add_argument("--local", action="store_true", help="write nine-local.json and the local logs")
    mode.add_argument("--check-local", action="store_true", help="rerun the local stage and compare nine-local.json")
    parser.add_argument("--order", type=int, default=LOCAL_ORDER)
    args = parser.parse_args()
    if args.emit:
        sys.stdout.write(script(args.emit))
        return 0
    if args.axis or args.check_axis:
        with tempfile.TemporaryDirectory() as tmp:
            log = HERE / "axis-boost.log" if args.axis else Path(tmp) / "axis-boost.log"
            missing = axis(log)
            if args.check_axis and not missing:
                missing = (
                    []
                    if log.read_text(encoding="utf-8") == (HERE / "axis-boost.log").read_text(encoding="utf-8")
                    else ["axis-boost.log differs"]
                )
        if missing:
            print("the axis check fails:", missing, file=sys.stderr)
            return 1
        print("axis check: J and the 21 generators vanish on the boost axis")
        return 0
    if args.local or args.check_local:
        with tempfile.TemporaryDirectory() as tmp:
            directory = HERE if args.local else Path(tmp)
            record = local_record(args.order, directory)
        failed = local_controls(record) if args.order == LOCAL_ORDER else []
        text = json.dumps(record, indent=1, sort_keys=True) + "\n"
        if failed:
            print("the local record fails its controls:", failed, file=sys.stderr)
            return 1
        if args.local:
            (HERE / "nine-local.json").write_text(text, encoding="utf-8")
            print(text)
            return 0
        if (HERE / "nine-local.json").read_text(encoding="utf-8") != text:
            print("nine-local.json differs from the recomputed record", file=sys.stderr)
            return 1
        print("nine-local.json reproduced")
        return 0
    import parallel

    print(parallel.ordered_map(run_case, list(CASES), min_items=2))
    record = {"schema": "a5-e8-vb-nine-coordinate-v1", "prime": bf.PRIME, **{case: read(case) for case in CASES}}
    text = json.dumps(record, indent=1, sort_keys=True) + "\n"
    RESULT.write_text(text, encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
