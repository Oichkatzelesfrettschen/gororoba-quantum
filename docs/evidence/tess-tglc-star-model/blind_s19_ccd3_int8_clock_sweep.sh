#!/bin/sh
# Locked-clock sweep of the 8-bit integer kernel: each step locks the SM clock, runs the rate script and a Nsight
# Compute profile, then resets the clock; the exit trap resets it on every exit but SIGKILL,
# once the command in the foreground returns.
# Usage: blind_s19_ccd3_int8_clock_sweep.sh EVIDENCE_DIR OUT_DIR (needs sudo for nvidia-smi -lgc and ncu).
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
for f in 1500 1800 2000 2150 2250 2400 2600 2800; do
  sudo -A nvidia-smi -lgc "$f,$f" >>"$O/lock.log" 2>&1
  rc=0; timeout 900 python3 blind_s19_ccd3_gpu_alu_rates.py --out "$O/r$f.json" --int8-reps 120 --sample-ms 10 >"$O/r$f.log" 2>&1 || rc=$?
  sudo -A timeout 600 env GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 /usr/bin/ncu --clock-control none --csv --page details \
    -k regex:gemm --launch-count 2 --section SpeedOfLight \
    --metrics sm__cycles_elapsed.avg.per_second,lts__cycles_elapsed.avg.per_second,dram__cycles_elapsed.avg.per_second,dram__bytes.sum \
    /usr/bin/python3 blind_s19_ccd3_int8_kernel_probe.py >"$O/s$f.csv" 2>"$O/s$f.err" || rc=$((rc + 100))
  reset
  echo "step $f rc=$rc $(date -u +%FT%TZ)"
done
trap - EXIT HUP INT QUIT ABRT PIPE TERM
echo "DONE $(date -u +%FT%TZ) $(nvidia-smi --query-gpu=clocks.sm,clocks.max.sm --format=csv,noheader)"
