#!/bin/sh
# Resumes the W8 modulo-colon cell from its saved saturation basis when the first run reaches its 12 h limit.
# Waits for the first run's .exit file; runs only on exit 124 with the basis file present, else records why it skipped.
set -eu
first=w8-nm-p32009-r10754.v4m
cell=w8-nm-p32009-r10754.v4m-resume
while [ ! -f "$first.exit" ]; do sleep 60; done
code=$(cat "$first.exit")
if [ "$code" != 124 ] || [ ! -s "$first.hs.ssi" ]; then
  printf 'skip: first exit %s, basis file %s\n' "$code" "$([ -s "$first.hs.ssi" ] && echo present || echo absent)" > "$cell.skip"
  exit 0
fi
rc=0
/usr/bin/time -o "$cell.time" -f '%e s wall %U s user %M KB max RSS' \
  timeout 43200 prlimit --as=27917287424 Singular -q --no-warn --no-rc "$cell.sing" < /dev/null > "$cell.out" 2>&1 || rc=$?
printf '%s\n' "$rc" > "$cell.exit"
