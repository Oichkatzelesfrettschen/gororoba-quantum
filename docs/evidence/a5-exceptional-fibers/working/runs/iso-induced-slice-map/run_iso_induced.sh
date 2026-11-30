#!/bin/sh
# The induced slice map of Iso -> N- and Iso -> N+ over Q(i) and its reduction checks; run from the repository root.
# Needs Singular on PATH and sympy and python-flint in $PYTHON. Exits nonzero unless both records pass, all six
# reduction checks print PASS, and every reduction at the other root of -1 and under the other sign convention prints
# FAIL with nonzero remainders in both directions. The runs of each stage go through parallel.ordered_map.
set -eu
PYTHON=${PYTHON:-python3}
export PYTHON PYTHONDONTWRITEBYTECODE=1
exec "$PYTHON" docs/evidence/a5-exceptional-fibers/working/runs/iso-induced-slice-map/iso_induced_slice_map.py --run
