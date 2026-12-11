"""Degree-bounded against unbounded slimgb on J + maxideal(N) of E8-bar -> VB, the falsifier run of A5-283.

For each N the script runs slimgb with degBound = 0 and with degBound = N on the tracked input `e8-vb.sing`
(p = 32009, r = 10754, dp), writes each sorted reduced basis as one comma-joined string, and records the byte length and
sha256 of both, whether they are equal, the sizes, vdim, the rtimer ticks and the isSB attribute Singular attaches to
each result. The bases themselves stay out of the tree; `slimgb-degbound-digests.jsonl` keeps the digests. A finite
computation on the listed cases at one prime and one germ.

    $PYTHON docs/evidence/a5-exceptional-fibers/structure/reaudit/slimgb_degbound.py [--out PATH] [--check]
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
TIMEOUT_S = 3600


def work(degree: int) -> dict[str, object]:
    with tempfile.TemporaryDirectory() as tmp:
        a_path, b_path = Path(tmp) / "unbounded.txt", Path(tmp) / "bounded.txt"
        script = (
            'LIB "general.lib";\n'
            + INPUT.read_text()
            + (
                f"\noption(redSB); ideal K=J+maxideal({degree});\n"
                f"degBound=0; int t0=rtimer; ideal A=slimgb(K); int ta=rtimer-t0;\n"
                f'write(":w {a_path}", string(sort(A)[1]));\n'
                f"degBound={degree}; t0=rtimer; ideal B=slimgb(K); int tb=rtimer-t0; degBound=0;\n"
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
        if res.returncode != 0 or len(lines) != 1 or "?" in res.stdout:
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


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, default=HERE / "slimgb-degbound-digests.jsonl")
    ap.add_argument("--check", action="store_true", help="compare the rerun with the retained file, ignoring timings")
    args = ap.parse_args()
    rows = parallel.ordered_map(work, list(DEGREES), min_items=1)
    if any("error" in r for r in rows):
        print(json.dumps(rows), file=sys.stderr)
        return 1
    for r in rows:
        print(r["N"], "equal" if r["equal"] else "DIFFER", r["sha256_unbounded"][:16], r["sha256_bounded"][:16])
    allequal = all(r["equal"] for r in rows)
    if args.check:
        kept = [json.loads(line) for line in args.out.read_text().splitlines()]
        drop = ("rtimer_ticks_unbounded", "rtimer_ticks_bounded")
        same = [{k: v for k, v in r.items() if k not in drop} for r in kept] == [
            {k: v for k, v in r.items() if k not in drop} for r in rows
        ]
        print("matches the retained file:", same)
        return 0 if same else 1
    args.out.write_text("".join(json.dumps(r) + "\n" for r in rows))
    return 0 if allequal else 1


if __name__ == "__main__":
    sys.exit(main())
