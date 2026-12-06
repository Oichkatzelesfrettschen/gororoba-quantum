import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import qi_bdsc_pauli_cases as cases  # noqa: E402


def test_a_variance_rounded_below_zero_reads_as_zero() -> None:
    """A pooled quadratic form w' C w of a covariance is nonnegative; cancellation can round it to -1e-40."""
    row = cases.statistic(0.0, -1.2e-40)
    if row["se"] != 0.0 or row["z"] != 0.0 or row["flag"]:
        raise AssertionError(row)
    flagged = cases.statistic(1e-3, -1.2e-40)
    if flagged["se"] != 0.0 or flagged["z"] is not None or not flagged["flag"]:
        raise AssertionError(flagged)
