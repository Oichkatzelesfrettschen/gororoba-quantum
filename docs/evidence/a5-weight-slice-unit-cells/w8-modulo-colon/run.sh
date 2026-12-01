#!/bin/sh
# One W8 unit-replacement cell with the modulo colon; run from this directory on the compute workstation.
# Writes the .out, .time and .exit files beside the script. The limits are those of A5-713.
set -eu
cell=w8-nm-p32009-r10754.v4m
rc=0
/usr/bin/time -o "$cell.time" -f '%e s wall %U s user %M KB max RSS' \
  timeout 43200 prlimit --as=27917287424 Singular -q --no-warn --no-rc "$cell.sing" < /dev/null > "$cell.out" 2>&1 || rc=$?
printf '%s\n' "$rc" > "$cell.exit"
