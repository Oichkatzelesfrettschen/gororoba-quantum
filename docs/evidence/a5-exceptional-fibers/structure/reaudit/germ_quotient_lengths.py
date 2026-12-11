"""Quotient lengths q_N = vdim(std(J + maxideal(N))) of the two presolved germs of A5-325.

Reads the tracked Singular inputs of the p = 32009, r = 10754 slice (X- -> N- as `xm-nm.sing` and E8-bar -> VB as
`e8-vb.sing`) and runs one `std` per (germ, N) in dp with option(redSB). The ordering is global; the quotient is
supported at the origin because the ideal contains m^N. One row per germ goes to `germ-checks-n2-12.jsonl` in the form
of `germ-checks.jsonl` (file, rc, seconds, results, errors), a result line being `RESULT N vdim size`. Every run
compares N = 2 to 7 of the rerun (N, vdim and size) with the rows of `germ-checks.jsonl` for the same two headers, so
that file is the baseline control. The run is a finite computation on the listed cases at one prime.

    $PYTHON PATH/germ_quotient_lengths.py [--out PATH] [--check]
    $PYTHON PATH/germ_quotient_lengths.py --self-test

PATH is this directory; `--self-test` takes no other option.
"""

import argparse
import json
import re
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
BASELINE = HERE / "germ-checks.jsonl"
BASELINE_DEGREES = 6
TIMEOUT_S = 1800
FILE_IDS = [str((INPUTS / name).relative_to(ROOT)) for name in FILES]
RESULT = re.compile(r"RESULT (\d+) (\d+) (\d+)")


def error_lines(stdout: str, stderr: str) -> list[str]:
    """Lines of either stream that carry a Singular error marker, each stream split on its own."""
    return [ln for ln in [*stdout.splitlines(), *stderr.splitlines()] if "?" in ln]


def first_nonzero(codes: list[int]) -> int:
    """The first nonzero return code, negative signal statuses included; 0 when every code is 0."""
    return next((code for code in codes if code != 0), 0)


def parse(line: str, fields: int = 3) -> tuple[int, ...] | None:
    """(N, vdim, size) of a `RESULT N vdim size` line, or None when it has another shape."""
    found = re.fullmatch(r"RESULT" + r" (\d+)" * fields, str(line))
    return tuple(int(x) for x in found.groups()) if found else None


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
    errors = error_lines(res.stdout, res.stderr)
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
                "rc": first_nonzero([int(d["rc"]) for d in mine]),
                "seconds": round(sum(float(str(d["seconds"])) for d in mine), 3),
                "results": [r for d in mine for r in d["results"]],
                "errors": [e for d in mine for e in d["errors"]],
            }
        )
    return out


def lengths(row: dict[str, Any]) -> list[int]:
    return [int(str(r).split()[2]) for r in row["results"]]


def baseline_problems(result: list[dict[str, Any]], historical: list[dict[str, Any]]) -> list[str]:
    """Differences between N = 2 to 7 of the rerun and the rows of `germ-checks.jsonl` for the same headers."""
    found = []
    for name, row in zip(FILES, result, strict=False):
        kept = [h for h in historical if str(h.get("file", "")).endswith("p32009-r10754/" + name)]
        if len(kept) != 1:
            found.append(f"{name}: {len(kept)} baseline rows, expected 1")
            continue
        old = [parse(r, 4) for r in kept[0]["results"][:BASELINE_DEGREES]]
        new = [parse(r) for r in row["results"][:BASELINE_DEGREES]]
        if None in old or len(old) != BASELINE_DEGREES or [o[:3] for o in old if o] != [n for n in new if n]:
            found.append(f"{name}: N = 2 to 7 differ from germ-checks.jsonl")
    return found


