"""One 8-bit integer product under Nsight Compute: the kernels it launches and the SM cycles each one takes.

Run under ncu with clock control off, so the cycle count is the clock the work ran at:
ncu --clock-control none --csv --page raw --metrics sm__cycles_elapsed.avg,gpu__time_duration.sum \
    python blind_s19_ccd3_int8_kernel_probe.py
The two warm products precede the profiled one; ncu's --launch-skip selects it. The per-cycle rate follows as
2 n^3 / (SMs x sm__cycles_elapsed.avg) summed over the kernels of one product.
"""

import argparse
import sys


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--n", type=int, default=8192)
    ap.add_argument("--products", type=int, default=3)
    a = ap.parse_args(argv)
    import torch

    dev = torch.device("cuda")
    ai = torch.randint(-64, 64, (a.n, a.n), device=dev, dtype=torch.int8)
    bi = torch.randint(-64, 64, (a.n, a.n), device=dev, dtype=torch.int8)
    torch.cuda.synchronize()
    for _ in range(a.products):
        torch._int_mm(ai, bi)
        torch.cuda.synchronize()
    print(
        torch.cuda.get_device_name(),
        torch.__version__,
        torch.version.cuda,
        torch.cuda.get_device_properties(0).multi_processor_count,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
