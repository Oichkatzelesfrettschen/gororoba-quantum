"""joint_fit.py run with the covariance of the clean cube for the injected cubes too (PREDICTION-clean-covariance.md).

Usage: python clean_covariance.py run BINNED STAGE2 MASK OUT I,J [I,J ...]
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import joint_fit  # noqa: E402


class FirstOnly:
    """The precision of the first covariance of a core, which is the clean cube's, for every later call."""

    def __init__(self, function):
        self.function, self.kept = function, None

    def __call__(self, covariance):
        if self.kept is None:
            self.kept = self.function(covariance)
        return self.kept


def main():
    plain, run_core = joint_fit.precision, joint_fit.run_core

    def one_core(*args):
        joint_fit.precision = FirstOnly(plain)
        return run_core(*args)

    joint_fit.run_core = one_core
    joint_fit.main()


if __name__ == "__main__":
    main()
