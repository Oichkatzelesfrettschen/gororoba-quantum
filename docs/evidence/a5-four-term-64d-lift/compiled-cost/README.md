# Compiled cost of the folded and unfolded (O, +-O) block circuits (MATH-332, second half)

Exploratory. [predictions.md](predictions.md) was written before any transpile (sha256
f120460f14ba25506c5259a125e17a1d6d380ad661892b32e3507c4e8d6e86c4, 2026-12-06T04:52Z). [fold_cost.py](fold_cost.py) wrote
[result.json](result.json). It imports the 64D record's block construction, uses no random draw and runs no provider
job. The run took 8 s on the compute workstation (Qiskit 2.6.2).

## Setting

The toy cases are the four-term block circuits of `gororoba_quantum/pathion_four_term_block.py`, built the same way for
each 8 x 8 block M of the lifts (O, O) and (O, -O): three data qubits, three selector qubits, one diagonal of signs,
and three CX. The selector-zero branch carries M psi / 8. On index bit 5 the fold F is sqrt(2) times a Hadamard, so the
folded operator H M H is the same circuit with H on the bit-5 data qubit before and after. Cost is the transpiled count
of cz, total gates and depth, over basis {cz, rz, sx, x} at optimization level 3. With no coupling map, the transpiler
runs no layout or routing pass and so needs no seed.

## Outcome (32 blocks: B12 and C8, both lifts, eight cosets each)

- **C0 held.** Each selector-zero branch equals M / 8 (unfolded) or H M H / 8 (folded). Each transpiled circuit equals
  its source operator to 1e-9, global phase included.
- **C1 held.** The folded circuit has exactly the unfolded circuit's cz count on every block, so folding moves the cost
  and saves no entangling gate.
- **C2 held.** H M H is not block diagonal on bit 5 for any block, so no selector qubit can be dropped. This is the
  block form of L5 in the [64D record](../README.md).
- **C3 held.** One 8 x 8 circuit costs 33 to 59 cz, and the two 4 x 4 circuits of its
  32D partners cost 16 to 32 together. With the doubled spectrum (L8) and the shared
  kernel (L9), running the two partner circuits reproduces the block's levels at lower cost.
- **C4 held.** Two transpiles of the same circuit give identical counts.

Folding saves work only when the folded operator splits on the folded bit, and no block of these lifts splits. On these
toy cases folding only moves the cost.

## Scope

- The comparison covers B12 and C8 and the lifts (O, +-O), with all-to-all connectivity and one transpiler version. It
  measures no device and makes no claim about post-quantum cryptography.
- Counts depend on the Qiskit version, so no gate replays this record.
