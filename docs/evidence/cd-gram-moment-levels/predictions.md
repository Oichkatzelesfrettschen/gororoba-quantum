# Predictions for the Gram-moment levels record: lambda / m across levels, gap ratios, truncation, sampler moment

The statements L1 to L4 below enter git in a commit of their own (recorded 2026-12-23T18:37:38Z) before the producer
`scripts/cd_gram_moment_levels.py` exists and before the QRNG draws that supply its supports are made. The record
succeeds [the Gram-moment record](../cd-gram-chebyshev-moments/README.md) and keeps its conventions: the product of
`gororoba_quantum/cd_core.py`, a support S of m distinct basis indices of A_n, x = sum of e_p over S, L = L_x,
A = L^T L, lambda the largest eigenvalue of A. The producer imports the merged producer
`scripts/cd_gram_chebyshev_moments.py` (gram, power_sums, bounds_roots, chebyshev, truncation_degree, defect_vector,
sign_table) and leaves its bytes unchanged.

## Why the record exists

The Gram-moment record measured, at n = 8 alone, that the truncation degree J of tr T_k(A / m^2) / 2^n follows
k lambda / m^2 with a ratio near 2.6, and that lambda / m stays between 3.2 and 4.4. A classical word contraction
then costs m^(2J) n, so the moments stay hard for that route only when k lambda log m / m^2 is of order n. Exploratory
runs after that record (listed at the end) found lambda / m rising with n, a level-spacing ratio flat near 0.584 from
n = 8, a sampling normalization (M_1 / lambda)^J and a sampler second moment near a floor of order 4^(-n). This record
decides each of those on fresh supports.

## Supports

ANU draws of 1024 uint16 values, made after this commit, read as one sequence in the order of their UTC stamps by a
cursor. Seventeen draws are planned; if the sequence runs out, further draws append in stamp order and the README names
them. Index rule: for n <= 8 a value v gives two indices, (v >> 8) mod 2^n and then (v & 255) mod 2^n; a low byte
left pending serves only the next index at n <= 8 and is dropped, and counted, when an index at n > 8 comes first. For
9 <= n <= 16 a value v gives v mod 2^n; for n > 16 two values v, w give (65536 v + w) mod 2^n. An index already in the
support under construction is skipped and counted. Order: L1 (n = 5 to 20 ascending, twelve supports of size 2n each),
L3 (n = 7, 8, 9; m = 14, 56, 112, 2^(n-2) in ascending order of m; two supports each), L4 (n = 8; m = 14 twice, then
m = 28 twice), L2 (n = 5 to 8 ascending; three hundred supports of size 2n each).

## Statements

- **L1 (lambda / m across levels, m = 2n, n = 5 to 20).** Arithmetic: at n = 5 to 9 lambda is bracketed to 1/1024 by
  exact bisection on the radical of the characteristic polynomial. At n = 10 to 20 the bracket's lower end is exact: the
  Rayleigh quotient |L w|^2 / |w|^2 of an integer vector w (the Lanczos Ritz vector scaled to 2^24 and rounded), in
  Python integers; its upper end is the Lanczos value (scipy eigsh, largest algebraic, tolerance 1e-12, a start vector
  fixed by the index and free of any seed), float. Calibration: the float route also runs on the 60 supports of
  n = 5 to 9 and lands inside the exact bracket on each. g(n) is the mean of lambda / m over the twelve supports of
  level n, taken at the bracket midpoints.
  - L1a: g(14) - g(8) >= 0.5 and g(20) - g(14) >= 0.3.
  - L1b: the mean of the exact lower ends at n = 18, 19, 20 (36 supports) exceeds the mean of the exact upper ends at
    n = 8, 9 by more than 1.0.
  - L1c (decision rule for boundedness, fixed here): fit g = c - d / n and g = a + b ln n by unweighted least squares
    to g(5) to g(14). For each fit, sum over n = 16 to 20 the squared residual of its prediction in units of the
    standard error of g(n) (sample standard deviation over sqrt 12). If the saturating sum exceeds four times the
    logarithmic sum and the saturating prediction lies below g(n) at four or more of the five levels, the README
    states that the bound c - d / n fitted on n <= 14 is rejected by n = 16 to 20 and that the levels exhibit no
    bound. If the logarithmic sum exceeds four times the saturating sum, it states that saturation is supported. Otherwise it states that the levels do not
    decide. Predicted: the first branch.
  - Falsifier: a calibration support outside its exact bracket, either inequality of L1a or L1b failing, or another
    branch of L1c.
