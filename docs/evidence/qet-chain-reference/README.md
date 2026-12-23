# QET chain reference: free-fermion energy teleportation against distance

`scripts/qet_chain_reference.py` computes the energy that Alice's measurement injects (E_A) and the energy that
Bob's rotation removes (E_B) on an open transverse-field Ising chain, exactly in the free-fermion picture, and checks
the result against dense exact diagonalization. [`prediction.md`](prediction.md) and
[`prediction-addendum.md`](prediction-addendum.md) record the predicted decay laws and were committed before the commits
that retain the results (git orders commits, not executions); [`record.json`](record.json) holds the retained numbers. This page reports each observed value beside its
prediction and states every deviation as a finding. The deviations are in "Findings against the predictions".

## Model and protocol

H = -h sum_n Z_n + 2k sum_n X_n X_{n+1} + c_N on N sites, with c_N placing the ground energy at zero. The chain is the
transverse-field Ising chain with coupling J = 2k, critical at g = h/(2k) = 1. N = 2 is the model of
`scripts/qet_two_qubit_reference.py`. Alice measures X_a (outcome mu = +-1, probability 1/2 each) and Bob applies
exp(-i phi_mu Y_b / 2) with the angle that minimizes the energy. All records use h = 1 and the three phases
g = 2 (paramagnet, k = 0.25), g = 1 (critical, k = 0.5) and g = 1/2 (ordered, k = 1).

## Method (derived, then cross-checked)

