#!/bin/sh
set -eu
PYTHON=${PYTHON:-python3}
A=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd -P)
D=$(dirname "$A")
Q=$(CDPATH='' cd "$D/../../.." && pwd -P)
# shellcheck source=profile.env
. "$A/profile.env"
export PYTHONPATH="$Q/gororoba_quantum:$Q:$D:$D/survey-response:$D/inference-calibration:$D/detector-controls"
: "${X:?detector archive}" "${S:?sector root}" "${TABLE:?redshift table}" "${RAW:?additional archive}"
for dir in "$X" "$S" "$RAW" "$TABLE"
do
    case "$dir" in /*) ;; *) echo "Absolute archive paths required" >&2; exit 1 ;; esac
done
export X S TABLE
(cd "$RAW" && sha256sum --quiet -c "$A/inputs.sha256")
(cd "$S" && sha256sum --quiet -c "$D/detector-controls/field.sha256")
(cd "$X" && sha256sum --quiet -c "$D/detector-controls/inputs.sha256")
test "$(sha256sum <"$TABLE" | cut -d' ' -f1)" = 53d10bde89d6dd38e64c1c06c37378dc2881ef466699a4463311876d1fb5dbf1
out=$(mktemp -d)
printf 'Output directory %s\n' "$out"
cd "$out"
for key in center.tsv codes.html dec.csv jan.csv spring.csv fall.csv MPCORB.DAT.gz ztf \
    2002VD95.json 2004TU357.json 2024XX49.json 2025BD4.json 2000YD2.json 2005YM292.json
do
    ln -s "$RAW/$key" "$key"
done
for step in core depth arcs visits signs
do
    "$PYTHON" -W error "$A/$step.py" > "$step.json"
done
"$PYTHON" -W error "$A/census.py" > census.txt
"$PYTHON" -W error "$A/refine.py" > refine.txt
"$PYTHON" -W error "$A/imports.py" > imports.tsv
cmp "$A/imports.tsv" imports.tsv
sha256sum --quiet -c "$A/outputs.sha256"
