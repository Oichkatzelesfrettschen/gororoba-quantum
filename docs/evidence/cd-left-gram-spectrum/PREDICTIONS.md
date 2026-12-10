# Predictions: the Gram spectrum of Cayley-Dickson left multiplication

Committed before the first run of `scripts/cd_left_gram_spectrum.py`. Notation: A_n is the Cayley-Dickson algebra of
dimension d = 2^n under `cd_core.cd_sign`, L_i is left multiplication by the basis unit e_i, L_a = sum a_i L_i, and
M_a = L_a^T L_a. S+(i, j) is the set of basis indices k at which the diagonal sign of (L_i L_j)^2 is +1, and
S(d) = sum over 0 < i < j < d of abs(S+(i, j)) = (d-2)(d-4)(d-8)/4 for d >= 8
([cd-random-defect-spectral](../cd-random-defect-spectral/README.md)). The normalized moments are
m_k(d) = (1/d) E tr M_a^k for a uniform on the unit sphere.

## Exact structure (derived; each holds at every d or fails at a named d)

**T1. Two-blade spectra.** For 0 < i < j < d and s = +1 or -1, a = (e_i + s e_j)/sqrt 2 gives
M_a = I + s (P + P^T)/2 with P = L_i^T L_j. P is a signed permutation that pairs k with k ^ i ^ j, so on each pair it is
[[0, x], [y, 0]] with x, y = +-1: a pair with x y = -1 gives eigenvalue 1 twice, and a pair with x y = +1 gives
eigenvalues 0 and 2. Since tr P^2 = 2 abs(S+(i, j)) - d, the prediction is spectrum {0^r, 1^(d - 2r), 2^r} with
r = abs(S+(i, j))/2, the same for both signs s.

- Consequence: the two-blade nullities sum to S(d)/2: sum over 0 < i < j < d of null(e_i + e_j) = (d-2)(d-4)(d-8)/8 =
  168, 2520, 26040, 234360, 1984248 at d = 16, 32, 64, 128, 256 (0 at d <= 8).
- Consequence: E abs(a(ab) - (aa)b)^2 = 8 sum_{i<j} null(e_i + e_j) / (d^2 (d + 2)); the alternativity moment of a
  random element counts the two-blade zero divisors.
- At d = 16: exactly 42 pairs have r > 0, each with r = 4, giving the 84 sedenion assessor diagonals; the other 63
  pairs have r = 0.
- At d = 32: null(e_1 + e_10) = 8 (the A_5 scalar orbit point of rank 24).
- Falsifier: any two-blade spectrum outside this form, a sign s whose spectrum differs, or a sum that misses S(d)/2.

**T2. Normality and pairing.** L_a = a_0 I + A with A^T = -A, since L_0 = I and L_i^T = -L_i for i > 0. So L_a is
normal, M_a = a_0^2 I - A^2, and every eigenvalue of M_a has even multiplicity for every a and every d >= 2.
Falsifier: a sampled M_a with sorted eigenvalues lambda_(2k) and lambda_(2k+1) more than 1e-9 apart.

**T3. Clifford regime.** For d <= 8, M_a = abs(a)^2 I (Hurwitz), so m_k = 1 for every k. Falsifier: m_k != 1 at d <= 8.

**T4. d = 16 symmetry (hypothesis).** For every unit a in A_4, the spectrum of M_a is symmetric under lambda -> 2 - lambda
on [0, 2], so m_3(16) = 1 + 3 (m_2(16) - 1) = 15/8 and E tr M_a^3 = 30. The red-team derivation
E tr M_a^3 = d + 12 S(d)/(d (d + 2)) - 6 T(d)/(d (d + 2)(d + 4)) with T(16) = 0 gives the same value; that agreement
is two lines of support, one of them unchecked. Falsifier: exact m_3(16) != 15/8, or one sampled spectrum at d = 16
with abs(sum (lambda - 1)^3) > 1e-9.

## The free limit (conjecture)

Mechanism: the L_i are complex structures (L_i^2 = -I, L_i^T = -L_i). For d <= 8 they anticommute (a Clifford
system), which forces M_a = I. As d grows, the conjecture holds that they become asymptotically free. Then
iA = sum a_i (i L_i) is a free sum of symmetric involutions with weights of order d^(-1/2). By the free central limit
theorem its spectrum tends to the semicircle on [-2, 2], and M_a = a_0^2 - A^2 tends to its square, the
Marchenko-Pastur law of ratio 1: density sqrt(x (4 - x))/(2 pi x) on [0, 4], moments the Catalan numbers 1, 2, 5, 14.

