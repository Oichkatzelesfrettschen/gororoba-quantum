"""Degree-bounded against unbounded slimgb and std on J + maxideal(N) of E8-bar -> VB, the falsifier runs of A5-283.

For each N the script runs slimgb with degBound = 0 and with degBound = N on the tracked input `e8-vb.sing`
(p = 32009, r = 10754, dp), writes each sorted reduced basis as one comma-joined string, and records the byte length and
sha256 of both, whether they are equal, the sizes, vdim, the rtimer ticks and the isSB attribute Singular attaches to
each result. The bases themselves stay out of the tree; `slimgb-degbound-digests.jsonl` keeps the digests. A finite
computation on the listed cases at one prime and one germ.

In Singular 4.4.1 slimgb does not honor degBound on this input (its output at degBound = 1 equals the unbounded one),
while std does, so the byte equality of the slimgb rows says nothing about the bound. `--control` records that
(slimgb at degBound = 1, 3 and 4 equal the unbounded basis; std at degBound = 1 and 3 differ from it; unbounded slimgb
equals unbounded std) and runs the informative test, std with degBound = N against std unbounded, at N = 9, 10 and 11.

    $PYTHON PATH/slimgb_degbound.py [--out PATH] [--check | --self-test | --control [--check]]

PATH is this directory. `--control` writes `slimgb-degbound-control.jsonl`; with `--check` it reruns the controls and
compares every field but the ticks with the retained record.
"""

import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
import parallel  # noqa: E402

INPUT = ROOT / "docs/evidence/a5-exceptional-fibers/working/build/inputs/p32009-r10754/e8-vb.sing"
DEGREES = tuple(range(9, 14))
# (N, degBound, unbounded engine, bounded engine, expected equality or None for a recorded test without expectation)
CONTROLS: tuple[tuple[int, int, str, str, bool | None], ...] = (
    (9, 1, "slimgb", "slimgb", True),
    (9, 3, "slimgb", "slimgb", True),
    (11, 4, "slimgb", "slimgb", True),
    (9, 0, "slimgb", "std", True),
    (9, 1, "std", "std", False),
    (9, 3, "std", "std", False),
    (9, 9, "std", "std", None),
    (10, 10, "std", "std", None),
    (11, 11, "std", "std", None),
)
TIMEOUT_S = 3600


TIMING = ("rtimer_ticks_unbounded", "rtimer_ticks_bounded")


def compute(degree: int, bound: int, unbounded: str = "slimgb", bounded: str = "slimgb") -> dict[str, object]:
    with tempfile.TemporaryDirectory() as tmp:
        a_path, b_path = Path(tmp) / "unbounded.txt", Path(tmp) / "bounded.txt"
        script = (
            'LIB "general.lib";\n'
            + INPUT.read_text()
            + (
                f"\noption(redSB); ideal K=J+maxideal({degree});\n"
                f"degBound=0; int t0=rtimer; ideal A={unbounded}(K); int ta=rtimer-t0;\n"
                f'write(":w {a_path}", string(sort(A)[1]));\n'
                f"degBound={bound}; t0=rtimer; ideal B={bounded}(K); int tb=rtimer-t0; degBound=0;\n"
                f'write(":w {b_path}", string(sort(B)[1]));\n'
                f'"RESULT",{degree},size(A),size(B),ta,tb,vdim(A),vdim(B),attrib(A,"isSB"),attrib(B,"isSB");quit;\n'
            )
        )
        path = Path(tmp) / "slimgb.sing"
        path.write_text(script)
        res = subprocess.run(
            ["Singular", "-q", "--no-rc", str(path)],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=TIMEOUT_S,
            check=False,
        )
        lines = [ln for ln in res.stdout.splitlines() if ln.startswith("RESULT")]
        if res.returncode != 0 or len(lines) != 1 or "?" in res.stdout + res.stderr:
            return {"N": degree, "error": res.stdout[-400:] + res.stderr[-400:]}
        a, b = a_path.read_bytes(), b_path.read_bytes()
    fields = lines[0].split()
    return {
        "N": degree,
        "size_unbounded": int(fields[2]),
        "size_bounded": int(fields[3]),
        "rtimer_ticks_unbounded": int(fields[4]),
        "rtimer_ticks_bounded": int(fields[5]),
        "vdim_unbounded": int(fields[6]),
        "vdim_bounded": int(fields[7]),
        "isSB_unbounded": int(fields[8]),
        "isSB_bounded": int(fields[9]),
        "bytes": len(a),
        "sha256_unbounded": hashlib.sha256(a).hexdigest(),
        "sha256_bounded": hashlib.sha256(b).hexdigest(),
        "equal": a == b,
    }


def work(degree: int) -> dict[str, object]:
    return compute(degree, degree)


def control(case: tuple[int, int, str, str, bool | None]) -> dict[str, object]:
    degree, bound, unbounded, bounded, expected = case
    row = compute(degree, bound, unbounded, bounded)
    return {**row, "bound": bound, "engine_unbounded": unbounded, "engine_bounded": bounded, "expected_equal": expected}


