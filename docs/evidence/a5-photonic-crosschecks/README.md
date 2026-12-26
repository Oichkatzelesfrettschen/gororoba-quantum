# A5 rank witnesses and photonic experiment candidates

This note connects retained Ascella and Belenos records, four exact Cayley–Dickson A5 examples, and the dimension-six manuscript collection. The calculations characterize encoded operators and observed device response. They do not establish that a quantum processor implements a nonassociative algebra, or that a finite hardware run proves a universal theorem. New jobs require their own current provider, cost and execution case.

## Existing photonic evidence

- The [21-pair Ascella character atlas](../../../results/quandela/runs/2026-10-29T221537Z-qpu_ascella-ascella_associator_character-job-01/analysis_report.json) returns 840,000 events across 84 settings. Its mean conditional character contrast is 1.997448, while raw unconditional output fidelity ranges from 89.17% to 99.84%. The conditional contrast excludes other modes: a high contrast alone does not bound the missing mass. The [exact three-qubit twin and falsification boundary](../ascella-sim-twin-falsification/README.md) show that an associative quantum circuit reproduces the encoded sign observable.
- The [Ascella two-photon associator experiment](../../../results/quandela/runs/2026-10-29T192905Z-qpu_ascella-ascella_two_photon_associator-job-00/analysis.json) reports encoded-arm contrast 1.7237 with a reported standard error 0.0101 and an associative-control contrast -0.0064 with reported standard error 0.0107. The interpretation and the quoted errors retain their selected-event and noise-model assumptions. Operator composition itself is associative; the contrast compares two programmed operators derived from the algebraic sign table.
- The [Ascella target-slot job](../../../results/quandela/runs/2026-10-30T165953Z-qpu_ascella-ascella_predecessor-current-schema/results.json) returns all eight iterations and passes the case's circuit and input identity checks. Its [descriptive common and reversal norms](../ascella-predecessor-admission/current-source-qpu.json) are about 0.01099 and 0.01016. No sampling-contract confidence claim or physical predecessor attribution is admitted.
- The [Belenos single-chip teleportation rehearsal](../../../results/quandela/runs/2026-10-26T025336Z-qpu_belenos-teleportation_rehearsal-job-00/results.json) reaches its shot limits with zero accepted three-click events in all six settings. Its verdict is inconclusive; accepted-state fidelity is undefined. The [cross-device design](../../design/ascella-belenos-entanglement-teleportation.md) records that a physical Ascella–Belenos carrier path has not been established.
- The [Belenos packed-mode swap](../../state/research_state_resolved.json) moves 32 encoded blocks between four-mode slots across six jobs. Twenty-six block contrasts exceed 4.5 reported two-sample standard errors, but the preregistered interpretation is mixed. The layouts run about an hour apart without same-layout repeats, so drift and slot effects remain confounded.

The separate 21-pair two-photon hardware atlas job `4c4f0273-6e69-4b52-af92-550a5e4356d8` is [canceled with zero shots](../../../results/quandela/cases/ascella_two_photon_character/job-01/results.json). Its [job-specific cancellation authority](../../../results/quandela/cases/ascella_two_photon_character/job-01/cancellation-authority.json) records the owner's direction. A replacement needs a separate case; the simulator atlas supplies no hardware result.

## A5 coefficient and spectral decomposition

For a doubly pure A5 element `y=(p,q)`, define `z_k=p_k+i q_k`, `u=(z_1,...,z_7)`, `mu=z_8`, `v=(z_9,...,z_15)`, and the complex-bilinear invariants

```
U = u.u,  V = v.v,  W = u.v
Q = U + mu^2 + V,  Delta = U V - W^2,  G = Q^2 - 4 Delta.
```

The [rank-strata record](../a5-zero-divisor-strata/README.md) gives `nullity_R(L_y)=28-2 rank_C(C_z)` and

```
chi_C(lambda) = lambda (lambda^2 + Q)^3
                (lambda^4 + 2 Q lambda^2 + G)^2.
```

The quartic contributes three independent coefficient terms: `1`, `2Q` and `G`. The equalities `Q=G=0` alone do not determine the kernel dimension. The [exact replay](a5_photonic_replay.py) computes multiplication with `cd_core`, checks matrix ranks independently with FLINT and SymPy, and evaluates the invariants; these are four finite witnesses, not a new classification theorem.

