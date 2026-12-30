"""Check the matched Tuna-17 proposals against the catalogue they bind.

scripts/qi_matched_zero_divisor.py names the sha256 of docs/evidence/quantum_inspire/catalogue.json as it stood on
2026-10-22, and its own sha256 stands in the toolchain receipts, so its bytes stay. The live catalogue has grown since.
This entry hands the script the retained catalogue version and passes the arguments on. It checks and writes nothing: a
new proposal reads the live catalogue and binds a digest of its own.

Usage: "$PYTHON" scripts/qi_matched_zero_divisor_retained.py --check | --check-toolchain PROPOSAL
"""

from __future__ import annotations

import sys

import qi_matched_zero_divisor as matched

CATALOGUE = matched.ROOT / "docs/evidence/quantum_inspire/catalogue-2026-10-22.json"


def main() -> int:
    if len(sys.argv) != 3 or sys.argv[1] not in ("--check", "--check-toolchain"):
        raise SystemExit(__doc__)
    matched.CATALOGUE = CATALOGUE
    return matched.main()


if __name__ == "__main__":
    raise SystemExit(main())