Control that can fail: the untwisted group algebra of (Z/2)^n (every sign +1) has commuting symmetric L_i, and the
Walsh transform diagonalizes L_a. Its eigenvalues are d u_chi^2 with u uniform on the sphere, so exactly
m_2 = 3d/(d+2), m_3 = 15 d^2/((d+2)(d+4)), m_4 = 105 d^3/((d+2)(d+4)(d+6)): a chi-square law with one degree of
freedom, not Marchenko-Pastur.

Predictions:

- **F1.** The exact m_3(d) from the sixth moment of the sphere, enumerated over the 15 pairings, increases from 1 at
  d = 8, stays below 5, and matches the Monte Carlo mean at four standard errors at each d enumerated.
- **F2.** Sampled at d = 1024: m_3 in [4.7, 5.1], m_4 in [12.8, 14.2], mean lambda_max in [3.8, 4.2], and the
  Kolmogorov distance of the pooled spectrum to Marchenko-Pastur below 0.02.
- **F3.** The group-algebra control matches its exact m_2, m_3 and m_4 at four standard errors at every d, and at
  d = 1024 lies at Kolmogorov distance above 0.1 from Marchenko-Pastur and below 0.02 from its chi-square law.
- Falsifiers: m_3 or m_4 at d = 1024 outside its interval; lambda_max at d = 1024 above 4.2 on average; a control
  that misses its exact moments (which would discredit the sampler, not the conjecture).

## Staging

Stage 1 enumerates m_3 exactly at d = 2 to 128. A closed form fitted to those values will predict m_3(256), and that
prediction is committed here before stage 2 computes it.

## Stage two: m_3 at d = 256 (2026-12-09, after stage one, before stage two)

Stage one enumerated the Gaussian sixth moment G(d) = d (d + 2)(d + 4) E tr M_a^3 exactly: 15, 96, 768, 7680, 172800,
3753216, 70879488, 1233588480 at d = 1 to 128 (m_3 = 1 through d = 8, 15/8 at d = 16, as T3 and T4 predicted). The
polynomial through d = 2 to 64 has degree 4, not 5:

G(d) = 5 d^4 - 54 d^3 + 288 d^2 - 480 d + 256,

and it reproduces d = 128 and d = 1, neither in the fit. So m_3 = G(d)/(d^2 (d + 2)(d + 4)), with
5 - m_3 = 4 (21 d^3 - 62 d^2 + 120 d - 64)/(d^2 (d + 2)(d + 4)) > 0, and the free cumulants factor:

- r_2 = m_2 - 1 = (d-2)(d-4)(d-8)/(d^2 (d+2)),
- r_3 = m_3 - 3 m_2 + 2 = (d-2)(d-4)(d-8)(d-16)/(d^2 (d+2)(d+4)).

Both tend to 1, the free cumulants of Marchenko-Pastur of ratio 1, and r_3 vanishes at d = 16 (T4).

Prediction: G(256) = 20587618560, m_3(256) = 5361359/1144832 = 4.68309673. Falsifier: any other value.

## Stage three: the fourth moment (2026-12-09, before any fourth-moment computation)

Hypothesis H4, read off the pattern of r_2 and r_3 with no fitted parameter: for k >= 2 the k-th free cumulant is
r_k(d) = prod_(j=1..k+1) (d - 2^j) / (d^2 prod_(m=1..k-1) (d + 2m)), so
r_4 = (d-2)(d-4)(d-8)(d-16)(d-32)/(d^2 (d+2)(d+4)(d+6)). With r_1 = 1 the moment-cumulant relation over non-crossing
partitions, m_4 = r_4 + 4 r_3 + 2 r_2^2 + 6 r_2 + 1, gives:

| d | predicted m_4 |
|---|---|
| <= 8 | 1 |
| 16 | 841/288 = 2.92013889 |
| 32 | 913593/147968 = 6.17426065 |
| 64 | 155629977/16850944 = 9.23568300 |
| 128 | 185356859689/16325410816 = 11.3538864 |
| 256 | 12.6031330 |
| 1024 | 13.6359859 |

