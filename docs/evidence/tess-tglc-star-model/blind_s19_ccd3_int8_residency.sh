#!/bin/sh
# Rates at three locked SM clocks and profiles at two of them, for 8-bit integer products inside and outside the L2 cache.
# The clock is reset on a normal exit, an error, and HUP, INT, QUIT, ABRT, PIPE or TERM, once the command in the foreground
# returns. Any other fatal signal, SIGKILL among them, leaves it locked: run sudo nvidia-smi -rgc.
# Usage: blind_s19_ccd3_int8_residency.sh EVIDENCE_DIR OUT_DIR [all|profiles] (needs sudo for nvidia-smi -lgc and ncu).
# profiles repeats the two profiled clocks without the rates. Exit 1 when any timed run or profile failed, after every step.
set -eu
[ $# -ge 2 ] && [ $# -le 3 ] || { echo "usage: $0 EVIDENCE_DIR OUT_DIR [all|profiles]" >&2 && exit 2; }
E=$1
O=$(cd "$2" && pwd)
MODE=${3:-all}
case $MODE in
all) CLOCKS="1500 2000 2600" ;;
profiles) CLOCKS="1500 2600" ;;
*) echo "mode $MODE: all or profiles" >&2 && exit 2 ;;
esac
export GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 OMP_NUM_THREADS=4 SUDO_ASKPASS="${SUDO_ASKPASS:?set SUDO_ASKPASS to an askpass program}"
cd "$E"
set -- --clock-control none --cache-control none --replay-mode application --launch-skip 2 --launch-count 1 --csv \
  --page details -k regex:gemm --section SpeedOfLight --section WarpStateStats \
  --metrics "dram__bytes_read.sum,dram__bytes_write.sum,lts__t_sectors_srcunit_tex_lookup_hit.sum,lts__t_sectors_srcunit_tex_lookup_miss.sum,smsp__average_warp_latency_per_inst_issued.ratio,smsp__average_warp_latency_issue_stalled_long_scoreboard.ratio"
# A wrong option or section stops the run before a clock is locked; a wrong metric name passes this check.
/usr/bin/ncu "$@" --list-metrics >"$O/metrics.txt" 2>&1 || { cat "$O/metrics.txt" >&2 && exit 2; }
reset() { sudo -A nvidia-smi -rgc >>"$O/lock.log" 2>&1 || sudo -A nvidia-smi -rgc; }
# A second signal during the reset is ignored, so it cannot cut the reset short.
trap 'trap "" HUP INT QUIT ABRT PIPE TERM; reset' EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 131' QUIT
trap 'exit 134' ABRT
trap 'exit 141' PIPE
trap 'exit 143' TERM
echo "start $(date -u +%FT%TZ) $(nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader)"
failed=0
for f in $CLOCKS; do
  sudo -A nvidia-smi -lgc "$f,$f" >>"$O/lock.log" 2>&1
  rc=0
  if [ "$MODE" = all ]; then
    timeout 300 python3 blind_s19_ccd3_int8_residency.py --out "$O/r$f.json" >"$O/r$f.log" 2>&1 || rc=$?
  fi
  if [ "$f" != 2000 ]; then
    for n in 2048 8192; do
      sudo -A timeout 600 env GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 /usr/bin/ncu "$@" \
        /usr/bin/python3 blind_s19_ccd3_int8_kernel_probe.py --n "$n" >"$O/p$f-$n.csv" 2>"$O/p$f-$n.err" || rc=$((rc + 100))
    done
  fi
  [ "$rc" -eq 0 ] || failed=1
  reset
  echo "step $f rc=$rc $(date -u +%FT%TZ)"
done
trap - EXIT HUP INT QUIT ABRT PIPE TERM
[ "$failed" -eq 0 ] && end=DONE || end=FAILED
echo "$end $(date -u +%FT%TZ) $(nvidia-smi --query-gpu=clocks.sm,clocks.max.sm --format=csv,noheader)"
exit "$failed"
