# Native numeric paths and retained-record replay

Every classical producer and every CI runner computes on its CPU's native numeric path: numpy's full
dispatch, the OpenBLAS kernel its `DYNAMIC_ARCH` selects, and the libm variants glibc's ifuncs pick,
AVX-512 included. Native paths round the same computation differently, and `ci/replay_check.py`
compares retained records by `float.hex()`, so byte replay keeps its meaning only between runs on one
measured numeric identity. This design replaces the capped single path with an identity-scoped
contract: exact bytes within an identity, exact decisions and bounded floats across identities.

## Measured facts

- The build host (AMD Ryzen 5 5600X3D, Zen 3, AVX2) selects the OpenBLAS `Haswell` core and numpy
  `X86_V3` with no cap, so its native path equals the capped one. All 36 gates that replay
  runner-image ledger records (`ci/runner_image_records.json`) pass on it with both caps unset.
- Under Intel SDE 10.13.1, the n21 dose-decisions record
  (`results/live/2026-10-27T014354.701394Z/dose-decisions.json`) replays exactly on emulated Emerald
  Rapids, Sapphire Rapids and Ice Lake server with both caps set, and all three agree on one different
  file without them; the OpenBLAS AVX-512 kernel moves 85 fields and numpy's dispatch none
  ([PYTHON.md](../PYTHON.md#emulating-another-cpu-with-intel-sde)).
- With both caps set, the same record fails on AMD EPYC 9V74 (Zen 4) and 9V45 (Zen 5) runners in 95
  fields by about one ulp, and passes on Intel Xeon Platinum 8573C (issue #679). The caps therefore
  never gave Zen 4/5 the build host's path, and SDE, which emulates Intel only, cannot reproduce it.
- Hosted `ubuntu-26.04` runners draw their CPU per job: one nightly audit drew nine AMD EPYC 7763
  (Zen 3, no AVX-512) shards, one Intel 8573C and one AMD 9V45; other runs drew Intel 8370C and AMD 9V74.
- SDE runs about 30 times slower than native (dose decisions 147 s against about 5 s), and its cache
  sizes and core count are the host's.
- Thread count alone moves native bits: the Ascella CZ ensemble's float64 least-squares prediction took four
  different values at OpenBLAS threads 1, 2, 4, 6 and 10 on the build host, up to 1.1e-15 apart
  ([least-squares precision](../evidence/least-squares-precision/README.md)).
- ci/gates.json declares 101 replay roots across 86 gates, of which three gates run `ci/replay_check.py`;
  634 of the 676 ledger records sit in the quantum-experiment case directory.

## Contract

1. Retained bytes stay immutable. The owner ruled on 2026-11-06 that no lane, gate, workflow or ledger
   forces a kernel: `OPENBLAS_CORETYPE` and `NPY_DISABLE_CPU_FEATURES` left `ci/run_gates.py`,
   `ci/pr_checks.sh`, the workflows and the ledger's arithmetic set, and
   `tests/ci/test_native_numeric_path.py` keeps them out. The ledger's 676 digests stay; its records are
   rewritten natively on a CPU whose OpenBLAS selects the Haswell core (the build host, AMD EPYC 7763
   runners), where they reproduce the capped bytes, and a record that a native rewrite does not reproduce
   byte for byte moves to a new file at a new path.
2. A record names its numeric identity: CPU model and flags, numpy dispatch targets, each OpenBLAS
   library and selected core, glibc and libm version, Python build, the loaded arithmetic objects'
   hashes, thread and worker counts, and an operation fingerprint
   (`scripts/numerics_fingerprint.py`). Two runs share an identity when every field matches.
3. Within one identity, a replay compares bytes; a mismatch there is a determinism defect.
4. Across identities, a replay keeps schema, integers, strings, categorical outputs, decisions and
   threshold classifications exact, and compares each float within a per-field absolute, relative or
   ulp bound with explicit rules for NaN, infinities and signed zero.
5. Every decision-bearing field carries its margin from the threshold or branch boundary it decides;
   a bound that reaches the margin fails closed.
6. Each audit reports, per record and identity, the exact, bounded, skipped and stale coverage with
   the last success time; a skip never counts as a pass.
7. A producer may take its computation out of the identity question: when each float it writes is certified as the
   correct rounding of a rigorous enclosure (an arb ball every point of which rounds to that float64) computed from
   its inputs, the record replays byte for byte on every identity that produces the same input bits. The record
   carries digests of those inputs, since float64 libm and BLAS calls still produce them; across identities the
   replay compares the floats within their bound as item 4 requires and reports a moved digest rather than failing
   on it. `tomography_prediction` of `scripts/ascella_cz_ensemble_case.py` writes its floats this way
   ([least-squares precision](../evidence/least-squares-precision/README.md)).
8. Intel SDE serves as a scheduled transfer check for named Intel identities after a real-chip
   comparison has shown agreement, and as a diagnostic; it stays off the pull-request lane, whose
   affected gates run within 15 measured seconds.

## Implemented comparators

`scripts/qet_chain_reference.py --check` applies items 3 to 5 to one float record: bytes on the path that the record's
`environment` names, and the bounds of `scripts/qet_chain_cross_path.py` on any other. The bounds of the
closed form and of the fits are propagated from a correlator error of 1e-14 and a relative tolerance of 1e-9, the other
floats carry fixed tolerances, and
each classified value must clear its band edge by more than its bound. It prints how many
fields each rule covered. [Its prediction](../evidence/qet-chain-reference/prediction-cross-path.md) names the paths that
test the bounds.

The photonic circuit_params of the teleportation rehearsal compare through their realized unitary
(`close_request` of `scripts/qd_teleportation_rehearsal.py`), which is item 4 of the contract for one field family.
`photonic_template` takes `np.angle` of elimination residues and of the entries of each Givens inverse, and two
inputs to that angle are not fixed across identities. A residue on the negative real axis has a rounding-sized
imaginary part whose sign follows the last-ulp result of libm `hypot`: for the arguments (-0.6123724356957945,
0.2041241452319315) glibc 2.43 returns `...028` on an x86-64 Zen 4 core and `...027` on a Xeon Platinum 8573C and on
a Neoverse N1 core, one residue then reads +pi or -pi, and the (alpha, beta) pairs of the later steps move by pi, which
multiplies two modes by -1 on both sides of a beam splitter. A beam splitter at theta = pi has a zero diagonal entry,
so the unitary fixes alpha - beta and leaves alpha + beta free. On the Neoverse N1 core job-03 setting 1 differs from
the retained vector in four blocks, three at theta = pi (one with alpha + beta moved by 0.37 rad, two by pi) and one
pi-gauge block, and `cnot_unitary()` carries 5 negative-signed real zeros there against 12 on Zen 4. hypothesis: those signed zeros
select the np.angle branch of the zero entries; the trace from a signed zero to a chosen branch is not isolated here.
Operator, column and ideal stay bit-identical in every case.

The retained `cases.json` of job-00 to job-03 keep their bytes; a rebuild passes when each setting's parameter vector
realizes the retained vector's unitary within `GAUGE_TOLERANCE` = 1e-12, with no global phase quotiented because the
unitary equals the setting's operator. Every other field keeps the exact comparison of `close`. Measured: the rebuilt
and retained unitaries differ by at most 6e-16 on the Zen 4 and Neoverse N1 hosts. The Zen 4 host rebuilds job-00 with
parameters up to pi from the retained ones; the Neoverse N1 host rebuilds job-00 and job-01 up to 6.28 rad and job-02
and job-03 up to 3.33 rad, and the comparator accepts every one. For parameter x30 of one job-00 setting, a move of
1e-11 moves the unitary by 3e-12, and an unpaired beta shift of pi moves it by 1.15. The plan step
`semantic-comparator` stays open for the float fields of decision records.

## Migration

The plan record [native-numeric-replay](../state/plans/open/native-numeric-replay.json) carries the order,
acceptance and receipts:

- freeze the v1 ledger digest on its recorded arithmetic environment, so removing the caps from the
  gate environment leaves `ci/runner_image_records.py` and gate core-635 working;
- classify every replay root as float-free exact, identity-exact, cross-identity bounded or
  decision-bearing, expanding directories to files and tracing each producer closure;
- extend the numeric-stack probe of `ci/run_gates.py` to the full identity of the contract;
- locate the Zen 4/5 dose divergence with a staged hexadecimal-float trace on identical inputs
  (kept sums, `psi.T @ psi`, covariance sums, block `np.var`, `math.sqrt`, then PCHIP, inverse,
  `einsum` and `chi2.sf`), where the first unequal checkpoint names the operation class;
- build the semantic comparator with mutation tests that move a decision across each boundary;
- benchmark fixed-order arithmetic for the decision-bearing reductions the trace implicates, adopted
  only within its accuracy and wall-time budgets;
- write native baselines with receipts and switch the gate declarations; the removal of
  `OPENBLAS_CORETYPE` and `NPY_DISABLE_CPU_FEATURES` from `ci/run_gates.py`, `ci/pr_checks.sh`, the
  workflows and the ledger landed ahead of the other steps by the owner's ruling of 2026-11-06.

## Falsifiers

The contract fails if a decision or threshold classification changes while every declared float bound
and margin check passes, which shows the comparator omitted a decision dependency, or if two runs
within one declared identity differ in bytes, which shows the identity or order contract is
incomplete. Its cost claim fails if the scheduled identity matrix exceeds the audit's CI budget.

The adversarial review that derived this contract is
[archive/reviews/2026-10-30-native-numeric-replay-review.md](../archive/reviews/2026-10-30-native-numeric-replay-review.md).
