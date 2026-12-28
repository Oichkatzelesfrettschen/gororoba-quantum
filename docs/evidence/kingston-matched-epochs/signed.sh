#!/bin/sh
# The archived circuits set the layout and the operator sequence.
set -eu
PYTHON=${PYTHON:-python3}
export GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 RAYON_NUM_THREADS=1
export QISKIT_PARALLEL=FALSE GOROROBA_WORKERS=1
export PYTHONPATH=gororoba_quantum:scripts
exec "$PYTHON" -B -W error scripts/kingston_matched_epochs.py --signed "$@"
