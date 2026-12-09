# Predictions: random-element defects of the Cayley-Dickson algebras as exact spectral and census quantities

Recorded before the first run of `scripts/cd_random_defect_spectral.py`. A later revision lands in a new section dated
after this one and leaves the text below as written.

## Input

An external audit of the scalar-ZPE manuscripts (2026-12-08; filed in gororoba-documents-private, cited there by
sha256) reports, as its Run C, sample means of three defects on random unit elements of the Cayley-Dickson algebras
A_n of dimension d = 2^n, n = 0 to 8: the norm defect | |ab| - |a||b| | (sample maximum), the associator norm
|(ab)c - a(bc)| and the alternativity defect |a(ab) - (aa)b| (sample means). The audit's script is not available; its
quoted values are 0.44, 0.29, 0.26, 0.13, 0.10 (norm, d = 16 to 256), 1.06, 1.31, 1.37, 1.37, 1.45, 1.42
(associator, d = 8 to 256) and 0.52, 0.74, 0.87, 0.94, 0.97 (alternativity, d = 16 to 256).

## Model

a, b, c are independent and uniform on the unit sphere of R^d, the product is `cd_core.cd_multiply`, `L_a` is left
multiplication and `M_a = L_a^T L_a`.

1. Alternativity. Every Cayley-Dickson algebra is quadratic, a^2 = 2 Re(a) a - |a|^2, and L_conj(a) = L_a^T, so
   a(ab) - (aa)b = (|a|^2 I - M_a) b for every a and b. With tr M_a = d |a|^2 (each basis unit acts as a signed
   permutation), E_b |a(ab) - (aa)b|^2 = (1/d) tr M_a^2 - 1 for unit a. Averaging over the sphere with
   E[a_i a_j a_k a_l] = (d_ij d_kl + d_ik d_jl + d_il d_jk) / (d(d+2)) leaves one term,
   E |alt|^2 = 4 S_d / (d^2 (d + 2)), S_d = sum over 0 < i < j < d of |S+(i, j)|, where S+(i, j) is the +1 eigenspace
   of the diagonal sign (L_i L_j)^2 (docs/notes/singular_sector_dynamics.md).
2. Associator. The basis associator (e_i e_j) e_k - e_i (e_j e_k) is 0 or +-2 e_(i XOR j XOR k), and independence
   leaves E |assoc|^2 = 4 N_d / d^3, N_d the number of ordered basis triples with a nonzero associator,
   N_d = (d - 2)(d - 4)(d + 6) / 2 for d >= 8 (1848 at d = 16: gororoba-math
   docs/archive/reviews/iterated-squares-associator-indices/record.md, the box-kite census of this repository).
3. Norm. |ab|^2 - |a|^2 |b|^2 = b^T (M_a - |a|^2 I) b has mean 0, and for unit a and uniform unit b its second moment
   is 2 tr((M_a - I)^2) / (d (d + 2)), so E (|ab|^2 - 1)^2 = 2 E |alt|^2 / (d + 2).

## Predicted values

| d | E assoc^2 | RMS assoc | E alt^2 | E (abs(ab)^2 - 1)^2 |
|---|---|---|---|---|
| 1, 2, 4 | 0 | 0 | 0 | 0 |
| 8 | 21/16 = 1.312500 | 1.1456 | 0 | 0 |
| 16 | 231/128 = 1.804688 | 1.3434 | 7/24 (S_16 = 336: 42 planes with abs(S+) = 8) | 7/216 |
| 32 | 1.948242 | 1.3958 | from S_32, in (7/24, 1) | 2 E alt^2 / 34 |
| 64 | 1.986694 | 1.4095 | from S_64, in (E alt^2 at 32, 1) | 2 E alt^2 / 66 |
| 128 | 1.996628 | 1.4130 | in (E alt^2 at 64, 1) | |
| 256 | 1.999151 | 1.4139 | in (E alt^2 at 128, 1) | |

Limits: E assoc^2 -> 2 and E alt^2 -> 1 as d grows (the second from abs(S+) -> d/2 on average). The norm defect's
second moment falls like 2/d.

## Controls and falsifiers