| A5 input | Q | Delta | G | Nullity of L_y | Squared singular values and multiplicities |
| --- | ---: | ---: | ---: | ---: | --- |
| `e1 + e9` | 2 | 0 | 4 | 0 | `2` (32) |
| `e1 + e10` | 2 | 1 | 0 | 8 | `0` (8), `2` (16), `4` (8) |
| `e1 + e18` | 0 | 0 | 0 | 12 | `0` (12), `2` (8), `4` (12) |
| `e1 - e10 + e18 + e25` | 0 | 0 | 0 | 16 | `0` (16), `4` (8), `8` (4), `16` (4) |

Both last rows give `chi_C(lambda)=lambda^15`, but the nullity identity gives
`rank_C(C_z)=8` and `6`, respectively. The characteristic polynomial counts
algebraic multiplicity and does not determine the kernel dimension of these
complex skew matrices. Rank minors or equivalent kernel checks retain the
information that the polynomial loses.

The [spectrum replay](spectrum.py) computes the multiplicities from `L_y^T L_y`. For `y=sum_i c_i e_i` and any basis input `e_j`, XOR multiplication sends each coefficient to a distinct output coordinate, so

```
||L_y e_j||^2 = sum_i c_i^2.
```

For an LCU herald implementing `L_y / alpha`, with `alpha=sum_i |c_i|`, every basis input has ideal success probability `sum_i c_i^2 / alpha^2`. In particular, both `e1+e9` (nullity 0) and `e1+e10` (nullity 8) give probability 1/2 on every basis input. A basis-only success survey cannot distinguish these two kernels. Coherent kernel vectors, bright superposition controls and phase-sensitive sign mutations are necessary to test the distinction. This is an ideal operator identity, not a calibrated device prediction.

## A5 computation frontier

