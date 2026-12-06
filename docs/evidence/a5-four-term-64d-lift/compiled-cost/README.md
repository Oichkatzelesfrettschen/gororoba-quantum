# Compiled cost of the folded and unfolded (O, +-O) block circuits (MATH-332, second half)

Exploratory. [predictions.md](predictions.md) was written before any transpile (sha256
f120460f14ba25506c5259a125e17a1d6d380ad661892b32e3507c4e8d6e86c4, 2026-12-06T04:52Z). [fold_cost.py](fold_cost.py) wrote
[result.json](result.json). It imports the 64D record's block construction, uses no random draw and runs no provider
job. The committed run took 8 s on the compute workstation (Qiskit 2.6.2).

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
- **C1 held, as an identity of this realization.** The folded circuit is the unfolded one with two Hadamards added, so
  equal cz counts hold by construction; the record does not synthesize H M H on its own.
- **C2 held.** H M H is not block diagonal on bit 5 for any block, so no selector qubit can be dropped. C2 restates L5
  of the [64D record](../README.md) block by block, so the two count as one line of evidence.
- **C3 held.** One 8 x 8 circuit costs 33 to 59 cz, and the two 4 x 4 circuits of its 32D partners cost 16 to 32
  together. That the two partner circuits reproduce
  the block's levels is a hypothesis suggested by L8 and L9, not checked here.
- **C4 held.** Two transpiles of the same circuit give identical counts.

Folding saves work only when the folded operator splits on the folded bit, and no block of these lifts splits. On these
blocks folding only moves the cost.

## Scope

- The comparison covers B12 and C8 and the lifts (O, +-O), with all-to-all connectivity and one transpiler version. It
  measures no device and makes no claim about post-quantum cryptography.
- The likelier reading of "the same controlled operator" in MATH-332, the bit-5-controlled pair of 4 x 4 blocks of the
  lift (O, 0) on the existing four-qubit circuits, is not compiled here; that case stays open.
- `result.json` comes from the committed `fold_cost.py`, a restructuring of the script that ran first against the
  predictions; the two outputs differ only in the `seconds` field.
- Counts depend on the Qiskit version, so no gate replays this record.