- **L2 (adjacent-gap ratio, m = 2n, n = 5 to 8, 300 supports per level).** The levels of a support are the distinct
  roots of its characteristic polynomial (python-flint factorization, root enclosures of the radical); r is the mean
  over adjacent gap pairs of min(s_i, s_(i+1)) / max(s_i, s_(i+1)), computed from the enclosure midpoints, float, and
  <r>(n) is the mean over the supports of level n. Reference values: Atas, Bogomolny, Giraud and Roux, Phys. Rev. Lett.
  110, 084101 (2013), arXiv:1212.5611, Table I: large-N fits 0.5307(1) (GOE), 0.5996(1) (GUE), 0.6744(1) (GSE);
  Poisson 2 ln 2 - 1 = 0.38629; the producer also evaluates the closed-form surmises 4 - 2 sqrt 3,
  2 sqrt 3 / pi - 1/2 and 32 sqrt 3 / (15 pi) - 1/2 of the same table.
  - L2a: every characteristic polynomial is a fourth power (1200 supports, exact).
  - L2b: <r>(7) and <r>(8) each lie in [0.565, 0.595].
  - L2c: <r>(8) - 0.5307 >= 0.03 and 0.5996 - <r>(8) >= 0.008.
  - L2d: <r>(7) - <r>(5) >= 0.04, and |<r>(8) - <r>(7)| <= 0.012.
  - L2e: with the integer levels (the rational roots) removed, the mean at each n lies in [0.575, 0.600], and the
    largest minus the smallest of the four means is at most 0.015.
  - The fraction of supports whose fourth root is not squarefree is recorded at each n without a prediction.
  - Falsifier: any bound above failing. Standard errors expected from the exploratory spread: 0.0064, 0.0043, 0.0032,
    0.0024 at n = 5 to 8.
