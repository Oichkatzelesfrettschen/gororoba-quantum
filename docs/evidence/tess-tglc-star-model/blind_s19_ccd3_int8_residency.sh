#!/bin/sh
# Rates at three locked SM clocks and profiles at two of them, for 8-bit integer products inside and outside the L2 cache.
# The exit trap resets the clock on every exit but SIGKILL, once the command in the foreground returns.
# Usage: blind_s19_ccd3_int8_residency.sh EVIDENCE_DIR OUT_DIR (needs sudo for nvidia-smi -lgc and ncu).
set -eu
E=$1
O=$2
export GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 OMP_NUM_THREADS=4 SUDO_ASKPASS="${SUDO_ASKPASS:?set SUDO_ASKPASS to an askpass program}"
cd "$E"
reset() { sudo -A nvidia-smi -rgc >>"$O/lock.log" 2>&1 || sudo -A nvidia-smi -rgc; }
trap reset EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 131' QUIT
trap 'exit 134' ABRT
trap 'exit 141' PIPE
trap 'exit 143' TERM
echo "start $(date -u +%FT%TZ) $(nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader)"
for f in 1500 2000 2600; do
  sudo -A nvidia-smi -lgc "$f,$f" >>"$O/lock.log" 2>&1
  rc=0
  timeout 300 python3 blind_s19_ccd3_int8_residency.py --out "$O/r$f.json" >"$O/r$f.log" 2>&1 || rc=$?
  if [ "$f" != 2000 ]; then
    for n in 2048 8192; do
      sudo -A timeout 600 env GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 /usr/bin/ncu --clock-control none \
        --cache-control none --replay-mode application --launch-skip 2 --csv \
        --page details -k regex:gemm --launch-count 1 --section SpeedOfLight --section WarpStateStatistics \
        --metrics "dram__bytes_read.sum,dram__bytes_write.sum,lts__t_sectors_srcunit_tex_lookup_hit.sum,lts__t_sectors_srcunit_tex_lookup_miss.sum,smsp__average_warp_latency_per_inst_issued.ratio,smsp__average_warp_latency_issue_stalled_long_scoreboard.ratio" \
        /usr/bin/python3 blind_s19_ccd3_int8_kernel_probe.py --n "$n" >"$O/p$f-$n.csv" 2>"$O/p$f-$n.err" || rc=$((rc + 100))
    done
  fi
  reset
  echo "step $f rc=$rc $(date -u +%FT%TZ)"
done
trap - EXIT HUP INT QUIT ABRT PIPE TERM
echo "DONE $(date -u +%FT%TZ) $(nvidia-smi --query-gpu=clocks.sm,clocks.max.sm --format=csv,noheader)"
