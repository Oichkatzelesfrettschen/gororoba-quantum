#!/usr/bin/env python3
"""Exact C = A @ B mod p throughput across number formats, p = 32009.

One process per mode; each mode appends JSON lines to <out>/cases.jsonl:
  ref     int64 reference per shape (blockwise, cached with sha256)
  env     environment record and the int8 Karatsuba feasibility enumeration
  cpu     NumPy float64 BLAS at --threads N
  gpu     torch CUDA backends
  cupy    DeviceArithmetic.mm of the repository, imported read-only
  merge   results.json and results.txt from cases.jsonl
Every backend result is compared bit for bit with the int64 reference.
"""
import argparse
import hashlib
import importlib.util
import json
import os
import platform
import statistics
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
# The bench runs from its own directory; qrng_seeds parses the seed flag (AGENTS.md, "Seeds").
sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "gororoba_quantum"))
import qrng_seeds  # noqa: E402

P = 32009
W2 = 65536 % P
KB_CPU = 4096
KB_LIMB = 256
KMAX_INT8 = 32768
SHAPES = [
    (2048, 4096, 1024, "basis-reduction tile"),
    (245, 2500, 5100, "echelon update, skinny"),
    (2048, 2048, 5100, "echelon update, square"),
    (8192, 8192, 8192, "throughput ceiling"),
]
SMOKE_SHAPES = [(96, 600, 104, "smoke a"), (245, 520, 130, "smoke b")]
WORST_SHAPE = (45, 8192, 83)
DEFAULT_MODULE = "~/worktrees/gororoba-quantum/a5-fiber-rank-v17-batched-echelon/gororoba_quantum/modular_echelon.py"

# Every exact-accumulation bound is asserted here so a change of P or a block size fails loudly.
assert KB_CPU * (P - 1) ** 2 < 2**53
assert KB_LIMB * 255 * 255 < 2**24 and 2 * KB_LIMB * 255 * 125 < 2**24
assert 8192 * (P - 1) ** 2 < 2**53


def parse():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    qrng_seeds.add_seed_argument(ap, "--seed", required=True)
    ap.add_argument("--mode", required=True, choices=["ref", "env", "cpu", "gpu", "cupy", "merge"])
    ap.add_argument("--threads", type=int, default=1)
    ap.add_argument("--out", default="~/scratch/modgemm-bench")
    ap.add_argument("--reps", type=int, default=5)
    ap.add_argument("--rounds", type=int, default=3, help="independent rounds of warm-up plus --reps timed runs")
    ap.add_argument("--smoke", action="store_true", help="tiny shapes for a self-test")
    ap.add_argument("--backends", default="all", help="comma list of gpu backend names")
    ap.add_argument("--shapes", default="all", help="comma list of shape indexes")
    ap.add_argument("--repo-module", default=DEFAULT_MODULE)
    return ap.parse_args()


ARGS = parse()
if ARGS.mode == "cpu":
    for var in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "GOTO_NUM_THREADS"):
        os.environ[var] = str(ARGS.threads)

import numpy as np  # noqa: E402  (after the BLAS thread variables are set)

OUT = os.path.expanduser(ARGS.out)
os.makedirs(OUT, exist_ok=True)
TORCH = None


def utc():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def emit(row):
    row = dict(row, date_utc=utc(), mode=ARGS.mode)
    with open(os.path.join(OUT, "cases.jsonl"), "a") as f:
        f.write(json.dumps(row, default=str) + "\n")
    return row


def run(cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=60).stdout.strip()
    except Exception as exc:  # noqa: BLE001
        return "unavailable: %s" % exc


def gpu_state():
    q = "utilization.gpu,memory.used,clocks.sm,clocks.mem,power.draw,temperature.gpu,clocks_throttle_reasons.active"
    raw = run(["nvidia-smi", "--query-gpu=" + q, "--format=csv,noheader,nounits"])
    keys = ["util_pct", "mem_used_MiB", "sm_MHz", "mem_MHz", "power_W", "temp_C", "throttle_mask"]
    return dict(zip(keys, [x.strip() for x in raw.split(",")])) if raw.count(",") == 6 else {"raw": raw}


def cpu_busy_pct(sec=1.0):
    def snap():
        v = [int(x) for x in open("/proc/stat").readline().split()[1:]]
        return sum(v), v[3] + v[4]

    t0, i0 = snap()
    time.sleep(sec)
    t1, i1 = snap()
    return 100.0 * (1.0 - (i1 - i0) / max(t1 - t0, 1))


def wait_quiet_cpu(limit=15.0, patience=120):
    waited, busy = 0, cpu_busy_pct()
    while busy > limit and waited < patience:
        time.sleep(5)
        waited += 6
        busy = cpu_busy_pct()
    return busy, busy > limit


def reset_hwm():
    try:
        with open("/proc/self/clear_refs", "w") as f:
            f.write("5")
    except OSError:
        pass


def hwm_mib():
    with open("/proc/self/status") as f:
        for line in f:
            if line.startswith("VmHWM:"):
                return int(line.split()[1]) / 1024.0
    return float("nan")


def sha(a):
    return hashlib.sha256(np.ascontiguousarray(a).data).hexdigest()


def inputs(m, k, n):
    rng = np.random.default_rng([ARGS.seed, m, k, n])
    return rng.integers(0, P, size=(m, k), dtype=np.int32), rng.integers(0, P, size=(k, n), dtype=np.int32)


def shapes():
    base = SMOKE_SHAPES if ARGS.smoke else SHAPES
    if ARGS.shapes == "all":
        return base
    return [base[int(i)] for i in ARGS.shapes.split(",")]


