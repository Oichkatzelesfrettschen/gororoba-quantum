"""Bind a fresh plan of the twirl-target case to job 1's placement, the cross-job half of the case's --check.

approved_run.sh compares a fresh plan only with the dry run it made seconds before, so a recalibration between two jobs
of this case would move or permute the replicas and break the pairing by replica index. This check admits a plan in
$RUN only when its pathion_complex_kernel_map group places the same replicas on the same physical qubits, with the same
per-member cz counts, as the reference plan named by REFERENCE (default: the baseline dry run beside this file), and,
when both directories carry isa.qpy.sha256, the same compiled archive. Exit 0 admits; exit 1 names each difference.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

GROUP = "pathion_complex_kernel_map"
HERE = Path(__file__).resolve().parent


def placement(run: Path) -> dict:
    record = json.loads((run / "record.json").read_text())
    groups = [g for g in record["groups"] if g["group"] == GROUP]
    if len(groups) != 1:
        raise SystemExit(f"same_placement: {run.name}: expected one {GROUP} group, found {len(groups)}")
    group = groups[0]
    digest = run / "isa.qpy.sha256"
    return {
        "backend": group["backend"],
        "replicas": [list(r["physical_qubits"]) for r in group["replicas"]],
        "cz": {m["name"]: m["cz"] for m in group["members"]},
        "isa": digest.read_text().split()[0] if digest.exists() else None,
    }


def main() -> int:
    reference = Path(os.environ.get("REFERENCE", str(HERE)))
    fresh, ref = placement(Path(os.environ["RUN"])), placement(reference)
    found = [
        f"{key}: {ref[key]!r} -> {fresh[key]!r}" for key in ("backend", "replicas", "cz") if fresh[key] != ref[key]
    ]
    if fresh["isa"] is not None and ref["isa"] is not None and fresh["isa"] != ref["isa"]:
        found.append(f"isa.qpy: {ref['isa'][:12]} -> {fresh['isa'][:12]}")
    for line in found:
        print(f"same_placement: {line}", file=sys.stderr)
    if not found:
        print(f"same_placement: {len(fresh['replicas'])} replicas on the reference qubits")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
