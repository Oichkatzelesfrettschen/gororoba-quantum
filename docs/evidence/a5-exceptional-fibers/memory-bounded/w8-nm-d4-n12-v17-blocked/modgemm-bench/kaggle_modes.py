"""Run modgemm_bench.py's modes in one Kaggle session and keep the record under kaggle-t4/.

The modes run in the order the bench needs: env, ref (the int64 references every
backend is checked against), cpu at the session's thread count, gpu, cupy when CuPy
imports, then merge. A mode that fails is recorded with its exit status and the next
mode runs, since each mode appends its own rows. The reference products (up to
256 MiB of int32 each) move out of the repository tree after the merge, so the
kernel returns the timing record and each reference's sha256 in ref/*.json.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[5] / "gororoba_quantum"))

import qrng_seeds  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    qrng_seeds.add_seed_argument(ap, "--seed", required=True)
    ap.add_argument("--threads", type=int, default=os.cpu_count() or 1)
    ap.add_argument("--mode-timeout", type=int, default=2400, help="seconds allowed to each mode")
    ap.add_argument(
        "--budget", type=int, default=5400, help="seconds for all modes; the kernel's --timeout also covers its setup"
    )
    args = ap.parse_args()
    seed = qrng_seeds.spellings([args.seed], [args.seed_source])[0]
    out = HERE / "kaggle-t4"
    out.mkdir(parents=True, exist_ok=True)
    bench = [sys.executable, "-B", str(HERE / "modgemm_bench.py"), "--seed", seed, "--out", str(out)]
    modes = [["--mode", "env"], ["--mode", "ref"], ["--mode", "cpu", "--threads", str(args.threads)], ["--mode", "gpu"]]
    if importlib.util.find_spec("cupy") is not None:
        modes.append(["--mode", "cupy"])
    modes.append(["--mode", "merge"])
    log: list[dict[str, object]] = []
    if importlib.util.find_spec("cupy") is None:
        log.append({"mode": ["--mode", "cupy"], "exit": "skipped: cupy does not import"})
    start = time.time()
    for mode in modes:
        left = args.budget - (time.time() - start)
        rc: int | str
        if left < 60:
            rc = "skipped: budget spent"
        else:
            t = time.time()
            try:
                rc = subprocess.run(bench + mode, timeout=min(args.mode_timeout, left)).returncode
            except subprocess.TimeoutExpired:
                rc = "timeout"
        log.append({"mode": mode, "exit": rc, "seconds": round(time.time() - t, 1) if left >= 60 else 0.0})
        print(json.dumps(log[-1]), flush=True)
        # Written after every mode, so a session the kernel ends early still returns the modes that ran.
        (out / "modes.json").write_text(json.dumps(log, indent=1) + "\n")
    held = Path(tempfile.mkdtemp(prefix="modgemm-ref-"))
    for npy in sorted((out / "ref").glob("*.npy")):
        shutil.move(str(npy), str(held / npy.name))
    return 0 if all(row["exit"] == 0 for row in log if not str(row["exit"]).startswith("skipped: cupy")) else 1


if __name__ == "__main__":
    sys.exit(main())