- Control: d <= 8 gives an alternativity defect of 0 to rounding on every sample, and d <= 4 gives an associator of 0.
- Control: tr M_a = d for every sampled unit a, and the identity of item 1 holds to rounding on every sample at every d.
- Falsifier: a Monte Carlo mean square more than 4 standard errors from the exact value at any d.
- Falsifier: S_16 differs from 336, or E alt^2 is not monotone increasing in d from 16 to 64.
- Comparison with the audit: by Jensen's inequality a sample mean of a norm sits at or below the RMS, up to sampling
  error. The audit's associator means 1.45 at d = 128 and 1.42 at d = 256 exceed the predicted RMS 1.4130 and 1.4139;
  the record states whether the replay's sampling error covers the excess or a different normalization is needed.
  The audit's alternativity means (0.52 at d = 16) sit below the predicted RMS (0.540 at d = 16).

## Revision before the run (2026-12-09, after the record above and before any execution)

docs/notes/singular_sector_dynamics.md (item 2 of scripts/singular_sector_dynamics.py, checked through D = 32 there)
already gives S_d = (d - 2)(d - 4)(d - 8) / 4 (336 at d = 16), so items 1 and 3 take closed forms:

E |alt|^2 = (d - 2)(d - 4)(d - 8) / (d^2 (d + 2)),   E (|ab|^2 - 1)^2 = 2 (d - 2)(d - 4)(d - 8) / (d^2 (d + 2)^2).

| d | E alt^2 | RMS alt | E (abs(ab)^2 - 1)^2 |
|---|---|---|---|
| 8 | 0.000000 | 0.0000 | 0.000000 |
| 16 | 0.291667 | 0.5401 | 0.032407 |
| 32 | 0.579044 | 0.7609 | 0.034061 |
| 64 | 0.770597 | 0.8778 | 0.023351 |
| 128 | 0.880258 | 0.9382 | 0.013542 |
| 256 | 0.938829 | 0.9689 | 0.007278 |

The interval predictions of the table above are replaced by these values; the falsifiers stand, with S_d checked
against the closed form at every d the run enumerates. The audit's alternativity means 0.52, 0.74, 0.87, 0.94, 0.97
(d = 16 to 256) sit at or just below these RMS values. A further consequence to test: for d >= 16 the two-term bright
sector (M_a = 2 on a subspace, docs/notes/singular_sector_dynamics.md) gives |ab| = sqrt 2 for unit a and b, and the
dark sector gives |ab| = 0, so the supremum of | |ab| - 1 | over unit pairs is at least 1 and the supremum of |ab| is
at least sqrt 2. Whether sqrt 2 is the supremum is open and is probed as an exploratory measurement.

## Prediction for the largest product at d = 64 (2026-12-09, after the first run, before any probe at d = 64)

The first run's exploratory probe (alternating top singular vectors of L_a and R_b, 64 starts of 200 steps) reached
sup |ab| over unit pairs of 1.41421356 at d = 16 and 2.0 at d = 32. Conjecture: sup over unit a, b of |ab| equals
sqrt(d / 8) for every d >= 8 (1 at d = 8 by Hurwitz). Mechanism under test: for unit a with m nonzero coordinates,
|ab| <= sum |a_i| <= sqrt m, and an element whose basis units pairwise commute on a common vector meets the bound;
the conjecture says such a set of size d / 8 exists and no element exceeds it.

Prediction at d = 64: the same probe, with 256 starts, reaches 2 sqrt 2 = 2.82842712 to 1e-8 and never exceeds it.
Falsifiers: any start that ends above 2.82842713 refutes the upper half; a best value below 2.8284 after 256 starts
counts against the lower half (weakly, since the probe is a local ascent).

## Amendment after review (2026-12-09)

The predictions above stand as committed. Review changed how the run tests them, after the first record
(d48a5ab3e) had met every prediction with largest abs(z) 2.11:

- The falsifier "more than 4 standard errors from the exact value" applies to the positive exact values. An exact
  zero (the associator below d = 8, the alternativity and norm defects through d = 8) has a zero standard error, so it
  is tested as a control: a sample mean square of 1e-11 or more refutes it.
- The calendar-date seed 20261209 is replaced by the QRNG value 43800 (index 24 of
  docs/evidence/anu_qrng/draw-2026-11-30T214535Z.json), and every sample chunk, check and probe start draws from its own
  SeedSequence child, so the record does not depend on the worker count. The regenerated record met the same
  predictions (largest abs(z) 1.87; probe values 1.41421356, 2, 2.82842712).
- Each probe start also checks abs(ab) <= sqrt(d/8) + 1e-9, the upper falsifier of the d = 64 prediction.
