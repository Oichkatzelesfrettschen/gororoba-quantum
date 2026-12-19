"""Batched closure insertion for the compact echelon bases of fiber_rank_v17.

`CompactEchelon.insert` reduces rows against the whole basis in `chunk` batches, and each batch is a thin panel
product: 64 rows per tile reach 46 GFLOP/s on 2 BLAS threads where 2,048 rows reach 93 (measured, float64 tiles of
4,096 inner columns). `BatchedEchelon` reduces `reduce_batch` rows against the basis with one tiled product per column
panel, drops the zero residual rows, runs `rref_flint` on the residual only and rebuilds each panel once for the
whole batch. `BatchBuffer` collects candidate rows per block until a batch is full. The row space after `flush_all`
equals the row space of per-chunk insertion; the pivot set of a reduced row echelon form is unique, and the
representatives may differ. Every product tile is checked against the exact-integer bound of
`modular_matmul_exact_bound`, and `check_modulus` limits p to an odd prime below 2^15.

`modular_echelon.py` and `modular_echelon_compact.py` are digest-pinned and stay byte-identical.
"""

from __future__ import annotations

import time

import numpy as np

from modular_echelon import modular_matmul_exact_bound, rref_flint
from modular_echelon_compact import COMPACT_COLS, COMPACT_INNER, CompactEchelon, StorageBackend

DEFAULT_REDUCE_BATCH = 2048
_RELEASED = np.zeros((0, 0), dtype=np.uint16)
# Per entry of a residual matrix handed to flint: the int64 copy (8), the Python list of int objects (8 + 28), the
# entries() list of the reduced matrix (8 + 28) and its int64 array (8); rounded up to 96.
RREF_BYTES_PER_ENTRY = 96


def batched_insert_bytes(block_size: int, batch: int, blocks: int) -> int:
    """Bytes live beyond the compact basis during one batched insert of `batch` rows into a block of `block_size`
    columns.

    Terms: the panel rebuild bound of `insert_panel_bytes` with `batch` rows per insertion and a `batch`-row float64
    tile; the pending uint16 rows of every block (`blocks` x batch x block_size x 2); three uint16 working copies of
    the batch (reduced rows, panel copy, reduction coefficients); and the residual matrix inside `rref_flint`
    (RREF_BYTES_PER_ENTRY per entry)."""
    tiles = 8 * (batch * COMPACT_INNER + COMPACT_INNER * COMPACT_COLS + 3 * batch * COMPACT_COLS)
    panels = 2 * COMPACT_COLS * (3 * block_size + batch) + 4 * block_size * batch
    pending = 2 * blocks * batch * block_size
    copies = 3 * 2 * batch * block_size
    rref = RREF_BYTES_PER_ENTRY * batch * block_size
    return tiles + panels + pending + copies + rref


