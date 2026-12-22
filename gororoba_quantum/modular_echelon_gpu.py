"""Three-plane INT8 modular products over F_p on a CUDA device, the successor product of `modular_echelon`.

`DeviceArithmetic3` keeps the PLUQ factorization and the reduced echelon routines of
`modular_echelon.DeviceArithmetic` and replaces its four-product modular GEMM with three INT8 tensor-core products.

`GpuBatchedEchelon` is `modular_echelon_batched.BatchedEchelon` with its two products, the reduction of a batch
against the basis panels and the rebuild of the panels after an insertion, on the device; the residual echelon step and
the panel bookkeeping stay on the host, so both classes reach the same basis.

Digits. A residue in [0, p) maps to its balanced value v, |v| <= (p - 1) / 2, and splits as v = 128 h + l: with
q = floor(v / 128) and r = v - 128 q in [0, 128), the split takes h = q and l = r when q + r <= 127, and h = q + 1 and
l = r - 128 otherwise. For |v| <= 16256, which holds for every p <= THREE_PLANE_PMAX = 32513, the digits h, l and
s = h + l all lie in [-127, 127]; at p = 32514 the residue 16257 takes h = 128. The products HH = H_x H_y,
LL = L_x L_y and SS = S_x S_y give the cross term H_x L_y + L_x H_y = SS - HH - LL, so
x y = 2^14 HH + 2^7 (SS - HH - LL) + LL.

Accumulators. Each digit has magnitude at most 127, so one term of a digit product is at most 127^2 = 16129, and an
inner dimension of KMAX3 = 65536 keeps every accumulator within 1,057,030,144 < 2^30; digits of magnitude 128 would
reach 2^30 itself. Each plane reduces mod p before weighting: the largest product h W14 is at most 32512 * 16384, and
the weighted sum stays below 130 p, both inside INT32.

Proof. Lean checks, for 2 <= p <= 32513, the digit range and its limit 32513, the accumulator bound, the recombination
inside INT32, the entry of one chunk and the entry over all chunks (`split_bound`, `int8_iff`, `acc_bound`,
`combine_int32`, `kernel_product`, `mmEntry_eq` of `ThreePlane`): gororoba-math,
lean/GororobaMath/Algebra/ThreePlaneDigits.lean at commit eef190f10, sha256
bb231ee130496ea200721de8e2c7375f9d909f2c5a61ae015959a83549401d0d. The elimination on top of the product is compared
with FLINT, not proved.
"""

from __future__ import annotations

from typing import Any

import numpy as np

import modular_echelon as me
from modular_echelon_batched import DEFAULT_REDUCE_BATCH, BatchedEchelon, ResidualRref

KMAX3 = 65536
THREE_PLANE_PMAX = 32513

_KERNELS3 = r"""
#define W14 (16384 % P)

__device__ __forceinline__ int modp3(int x) { x %= P; return x < 0 ? x + P : x; }

extern "C" {

__global__ void split3_k(const int* src, long long ld, int rows, int cols, signed char* h, signed char* l,
                         signed char* s, int orows, int ocols) {
  long long n = (long long)orows * ocols;
  for (long long t = (long long)blockIdx.x * blockDim.x + threadIdx.x; t < n; t += (long long)gridDim.x * blockDim.x) {
    int i = (int)(t / ocols), j = (int)(t % ocols);
    int v = 0;
    if (i < rows && j < cols) { v = src[i * ld + j]; if (v > P / 2) v -= P; }
    int q = v >= 0 ? v / 128 : -((127 - v) / 128);
    int r = v - 128 * q;
    if (q + r > 127) { q += 1; r -= 128; }
    h[t] = (signed char)q;
    l[t] = (signed char)r;
    s[t] = (signed char)(q + r);
  }
}

// mode 0: dst = prod; mode 1: dst = dst - prod; mode 2: dst = dst + prod (all mod P)
__global__ void combine3_k(const int* chh, const int* cll, const int* css, int ccols, int* dst, long long ld,
                           int rows, int cols, int mode) {
  long long n = (long long)rows * cols;
  for (long long t = (long long)blockIdx.x * blockDim.x + threadIdx.x; t < n; t += (long long)gridDim.x * blockDim.x) {
    int i = (int)(t / cols), j = (int)(t % cols);
    long long idx = (long long)i * ccols + j;
    int hh = modp3(chh[idx]), ll = modp3(cll[idx]), ss = modp3(css[idx]);
    int x = modp3(ss - hh - ll);
    int v = ((hh * W14) % P + x * 128 + ll) % P;
    long long o = i * ld + j;
    if (mode == 0) dst[o] = v;
    else if (mode == 1) { int d = dst[o] - v; dst[o] = d < 0 ? d + P : d; }
    else { int d = dst[o] + v; dst[o] = d >= P ? d - P : d; }
  }
}

}
"""


def check_three_plane_modulus(p: int) -> None:
    """Refuse a modulus the three-plane split cannot hold: p must be an odd prime at most THREE_PLANE_PMAX."""
    me.check_modulus(p)
    if p > THREE_PLANE_PMAX:
        raise ValueError(f"the three-plane product needs p <= {THREE_PLANE_PMAX}, got {p}")


