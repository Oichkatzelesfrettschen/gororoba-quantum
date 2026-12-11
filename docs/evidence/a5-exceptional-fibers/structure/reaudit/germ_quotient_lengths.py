"""Quotient lengths q_N = vdim(std(J + maxideal(N))) of the two presolved germs of A5-325.

Reads the tracked Singular inputs of the p = 32009, r = 10754 slice (X- -> N- as `xm-nm.sing` and E8-bar -> VB as
`e8-vb.sing`), runs one `std` per (germ, N) in dp with option(redSB), and writes one row per germ in the form of
`germ-checks.jsonl` (file, rc, seconds, results, errors) to `germ-checks-n2-12.jsonl`. A result line is
`RESULT N vdim size`. The run is a finite computation on the listed cases at one prime.

    $PYTHON PATH/germ_quotient_lengths.py [--out PATH] [--check | --self-test]

PATH is this directory.
"""

import argparse
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(ROOT / "gororoba_quantum"))
import parallel  # noqa: E402

INPUTS = ROOT / "docs/evidence/a5-exceptional-fibers/working/build/inputs/p32009-r10754"
FILES = ("xm-nm.sing", "e8-vb.sing")
DEGREES = tuple(range(2, 13))
TIMEOUT_S = 1800


def work(item: tuple[str, int]) -> dict[str, Any]:
    name, degree = item
    script = (INPUTS / name).read_text() + (
        f'\noption(redSB); ideal S=std(J+maxideal({degree})); "RESULT",{degree},vdim(S),size(S);\nquit;\n'
    )
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "germ.sing"
        path.write_text(script)
        start = time.monotonic()
        res = subprocess.run(
            ["Singular", "-q", "--no-rc", str(path)],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=TIMEOUT_S,
            check=False,
        )
    lines = res.stdout.splitlines()
    errors = [ln for ln in (res.stdout + res.stderr).splitlines() if "?" in ln]
    return {
        "name": name,
        "rc": res.returncode,
        "seconds": round(time.monotonic() - start, 3),
        "results": [ln for ln in lines if ln.startswith("RESULT")],
        "errors": errors,
    }


def rows() -> list[dict[str, Any]]:
    items = [(name, degree) for name in FILES for degree in DEGREES]
    done = parallel.ordered_map(work, items, min_items=1)
    out = []
    for name in FILES:
        mine = [d for d in done if d["name"] == name]
        out.append(
            {
                "file": str((INPUTS / name).relative_to(ROOT)),
                "rc": next((int(d["rc"]) for d in mine if d["rc"] != 0), 0),
                "seconds": round(sum(float(str(d["seconds"])) for d in mine), 3),
                "results": [r for d in mine for r in d["results"]],
                "errors": [e for d in mine for e in d["errors"]],
            }
        )
    return out


def lengths(row: dict[str, Any]) -> list[int]:
    return [int(str(r).split()[2]) for r in row["results"]]


def problems(result: list[dict[str, Any]]) -> list[str]:
    """Reasons a set of rows is no valid run: a count, return code, error line or result list that is off."""
    found = []
    if len(result) != len(FILES):
        found.append(f"{len(result)} rows, expected {len(FILES)}")
    for row in result:
        if row["rc"] != 0:
            found.append(f"{row['file']}: rc {row['rc']}")
        if row["errors"]:
            found.append(f"{row['file']}: Singular error lines")
        if [str(r).split()[1] for r in row["results"]] != [str(n) for n in DEGREES]:
            found.append(f"{row['file']}: result lines do not cover N = {DEGREES[0]} to {DEGREES[-1]} in order")
    return found


def same_record(kept: list[dict[str, Any]], fresh: list[dict[str, Any]]) -> bool:
    """Every field of every row agrees except the wall-clock seconds."""
    return [{k: v for k, v in r.items() if k != "seconds"} for r in kept] == [
        {k: v for k, v in r.items() if k != "seconds"} for r in fresh
    ]


def self_test() -> int:
    def row(name: str, q: list[int]) -> dict[str, Any]:
        return {
            "file": name,
            "rc": 0,
            "seconds": 1.0,
            "results": [f"RESULT {n} {v} {v + 1}" for n, v in zip(DEGREES, q, strict=True)],
            "errors": [],
        }

    q = [8, 27, 66, 135, 246, 413, 652, 981, 1420, 1991, 2718]
    good = [row("a", q), row("b", q)]
    bad_rc = [{**good[0], "rc": 1}, good[1]]
    bad_err = [good[0], {**good[1], "errors": ["? failure"]}]
    short = [{**good[0], "results": good[0]["results"][:-1]}, good[1]]
    other = [row("a", q), row("b", [*q[:-1], q[-1] + 1])]
    cases = {
        "good rows are valid": problems(good) == [],
        "rc 1 is rejected": problems(bad_rc) != [],
        "an error line is rejected": problems(bad_err) != [],
        "a short result list is rejected": problems(short) != [],
        "one row is rejected": problems(good[:1]) != [],
        "seconds alone do not distinguish records": same_record(good, [{**r, "seconds": 9.0} for r in good]),
        "a retained rc 1 differs from a good rerun": not same_record(bad_rc, good),
        "a retained error line differs from a good rerun": not same_record(bad_err, good),
        "a differing result differs": not same_record(other, good),
        "equal lengths read equal": lengths(good[0]) == lengths(good[1]),
        "a differing last length reads unequal": lengths(other[0]) != lengths(other[1]),
    }
    failed = [name for name, ok in cases.items() if not ok]
    print("self-test:", "FAIL " + "; ".join(failed) if failed else f"{len(cases)} cases pass")
    return 1 if failed else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=HERE / "germ-checks-n2-12.jsonl")
    ap.add_argument(
        "--check", action="store_true", help="compare the rerun with the retained file on every field but seconds"
    )
    ap.add_argument("--self-test", action="store_true", help="run the verdict logic on good and known-bad rows")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    result = rows()
    found = problems(result)
    if found:
        print("; ".join(found), file=sys.stderr)
        return 1
    equal = lengths(result[0]) == lengths(result[1])
    print("q_N equal between the germs:", equal, lengths(result[0]))
    if args.check:
        kept = [json.loads(line) for line in args.out.read_text().splitlines()]
        same = same_record(kept, result)
        print("matches the retained file:", same)
        return 0 if same and equal else 1
    args.out.write_text("".join(json.dumps(r) + "\n" for r in result))
    return 0 if equal else 1


if __name__ == "__main__":
    sys.exit(main())