def ref_paths(m, k, n):
    d = os.path.join(OUT, "ref")
    os.makedirs(d, exist_ok=True)
    stem = os.path.join(d, "ref_%dx%dx%d" % (m, k, n))
    return stem + ".npy", stem + ".json"


def load_ref(m, k, n, A, B):
    npy, js = ref_paths(m, k, n)
    meta = json.load(open(js))
    C = np.load(npy)
    assert meta["seed"] == ARGS.seed and meta["sha256_A"] == sha(A) and meta["sha256_B"] == sha(B), "input hash differs"
    assert meta["sha256_C"] == sha(C), "reference file corrupt"
    return C


def median_of(f, reps):
    f()
    ts = []
    for _ in range(reps):
        t = time.perf_counter()
        f()
        ts.append(time.perf_counter() - t)
    return statistics.median(ts)


class Stages:
    """Stage clock: mark(name) closes the interval since the previous mark under that name."""

    def __init__(self, gpu):
        self.gpu = gpu
        self.marks = []

    def reset(self):
        self.marks = []

    def mark(self, name):
        if self.gpu:
            ev = TORCH.cuda.Event(enable_timing=True)
            ev.record()
            self.marks.append((name, ev))
        else:
            self.marks.append((name, time.perf_counter()))

    def totals(self):
        out = {}
        for (_, t0), (name, t1) in zip(self.marks, self.marks[1:]):
            out[name] = out.get(name, 0.0) + (t0.elapsed_time(t1) / 1000.0 if self.gpu else t1 - t0)
        return out


def median_stages(rows):
    keys = set().union(*[r.keys() for r in rows]) if rows else set()
    return {k: statistics.median([r.get(k, 0.0) for r in rows]) for k in sorted(keys)}


def ramp(fn, sync, budget=1.5, cap=5000):
    """Repeat fn for at least budget seconds so clocks and the PCIe link reach their working state; returns the last result."""
    t0, calls = time.perf_counter(), 0
    while True:
        r = fn()
        sync()
        calls += 1
        if time.perf_counter() - t0 >= budget or calls >= cap:
            return r, calls


def timed_median(fn, sync, reps, budget=1.0):
    ramp(fn, sync, budget)
    ts = []
    for _ in range(reps):
        sync()
        t = time.perf_counter()
        fn()
        sync()
        ts.append(time.perf_counter() - t)
    return statistics.median(ts)


def check(out, ref):
    """Bit-for-bit comparison of a residue matrix with the int64 reference."""
    out = np.asarray(out)
    mism = int(np.count_nonzero(out != ref))
    in_range = bool(out.min() >= 0 and out.max() < P)
    return {"mismatches": mism, "in_range": in_range, "exact": mism == 0 and in_range}