Test: m_4 enumerated exactly over the 105 pairings of eight positions at d <= 64 (the untwisted control must return
105 d^3/((d+2)(d+4)(d+6))), and sampled at d >= 128 at four standard errors. Falsifier: any enumerated value that
differs, or a sampled mean more than four standard errors off. A failure refutes H4 alone; m_3 and the free limit stand
on their own tests.

## Stage four: the top of the spectrum (2026-12-09, after the stage-three record, before any run above d = 1024)

The stage-three record refutes H4: the exact m_4 is 647/220 at d = 16 (H4: 841/288), 32727/5168 at d = 32 and
567107/59840 at d = 64. The degree-5 polynomial through d = 2 to 64 misses d = 1 (-840 against 105) and leads with
2216/155, so the Gaussian eighth moment has no polynomial form on d >= 2 of that degree; its closed form is open.

F2 met its moment intervals at d = 1024 (m_3 4.889, m_4 13.80) and missed its edge: the mean largest eigenvalue reads
3.46, 3.79, 4.13, 4.36 at d = 128, 256, 512, 1024, above the Marchenko-Pastur edge 4 and rising. Two thresholds were
set without computing them: the Kolmogorov distance between the chi-square law and Marchenko-Pastur is 0.082 (the
control measures it at every d), below F3's 0.1; and the smallest eigenvalue near 2/d puts a hard-edge gap of about
(2/pi) sqrt(lambda_min) = 0.03 under F2's 0.02 at d = 1024.

Hypothesis E1 (exploratory): the norm of a random left multiplication escapes the free value, so the mean of
lambda_max exceeds 4.36 at d = 2048 (16 samples) and exceeds its d = 2048 value at d = 4096 (8 samples). Alternative E0:
lambda_max turns back toward 4. Recorded with it: the count of eigenvalues above 4 per sample and the gap between the
top eigenvalue pair and the next. Falsifier of E1: a mean at d = 4096 at or below the d = 2048 mean, or a d = 2048
mean at or below 4.36.


## Stage five: review findings and the reviewers' conjectures (2026-12-10, before the rerun)

Two read-only reviews of the stage-four record found four defects that this stage repairs before the next run:

- The top eigenvalue sits in an eigenspace of dimension a multiple of 4 (BCDI Proposition 3.20), so the stage-four
  "top_gap", lam[0] - lam[2], measured rounding inside that eigenspace, about 1.6e-14.
- The stage-four hard-edge reading of the Kolmogorov distance at d = 1024 is unsupported: (2/pi) sqrt(lambda_min) exceeds
  the measured distance at d = 256 and 512, and the record never located where the supremum occurs.
- The sign table was compared with cd_core.cd_sign only through d = 64, while the exact claims reach d = 256.
- The two-blade spectrum, its nullity |S+|/2, the sum S(d) and the largest nullity d/2 - 4 are prior results of
  docs/notes/singular_sector_dynamics.md (claim singular-sector-split), which this record reproduces. BCDI Corollary 7.3
  gives the d = 16 spectrum {1^8, (1 + 2|u x v|)^4, (1 - 2|u x v|)^4}, which proves T4 and gives m_3(16) = 15/8 and
  m_4(16) = 647/220 by hand.

Predictions for the rerun, with the same seed and samples:

- R1 (regression): every stage-one to stage-four value of the record replays within 1e-6. The rerun drops only the
  invalid top_gap and adds fields.
- R2 (sign map): sign_array equals cd_core.cd_sign at every entry through d = 256, and at 65536 random entries at each
  d = 512 to 4096.
- R3 (multiplicity): the eigenvalues of every sampled M_a at d >= 16 come in blocks of four equal values within 1e-9.
- E2 (free-limit fourth moment): the sampled m_4 at d = 2048 and 4096 lies in (13.3, 14.5). Falsifier: a mean above 14.5
  at d = 4096, which would support the reviewer conjecture that the limit law has m_4 > 14.
- E3 (crossing pairings): split the exact m_4 into its 14 noncrossing and 91 crossing pairings. The free limit predicts
  that the crossing part tends to 0. Prediction: its absolute value falls from d = 16 to 32 to 64. Falsifier: a
  crossing part that does not fall.
- E4 (top eigenspace): the top eigenspace is exactly four-dimensional and isolated: the mean of lam[0] - lam[4] exceeds
  0.05 at d = 2048 and 4096, and lam[0] - lam[3] stays below 1e-9. Falsifier: a mean gap at or below 0.05.
- Recorded without prediction (exploratory): the abscissa of the Kolmogorov supremum at each sampled d.
