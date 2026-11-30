"""IQM Garnet replication of the complex kernel case of A_5 (ledger A5-669) on a later calibration set.

A5-669 names its own falsifier: a rerun on another calibration set whose null-subtracted N_c leaves the 2.0 tolerance of
16, 12 or 4, or whose s412 plain mutation reads non-negative at 5 standard errors. This builder reruns the circuits,
the operand order, the star rule (rank_stars), the decision rule and the noise audit of
scripts/iqm_complex_kernel_case.py unchanged; it changes the case name, the shot count and the credit ceiling, since
7.75 credits remain on the balance that lapses 2026-12-01T00:00Z.

Usage: "$PYTHON" scripts/iqm_complex_kernel_replicate.py build DIR [--calibration SRC | --live]
       "$PYTHON" scripts/iqm_complex_kernel_replicate.py check DIR
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parent)]
import iqm_complex_kernel_case as base  # noqa: E402

base.CASE = "a5-complex-kernel-garnet-replicate"
# The balance holds 7.75 credits; the ceiling leaves 0.75 credits unspent at the cancel threshold.
base.OWNER_BOUND_CREDITS = 7.75
base.CEILING_CREDITS = 7.0
# The largest count in steps of 100 whose 2.2 times overrun still clears the 7.0-credit cancel threshold by 1.5 s.
base.SHOTS = 3800

if __name__ == "__main__":
    sys.exit(base.main())