# ---------------------------------------------------------------- worst cases
def centered_digits(v):
    c = np.where(v > P // 2, v - P, v)
    d0 = ((c + 128) & 255) - 128
    return d0, (c - d0) >> 8


def worst_pairs():
    r = np.arange(P)
    d0, d1 = centered_digits(r)
    rs = int(np.argmax(np.abs(d0 + d1)))
    return [(31999, 31999), (32008, 32008), (16009, 16009), (16009, 15999), (16004, 16005), (15999, 15999), (rs, rs)]


def worst_inputs():
    m, k, n = WORST_SHAPE
    cases = []
    for a, b in worst_pairs():
        exp = np.full((m, n), (a * b * k) % P, dtype=np.int32)
        cases.append(("const %d x %d" % (a, b), np.full((m, k), a, np.int32), np.full((k, n), b, np.int32), exp))
    pool = np.array([0, 1, 127, 128, 255, 256, 257, 15999, 16003, 16004, 16005, 16009, 16010, 31999, 32000, 32007, 32008], np.int32)
    rng = np.random.default_rng([ARGS.seed, 7, m, k, n])
    A = pool[rng.integers(0, len(pool), (m, k))]
    B = pool[rng.integers(0, len(pool), (k, n))]
    exp = (np.einsum("ik,jk->ij", A.astype(np.int64), np.ascontiguousarray(B.T).astype(np.int64)) % P).astype(np.int32)
    cases.append(("extreme-mix", A, B, exp))
    return cases


# ---------------------------------------------------------------- environment
def blas_info():
    try:
        from threadpoolctl import threadpool_info

        return [
            {k: (os.path.basename(v) if k == "filepath" else v) for k, v in d.items()}
            for d in threadpool_info()
        ]
    except ImportError:
        return "threadpoolctl missing"


def env_record():
    rec = {
        "kind": "env",
        "python": sys.version.split()[0],
        "numpy": np.__version__,
        "platform": platform.platform(),
        "cpu_model": next((l.split(":", 1)[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name")), "?"),
        "cpu_threads": os.cpu_count(),
        "blas": blas_info(),
        "env": {v: os.environ.get(v) for v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "GOROROBA_GPU_GIB")},
        "nvidia_smi": run(["nvidia-smi", "--query-gpu=name,driver_version,memory.total,clocks.max.sm,power.limit", "--format=csv,noheader"]),
        "gpu_state": gpu_state(),
        "loadavg": os.getloadavg(),
        "seed": ARGS.seed,
        "p": P,
    }
    try:
        import torch

        rec.update(torch=torch.__version__, torch_cuda=torch.version.cuda, cuda_available=torch.cuda.is_available())
        if torch.cuda.is_available():
            rec["gpu_name"] = torch.cuda.get_device_name(0)
            rec["gpu_capability"] = torch.cuda.get_device_capability(0)
    except ImportError:
        pass
    try:
        import cupy

        rec["cupy"] = cupy.__version__
    except ImportError:
        pass
    return rec


def karatsuba_feasibility():
    """Smallest max |lo + hi| over every balanced two-digit split of the residues, by base."""
    out = {}
    for label, v in (("centered", np.where(np.arange(P) > P // 2, np.arange(P) - P, np.arange(P))), ("uncentered", np.arange(P))):
        best_sum, best_diff, fit_sum = (10**9, 0), (10**9, 0), (10**9, 0)
        for base in range(2, 1 << 15):
            lo = ((v + base // 2) % base) - base // 2
            hi = (v - lo) // base
            s, d = int(np.abs(lo + hi).max()), int(np.abs(hi - lo).max())
            fits = max(int(np.abs(lo).max()), int(np.abs(hi).max())) <= 127
            best_sum, best_diff = min(best_sum, (s, base)), min(best_diff, (d, base))
            if fits:
                fit_sum = min(fit_sum, (min(s, d), base))
        out[label] = {"min_max_abs_sum": best_sum, "min_max_abs_diff": best_diff, "min_over_int8_digit_bases": fit_sum}
    out["int8_limit"] = 127
    out["feasible"] = any(out[l]["min_max_abs_sum"][0] <= 127 or out[l]["min_max_abs_diff"][0] <= 127 for l in ("centered", "uncentered"))
    return out


# ---------------------------------------------------------------- reference
def int64_reference(A, B, kb=1024):
    import torch

    torch.set_num_threads(os.cpu_count())
    assert kb * (P - 1) ** 2 < 2**63
    m, k = A.shape
    C = torch.zeros((m, B.shape[1]), dtype=torch.int64)
    for k0 in range(0, k, kb):
        a = torch.from_numpy(A[:, k0 : k0 + kb]).to(torch.int64)
        b = torch.from_numpy(B[k0 : k0 + kb]).to(torch.int64)
        C = (C + torch.mm(a, b)) % P
    return C.numpy().astype(np.int32)


def spot_check(A, B, C, count=96):
    rng = np.random.default_rng([ARGS.seed, 99])
    m, n = C.shape
    for _ in range(count):
        i, j = int(rng.integers(m)), int(rng.integers(n))
        s = sum(int(x) * int(y) for x, y in zip(A[i].tolist(), B[:, j].tolist()))
        assert s % P == int(C[i, j]), "reference spot check failed at %d,%d" % (i, j)
    return count


def mode_ref():
    import torch

    for m, k, n, name in shapes():
        A, B = inputs(m, k, n)
        t = time.perf_counter()
        C = int64_reference(A, B)
        sec = time.perf_counter() - t
        spots = spot_check(A, B, C)
        npy, js = ref_paths(m, k, n)
        np.save(npy, C)
        meta = {"shape": [m, k, n], "seed": ARGS.seed, "sha256_A": sha(A), "sha256_B": sha(B), "sha256_C": sha(C), "seconds": sec,
                "method": "torch int64 CPU mm, k blocks of 1024, reduced mod p per block", "torch": torch.__version__,
                "numpy": np.__version__, "python_int_spot_checks": spots}
        json.dump(meta, open(js, "w"), indent=1)
        emit({"kind": "ref", "name": name, **meta})
        print("ref %dx%dx%d %.1fs spot checks %d" % (m, k, n, sec, spots), flush=True)


# ---------------------------------------------------------------- cpu
POOLS = {}


def par_rows(fn, m, workers):
    """Run fn(i0, i1) over row slabs on a persistent thread pool; NumPy releases the GIL inside each ufunc."""
    pool = POOLS.setdefault(workers, ThreadPoolExecutor(workers))
    step = -(-m // workers)
    list(pool.map(lambda i0: fn(i0, min(m, i0 + step)), range(0, m, step)))


class CpuWork:
    """Result, partial-sum and quotient buffers reused across calls, the CPU analogue of a caching allocator."""

    def __init__(self, m, k, n):
        self.acc = np.empty((m, n))
        self.tmp = np.empty((m, n)) if k > KB_CPU else None
        self.q = np.empty((m, n))


def cpu_mm(A64, B64, ws, st, workers):
    m, k = A64.shape
    n = B64.shape[1]
    st.reset()
    st.mark("start")
    acc, tmp, qbuf = ws.acc, ws.tmp, ws.q
    np.matmul(A64[:, :KB_CPU], B64[:KB_CPU], out=acc)
    for k0 in range(KB_CPU, k, KB_CPU):
        np.matmul(A64[:, k0 : k0 + KB_CPU], B64[k0 : k0 + KB_CPU], out=tmp)
        par_rows(lambda i0, i1: np.add(acc[i0:i1], tmp[i0:i1], out=acc[i0:i1]), m, workers)
    st.mark("gemm")
    tile = max(1, (1 << 18) // n)

    def reduce_rows(i0, i1):
        # q = floor(s / p) is off by one at most (the product rounds), so one conditional step each way fixes s
        for r0 in range(i0, i1, tile):
            r1 = min(i1, r0 + tile)
            s, q = acc[r0:r1], qbuf[r0:r1]
            np.multiply(s, 1.0 / P, out=q)
            np.floor(q, out=q)
            q *= P
            s -= q
            np.add(s, P, out=s, where=s < 0)
            np.subtract(s, P, out=s, where=s >= P)

    par_rows(reduce_rows, m, workers)
    st.mark("reduce")
    return acc


def sys_busy_s():
    v = [int(x) for x in open("/proc/stat").readline().split()[1:]]
    return (v[0] + v[1] + v[2] + v[5] + v[6] + v[7]) / 100.0


class Interference:
    """CPU seconds other processes consumed during a timed region, in thread-equivalents (system busy time minus our own)."""

    def __enter__(self):
        self.c0, self.s0, self.w0 = time.process_time(), sys_busy_s(), time.perf_counter()
        return self

    def __exit__(self, *exc):
        wall = time.perf_counter() - self.w0
        self.other_threads = ((sys_busy_s() - self.s0) - (time.process_time() - self.c0)) / max(wall, 1e-9)


def mode_cpu():
    info = [d for d in blas_info() if d.get("internal_api") == "openblas"]
    assert len(info) == 1 and info[0]["num_threads"] == ARGS.threads, info
    workers = ARGS.threads
    emit(env_record())
    worst = []
    for label, A, B, exp in worst_inputs():
        out = cpu_mm(A.astype(np.float64), B.astype(np.float64), CpuWork(*WORST_SHAPE), Stages(False), workers)
        worst.append({"case": label, **check(out, exp)})
    emit({"kind": "worst", "backend": "cpu-f64-blas", "threads": ARGS.threads, "results": worst, "shape": WORST_SHAPE})
    print("worst", [w["exact"] for w in worst], flush=True)
    for m, k, n, name in shapes():
        A, B = inputs(m, k, n)
        C = load_ref(m, k, n, A, B)
        A64, B64 = A.astype(np.float64), B.astype(np.float64)
        ws, st = CpuWork(m, k, n), Stages(False)
        for rnd in range(ARGS.rounds):
            prep_s = median_of(lambda: (A.astype(np.float64), B.astype(np.float64)), ARGS.reps)
            busy0, contended = wait_quiet_cpu()
            reset_hwm()
            load0 = os.getloadavg()[0]
            out = cpu_mm(A64, B64, ws, st, workers)
            chk = [check(out, C)]
            times, stages = [], []
            with Interference() as itf:
                for _ in range(ARGS.reps):
                    t = time.perf_counter()
                    out = cpu_mm(A64, B64, ws, st, workers)
                    times.append(time.perf_counter() - t)
                    stages.append(st.totals())
            chk.append(check(out, C))
            post_s = median_of(lambda: out.astype(np.int32), ARGS.reps)
            sec = statistics.median(times)
            row = {
                "kind": "case", "backend": "cpu-f64-blas", "threads": ARGS.threads, "shape": [m, k, n], "name": name, "round": rnd,
                "seconds": sec, "seconds_all": times, "gflops": 2.0 * m * k * n / sec / 1e9, "stages": median_stages(stages),
                "exact": all(c["exact"] for c in chk), "mismatches": max(c["mismatches"] for c in chk),
                "prep_s": prep_s, "post_s": post_s, "e2e_s": prep_s + sec + post_s,
                "host_hwm_MiB": hwm_mib(), "loadavg1_before": load0, "cpu_busy_pct_before": busy0, "contended": contended,
                "other_cpu_threads_during": itf.other_threads,
            }
            emit(row)
            print("cpu t=%d r%d %dx%dx%d %.3fs %.1f GFLOP/s exact=%s other=%.1f" % (ARGS.threads, rnd, m, k, n, sec, row["gflops"], row["exact"], itf.other_threads), flush=True)
        del A64, B64, out, ws


# ---------------------------------------------------------------- gpu backends
def ceil_to(x, q):
    return -(-x // q) * q


def pad_to(x, rows, cols):
    if tuple(x.shape) == (rows, cols):
        return x
    return TORCH.nn.functional.pad(x, (0, cols - x.shape[1], 0, rows - x.shape[0]))


def split_digits(x):
    """Residues in [0, P) to signed base-256 int8 digits d0 in [-128, 127], d1 in [-63, 63] of the centered value."""
    v = TORCH.where(x > P // 2, x - P, x)
    d0 = ((v + 128) & 255) - 128
    d1 = (v - d0) >> 8
    return d0.to(TORCH.int8), d1.to(TORCH.int8)


def bk_f64(dA, dB, st):
    st.reset(); st.mark("start")
    a, b = dA.to(TORCH.float64), dB.to(TORCH.float64)
    st.mark("prep")
    c = TORCH.mm(a, b)
    st.mark("gemm")
    c = TORCH.fmod(c, P).to(TORCH.int32)
    st.mark("reduce")
    return c


def make_limb_backend(work, out_dtype):
    def mm(a, b):
        return TORCH.mm(a, b) if out_dtype is None else TORCH.mm(a, b, out_dtype=out_dtype)

    def fn(dA, dB, st):
        st.reset(); st.mark("start")
        m, k = dA.shape
        n = dB.shape[1]
        xl, xh = (dA & 255).to(work), (dA >> 8).to(work)
        yl, yh = (dB & 255).to(work), (dB >> 8).to(work)
        acc = TORCH.zeros((m, n), dtype=TORCH.float64, device=dA.device)
        st.mark("prep")
        for k0 in range(0, k, KB_LIMB):
            k1 = min(k, k0 + KB_LIMB)
            c00 = mm(xl[:, k0:k1], yl[k0:k1])
            cross = mm(xl[:, k0:k1], yh[k0:k1])
            cross.add_(mm(xh[:, k0:k1], yl[k0:k1]))
            c11 = mm(xh[:, k0:k1], yh[k0:k1])
            st.mark("gemm")
            acc.add_(c00)
            acc.add_(cross, alpha=256.0)
            acc.add_(c11, alpha=65536.0)
            st.mark("accumulate")
        c = TORCH.fmod(acc, P).to(TORCH.int32)
        st.mark("reduce")
        return c

    return fn


def int8_prepare(dA, dB, col_major_b):
    m, k = dA.shape
    n = dB.shape[1]
    mp, kp, np_ = max(32, ceil_to(m, 32)), ceil_to(k, 16), ceil_to(n, 16)
    assert kp <= KMAX_INT8
    a0, a1 = split_digits(pad_to(dA, mp, kp))
    b0, b1 = split_digits(pad_to(dB, kp, np_))
    if col_major_b:
        b0, b1 = b0.t().contiguous().t(), b1.t().contiguous().t()
    return a0, a1, b0, b1


def int8_combine(c00, c01, c10, c11, m, n):
    # |c00| <= K 2^14, |c01 + c10| <= 2 K 128 63, c11 < K 63^2: every intermediate stays below 2^31 for K <= KMAX_INT8
    c11.remainder_(P).mul_(W2)
    c01.add_(c10).remainder_(P).mul_(256)
    c11.add_(c01).add_(c00).remainder_(P)
    return c11[:m, :n].contiguous()


def make_int8_backend(col_major_b):
    def fn(dA, dB, st):
        st.reset(); st.mark("start")
        m, n = dA.shape[0], dB.shape[1]
        a0, a1, b0, b1 = int8_prepare(dA, dB, col_major_b)
        st.mark("prep")
        mm = TORCH._int_mm
        c00, c01, c10, c11 = mm(a0, b0), mm(a0, b1), mm(a1, b0), mm(a1, b1)
        st.mark("gemm")
        out = int8_combine(c00, c01, c10, c11, m, n)
        st.mark("combine")
        return out

    return fn


def bk_int8_hybrid(dA, dB, st):
    """Karatsuba with two int8 products and the digit-sum product on fp16 tensor cores with fp32 output."""
    st.reset(); st.mark("start")
    m, n = dA.shape[0], dB.shape[1]
    a0, a1, b0, b1 = int8_prepare(dA, dB, False)
    sa, sb = a0.to(TORCH.float16) + a1.to(TORCH.float16), b0.to(TORCH.float16) + b1.to(TORCH.float16)
    st.mark("prep")
    mm = TORCH._int_mm
    p0, p2 = mm(a0, b0), mm(a1, b1)
    st.mark("gemm")
    p1 = TORCH.zeros_like(p0)
    kp = sa.shape[1]
    for k0 in range(0, kp, KB_LIMB):
        t = TORCH.mm(sa[:, k0 : k0 + KB_LIMB], sb[k0 : k0 + KB_LIMB], out_dtype=TORCH.float32)
        st.mark("gemm")
        p1.add_(t.to(TORCH.int32))
        st.mark("accumulate")
    p1.sub_(p0).sub_(p2)
    p2.remainder_(P).mul_(W2)
    p1.remainder_(P).mul_(256)
    p2.add_(p1).add_(p0).remainder_(P)
    out = p2[:m, :n].contiguous()
    st.mark("combine")
    return out


def exactness_of_digit_formats():
    t = TORCH
    res = {}
    for name, dt in (("fp16", t.float16), ("bf16", t.bfloat16)):
        v = t.arange(0, 4097, dtype=t.float32)
        bad = (v.to(dt).to(t.float32) != v).nonzero()
        res[name + "_first_inexact_integer"] = int(bad[0]) if len(bad) else None
        res[name + "_holds_0_255_and_minus128_127"] = bool((t.arange(-128, 256, dtype=t.float32).to(dt).to(t.float32) == t.arange(-128, 256, dtype=t.float32)).all())
    return res


def mode_gpu(devarith=False):
    global TORCH
    import torch

    TORCH = torch
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    torch.set_float32_matmul_precision("highest")
    torch.backends.cuda.matmul.allow_fp16_reduced_precision_reduction = False
    torch.backends.cuda.matmul.allow_bf16_reduced_precision_reduction = False
    pre_env = gpu_state()
    torch.zeros(1, device="cuda")
    rec = env_record()
    rec["flags"] = {
        "allow_tf32": torch.backends.cuda.matmul.allow_tf32,
        "float32_matmul_precision": torch.get_float32_matmul_precision(),
        "allow_fp16_reduced_precision_reduction": str(torch.backends.cuda.matmul.allow_fp16_reduced_precision_reduction),
        "allow_bf16_reduced_precision_reduction": str(torch.backends.cuda.matmul.allow_bf16_reduced_precision_reduction),
    }
    rec["gpu_state_before_context"] = pre_env
    if devarith:
        path = os.path.expanduser(ARGS.repo_module)
        spec = importlib.util.spec_from_file_location("modular_echelon_readonly", path)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = mod
        spec.loader.exec_module(mod)
        da = mod.DeviceArithmetic.get(P)
        rec["repo_module_sha256"] = hashlib.sha256(open(path, "rb").read()).hexdigest()
        rec["repo_head"] = run(["git", "-C", os.path.dirname(os.path.dirname(path)), "rev-parse", "HEAD"])
        backends = {"devarith-int8-fused": lambda dA, dB, st: (st.reset(), st.mark("start"), da.matmul(dA, dB), st.mark("matmul"))[2]}
    else:
        rec["digit_formats"] = exactness_of_digit_formats()
        backends = {
            "gpu-f64": bk_f64,
            "gpu-f32-limbs": make_limb_backend(torch.float32, None),
            "gpu-int8x4": make_int8_backend(False),
            "gpu-int8x4-colB": make_int8_backend(True),
            "gpu-int8x3-karatsuba-hybrid": bk_int8_hybrid,
            "gpu-fp16-limbs": make_limb_backend(torch.float16, torch.float32),
            "gpu-bf16-limbs": make_limb_backend(torch.bfloat16, torch.float32),
        }
    if ARGS.backends != "all":
        backends = {k: v for k, v in backends.items() if k in ARGS.backends.split(",")}
    emit(rec)
    sync = torch.cuda.synchronize
    for name, fn in backends.items():
        worst = []
        for label, A, B, exp in worst_inputs():
            try:
                dA, dB = torch.from_numpy(A).cuda(), torch.from_numpy(B).cuda()
                out = fn(dA, dB, Stages(True))
                sync()
                worst.append({"case": label, **check(out.cpu().numpy(), exp)})
            except Exception as exc:  # noqa: BLE001
                worst.append({"case": label, "error": repr(exc)[:300], "exact": False})
                break
        emit({"kind": "worst", "backend": name, "results": worst, "shape": WORST_SHAPE})
        print("worst", name, [w["exact"] for w in worst], flush=True)
    for m, k, n, sname in shapes():
        A, B = inputs(m, k, n)
        C = load_ref(m, k, n, A, B)
        for rnd in range(ARGS.rounds):
            torch.cuda.empty_cache()
            h2d_s = timed_median(lambda: (torch.from_numpy(A).cuda(), torch.from_numpy(B).cuda()), sync, ARGS.reps)
            pA, pB = torch.from_numpy(A).pin_memory(), torch.from_numpy(B).pin_memory()
            h2dp_s = timed_median(lambda: (pA.to("cuda", non_blocking=True), pB.to("cuda", non_blocking=True)), sync, ARGS.reps)
            dA, dB = torch.from_numpy(A).cuda(), torch.from_numpy(B).cuda()
            dout = torch.zeros((m, n), dtype=torch.int32, device="cuda")
            hbuf = torch.empty((m, n), dtype=torch.int32).pin_memory()
            d2h_pg_s = timed_median(lambda: dout.cpu(), sync, ARGS.reps)
            d2h_pin_s = timed_median(lambda: hbuf.copy_(dout), sync, ARGS.reps)
            del pA, pB, dout, hbuf
            for name, fn in backends.items():
                quiet_wait = 0
                while quiet_wait < 120:
                    time.sleep(1)
                    if float(gpu_state().get("util_pct", 0) or 0) <= 10:
                        break
                    quiet_wait += 5
                contended = quiet_wait >= 120
                torch.cuda.empty_cache()
                torch.cuda.reset_peak_memory_stats()
                reset_hwm()
                free0, total = torch.cuda.mem_get_info()
                pre, load0 = gpu_state(), os.getloadavg()[0]
                busy0 = cpu_busy_pct(0.5)
                st = Stages(True)
                try:
                    out = fn(dA, dB, st)
                    sync()
                    chk = [check(out.cpu().numpy(), C)]
                    _, warm_calls = ramp(lambda: fn(dA, dB, st), sync)
                    times, stages = [], []
                    with Interference() as itf:
                        for _ in range(ARGS.reps):
                            sync()
                            t = time.perf_counter()
                            out = fn(dA, dB, st)
                            sync()
                            times.append(time.perf_counter() - t)
                            stages.append(st.totals())
                    post = gpu_state()
                    chk.append(check(out.cpu().numpy(), C))
                    free1, _ = torch.cuda.mem_get_info()
                    sec = statistics.median(times)
                    row = {
                        "kind": "case", "backend": name, "shape": [m, k, n], "name": sname, "round": rnd, "seconds": sec,
                        "seconds_all": times, "gflops": 2.0 * m * k * n / sec / 1e9, "stages": median_stages(stages),
                        "exact": all(c["exact"] for c in chk), "mismatches": max(c["mismatches"] for c in chk),
                        "h2d_pageable_s": h2d_s, "h2d_pinned_s": h2dp_s, "d2h_pageable_s": d2h_pg_s, "d2h_pinned_s": d2h_pin_s,
                        "e2e_s": h2d_s + sec + d2h_pg_s, "e2e_pinned_s": h2dp_s + sec + d2h_pin_s, "warmup_calls": warm_calls,
                        "gpu_peak_alloc_MiB": torch.cuda.max_memory_allocated() / 2**20,
                        "gpu_peak_reserved_MiB": torch.cuda.max_memory_reserved() / 2**20,
                        "gpu_used_delta_MiB": (free0 - free1) / 2**20, "host_hwm_MiB": hwm_mib(),
                        "gpu_pre": pre, "gpu_post": post, "loadavg1_before": load0, "cpu_busy_pct_before": busy0,
                        "contended": contended, "other_cpu_threads_during": itf.other_threads,
                    }
                    if devarith:
                        import cupy

                        row["cupy_pool_total_MiB"] = cupy.get_default_memory_pool().total_bytes() / 2**20
                except Exception as exc:  # noqa: BLE001
                    row = {"kind": "case", "backend": name, "shape": [m, k, n], "name": sname, "round": rnd, "error": repr(exc)[:400], "exact": False}
                emit(row)
                print(name, "r%d" % rnd, "%dx%dx%d" % (m, k, n), "%.4fs" % row.get("seconds", float("nan")),
                      "%.1f GFLOP/s" % row.get("gflops", float("nan")), "exact=%s" % row["exact"], row.get("error", ""), flush=True)
                out = None
                torch.cuda.empty_cache()
            del dA, dB


# ---------------------------------------------------------------- merge
def fmt(x, spec):
    return format(x, spec) if isinstance(x, (int, float)) else "-"


def aggregate(cases):
    """One entry per (backend, threads, shape): the median over rounds of each round's median-of-reps."""
    groups = {}
    for c in cases:
        groups.setdefault((c["backend"], c.get("threads"), tuple(c["shape"])), []).append(c)
    out = {}
    for key, rs in groups.items():
        ok = [r for r in rs if "seconds" in r]
        if not ok:
            out[key] = {"backend": key[0], "threads": key[1], "shape": list(key[2]), "error": rs[0].get("error"), "exact": False, "rounds": 0}
            continue

        def med(field):
            vals = [r[field] for r in ok if isinstance(r.get(field), (int, float))]
            return statistics.median(vals) if vals else None

        mid = sorted(ok, key=lambda r: r["seconds"])[len(ok) // 2]
        sec = statistics.median([r["seconds"] for r in ok])
        m, k, n = key[2]
        agg = {"backend": key[0], "threads": key[1], "shape": list(key[2]), "name": ok[0]["name"], "rounds": len(ok), "seconds": sec,
               "seconds_min": min(r["seconds"] for r in ok), "seconds_max": max(r["seconds"] for r in ok), "gflops": 2.0 * m * k * n / sec / 1e9,
               "exact": all(r["exact"] for r in ok) and len(ok) == len(rs), "mismatches": max(r["mismatches"] for r in ok),
               "stages": mid.get("stages"), "other_cpu_threads_max": max((r.get("other_cpu_threads_during") or 0) for r in ok),
               "contended_rounds": sum(1 for r in ok if r.get("contended"))}
        for f in ("h2d_pageable_s", "h2d_pinned_s", "d2h_pageable_s", "d2h_pinned_s", "prep_s", "post_s", "e2e_s", "e2e_pinned_s",
                  "gpu_peak_alloc_MiB", "gpu_peak_reserved_MiB", "gpu_used_delta_MiB", "host_hwm_MiB", "cupy_pool_total_MiB"):
            agg[f] = med(f)
        out[key] = agg
    return out


def verdicts(agg):
    """Evaluate the three parent predictions with the definitions recorded in predictions.txt."""
    res = {}
    large = [(2048, 4096, 1024), (2048, 2048, 5100), (8192, 8192, 8192)]
    gpu = lambda s: [v for kk, v in agg.items() if kk[2] == s and (kk[0].startswith("gpu-") or kk[0].startswith("devarith"))]
    cpu = lambda s, t=32: agg.get(("cpu-f64-blas", t, s))
    int8_names = ("gpu-int8x4", "gpu-int8x4-colB", "devarith-int8-fused")
    a1, a2 = [], []
    for s in large:
        g = [v for v in gpu(s) if "seconds" in v]
        c = cpu(s)
        if not g or not c or "seconds" not in c:
            continue
        i8 = [v for v in g if v["backend"] in int8_names]
        best = min(i8, key=lambda v: v["seconds"])
        fastest = min(g, key=lambda v: v["seconds"])
        a1.append({"shape": list(s), "best_int8": best["backend"], "best_int8_s": best["seconds"], "fastest_gpu": fastest["backend"],
                   "cpu32_s": c["seconds"], "ratio_cpu32_over_best_int8": c["seconds"] / best["seconds"], "int8_is_fastest": best["backend"] == fastest["backend"]})
        f64 = agg.get(("gpu-f64", None, s))
        if f64 and "seconds" in f64:
            a2.append({"shape": list(s), "gpu_f64_s": f64["seconds"], "cpu32_s": c["seconds"], "ratio_gpu_f64_over_cpu32": f64["seconds"] / c["seconds"], "gpu_loses": f64["seconds"] > c["seconds"]})
    res["A1"] = {"per_shape": a1, "holds": bool(a1) and all(x["int8_is_fastest"] and x["ratio_cpu32_over_best_int8"] >= 5 for x in a1)}
    res["A2"] = {"per_shape": a2, "holds": bool(a2) and all(x["gpu_loses"] for x in a2)}
    s = (245, 2500, 5100)
    g = [v for v in gpu(s) if "seconds" in v]
    c = cpu(s)
    if g and c:
        best = min(g, key=lambda v: (v["e2e_s"] if v.get("e2e_s") is not None else (v["seconds"] + (v.get("h2d_pageable_s") or 0))))
        best_c = min(g, key=lambda v: v["seconds"])
        frac = ((best["h2d_pageable_s"] or 0) + (best["d2h_pageable_s"] or 0)) / best["e2e_s"] if best.get("e2e_s") else None
        res["A3"] = {"fastest_gpu_end_to_end": best["backend"], "gpu_e2e_s": best["e2e_s"], "gpu_compute_s": best["seconds"], "copies_fraction": frac,
                     "copies_dominate": bool(frac is not None and frac > 0.5), "cpu32_e2e_s": c["e2e_s"], "cpu32_compute_s": c["seconds"],
                     "cpu_wins_end_to_end": c["e2e_s"] < best["e2e_s"], "fastest_gpu_compute": best_c["backend"], "gpu_best_compute_s": best_c["seconds"],
                     "cpu_wins_compute_only": c["seconds"] < best_c["seconds"]}
        res["A3"]["holds"] = res["A3"]["copies_dominate"] and res["A3"]["cpu_wins_end_to_end"]
    return res


def mode_merge():
    rows = [json.loads(l) for l in open(os.path.join(OUT, "cases.jsonl"))]
    cases = [r for r in rows if r.get("kind") == "case"]
    worst = [r for r in rows if r.get("kind") == "worst"]
    envs = [r for r in rows if r.get("kind") == "env"]
    refs = [json.load(open(os.path.join(OUT, "ref", f))) for f in sorted(os.listdir(os.path.join(OUT, "ref"))) if f.endswith(".json")]
    kar = [r for r in rows if r.get("kind") == "karatsuba"]
    pred = open(os.path.join(OUT, "predictions.txt")).read() if os.path.exists(os.path.join(OUT, "predictions.txt")) else ""
    agg = aggregate(cases)
    ver = verdicts(agg)
    summary = {"envs": envs, "references": refs, "karatsuba": kar, "worst_cases": worst, "aggregated": list(agg.values()), "rounds": cases,
               "verdicts": ver, "predictions_text": pred, "predictions_sha256": hashlib.sha256(pred.encode()).hexdigest()}
    json.dump(summary, open(os.path.join(OUT, "results.json"), "w"), indent=1, default=str)
    L = ["modgemm bench: C = A @ B mod %d, seed %d; seconds = median over rounds of each round's median of 5 timed runs" % (P, ARGS.seed)]
    cpu_env = next((e for e in envs if e.get("mode") == "cpu"), None)
    if cpu_env:
        L.append("host: %s | %s threads | python %s numpy %s | %s" % (cpu_env.get("cpu_model"), cpu_env.get("cpu_threads"), cpu_env.get("python"), cpu_env.get("numpy"), cpu_env.get("platform")))
        L.append("blas: %s" % json.dumps(cpu_env.get("blas")))
    for e in envs:
        if e.get("mode") == "gpu":
            L.append("gpu: %s (compute capability %s) | torch %s cuda %s | python %s numpy %s" % (e.get("nvidia_smi"), e.get("gpu_capability"), e.get("torch"), e.get("torch_cuda"), e.get("python"), e.get("numpy")))
            L.append("gpu flags: %s" % json.dumps(e.get("flags")))
            L.append("digit formats: %s" % json.dumps(e.get("digit_formats")))
        if e.get("mode") == "cupy":
            L.append("cupy %s | repository module sha256 %s | repository head %s" % (e.get("cupy"), e.get("repo_module_sha256"), e.get("repo_head")))
    L.append("")
    shapes_seen = sorted({tuple(v["shape"]) + (v.get("name", ""),) for v in agg.values()}, key=lambda s: s[0] * s[1] * s[2])
    for m, k, n, name in shapes_seen:
        sel = [v for v in agg.values() if v["shape"] == [m, k, n]]
        L.append("shape %dx%dx%d (%s), %.2f GFLOP per product" % (m, k, n, name, 2.0 * m * k * n / 1e9))
        L.append("%-29s %8s %8s %-15s %5s %7s %7s %7s %7s %8s %7s %7s %4s" % ("backend", "sec", "GFLOP/s", "sec min-max", "exact", "h2d_pg", "h2d_pin", "d2h_pg", "d2h_pin", "e2e_s", "gpuMiB", "hostMiB", "oth"))
        for v in sorted(sel, key=lambda v: v.get("seconds", 1e9)):
            b = v["backend"] + ("" if v.get("threads") is None else " t=%d" % v["threads"])
            rng_s = "%s-%s" % (fmt(v.get("seconds_min"), ".4f"), fmt(v.get("seconds_max"), ".4f")) if "seconds" in v else "-"
            L.append("%-29s %8s %8s %-15s %5s %7s %7s %7s %7s %8s %7s %7s %4s" % (
                b, fmt(v.get("seconds"), ".4f"), fmt(v.get("gflops"), ".0f"), rng_s, "yes" if v.get("exact") else "NO",
                fmt(v.get("h2d_pageable_s"), ".4f"), fmt(v.get("h2d_pinned_s"), ".4f"), fmt(v.get("d2h_pageable_s"), ".4f"), fmt(v.get("d2h_pinned_s"), ".4f"),
                fmt(v.get("e2e_s"), ".4f"), fmt(v.get("gpu_peak_alloc_MiB"), ".0f"), fmt(v.get("host_hwm_MiB"), ".0f"), fmt(v.get("other_cpu_threads_max"), ".1f")))
            if v.get("error"):
                L.append("    error: %s" % v["error"])
        L.append("")
    L.append("worst-case (shape %s): constants at the digit extremes plus an extreme-value mix, against Python-int and int64 expectations" % (WORST_SHAPE,))
    for w in worst:
        L.append("  %-30s %s" % (w["backend"] + (" t=%s" % w["threads"] if "threads" in w else ""), "all %d exact" % len(w["results"]) if all(r.get("exact") for r in w["results"]) else json.dumps(w["results"])))
    for kr in kar:
        L.append("int8 Karatsuba feasibility enumeration: %s" % json.dumps(kr.get("result")))
    L.append("")
    L.append("verdicts on the parent predictions: %s" % json.dumps(ver, indent=1))
    L.append("")
    nt = os.path.join(OUT, "notes.txt")
    if os.path.exists(nt):
        L.append(open(nt).read())
    L.append(pred)
    open(os.path.join(OUT, "results.txt"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    if ARGS.mode == "ref":
        mode_ref()
    elif ARGS.mode == "env":
        emit(env_record())
        emit({"kind": "karatsuba", "result": karatsuba_feasibility()})
    elif ARGS.mode == "cpu":
        mode_cpu()
    elif ARGS.mode == "gpu":
        mode_gpu(False)
    elif ARGS.mode == "cupy":
        mode_gpu(True)
    elif ARGS.mode == "merge":
        mode_merge()
