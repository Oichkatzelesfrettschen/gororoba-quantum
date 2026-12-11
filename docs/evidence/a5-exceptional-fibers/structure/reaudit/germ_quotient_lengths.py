"""Quotient lengths q_N = vdim(std(J + maxideal(N))) of the two presolved germs of A5-325.

Reads the tracked Singular inputs of the p = 32009, r = 10754 slice (X- -> N- as `xm-nm.sing` and E8-bar -> VB as
`e8-vb.sing`), runs one `std` per (germ, N) in dp with option(redSB), and writes one row per germ in the form of
`germ-checks.jsonl` (file, rc, seconds, results, errors) to `germ-checks-n2-12.jsonl`. A result line is
`RESULT N vdim size`. The run is a finite computation on the listed cases at one prime.

    $PYTHON docs/evidence/a5-exceptional-fibers/structure/reaudit/germ_quotient_lengths.py [--out PATH] [--check]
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
    return {
        "name": name,
        "rc": res.returncode,
        "seconds": round(time.monotonic() - start, 3),
        "results": [ln for ln in lines if ln.startswith("RESULT")],
        "errors": [ln for ln in lines if "?" in ln],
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
                "rc": max(int(str(d["rc"])) for d in mine),
                "seconds": round(sum(float(str(d["seconds"])) for d in mine), 3),
                "results": [r for d in mine for r in d["results"]],
                "errors": [e for d in mine for e in d["errors"]],
            }
        )
    return out


def lengths(row: dict[str, Any]) -> list[int]:
    return [int(str(r).split()[2]) for r in row["results"]]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=HERE / "germ-checks-n2-12.jsonl")
    ap.add_argument("--check", action="store_true", help="compare the rerun with the retained file, ignoring seconds")
    args = ap.parse_args()
    result = rows()
    if len(result) != 2 or any(r["rc"] != 0 or r["errors"] or len(lengths(r)) != len(DEGREES) for r in result):
        print("Singular failed or returned a short result", file=sys.stderr)
        return 1
    equal = lengths(result[0]) == lengths(result[1])
    print("q_N equal between the germs:", equal, lengths(result[0]))
    if args.check:
        kept = [json.loads(line) for line in args.out.read_text().splitlines()]
        same = [(k["file"], k["results"]) for k in kept] == [(r["file"], r["results"]) for r in result]
        print("matches the retained file:", same)
        return 0 if same and equal else 1
    args.out.write_text("".join(json.dumps(r) + "\n" for r in result))
    return 0 if equal else 1


if __name__ == "__main__":
    sys.exit(main())