- **L3 (truncation degree and sampling normalization, n = 7, 8, 9, 24 supports).** For k in {112, 224, 448, 896, 1792,
  3584}, J is the least degree from which every monomial partial sum of tr T_k(A / m^2) / 2^n stays within 1/1000 of
  its value (the Gram-moment record's rule, exact). lambda is bracketed to 1/1024 exactly; s0 = lambda / m^2. rho*(s0)
  is the root in (0, 1) of Phi(rho) = (1/2) ln((1 + rho) / (1 - rho)) + rho ln(s0 sqrt(1 - rho^2) / rho), the degree
  ratio at which the saddle-point bound on |t_j| s0^j, max over |z| = R of |T_k(z)| / R^j, reaches 1 (float, bisection
  to 1e-12). M_1 = m + 2 E, with E the number of pairs of support indices whose defect operator is nonzero, is the
  number of signed-permutation letters L_p^T L_q of A. N_J = sum over j <= J of |t_j| (M_1 / m^2)^j, exact.
  - L3a: at k = 3584, J m^2 / (k lambda) lies in [rho*(s0) / s0 - 0.07, rho*(s0) / s0 + 2 / (k s0)] on every
    support (the upper margin is one step of J, which moves by 2).
  - L3b: at k = 3584, J m^2 / (k lambda) <= e on every support, by the upper end of its exact bracket.
  - L3c: the ratio J ln(M_1 / lambda) / ln N_J lies in [0.95, 1.20] at k = 112, in [0.98, 1.05] at k >= 448 and in
    [0.99, 1.01] at k = 3584, on every support.
  - L3d: ln N_J >= k lambda / m^2 on every support and k.
  - Falsifier: any of these failing.
- **L4 (second moment of the path sampler, n = 8, m = 14 and 28, two supports each).** The sampler draws j <= J with
  probability pi_j proportional to |t_j| (M_1 / m^2)^j, then a word W of j letters drawn uniformly and independently
  among the M_1 letters, and returns X = N_J sign(t_j) tr W / 2^n, whose mean is the truncated moment. With
  T = E[l (x) l] over one letter, E[X^2] / N_J^2 = sum_j pi_j q_j with q_j = tr T^j / 4^n. Every letter maps e_u to
  plus or minus e_(u xor p xor q), so T preserves u xor v and splits into 2^n integer blocks M_1 T_d of size 2^n; the
  producer computes q_j exactly from their characteristic polynomials and the dimension mu of the fixed space of T
  (the matrices X with l X l^T = X for every letter) from their exact null spaces.
  - L4a: mu = 2 on each of the four supports.
  - L4b: at k = 224, 1 <= E[X^2] / (mu N_J^2 4^(-n)) <= 1.15 on each support.
  - L4c: at k = 896, E[X^2] / (mu N_J^2 4^(-n)) <= 1 + 1e-6 on each support.
  - Control: at n = 5 the block route reproduces q_1 and q_2 of an enumeration over all words of one and two letters
    exactly.
  - Falsifier: any of these failing.

## Exploratory runs before this file

All runs used numpy generators seeded by literals, so none of their numbers enters the record.

- Two worker runs on 2026-12-22 and 2026-12-23 UTC. Level spacing: 1000 supports per level at n = 5 to 10 gave
  <r> = 0.509, 0.547, 0.577, 0.580, 0.5835, 0.5838; with the integer levels removed, 0.5915, 0.5854, 0.5914, 0.5873
  at n = 5 to 8; non-squarefree rates 21, 3.3, 4.4, 8.2 percent at n = 5 to 8. lambda / m at m = 2n, 8 to 13
  supports per level: 2.38, 2.73, 3.16, 3.68, 3.65, 4.00, 4.13, 4.41, 4.63, 4.81 at n = 5 to 14. Truncation at
  n = 7 to 9, 24 supports: J m^2 / (k lambda) between 2.51 and 2.70 at k = 3584, within 0.031 below rho*(s0) / s0.
  Normalization: J ln(M_1 / lambda) / ln N_J between 0.992 and 1.120 at k = 112 and between 0.998 and 1.003 at
  k = 3584; M_1 / lambda between 0.21 m and 0.44 m. The worker report stated 1.000 to 1.081 on every cell, which its
  own data contradict at k = 112. Second moment at n = 7, m = 14: tr T^j / 4^n by Lanczos gave E[X^2] / N_J^2 =
  1.257e-4 at k = 112 and 1.222e-4 at k = 224 against 2 x 4^(-7) = 1.221e-4.
- Prototypes on 2026-12-23 UTC, before this file. The closed-form sign row equals the sign table at n = 4, 6, 8.
  lambda at n = 14, m = 28 by Lanczos in 0.07 s, with an exact Rayleigh lower bound 2e-13 below it. lambda / m at
  m = 2n, eight supports per level: means 4.92, 5.21, 5.36, 5.68, 5.60, 5.75 at n = 15 to 20, standard deviations 0.29
  to 0.54, 38 s per support at n = 20. The fits g = c - d / n and g = a + b ln n on the worker means at n <= 14 predict
  4.78, 4.91, 5.02 and 5.09, 5.37, 5.61 at n = 16, 18, 20. Exact level sets at n = 8 in 0.4 s per support. The block
  route of L4: the fixed space has dimension 4 at n = 5 and 2 at n = 7 (worker support), equal to the multiplicity of
  the eigenvalue 1 that Lanczos found there; it reproduces the n = 7 second moments above to the printed digits and
  enumeration at n = 5 exactly. At n = 8 (170 s per support, serial): mu = 2 on one support each of m = 14 and 28;
  E[X^2] / (mu N_J^2 4^(-8)) = 1.039, 1.0012 and 1 + 1.2e-12 at k = 112, 224 and 896 for m = 14, and 1.087 at k = 224
  for m = 28.