def control_problems(rows: list[dict[str, object]]) -> list[str]:
    """Reasons a control set is no valid run: an error, or an equality that contradicts its expectation."""
    found = [f"N = {r['N']}, degBound = {r['bound']}: {r['error']}" for r in rows if "error" in r]
    found += [
        f"N = {r['N']}, degBound = {r['bound']}, {r['engine_unbounded']} against {r['engine_bounded']}: "
        f"equal is {r['equal']}, expected {r['expected_equal']}"
        for r in rows
        if "error" not in r and r["expected_equal"] is not None and r["equal"] is not r["expected_equal"]
    ]
    return found


def problems(rows: list[dict[str, object]]) -> list[str]:
    """Reasons a set of rows is no valid run: an error, a missing degree or a bounded basis that differs."""
    found = [f"N = {r['N']}: {r['error']}" for r in rows if "error" in r]
    if [r["N"] for r in rows] != list(DEGREES):
        found.append(f"degrees {[r['N'] for r in rows]}, expected {list(DEGREES)}")
    found += [
        f"N = {r['N']}: the bounded basis differs from the unbounded one" for r in rows if r.get("equal") is False
    ]
    return found


def same_record(kept: list[dict[str, object]], fresh: list[dict[str, object]]) -> bool:
    """Every field of every row agrees except the rtimer ticks."""
    return [{k: v for k, v in r.items() if k not in TIMING} for r in kept] == [
        {k: v for k, v in r.items() if k not in TIMING} for r in fresh
    ]


def self_test() -> int:
    def row(degree: int, equal: bool = True) -> dict[str, object]:
        return {"N": degree, "sha256_unbounded": "a", "sha256_bounded": "a" if equal else "b", "equal": equal}

    good = [row(n) for n in DEGREES]
    differ = [*good[:-1], row(DEGREES[-1], equal=False)]
    cases = {
        "good rows are valid": problems(good) == [],
        "a differing basis is rejected": problems(differ) != [],
        "an error row is rejected": problems([{"N": DEGREES[0], "error": "x"}, *good[1:]]) != [],
        "a missing degree is rejected": problems(good[:-1]) != [],
        "ticks alone do not distinguish records": same_record(good, [{**r, "rtimer_ticks_bounded": 7} for r in good]),
        "a retained inequality differs from an equal rerun": not same_record(differ, good),
    }

    def crow(equal: bool, expected: bool | None) -> dict[str, object]:
        return {
            "N": 9,
            "bound": 1,
            "engine_unbounded": "std",
            "engine_bounded": "std",
            "equal": equal,
            "expected_equal": expected,
        }

    cases["a control that matches its expectation is valid"] = (
        control_problems([crow(False, False), crow(True, True)]) == []
    )
    cases["a known-bad std control that reads equal is rejected"] = control_problems([crow(True, False)]) != []
    cases["an inert slimgb control that reads unequal is rejected"] = control_problems([crow(False, True)]) != []
    cases["a control without expectation is never rejected"] = (
        control_problems([crow(True, None), crow(False, None)]) == []
    )
    cases["a control error is rejected"] = control_problems([{"N": 9, "bound": 1, "error": "x"}]) != []
    failed = [name for name, ok in cases.items() if not ok]
    print("self-test:", "FAIL " + "; ".join(failed) if failed else f"{len(cases)} cases pass")
    return 1 if failed else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=HERE / "slimgb-degbound-digests.jsonl")
    ap.add_argument(
        "--check",
        action="store_true",
        help="compare the rerun with the retained file on every field but the rtimer ticks",
    )
    ap.add_argument(
        "--control",
        action="store_true",
        help="run CONTROLS and write the control record; exit 1 on a contradicted expectation",
    )
    ap.add_argument("--self-test", action="store_true", help="run the verdict logic on good and known-bad rows")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    if args.control:
        crows = parallel.ordered_map(control, list(CONTROLS), min_items=1)
        for c in crows:
            print(c["N"], c.get("bound"), c.get("engine_unbounded"), c.get("engine_bounded"), c.get("equal"))
        found = control_problems(crows)
        if found:
            print("; ".join(found), file=sys.stderr)
            return 1
        control_path = HERE / "slimgb-degbound-control.jsonl"
        if args.check:
            kept = [json.loads(line) for line in control_path.read_text().splitlines()]
            same = same_record(kept, crows)
            print("matches the retained control record:", same)
            return 0 if same and not control_problems(kept) else 1
        control_path.write_text("".join(json.dumps(c) + "\n" for c in crows))
        return 0
    rows = parallel.ordered_map(work, list(DEGREES), min_items=1)
    if any("error" in r for r in rows):
        print(json.dumps(rows), file=sys.stderr)
        return 1
    for r in rows:
        print(
            r["N"], "equal" if r["equal"] else "DIFFER", str(r["sha256_unbounded"])[:16], str(r["sha256_bounded"])[:16]
        )
    found = problems(rows)
    allequal = not found
    if args.check:
        kept = [json.loads(line) for line in args.out.read_text().splitlines()]
        same = same_record(kept, rows)
        print("matches the retained file:", same)
        return 0 if same and allequal and not problems(kept) else 1
    args.out.write_text("".join(json.dumps(r) + "\n" for r in rows))
    return 0 if allequal else 1


if __name__ == "__main__":
    sys.exit(main())
