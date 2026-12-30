"""Check the matched Tuna-17 proposals against the catalogue they bind.

scripts/qi_matched_zero_divisor.py names the sha256 of docs/evidence/quantum_inspire/catalogue.json as it stood on
2026-10-22, and its own sha256 stands in the toolchain receipts, so its bytes stay. The live catalogue has grown since.
This entry hands the script the retained catalogue, in the live compiler process too, and passes the arguments on. It
writes nothing: a new proposal reads the live catalogue and binds a digest of its own.

Usage: "$PYTHON" scripts/qi_matched_zero_divisor_retained.py --check | --check-toolchain | --emit-toolchain PROPOSAL
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path
from typing import Any

import qi_matched_zero_divisor as matched

import qi_stack

CATALOGUE = matched.ROOT / "docs/evidence/quantum_inspire/matched-zero-divisor-catalogue.json"
run_live = qi_stack.run
check_circuit = matched._check_toolchain


def run(arguments: list[str], stdin: str | None = None) -> str:
    """qi_stack.run, with this entry in place of the script that starts itself for the live comparison."""
    script = str(Path(matched.__file__).resolve())
    return run_live([str(Path(__file__).resolve()) if part == script else part for part in arguments], stdin)


def check_retained_circuit(item: tuple[str, str]) -> dict[str, Any]:
    """The compiler check of one circuit; a worker process imports the script afresh, with the live catalogue."""
    matched.CATALOGUE = CATALOGUE
    return check_circuit(item)


def main() -> int:
    if len(sys.argv) != 3 or sys.argv[1] not in ("--check", "--check-toolchain", "--emit-toolchain"):
        raise SystemExit(__doc__)
    if hashlib.sha256(CATALOGUE.read_bytes()).hexdigest() != matched.CATALOGUE_SHA256:
        raise ValueError("the retained matched-case catalogue has different bytes")
    matched.CATALOGUE = CATALOGUE
    matched._check_toolchain = check_retained_circuit
    qi_stack.run = run
    return matched.main()


if __name__ == "__main__":
    raise SystemExit(main())