class BatchedEchelon(CompactEchelon):
    """`CompactEchelon` whose compact insertion reduces and inserts `reduce_batch` rows at a time."""

    def __init__(
        self, ncols: int, p: int, backend: StorageBackend = "compact", reduce_batch: int = DEFAULT_REDUCE_BATCH
    ):
        if reduce_batch < 1:
            raise ValueError("reduce_batch must be at least 1")
        super().__init__(ncols, p, backend)
        self.reduce_batch = reduce_batch
        self.reduce_seconds = 0.0
        self.rref_seconds = 0.0
        self.rebuild_seconds = 0.0
        self.batches = 0
        self.residual_rows = 0

    def insert(self, x: np.ndarray, chunk: int) -> np.ndarray:
        """Insert rows in batches of `reduce_batch`; `chunk` only serves the non-compact backends."""
        if not self.compact:
            return super().insert(x, chunk)
        start = set(self.piv.tolist())
        t0 = time.perf_counter()
        for s in range(0, len(x), self.reduce_batch):
            self._insert_compact(x[s : s + self.reduce_batch])
        self.insert_seconds += time.perf_counter() - t0
        return self.new_indices(start)

    def _subtract_compact_product(self, out: np.ndarray, a: np.ndarray, b: np.ndarray) -> None:
        """Set uint16 `out` to out - a @ b mod p with float64 tiles of `reduce_batch` rows."""
        if a.shape[1] != b.shape[0] or out.shape != (a.shape[0], b.shape[1]):
            raise ValueError("compact product shape mismatch")
        for r0 in range(0, len(out), self.reduce_batch):
            r1 = min(r0 + self.reduce_batch, len(out))
            for c0 in range(0, out.shape[1], COMPACT_COLS):
                c1 = min(c0 + COMPACT_COLS, out.shape[1])
                z = out[r0:r1, c0:c1].astype(np.float64)
                for k0 in range(0, a.shape[1], COMPACT_INNER):
                    k1 = min(k0 + COMPACT_INNER, a.shape[1])
                    if not modular_matmul_exact_bound(k1 - k0, self.p):
                        raise RuntimeError(f"inner tile {k1 - k0} leaves the exact float64 range at p = {self.p}")
                    z = np.mod(
                        z - a[r0:r1, k0:k1].astype(np.float64) @ b[k0:k1, c0:c1].astype(np.float64),
                        self.p,
                    )
                out[r0:r1, c0:c1] = z.astype(np.uint16)

    def _residual_rref(self, y: np.ndarray, free: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Reduced row echelon rows and relative pivot positions of the residual restricted to the nonpivot columns."""
        return rref_flint(y[:, free].astype(np.int64), self.p)

    def _insert_compact(self, x: np.ndarray) -> None:
        t0 = time.perf_counter()
        y = self._reduce_compact(x)
        y = y[np.any(y != 0, axis=1)]
        t1 = time.perf_counter()
        self.reduce_seconds += t1 - t0
        self.batches += 1
        if len(y) == 0:
            return
        self.residual_rows += len(y)
        free = np.concatenate(self._compact_cols) if self._compact_cols else np.zeros(0, dtype=np.int64)
        rows, piv_rel = self._residual_rref(y, free)
        del y
        t2 = time.perf_counter()
        self.rref_seconds += t2 - t1
        rk = len(rows)
        if rk == 0:
            return
        rows = rows.astype(np.uint16)
        q = free[piv_rel]
        pivot_at = {int(pos): i for i, pos in enumerate(piv_rel.tolist())}
        coef = np.zeros((self._nrows, rk), dtype=np.uint16)
        offset = 0
        for part in self._compact_parts:
            for j in range(part.shape[1]):
                slot = pivot_at.get(offset + j)
                if slot is not None and self._nrows:
                    coef[:, slot] = part[:, j]
            offset += part.shape[1]

        # Each old panel is released before its replacement is built, so the basis never exists twice.
        old_cols, old_parts = self._compact_cols, self._compact_parts
        self._compact_cols, self._compact_parts = [], []
        offset = 0
        for index in range(len(old_cols)):
            cols, part = old_cols[index], old_parts[index]
            old_parts[index] = _RELEASED
            keep = np.array([offset + j not in pivot_at for j in range(len(cols))], dtype=bool)
            kept_cols = cols[keep]
            new_rows = rows[:, offset : offset + len(cols)][:, keep]
            grown = np.empty((self._nrows + rk, len(kept_cols)), dtype=np.uint16)
            if self._nrows:
                grown[: self._nrows] = part[:, keep]
                self._subtract_compact_product(grown[: self._nrows], coef, new_rows)
            grown[self._nrows :] = new_rows
            del part
            if len(kept_cols):
                self._compact_cols.append(kept_cols)
                self._compact_parts.append(grown)
            offset += len(cols)
        self._nrows += rk
        self.piv = np.concatenate([self.piv, q.astype(np.int64)])
        self.rebuild_seconds += time.perf_counter() - t2


class BatchBuffer:
    """Candidate rows collected per block and inserted once `batch` rows are pending."""

    def __init__(self, bases: dict[int, CompactEchelon], p: int, batch: int, chunk: int):
        self.bases, self.p, self.batch, self.chunk = bases, p, batch, chunk
        self.pending: dict[int, list[np.ndarray]] = {b: [] for b in bases}
        self.count = dict.fromkeys(bases, 0)

    def add(self, block: int, x: np.ndarray) -> None:
        """Queue the nonzero rows of x (any integer or float residues) for `block`; flush a full batch."""
        x = x[np.any(x != 0, axis=1)]
        if not len(x):
            return
        self.pending[block].append(np.mod(x, self.p).astype(np.uint16))
        self.count[block] += len(x)
        if self.count[block] >= self.batch:
            self.flush(block)

    def flush(self, block: int) -> None:
        if not self.pending[block]:
            return
        rows = np.concatenate(self.pending[block])
        self.pending[block], self.count[block] = [], 0
        self.bases[block].insert(rows, self.chunk)

    def flush_all(self) -> None:
        for block in self.bases:
            self.flush(block)
