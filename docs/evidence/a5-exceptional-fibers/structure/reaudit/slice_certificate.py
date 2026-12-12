"""Test the adapted X- presentation and certify an E8-bar truncation with fresh Singular processes."""

import argparse
import hashlib
import json
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
INPUTS = HERE.parents[1] / "working/build/inputs/p32009-r10754"


def singular(program: str, folder: Path) -> str:
    result = subprocess.run(
        ["Singular", "-q", "--no-rc"],
        input=program + "\nquit;\n",
        cwd=folder,
        text=True,
        capture_output=True,
        timeout=1800,
        check=True,
    )
    if result.stderr or "?" in result.stdout or "// **" in result.stdout:
        raise ValueError(result.stderr + result.stdout[:500])
    return result.stdout.strip()


def run(bound: int, previous: bytes | None = None) -> tuple[bytes, int]:
    source = (INPUTS / "e8-vb.sing").read_text()
    if previous is None:
        source += "\nideal K=J+maxideal(15);"
    else:
        source = source.split("ideal J=")[0] + "ideal K=" + previous.decode("ascii").strip() + ";"
    with tempfile.TemporaryDirectory() as folder:
        start = time.monotonic_ns()
        text = singular(
            'LIB "general.lib";\n' + source + f"\noption(redSB);degBound={bound};ideal B=slimgb(K);"
            'write(":w basis",string(sort(B)[1]));print(size(B));',
            Path(folder),
        )
        data = (Path(folder) / "basis").read_bytes()
        ns = time.monotonic_ns() - start
        if not data.strip() or int(text) != data.count(b",") + 1:
            raise ValueError("incomplete basis")
        return data, ns


def measure() -> list[dict[str, Any]]:
    rows = []
    baseline = b""
    # The two timing pairs share a serial order. Certification consumes the actual bounded bytes.
    for mode in ("direct", "bounded", "bounded", "direct"):
        data, ns = run(15 if mode == "bounded" else 0)
        if not baseline:
            baseline = data
        for stage in [mode, "certificate"] if mode == "bounded" else [mode]:
            if stage == "certificate":
                data, ns = run(0, data)
            row = {
                "stage": stage,
                "ns": ns,
                "sha256": hashlib.sha256(data).hexdigest(),
                "bytes": len(data),
                "size": data.count(b",") + 1,
                "equal": data == baseline,
            }
            rows.append(row)
            print(row, flush=True)
    return rows


def projection() -> None:
    source = (INPUTS / "xm-nm.sing").read_text()
    program = """
ideal A=subst(J,t1,t1-t9);
ideal B=subst(A,t1,t1+t9);
ideal D=subst(subst(J,t1,t1+t9),t1,t1-t9);
ideal P=subst(subst(subst(subst(A,t4,0),t5,0),t6,0),t7,0);
if(size(J)!=12){print("count");}
for(int j=1;j<=12;j++){
  if(B[j]!=J[j] || D[j]!=J[j]){print("round trip");}
  if(j<12 && P[j]!=0){print("extra generator");}
}
if(P[12]==t1^2*t9*(t9-2)-t2^2){print("projected");}else{print("different");}
"""
    with tempfile.TemporaryDirectory() as folder:
        if singular(source + program, Path(folder)) != "projected":
            raise ValueError("shear projection")
        inverse = program.replace("t1-t9", "SWAP").replace("t1+t9", "t1-t9").replace("SWAP", "t1+t9")
        if singular(source + inverse, Path(folder)) != "different":
            raise ValueError("changed shear survived")
    import basis_orders

    if basis_orders.basis(6, "slimgb", 0, False)[0] == basis_orders.basis(6, "slimgb", 1, False)[0]:
        raise ValueError("degree-one control failed")


def validate(rows: list[dict[str, Any]]) -> list[int]:
    stages = ["direct", "bounded", "certificate", "bounded", "certificate", "direct"]
    if [r["stage"] for r in rows] != stages:
        raise ValueError("stage order")
    for row in rows:
        if (
            type(row["ns"]) is not int
            or row["ns"] <= 0
            or row["equal"] is not True
            or row["size"] != 1797
            or row["bytes"] != 1450877
            or row["sha256"] != "47364c8e7d6bd329a1e30fdfaceffef22ebe41791e7cb64afc26bec56218c255"
        ):
            raise ValueError("basis or clock mismatch")
    ns = [r["ns"] for r in rows]
    return [ns[0] - ns[1] - ns[2], ns[5] - ns[3] - ns[4]]


def main() -> None:
    parser = argparse.ArgumentParser()
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--out", type=Path)
    modes.add_argument("--check", type=Path)
    modes.add_argument("--projection", action="store_true")
    args = parser.parse_args()
    if args.projection:
        projection()
        return
    if args.out:
        rows = measure()
        args.out.write_text(json.dumps(rows, indent=1) + "\n")
    else:
        raw = args.check.read_bytes()
        if hashlib.sha256(raw).hexdigest() != "cba770cd046ec6a6f0dfd47b662628ac52e8b12b0caebe700a8a843dc4aab8ba":
            raise ValueError("retained timing digest mismatch")
        rows = json.loads(raw)
    print("paired savings in ns", validate(rows))
    for change in ({"sha256": "0" * 64}, {"ns": 0}, {"equal": False}, {"stage": "direct"}):
        altered = rows.copy()
        altered[2] = {**rows[2], **change}
        try:
            validate(altered)
        except ValueError:
            continue
        raise ValueError("damaged certificate accepted")


if __name__ == "__main__":
    main()