def problems(result: list[dict[str, Any]]) -> list[str]:
    """Reasons a set of rows is no valid run: a count, return code, error line or result list that is off."""
    found = []
    if [r.get("file") for r in result] != FILE_IDS:
        found.append(f"rows {[r.get('file') for r in result]}, expected {FILE_IDS}")
    for row in result:
        if row["rc"] != 0:
            found.append(f"{row['file']}: rc {row['rc']}")
        if row["errors"]:
            found.append(f"{row['file']}: Singular error lines")
        parsed = [parse(r) for r in row["results"]]
        if None in parsed or [p[0] for p in parsed if p] != list(DEGREES):
            found.append(f"{row['file']}: result lines do not cover N = {DEGREES[0]} to {DEGREES[-1]} in order")
            continue
        values = [p for p in parsed if p]
        if any(p[1] < 1 or p[2] < 1 for p in values) or any(
            a[1] >= b[1] for a, b in zip(values, values[1:], strict=False)
        ):
            found.append(f"{row['file']}: quotient lengths or basis sizes are not positive and increasing")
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
    good = [row(FILE_IDS[0], q), row(FILE_IDS[1], q)]
    bad_rc = [{**good[0], "rc": 1}, good[1]]
    bad_err = [good[0], {**good[1], "errors": ["? failure"]}]
    short = [{**good[0], "results": good[0]["results"][:-1]}, good[1]]
    other = [row(FILE_IDS[0], q), row(FILE_IDS[1], [*q[:-1], q[-1] + 1])]
    junk = [{**r, "results": [f"RESULT {n} -1 0" for n in DEGREES]} for r in good]
    flat = [{**r, "results": [f"RESULT {n} 5 6" for n in DEGREES]} for r in good]
    history = [
        {"file": "x/p32009-r10754/" + name, "results": [f"{r} 0" for r in good[k]["results"][:BASELINE_DEGREES]]}
        for k, name in enumerate(FILES)
    ]
    moved = [{**history[0], "results": [*history[0]["results"][:-1], "RESULT 7 414 271 0"]}, history[1]]
    cases = {
        "good rows are valid": problems(good) == [],
        "rc 1 is rejected": problems(bad_rc) != [],
        "a negative signal rc survives the aggregate": first_nonzero([0, -9, 0]) == -9 and first_nonzero([0, 0]) == 0,
        "an error line is rejected": problems(bad_err) != [],
        "an error line of stderr is found": error_lines("ok", "? bad") == ["? bad"],
        "a stdout tail and a stderr head stay apart": error_lines("RESULT 2 8 9", "? bad") == ["? bad"],
        "a short result list is rejected": problems(short) != [],
        "one row is rejected": problems(good[:1]) != [],
        "no rows are rejected": problems([]) != [],
        "a duplicated row is rejected": problems([good[0], good[0]]) != [],
        "swapped rows are rejected": problems(good[::-1]) != [],
        "complete rows with nonpositive lengths are rejected": problems(junk) != [],
        "complete rows with equal lengths at every N are rejected": problems(flat) != [],
        "seconds alone do not distinguish records": same_record(good, [{**r, "seconds": 9.0} for r in good]),
        "a retained rc 1 differs from a good rerun": not same_record(bad_rc, good),
        "a retained error line differs from a good rerun": not same_record(bad_err, good),
        "a differing result differs": not same_record(other, good),
        "an empty retained record differs": not same_record([], good),
        "equal lengths read equal": lengths(good[0]) == lengths(good[1]),
        "a differing last length reads unequal": lengths(other[0]) != lengths(other[1]),
        "the baseline control accepts matching rows": baseline_problems(good, history) == [],
        "the baseline control rejects a moved value": baseline_problems(good, [moved[0], history[1]]) != [],
        "the baseline control rejects a missing row": baseline_problems(good, history[:1]) != [],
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
        if args.check or args.out != HERE / "germ-checks-n2-12.jsonl":
            ap.error("--self-test takes no other option")
        return self_test()
    result = rows()
    found = problems(result) + baseline_problems(
        result, [json.loads(line) for line in BASELINE.read_text().splitlines()]
    )
    if found:
        print("; ".join(found), file=sys.stderr)
        return 1
    equal = lengths(result[0]) == lengths(result[1])
    print("q_N equal between the germs:", equal, lengths(result[0]))
    if args.check:
        kept = [json.loads(line) for line in args.out.read_text().splitlines()]
        same = same_record(kept, result)
        print("matches the retained file:", same)
        return 0 if same and equal and not problems(kept) else 1
    args.out.write_text("".join(json.dumps(r) + "\n" for r in result))
    return 0 if equal else 1


if __name__ == "__main__":
    sys.exit(main())