def three_plane_digits(a: np.ndarray, p: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """The digit planes h, l, s = h + l of residues a in [0, p), as the device kernel computes them (int64 arrays)."""
    check_three_plane_modulus(p)
    v = np.asarray(a, dtype=np.int64) % p
    v = np.where(v > p // 2, v - p, v)
    q = np.floor_divide(v, 128)
    r = v - 128 * q
    over = q + r > 127
    q = np.where(over, q + 1, q)
    r = np.where(over, r - 128, r)
    return q, r, q + r


class DeviceArithmetic3(me.DeviceArithmetic):
    """`DeviceArithmetic` with the three-plane INT8 product; elimination and rref are inherited unchanged."""

    _instances: dict[int, me.DeviceArithmetic] = {}

    @classmethod
    def get(cls, p: int) -> DeviceArithmetic3:
        """The shared three-plane instance for p."""
        instance = super().get(p)
        if not isinstance(instance, DeviceArithmetic3):
            raise TypeError("the three-plane instance cache holds another class")
        return instance

    def __init__(self, p: int, w: int = 256, tb: int = 256):
        check_three_plane_modulus(p)
        super().__init__(p, w, tb)
        module = self.cp.RawModule(code=f"#define P {int(p)}\n" + _KERNELS3, options=("-std=c++17",))
        self.k_split3 = module.get_function("split3_k")
        self.k_comb3 = module.get_function("combine3_k")

    def _split3(self, x: Any, h: Any, lo: Any, s: Any) -> None:
        rows, cols = x.shape
        if x.strides[1] != 4:
            raise ValueError("operand needs unit column stride")
        orows, ocols = h.shape
        cp = self.cp
        self.k_split3(
            self._grid(orows * ocols),
            (256,),
            (x, np.int64(x.strides[0] // 4), np.int32(rows), np.int32(cols), cp.from_dlpack(h))
            + (cp.from_dlpack(lo), cp.from_dlpack(s), np.int32(orows), np.int32(ocols)),
        )

    def _mm_chunk(self, x: Any, y: Any, d: Any, mode: int) -> None:
        """d (op)= x y mod p for cupy views with inner dimension at most KMAX3; mode 0 sets, 1 subtracts, 2 adds."""
        torch, cp = self.torch, self.cp
        m, k = x.shape
        n = y.shape[1]
        mp, kp, npad = max(32, -(-m // 32) * 32), -(-k // 16) * 16, -(-n // 16) * 16
        i8 = {"dtype": torch.int8, "device": "cuda"}
        xh, xl, xs = (torch.empty((mp, kp), **i8) for _ in range(3))
        yh, yl, ys = (torch.empty((kp, npad), **i8) for _ in range(3))
        self._split3(x, xh, xl, xs)
        self._split3(y, yh, yl, ys)
        mmf = torch._int_mm
        chh, cll, css = mmf(xh, yh), mmf(xl, yl), mmf(xs, ys)
        self.k_comb3(
            self._grid(m * n),
            (256,),
            (cp.from_dlpack(chh), cp.from_dlpack(cll), cp.from_dlpack(css), np.int32(npad), d)
            + (np.int64(d.strides[0] // 4), np.int32(m), np.int32(n), np.int32(mode)),
        )

    def mm(self, x: Any, y: Any, d: Any, mode: int) -> None:
        """d = x y (mode 0), d -= x y (mode 1) or d += x y (mode 2) mod p; cupy int32 views, unit column strides."""
        m, k = x.shape
        if y.shape[0] != k or d.shape != (m, y.shape[1]):
            raise ValueError("shape mismatch")
        if k == 0:
            if mode == 0:
                d[...] = 0
            return
        for k0 in range(0, k, KMAX3):
            k1 = min(k, k0 + KMAX3)
            self._mm_chunk(x[:, k0:k1], y[k0:k1], d, mode if (mode != 0 or k0 == 0) else 2)


class GpuBatchedEchelon(BatchedEchelon):
    """`BatchedEchelon` (compact storage) whose `out - a @ b mod p` products run on the CUDA device."""

    def __init__(
        self,
        ncols: int,
        p: int,
        reduce_batch: int = DEFAULT_REDUCE_BATCH,
        residual: ResidualRref = "blocked",
    ):
        check_three_plane_modulus(p)
        super().__init__(ncols, p, "compact", reduce_batch, residual)
        self.device = DeviceArithmetic3.get(p)
        self.upload_bytes = 0
        # The left factor of one reduction or rebuild is the same array for every panel, so its device copy is kept
        # until the insertion ends; the parent creates it fresh per call and never writes it afterwards.
        self._left: tuple[np.ndarray, Any] | None = None

    def _to_device(self, x: np.ndarray) -> Any:
        """int32 device copy of a residue array; the uint16 operands travel as uint16 and widen on the device."""
        x = np.ascontiguousarray(x)
        self.upload_bytes += x.nbytes
        return self.device.torch.from_numpy(x).cuda().to(self.device.torch.int32)

    def _subtract_compact_product(self, out: np.ndarray, a: np.ndarray, b: np.ndarray) -> None:
        """Set uint16 `out` to out - a @ b mod p on the device."""
        if a.shape[1] != b.shape[0] or out.shape != (a.shape[0], b.shape[1]):
            raise ValueError("compact product shape mismatch")
        if out.size == 0 or a.shape[1] == 0:
            return
        if self._left is None or self._left[0] is not a:
            self._left = (a, self._to_device(a))
        cp = self.device.cp
        acc = self._to_device(out)
        self.device.mm(cp.from_dlpack(self._left[1]), cp.from_dlpack(self._to_device(b)), cp.from_dlpack(acc), 1)
        # Residues below p <= 32,513 fit int16, so the download moves two bytes per entry.
        out[...] = acc.to(self.device.torch.int16).cpu().numpy().view(np.uint16)

    def _insert_compact(self, x: np.ndarray) -> None:
        try:
            super()._insert_compact(x)
        finally:
            self._left = None

    def reduce(self, x: np.ndarray) -> np.ndarray:
        try:
            return super().reduce(x)
        finally:
            self._left = None
