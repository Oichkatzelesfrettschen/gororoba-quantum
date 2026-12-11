"""Degree-bounded against unbounded slimgb and std on J + maxideal(N) of E8-bar -> VB, the falsifier runs of A5-283.

For each N the script runs slimgb with degBound = 0 and with degBound = N on the tracked input `e8-vb.sing`
(p = 32009, r = 10754, dp), writes each sorted reduced basis as one comma-joined string, and records the byte length and
sha256 of both, whether they are equal, the sizes, vdim, the rtimer ticks and the isSB attribute Singular attaches to
each result. The bases themselves stay out of the tree; `slimgb-degbound-digests.jsonl` keeps the digests. A finite
computation on the listed cases at one prime and one germ.

Under option(redSB) the bounded slimgb returns the unbounded basis on this input at degBound = 1, 3 and 4, and the
unbounded basis equals interred(J + m^N), the interreduction of the input with no S-pair. The equality of the main rows
therefore cannot discriminate a complete bounded basis from an incomplete one on this input. slimgb does honor the bound
without redSB, and std honors it with redSB. `--control` records these cases, each with its expected equality, and runs
std with degBound = N against std unbounded at N = 9, 10 and 11, a test recorded without an expectation.

    $PYTHON PATH/slimgb_degbound.py [--out PATH] [--check]
    $PYTHON PATH/slimgb_degbound.py --control [--out PATH] [--check]
    $PYTHON PATH/slimgb_degbound.py --self-test

PATH is this directory; the default `--out` is `slimgb-degbound-digests.jsonl`, or `slimgb-degbound-control.jsonl` with
`--control`. `--self-test` takes no other option.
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
# (N, degBound, unbounded engine, bounded engine, option(redSB), expected equality or None for a recorded test)
CONTROLS: tuple[tuple[int, int, str, str, bool, bool | None], ...] = (
    (9, 1, "slimgb", "slimgb", True, True),
    (9, 3, "slimgb", "slimgb", True, True),
    (11, 4, "slimgb", "slimgb", True, True),
    (9, 0, "slimgb", "std", True, True),
    (9, 0, "slimgb", "interred", True, True),
    (13, 0, "slimgb", "interred", True, True),
    (6, 1, "slimgb", "slimgb", False, False),
    (9, 1, "std", "std", True, False),
    (9, 3, "std", "std", True, False),
    (9, 9, "std", "std", True, None),
    (10, 10, "std", "std", True, None),
    (11, 11, "std", "std", True, None),
)
TIMEOUT_S = 3600


TIMING = ("rtimer_ticks_unbounded", "rtimer_ticks_bounded")


def compute(
    degree: int, bound: int, unbounded: str = "slimgb", bounded: str = "slimgb", redsb: bool = True
) -> dict[str, object]:
    with tempfile.TemporaryDirectory() as tmp:
        a_path, b_path = Path(tmp) / "unbounded.txt", Path(tmp) / "bounded.txt"
        script = (
            'LIB "general.lib";\n'
            + INPUT.read_text()
            + (
                f"\noption({'redSB' if redsb else 'noredSB'}); ideal K=J+maxideal({degree});\n"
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
        "bytes_bounded": len(b),
        "sha256_unbounded": hashlib.sha256(a).hexdigest(),
        "sha256_bounded": hashlib.sha256(b).hexdigest(),
        "equal": a == b,
    }


def work(degree: int) -> dict[str, object]:
    return compute(degree, degree)


def control(case: tuple[int, int, str, str, bool, bool | None]) -> dict[str, object]:
    degree, bound, unbounded, bounded, redsb, expected = case
    row = compute(degree, bound, unbounded, bounded, redsb)
    return {
        **row,
        "bound": bound,
        "engine_unbounded": unbounded,
        "engine_bounded": bounded,
        "redSB": redsb,
        "expected_equal": expected,
    }


def inconsistent(row: dict[str, object]) -> bool:
    """A row whose equal flag is no bool or disagrees with its two digests."""
    if "error" in row:
        return False
    digests = row.get("sha256_unbounded"), row.get("sha256_bounded")
    return not (isinstance(row.get("equal"), bool) and all(isinstance(x, str) and x for x in digests)) or (
        row["equal"] is not (digests[0] == digests[1])
    )


def control_problems(rows: list[dict[str, object]]) -> list[str]:
    """Reasons a control set is no valid run: a wrong case list, an error, a bad row or a contradicted expectation."""
    found = [f"N = {r['N']}, degBound = {r['bound']}: {r['error']}" for r in rows if "error" in r]
    keys = [
        (r.get("N"), r.get("bound"), r.get("engine_unbounded"), r.get("engine_bounded"), r.get("redSB")) for r in rows
    ]
    if keys != [c[:5] for c in CONTROLS] or [r.get("expected_equal") for r in rows] != [c[5] for c in CONTROLS]:
        found.append("the rows are not the CONTROLS cases, in order, with their expectations")
    found += [
        f"N = {r['N']}, degBound = {r['bound']}: equal flag and digests disagree" for r in rows if inconsistent(r)
    ]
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
    found += [f"N = {r['N']}: equal flag and digests disagree" for r in rows if inconsistent(r)]
    found += [
        f"N = {r['N']}: the bounded basis differs from the unbounded one" for r in rows if r.get("equal") is not True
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

    def ctrl(case: tuple[int, int, str, str, bool, bool | None], equal: bool | None = None) -> dict[str, object]:
        flag = case[5] is not False if equal is None else equal
        return {
            **row(case[0], flag),
            "bound": case[1],
            "engine_unbounded": case[2],
            "engine_bounded": case[3],
            "redSB": case[4],
            "expected_equal": case[5],
        }

    good = [row(n) for n in DEGREES]
    differ = [*good[:-1], row(DEGREES[-1], equal=False)]
    lying = [*good[:-1], {**good[-1], "sha256_bounded": "b"}]
    unflagged = [*good[:-1], {"N": DEGREES[-1], "sha256_unbounded": "a", "sha256_bounded": "a"}]
    controls = [ctrl(c) for c in CONTROLS]
    bad_std = next(k for k, c in enumerate(CONTROLS) if c[5] is False and c[2] == "std")
    inert = next(k for k, c in enumerate(CONTROLS) if c[5] is True)
    free = next(k for k, c in enumerate(CONTROLS) if c[5] is None)

    def swap(k: int, **fields: object) -> list[dict[str, object]]:
        return [{**r, **fields} if n == k else r for n, r in enumerate(controls)]

    cases = {
        "good rows are valid": problems(good) == [],
        "a differing basis is rejected": problems(differ) != [],
        "an error row is rejected": problems([{"N": DEGREES[0], "error": "x"}, *good[1:]]) != [],
        "a missing degree is rejected": problems(good[:-1]) != [],
        "no rows are rejected": problems([]) != [],
        "a duplicated degree is rejected": problems([good[0], *good[:-1]]) != [],
        "an equal flag against differing digests is rejected": problems(lying) != [],
        "a row without an equal flag is rejected": problems(unflagged) != [],
        "ticks alone do not distinguish records": same_record(good, [{**r, "rtimer_ticks_bounded": 7} for r in good]),
        "a retained inequality differs from an equal rerun": not same_record(differ, good),
        "the CONTROLS rows are valid": control_problems(controls) == [],
        "a known-bad std control that reads equal is rejected": control_problems(swap(bad_std, equal=True)) != [],
        "an inert control that reads unequal is rejected": control_problems(swap(inert, equal=False)) != [],
        "a control without expectation is never rejected for its value": control_problems(
            swap(free, equal=False, sha256_bounded="b")
        )
        == [],
        "a control error is rejected": control_problems([{"N": 9, "bound": 1, "error": "x"}, *controls[1:]]) != [],
        "no control rows are rejected": control_problems([]) != [],
        "a dropped control row is rejected": control_problems(controls[:-1]) != [],
        "a duplicated control row is rejected": control_problems([controls[0], *controls[:-1]]) != [],
        "a control equal flag against its digests is rejected": control_problems(swap(inert, sha256_bounded="b")) != [],
    }
    failed = [name for name, ok in cases.items() if not ok]
    print("self-test:", "FAIL " + "; ".join(failed) if failed else f"{len(cases)} cases pass")
    return 1 if failed else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=None, help="the record file; the default depends on the mode")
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
        if args.check or args.control or args.out is not None:
            ap.error("--self-test takes no other option")
        return self_test()
    if args.control:
        crows = parallel.ordered_map(control, list(CONTROLS), min_items=1)
        for c in crows:
            print(c["N"], c.get("bound"), c.get("engine_unbounded"), c.get("engine_bounded"), c.get("equal"))
        found = control_problems(crows)
        if found:
            print("; ".join(found), file=sys.stderr)
            return 1
        control_path = args.out or HERE / "slimgb-degbound-control.jsonl"
        if args.check:
            kept = [json.loads(line) for line in control_path.read_text().splitlines()]
            same = same_record(kept, crows)
            print("matches the retained control record:", same)
            return 0 if same and not control_problems(kept) else 1
        control_path.write_text("".join(json.dumps(c) + "\n" for c in crows))
        return 0
    out_path = args.out or HERE / "slimgb-degbound-digests.jsonl"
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
        kept = [json.loads(line) for line in out_path.read_text().splitlines()]
        same = same_record(kept, rows)
        print("matches the retained file:", same)
        return 0 if same and allequal and not problems(kept) else 1
    out_path.write_text("".join(json.dumps(r) + "\n" for r in rows))
    return 0 if allequal else 1


if __name__ == "__main__":
    sys.exit(main())
