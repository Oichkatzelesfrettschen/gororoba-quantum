#!/bin/sh
set -eu
PYTHON=${PYTHON:-python3}
A=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd -P)
D=$(dirname "$A")
Q=$(CDPATH='' cd "$D/../../.." && pwd -P)
# shellcheck source=profile.env
. "$A/profile.env"
export PYTHONPATH="$Q/gororoba_quantum:$Q:$D:$D/survey-response:$D/inference-calibration:$D/detector-controls:$D/sky-anchors"
case "${RAW:?survey image archive}" in /*) ;; *) echo "Absolute archive path required" >&2; exit 1 ;; esac
(cd "$RAW" && sha256sum --quiet -c "$A/inputs.sha256")
out=$(mktemp -d)
printf 'Output directory %s\n' "$out"
cd "$out"
for file in 10213.fits 10215.fits 10217.fits g.fits.bz2 r.fits.bz2 ps1-g.fits ps1-r.fits stamps.npz
do
    ln -s "$RAW/$file" "$file"
done
"$PYTHON" -W error "$A/imports.py" > imports.tsv
cmp "$A/imports.tsv" imports.tsv
for step in family disk green bench
do
    "$PYTHON" -W error "$A/$step.py" > "$step.json"
done
sha256sum --quiet -c "$A/outputs.sha256"