- The ground state of the chain is Gaussian in the Jordan-Wigner Majorana operators. A Pauli string maps to a signed
  Majorana monomial whose expectation is a Pfaffian of the matching block of the covariance (Wick's theorem). The
  lowest mode of the ordered phase is numerically zero from N = 56 on (singular value 0.0 in float64). Its
  orientation fixes the parity prod_n Z_n of the state, so a parity check flips the pair when the SVD returns the
  reversed orientation. The SVD returned the correct orientation for all three phases at N = 64 (the
  `orientation_corrected_at_n64` entry of the record's `environment` block is false for each; the block depends on
  the LAPACK build, and `--check` compares it on the numeric path that wrote it alone). A probe over N = 16 to 96, not retained, found the same. A control forces
  the reversed orientation, read from the parity of the returned factors, whichever orientation the library returned,
  to exercise the branch.
- E_A, the branch energies and the total energy after the protocol come from Pauli sums evaluated through the
  Pfaffian, with no use of the closed forms below.
- Closed forms (hand derivation, listed in the module docstring): E_A = h <Z_a>; C_b = -<K_b>; A_ab = h <Y_a Y_b>;
  E_B = sqrt(C_b^2 + A_ab^2) - C_b = A_ab^2 / (sqrt(C_b^2 + A_ab^2) + C_b). The right-hand form keeps its relative
  precision at small A_ab, where the difference E_A - (energy after) falls into rounding noise near 1e-14. The
  fits use that form.
- Dense exact diagonalization acts on state vectors: project with (1 + mu X_a)/2, rotate site b, apply H, and
  minimize over the angle numerically. Full-space `eigh` serves N = 12 and one `eigh` per parity sector serves
  N = 14. The two paths share the model parameters (`H_FIELD` and `coupling(g)`), the Pauli letters, the rotation
  exp(-i phi Y_b / 2), the three-point sampling of a branch energy at phi = 0, pi/2 and pi that yields C_b and A_ab, and
  the free-fermion angles, which the dense side takes for its total-energy comparison alone. The dense side computes
  independently the ground state (`eigh` against the Gaussian covariance), the projector and the rotation as
  operations on amplitudes (against products of Pauli sums), the energy as a sum over amplitude bit flips, Bob's
  optimal angle and E_B by numerical minimization, the wrong-sign rise at the negated angles of its own optimum, and
  the no-communication extraction. A fault in a shared piece passes both paths. The N = 2 comparison with
  `qet_two_qubit_reference.py`, which builds its own matrices and applies the protocol to density matrices, checks the
  Hamiltonian terms, the rotation and the sampling at two sites against code outside both paths; `coupling(g)`, the
  definition g = h / (2k), has no such check.

## Verification

The runs below executed on the workstation through the repository's pinned interpreter.

| Check | Result (record values) |
|---|---|
| Free fermions against dense ED at N = 12 (full space) and N = 14 (parity sectors), every ordered pair (132 and 182 per phase), three phases | largest differences: E_A 4.93e-14, total energy 4.92e-14, E_B 7.68e-14, C_b 3.02e-14, A_ab 3.64e-14, constant 1.07e-14; limit 1e-10 |
| N = 2 against `qet_two_qubit_reference.py` closed forms, five k values, both site orders | largest difference 2.22e-15; limit 1e-12 |
| k = 0, N = 8 | E_B = 0, E_A = h for every pair |
| Passivity E_A - E_B at N = 64, all 4032 ordered pairs per phase | minimum 0.2585; limit above zero |
| Wrong-sign mutant (angle +mu phi) at N = 64 | raises the total energy above E_A by E_B (1 + 2 C_b / s), more than E_B, for every pair with E_B above 1e-8 (the numeric test; the closed form matches the computed rise to 1e-13 for every pair, and E_B (1 + 2 C_b / s) > 0 follows from E_B > 0); the dense side agrees |
| No-communication extraction (one angle for both outcomes) | maximum -0.3201, never above zero |
| Identities at N = 64, every pair | A_ab = h <Y_a Y_b> to 2.24e-15; E_B closed form to 2.66e-14; branch energies are sinusoids in the angle to 1.78e-15 |

`--self-test` runs thirteen paired controls, each with a property that holds on the record's input and a planted fault on
which it fails: Pfaffian pivot sign, Majorana anticommutation signs, dense operator coupling, covariance of the
ground state against the highest state, free fermions against dense ED at N = 6, A_ab and E_A against correlators,
C_b against the terms at the site, orientation of an unresolved lowest mode, the N = 2 constant, passivity, feedback
sign, no-communication extraction and the product state. `tests/scripts/test_qet_chain_reference.py` applies eleven
edits to the script source (Pfaffian pivot sign, feedback angle sign, ground-energy offset, A_ab sign, C_b sign, hopping
and field coefficients of M, disabled orientation correction, two Majorana inversion counts, a Majorana i-power) and
requires the self-test to raise ValueError for each, which the command reports as exit 1. Two further edits (removing
a guard that never fires, and dropping the largest right index of an inversion count) changed no behavior in a scratch
run and are not part of the test.

## Result: E_B against distance at N = 64 (bulk sites)

Pairs sit at a = N/2 - 1 - (d - 1)//2, b = a + d. E_B in units of h, from the closed form; entries with
|A_ab| below the 1e-10 noise cut are not fitted and not listed. A_ab alternates in sign with d in all three phases.

| d | paramagnet (g = 2) | critical (g = 1) | ordered (g = 1/2) |
|---|---|---|---|
| 1 | 2.107e-2 | 1.268e-2 | 1.402e-4 |
| 2 | 3.098e-4 | 3.934e-4 | 1.467e-7 |
| 4 | 1.784e-6 | 1.817e-5 | 1.150e-11 |
| 6 | 2.994e-8 | 3.280e-6 | 4.462e-15 |
| 8 | 7.513e-10 | 1.011e-6 | 3.330e-18 |
| 10 | 2.334e-11 | 4.152e-7 | 3.571e-21 |
| 14 | 3.210e-14 | 1.132e-7 | below floor |
| 20 | 2.619e-18 | 3.010e-8 | below floor |
| 28 | below floor | 8.896e-9 | below floor |

| Phase | Fit window | Model | Observed | Predicted |
|---|---|---|---|---|
| paramagnet | d = 6 to 20 (15 points) | ln E_B = c - kappa d - p ln d | kappa = 1.377, p = 3.22, rms 1.4e-3 | kappa = 2 ln 2 = 1.386, band [1.18, 1.59] |
| ordered | d = 4 to 12; the noise cut keeps the 7 points d = 4 to 10 | same | kappa = 2.797, p = 5.58, rms 5.6e-4 | kappa = 4 ln 2 = 2.773, band [2.36, 3.19] |
| critical | d = 4 to 14 (11 points) | ln E_B = c - beta ln d | beta = 4.046, rms 2.8e-2 | beta = 9/2, band [4.0, 5.0] |
| critical | d = 4 to 14 | ln \|<Y_a Y_b>\| = c - beta_Y ln d | beta_Y = 2.023 | 9/4, band [2.0, 2.5] |

The ordered phase keeps |<X_a X_b>| = 0.930605 (m^2 = (1 - g^2)^(1/4) = 0.930605) for 6 <= d <= 28 while E_B falls
from 1.15e-11 at d = 4 to 4.82e-24 at d = 12. The extractable energy follows the
connected <Y_a Y_b>, which decays with the gap, and not the long-range order of the measured operator.

## Result: critical exponent against chain length

Pair family a = N/2 - 1 - (d - 1)//2, b = a + d for d = 1 to 28, centered on the chain. Fits of ln E_B on ln d.

| N | E_B exponent, d = 4 to 14 | E_B exponent, d = 10 to 28 | \|YY\| exponent, d = 4 to 14 | E_B over YY exponent | evidence |
|---|---|---|---|---|---|
| 64 | 4.046 | 3.716 | 2.023 | 1.9999 | seen in the exploratory run that the addendum reports |
| 96 | 4.179 | 3.873 | 2.090 | 2.0000 | seen in the exploratory run that the addendum reports |
| 128 | 4.255 | 3.990 | 2.127 | 2.0000 | fresh: predicted in the addendum, committed before the commits that retain the results |
| 192 | 4.336 | 4.133 | 2.168 | 2.0000 | fresh: predicted in the addendum, committed before the commits that retain the results |
| 256 | 4.380 | 4.214 | 2.190 | 2.0000 | fresh: predicted in the addendum, committed before the commits that retain the results |

E_B and the correlator carry the same decay law: the ratio of their fitted exponents is 2 to within 1e-4 at every
length, as E_B = A_ab^2 / (2 C_b) predicts for a nearly constant C_b (C_b changes by under 0.2 percent across d = 1 to 28). A = h <Y_a Y_b> holds to 1e-15 on the curve pairs of every critical length (largest 9.99e-16), so the connected <Z Z> alternative named in `prediction.md` is excluded
structurally, not by the exponent alone. Both exponents rise with N toward 9/2 and 9/4.

Exploratory, not retained in `record.json` (one run, same script): N = 512 gives 4.448 (d = 4 to 14), 4.350 (d = 10 to 28)
and 2.224 for the correlator; N = 1024 gives 4.483, 4.425 and 2.242. The window gap closes with N. This is the
evidence that the infinite-chain exponent is 9/2 and that the shortfall at N <= 256 is finite size, with
uncertainty set by one run per length. A retained run at N = 512 and 1024 would carry that claim into the record (open-work item (c) of
[vacuum_field_run_opportunities.md](../../notes/vacuum_field_run_opportunities.md#open-work)).

## Findings against the predictions

Each row is a count against the text of the prediction files; "observed" values come from `record.json`.

| Prediction | Observed | Verdict |
|---|---|---|
| Free fermions agree with dense ED to 1e-10 at N = 12, 14 | 7.7e-14 at most | holds |
| Controls (N = 2, k = 0, wrong sign, no communication, passivity) | all hold, tables above | holds |
| Paramagnet kappa in [1.18, 1.59] | 1.377 | holds; the decay-ratio structure was seen in the exploratory run, so this test is confirmatory |
| Ordered kappa in [2.36, 3.19] and about twice the paramagnet value | 2.797; ratio to the paramagnet 2.03 | holds; confirmatory for the same reason |
| Critical beta in [4.0, 5.0]; beta_Y in [2.0, 2.5] at N = 64 | 4.046; 2.023 | holds, near the lower edges |
| N = 96 exponent within 0.2 of N = 64 | +0.133 | holds |
| Ordered <X_a X_b> within 0.02 of 0.9306 for 6 <= d <= 28 | magnitude 0.930605 to 0.930605; signed values run from -0.9306 to +0.9306 | fails as written (finding 1) |
| Ordered E_B falls by at least 1e3 from d = 4 to d = 12 | factor 2.4e+12 | holds |
| Addendum 1: window d = 4 to 14 exponent rises at every step of N = 64, 96, 128, 192, 256 and reaches 4.25 to 4.60 at N = 256 | 4.046, 4.179, 4.255, 4.336, 4.380 | holds |
| Addendum 2: window d = 10 to 28 exponent at N = 256 in [4.35, 4.65] | 4.214 | fails (finding 2) |
| Addendum 3: |<Y_a Y_b>| exponent, d = 4 to 14, N = 256 in [2.10, 2.35] | 2.190 | holds |

1. Signed plateau. The ordered phase has <X_a X_b> = (-1)^d m^2, because +2k X X orders the chain antiferromagnetically
   in the X basis. The prediction states the plateau without the sign. The literal test fails; the magnitude passes to
   3e-7. The addendum's phrase "antiferromagnetic in the Z basis" carries the same slip and reads "X basis".
2. Long-window exponent. The addendum expected the window d = 10 to 28 to sit closer to 9/2 than d = 4 to 14, on the
   argument that lattice corrections weigh less at long distance. The record shows the opposite order at every length
   from N = 64 to 256 (gap 0.33, 0.31, 0.27, 0.20, 0.17). The dominant correction at these sizes is finite size, which
   grows with d/N, and the exploratory N = 512 and 1024 values follow the same pattern with a shrinking gap. The
   addendum's reasoning is refuted; its first and third predictions, which do not depend on it, hold.
3. Method change before the final record. The exploratory run computed E_B as E_A minus the energy after the
   protocol, a difference with a floor near 1e-14, and its gapped-phase fits at that floor returned negative kappa.
   The addendum records the switch to the algebraically identical closed form and was committed before the commits that
   retain the final record. Windows, noise cut and bands stayed as committed.

## Reproduce

```sh
"$PYTHON" -B -W error scripts/qet_chain_reference.py --self-test
"$PYTHON" -B -W error scripts/qet_chain_reference.py --check docs/evidence/qet-chain-reference/record.json
```

`--out` writes the record; `--check` recomputes it. On the numeric path that the record's `environment` names, `--check`
compares the orientation flags of that key and the bytes of the rest. On any other path it applies the per-field bounds of
`scripts/qet_chain_cross_path.py` and prints how many fields each rule covered (item 4 of the contract in
[native-numeric-replay.md](../../design/native-numeric-replay.md)). The
retained record was built at the default worker count and reproduced byte for byte by `--check` at `GOROROBA_WORKERS=3`, with one BLAS thread. Values keep 10 significant
digits. The module uses no random draw. The record stores the sha256 of the script that wrote it.

The last bits of an SVD or an eigensolve follow the BLAS thread count: between one and 32 BLAS threads the bytes of the
N = 192 ordered-phase covariance and of the N = 12 dense ground vector differ (measured on the workstation). The script
holds every BLAS library threadpoolctl can see at one thread (Apple Accelerate, behind the macOS numpy wheels, is outside its reach: an empty list passes on macOS alone and stops the run elsewhere), in the parent and inside each pool item, so
`--out` and `--check` give the same bytes whatever `OPENBLAS_NUM_THREADS` the caller exports, and the `environment`
block of the record names the numeric path it was written on: the numpy dispatch targets, each BLAS library with its
kernel core and thread count, and the kernel caps. A `--check` takes about 240 s on one worker and 133 s at 32 workers
(measured on the workstation). Two gates run the script: `core-self-test-09` runs `--self-test` with the other
self-tests of its group, and `core-record-check-09` runs `--check` alone, because its cost exceeds the 27 s bound
of the other record-check groups. `core-record-check-09` lists the record under `replays`, and
`ci/runner_image_records.json` binds it to the runner image, so a pin or image change rewrites it through
`ci/runner_image_rebind.sh`.

## Cross-path runs

[prediction-cross-path.md](prediction-cross-path.md) was committed before runs P1 to P4. The records of the runs are not
retained, so Git shows the order of the two commits alone. All ran on one Zen 4 CPU, with
the kernel forced by hand for every run but P4. "Moved" counts the float fields whose recorded digits differ from the
record's, of 1940 fields under a bound and 136 rounding residuals; the comparison also clears 71 decisions and the
minimum pair
of each of the 8 summaries in both records. The predicted runs passed the rule as committed with the prediction. Review
then tightened it: 47 model and band inputs and the two product-state values became exact, the minimum pair of
both records is checked against the pairs and the minimum of the recomputed one, and the ratio of the two critical
exponents clears its band.
The table states the result under the tightened rule, applied to the saved records of the same runs.

| Run | OpenBLAS core | numpy targets | Moved | Result |
|---|---|---|---|---|
| P1 | Sandybridge | native | 440 | passes every rule, as predicted |
| P2 | Nehalem | native | 440 | passes every rule, as predicted |
| P3 | Nehalem | X86_V3, X86_V4 and AVX512_ICL disabled | 440 | passes, and returns P2's values in every field |
| P4, control | SkylakeX (native) | native | 0 | matches byte for byte, as predicted |
| not predicted | Katmai (requested as Prescott) | native | 444 | passes every rule |
| read before the bounds were set | Haswell | native | 445 | passes every rule |

The prediction says that every bound follows from the correlator error of 1e-14. That holds for the correlators alone.
The bounds of the closed form and of the fits come from that error and from the relative tolerance of 1e-9 for values at
ten digits; the relative term gives more than 99 % of the bound of each critical E_B exponent. Energies, dense wrong-sign minima
and residuals carry fixed tolerances, which the module docstring names. P1 and P2 differ from each other in 212 fields, so they are two tests of the bounds. P3 is no third test: on
this CPU the disabled dispatch targets move no field of this record. The Haswell row is a rerun with native targets. It
returns, in every field, the values of the run read first, whose numpy target was X86_V3, and those of an AVX2 host that
takes the Haswell core natively. Its 445 moved floats and the two sites of one minimum pair are the 447 changed fields of
"Limits". The predicted runs used one
CPU, libm and library builds, so a machine with another libm or another OpenBLAS build stays untested.

## Consumers

[Experiment 4 of the falsification note](../../notes/topics/pais-claims-falsification.md#falsification-experiments)
reads the decay laws above as the exact reference for a hardware distance scan, and the
[open-work list](../../notes/vacuum_field_run_opportunities.md#open-work) holds the scan and the retained records at
N = 512 and 1024 as items (a) and (c).

## Limits

- The records are float64. Free-fermion values at |A_ab| below 1e-10 sit near the Pfaffian cancellation floor and are
  excluded from fits.
- Dense agreement reaches N = 14. Larger sizes rest on the identities above, which hold to 2.24e-15 (A against <Y Y>) and 5.06e-14 (E_B against its closed form) over every pair at N = 64 and
  every curve pair at the critical lengths, and on the N = 2 and k = 0 controls.
- The protocol paper (Hotta, arXiv:0803.0348) was not available in the local cache. Every equation here is derived in
  the module docstring and checked by dense ED; none is quoted from the paper.
- The bytes follow the CPU's numeric path. The record was written on a Zen 4 CPU with the OpenBLAS SkylakeX core and
  numpy's X86_V3, X86_V4 and AVX512_ICL targets (its `environment` block names them), and a write in the runner image
  on that CPU reproduces it byte for byte. Its byte replay holds on a CPU that takes the same path, as `ci/AGENTS.md`
  states for a record from a Zen 4 runner with AVX-512 dispatch. One run forced by hand to the Haswell core and
  numpy's X86_V3 target (exploratory: the repository's native-path rule keeps both caps out of every record writer)
  changed 447 fields outside `environment` and `sources`, in the critical-length curves, the dense agreement table, the
  three phases, the two-qubit controls and the prediction checks. The changes are the values at the 1e-14 floor, the
  dense angle differences (at most 7e-8), the dense wrong-sign rise (at most 5.4e-11), the fitted parameters (at most
  1.5e-7) and the pair that attains the ordered-phase passivity minimum, (30, 31)
  against (29, 30), whose margins agree to rounding deep in the ordered chain.
  `core-record-check-09` on a Haswell-core CPU, the AVX2 build host included, therefore compares within bounds: each
  float stays within the bound of its field, each input, string, decision and integer stays equal, the two sites of a tied
  minimum aside, and each classified value clears its band edge by more than its bound. That pass is weaker than a byte
  match: it leaves uncompared the digits of 136 rounding residuals, six orientation flags and the three flags of the
  `environment` block. The bounds were set after
  the Haswell run was read, so [prediction-cross-path.md](prediction-cross-path.md) tests them on paths that no run had
  read; "Cross-path runs" above reports them.
- Fits at N = 512 and 1024 are exploratory.