The [exceptional-fiber ledger](../a5-exceptional-fibers/README.md) owns the current algebraic status. As of
2026-11-11, E8 degree five has h5=952 at both retained primes, and the Iso, W8 and E8-to-VB full fiber equalities
are established at both primes. E8 degree six is settled at h6 = 1666 on both headers at both primes (A5-335); A5-251 had bounded it by
1526 <= h6 <= 1666. Its 140-dimensional
target space belongs to the [monomial-ladder computation](https://github.com/Oichkatzelesfrettschen/gororoba-quantum/blob/5a8b151c5edeafbd9e6f17fa38610ed5467497b3/docs/evidence/a5-exceptional-fibers/monomial-ladder/README.md).
These finite-field results do not establish characteristic-zero transfer, real attaching maps or a hardware speedup.

## Math-source connection and bounded next cases

The local `openai/math` checkout is at `7ef5c0cc5ca4b0e072b7a050fca09ab24bc6fa3a`. Its dimension-six manuscript claims exclusion of four mutually unbiased bases under a specified binary64 computation, while its [Lean scope](https://github.com/openai/math/blob/7ef5c0cc5ca4b0e072b7a050fca09ab24bc6fa3a/lean/docs/266.md) explicitly states a weaker five-basis bound. The repository already records the three product bases and the relevant [transition-conformance design](../../design/quantum-experiment-conformance.md). The exact replay here independently checks all six pairwise overlap matrices and detects a qutrit-phase mutation; it does not replay or prove the manuscript's upper bound.

The following are design candidates, not approved submissions:

1. **A5 kernel-sensitive encoding.** The [Ascella two-dimensional slice case](../../design/ascella-a5-kernel-slice.md) encodes selected kernel and bright superpositions, plus a sign mutation, in eight optical modes. Its selected actions already occur in embedded A4, as the scope replay below checks. A5 has 32 algebra basis coordinates; this slice does not test full nullity or distinguish A5 from A4. Neither a 12-mode Ascella nor a 24-mode Belenos single-photon encoding directly holds all 32. A full-space compression, multi-photon encoding or five-qubit circuit needs an exact operator map and resource budget.
2. **Target-slot drift discrimination.** Develop the eight-target predecessor-label sequence `A,B,B,A,B,A,A,B`, randomized repetitions, target-sensitive references and a carryover model. The signed contrast cancels constant, linear and quadratic drift in equally spaced observation indices. Provider-supported physical chronology and actual timing remain separate requirements; a changed schedule is a new case.
3. **Atlas acceptance accounting.** Reanalyze the retained 21-pair data with unconditional predicted-mode probability, excluded-mode mass and conditional contrast reported together. Use the same declared denominators and a simultaneous uncertainty policy before comparing settings. Hardware follow-up needs a decision margin and a power and cost calculation rather than selecting the lowest observed-fidelity settings after the fact.
4. **Belenos slot-versus-time control.** Design a balanced, randomized slot-assignment and same-layout reference schedule for the packed-mode swap. Freeze the block-level effect, practical margin, acquisition order evidence and cost before collecting. A successful design needs provider-supported chronology and enough repetition to separate slot assignment from drift; the earlier six-job contrast does not supply that separation.

## Replay

With system Python selected as `PYTHON`, the project TLS setting and the recorded two-worker, single-BLAS-thread limits, run `"$PYTHON" docs/evidence/a5-photonic-crosschecks/a5_photonic_replay.py --check` and `"$PYTHON" docs/evidence/a5-photonic-crosschecks/spectrum.py --check`. The records bind the producer and `cd_core` source digests. The mutation removes the qutrit phase and must fail the exact basis-overlap check.

The [Ascella kernel-slice case](../../design/ascella-a5-kernel-slice.md) retains a [simulator analysis](ascella-simulator-kernel-slice.json) and a [hardware analysis](ascella-hardware-kernel-slice.json). Both jobs return 60,000 events. The six hardware conditional branch fractions are 0.513568, 0.002622, 0.998198, 0.001953, 0.999700 and 0.518652 in request order. The original analyses and raw provider files retain their bytes.

### Scope and denominator successor

The versioned [simulator scope report](ascella-simulator-kernel-scope.json) and
[hardware scope report](ascella-hardware-kernel-scope.json) add exact count fractions and operator checks.
The reusable implementation is [a5_photonic_scope.py](../../../gororoba_quantum/a5_photonic_scope.py), with the
retained-run wrapper [ascella_a5_kernel_scope_analysis.py](../../../scripts/ascella_a5_kernel_scope_analysis.py).

For each setting, let S be success-branch events, F failure-branch events and E all other returned events,
including sentinel modes and invalid occupations. The two reported fractions are S/(S+F) and S/(S+F+E).
The report stores their integer numerators and denominators and an explicit defined flag; zero eligible events
do not produce a fabricated conditional success. These are descriptive fractions of returned events, not
probabilities per emitted photon or confidence bounds under an assumed independent-shot model.

| Setting order | Success events | Eligible events | All returned events | Excluded events | Success per returned event |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1 | 5129 | 9987 | 10000 | 13 | 0.5129 |
| 2 | 26 | 9917 | 10000 | 83 | 0.0026 |
| 3 | 9969 | 9987 | 10000 | 13 | 0.9969 |
| 4 | 19 | 9727 | 10000 | 273 | 0.0019 |
| 5 | 9982 | 9985 | 10000 | 15 | 0.9982 |
| 6 | 5047 | 9731 | 10000 | 269 | 0.5047 |

For all six settings, the wrapper binds the saved 12-mode request and compares its decimal components to the
exact algebraic optical matrix with rational tolerance 1/10^12. It then removes the two-input preparation and
checks every entry of both selected success columns exactly against L_a/2. A same-name operator mutation and
a change in the otherwise unprobed input column are separate negative controls. Thus matching a setting name
or a single prepared column is insufficient.

For a=e1+e10, the inputs e4 and e15 map into outputs e5,e6,e13,e14. All lie in A4, and the complete selected
A4 and A5 actions agree. The other settings also satisfy the exact embedded restriction check. The measurement
therefore establishes the programmed slice contrast, with its declared conditioning, but does not discriminate
A5 from A4 or establish full operator nullity, physical nonassociativity or a computational speedup.

```sh
"$PYTHON" -B -W error scripts/ascella_a5_kernel_scope_analysis.py \
  results/quandela/runs/2026-10-30T190300Z-qpu_ascella-a5-kernel-slice \
  --out docs/evidence/a5-photonic-crosschecks/ascella-hardware-kernel-scope.json --check
"$PYTHON" -B -W error scripts/ascella_a5_kernel_scope_analysis.py \
  results/quandela/runs/2026-10-30T190014Z-sim_ascella-a5-kernel-slice \
  --out docs/evidence/a5-photonic-crosschecks/ascella-simulator-kernel-scope.json --check
```

These two float-free, source-bound records have on-demand replay gates. Bounded
[semantic tests](../../../tests/test_a5_photonic_scope.py) construct their own cases and exercise mutations;
they do not depend on retained jobs or contact a provider. The [exact LCU and filter contracts](../a5-quantum-contracts/README.md)
cover the separate algebraic construction.

The [pooled replay record](pooled-result.json) preserves the [serial replay record](result.json); their scientific fields match while their producer digests identify different implementations. The serial producer remains available in the parent commit.

The [pooled spectrum record](pooled-spectrum-result.json) binds the pooled replay; the [original spectrum record](spectrum-result.json) remains unchanged. The spectra match apart from producer and replay digests.

The [named-source spectrum record](named-source-spectrum-result.json) binds the uniquely named replay module and preserves both earlier spectrum records.
