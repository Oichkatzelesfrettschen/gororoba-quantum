# Brief: gororoba-quantum PR 1394, the Gram-moment levels record, later pass on the resolved head

Read first: .review-guides/AGENTS.md and .review-guides/reviews.md, then AGENTS.md, scripts/AGENTS.md and
docs/PYTHON.md in the working directory. The working directory is an export of commit 0480ab14d limited to the files
this change touches or cites; it holds no Git history, and a file missing from it is not a defect of the change. The
previous pass read aafc95ac2; the fix diff stands at the end of this brief. Work read-only, spawn no subagents, and
print your report as your answer. If an interpreter runs, keep each computation under 5 minutes and in /tmp; the
producer needs numpy, scipy and python-flint, which may be absent. Then compute with plain Python: the product is
e_a e_b = s(a, b) e_(a xor b) with the sign of gororoba_quantum/cd_core.py. Say which checks you ran and which you read.

## Findings so far

docs/archive/reviews/cd-gram-moment-levels/README.md holds the table of 18 findings with their dispositions. Check each
row marked Fixed against the fix diff, and test the evidence of the Refuted rows (13 in part, 18). Report a resolved
finding again only with new evidence that its disposition fails.

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. mu >= 2^(1 + n - rho), rho the GF(2) rank of the differences of the support (README, "Mechanism of mu"). Status:
   proof in prose, with one ingredient (the top unit anticommutes with every other imaginary unit under left
   multiplication) computed at n = 3 to 7, and one (no letter mixes {0, 2^(n-1)} with the rest) computed on four supports.
   Falsifier: a letter that moves a coset-constant diagonal D, a support where L_t D is not fixed, a dependence between
   the two families, or a use of the exhaustive check beyond its levels (the record applies it at n = 8).
2. A e_0 = m e_0 for every support at every level (README statement 2). Status: proof in prose. Falsifier: a support or a
   sign convention for which a pair (p, q) fails to cancel, or a step that needs alternativity where it fails.
3. m <= lambda <= m^2 and spec(A / m^2) in [0, 1] (README statement 1). Status: proof in one line. Falsifier: a gap in it.
4. The four verdict conditions changed after the first output (README, "Changes after the first output") move toward the
   text of predictions.md and change no verdict. Status: computed. Falsifier: a condition that is now looser than the text,
   or a further difference between `verdicts` and predictions.md that the README omits.
5. Every number in the README agrees with result.json or is labeled exploratory. Status: computed. Falsifier: one that does not.
6. The README's "Consequence" follows from its statements. Status: inference. Falsifier: a step that needs more, such as a
   regime of k where the measured constants were not measured, or a sample count that ignores the variance.
7. The L1c rule supports "saturation rejected" and nothing stronger. Status: computed plus inference. Falsifier: a sentence that
   claims more, or a flaw in the rule (few levels, twelve supports each, a two-parameter alternative) the README hides.

## Questions to answer

- Is there an elementary proof that L_t L_p = - L_p L_t for t = 2^(n-1) and every p outside {0, t}, at every level, from the doubling
  rule? Give it, or the step that fails.
- Why does no pair {0, q} or {t, q} have a nonzero defect L_p^T L_q + L_q^T L_p? A proof would make claim 1 unconditional.
- Is mu <= 2^(1 + n - rho) provable? Name the obstruction and the cheapest support that could break the equality.
- Read the whole change for what no earlier reader found: code, claims, records, tests, with file:line.

Report ranked by consequence, every claim tied to a file:line, a command with its output, or a proof, each marked proved,
computed, measured or hypothesis, under 200 lines.

## Fix diff aafc95ac2..0480ab14d (result.json, the review record and unchanged files left out)

```diff
diff --git a/ci/gates.json b/ci/gates.json
index c127bb2e0..6a20f20a0 100644
--- a/ci/gates.json
+++ b/ci/gates.json
@@ -6111,7 +6111,7 @@
       "cwd": ".",
       "cmd": "\"$PYTHON\" -B -W error scripts/cd_gram_moment_levels.py --check docs/evidence/cd-gram-moment-levels/result.json",
       "name": "core-cd-gram-moment-levels",
-      "seconds": 520.0,
+      "seconds": 760.0,
       "workers": "all",
       "replays": [
         "docs/evidence/cd-gram-moment-levels/result.json"
diff --git a/docs/README.md b/docs/README.md
index 976b30725..90224cac1 100644
--- a/docs/README.md
+++ b/docs/README.md
@@ -25,7 +25,7 @@ Placement, naming, linking and immutability rules for every new or moved documen
 | A5 kernel-limit tree | limits of ker L along lines and arcs read order by order on the kernel: first- and second-order forms at e_1 + e_10 with polynomial-kernel certificates, six limit planes, the prefix multi-controlled-Z form of the sign rows, and invariant-factor valuations and limit planes of the W8 -> N- arcs | [A5 kernel-limit tree](evidence/a5-kernel-limit-tree/README.md) |
 | A5 kernel branching | exact layered width of the Cayley-Dickson sign table (20 top-down, 11 bottom-up through A_11, boundary bound 10 from the closed form of the twist) against a crossed-pairing mutant, bond dimension at most 3 per basis unit, compressions of L_w to ker L_y with characteristic polynomial s(x^2)^2 for every pure w at every zero divisor of every level, from the doubling-unit theorems (published and kernel-checked in gororoba-math) and replayed at levels 2 to 11 and in A_7, with s squarefree for generic w wherever a witness was read (every four-term point of A_5 with nonzero nullity and the listed A_6 and A_7 points) and not squarefree at w = e_h for every zero divisor of nullity at least 8, controls including the octonion frame, and the four-term censuses of A_5 and A_6 | [A5 kernel branching](evidence/a5-kernel-branching/README.md), [predictions](evidence/a5-kernel-branching/predictions.md) |
 | Cayley-Dickson Gram moments | exact checks of a proposed one-clean-qubit candidate, Chebyshev moments of A = L_x^T L_x for an operand of m basis units: an anticommuting support of full rank with scalar A, operands with largest eigenvalue 2^(n-3) \|x\|^2 at n = 4 to 7, fourfold spectra and cut ranks of drawn supports (not always generic at n = 6), defect operators and their Walsh supports, the group of unit left multiplications, the truncation degree J near 2.6 k lambda / m^2 of tr T_k(A / m^2), and a word contraction of tr A^J linear in n checked through n = 32 | [Gram moments](evidence/cd-gram-chebyshev-moments/README.md), [predictions](evidence/cd-gram-chebyshev-moments/predictions.md) |
-| Cayley-Dickson Gram-moment levels | successor of the Gram moments with predictions first: lambda / m at m = 2n through n = 20 rising with no bound on the tested levels, exact gap ratios between GOE and GUE at n = 5 to 8, the truncation constant below the saddle-point rho*(s0) / s0, the normalization (M_1 / lambda)^J, and the exact second moment of a path sampler at its floor mu N_J^2 4^(-n) | [Gram-moment levels](evidence/cd-gram-moment-levels/README.md), [predictions](evidence/cd-gram-moment-levels/predictions.md) |
+| Cayley-Dickson Gram-moment levels | successor of the Gram moments with predictions first: lambda / m at m = 2n through n = 20, higher at n = 18 to 20 than at every lower level and with no bound on the tested levels; exact gap ratios between GOE and GUE at n = 5 to 8; the truncation constant below the saddle-point rho*(s0) / s0; the normalization (M_1 / lambda)^J up to a factor small in the logarithm; and the exact second moment of a path sampler near its floor mu N_J^2 4^(-n), where two predicted parts fail and mu >= 2^(1 + n - rho) | [Gram-moment levels](evidence/cd-gram-moment-levels/README.md), [predictions](evidence/cd-gram-moment-levels/predictions.md) |
 | Real zero tensors | The dimension by XOR block from level four, the two extra sedenion equations and the bridge from a lower zero pair | [Derivation and ranks](evidence/cd-zero-tensors/README.md), [predictions](evidence/cd-zero-tensors/predictions.md) |
 | A5 scalar mutation | the mutations x *_t y = (xy + yx)/2 + t (xy - yx)/2 of A_5: real annihilators and kernel compressions (up to t) fixed for t != 0, the pure-element rule ker L^(t) = D_t ker L (t != 0) over any field, non-pure complex and mod-p zero divisors that separate the family, Lean proofs in gororoba-math, and the Gram trace 2 + 30 t^2 that classifies it by abs(t); the larger classes with the same real zero products: definite twists that change the pencils, the 868-dimensional span of the zero pairs and the bilinear maps that vanish on it, a principal isotope, and the derivations g_2 that the mutations share | [A5 scalar mutation](evidence/a5-scalar-mutation/README.md), [predictions](evidence/a5-scalar-mutation/predictions.md) |
 | A5 scalar-mutation identifiability | exact check of an outside identifiability analysis of the scalar mutations B_t (issue 1067): eleven claims confirmed with a second implementation (congruence, the spectrum of J_t, the non-pure witness nullity and Gram traces, the Gram moments, the kernel orientation t e_0 + i e_3, the basis associator (t^2 - 1) e_2, conjugation, the definite-twist traces, the 4,992-dimensional vanishing space given the span of A5-692, the Garnet s124 residual), and a successor design that measures separating observables, as a proposal | [A5 scalar-mutation identifiability](evidence/a5-scalar-mutation-identifiability/README.md), [predictions](evidence/a5-scalar-mutation-identifiability/predictions.md) |
diff --git a/docs/evidence/cd-gram-moment-levels/README.md b/docs/evidence/cd-gram-moment-levels/README.md
index 4023304f8..33cabb2b0 100644
--- a/docs/evidence/cd-gram-moment-levels/README.md
+++ b/docs/evidence/cd-gram-moment-levels/README.md
@@ -19,7 +19,8 @@ of those on fresh supports, with predictions fixed first.
 **Evidence class.** Exact: every characteristic polynomial, factorization, rank, null space, power sum, partial sum,
 truncation degree, normalization N_J and second moment, the bisection brackets of lambda at n <= 9, and the Rayleigh
 lower ends at n >= 10. Float, with its grid or tolerance: the Lanczos upper ends of lambda at n >= 10 (grid 1/1024, each
-end moved outward by 1e-4 grid units before rounding), the gap ratios (midpoints of arb enclosures, written in units of
+end moved outward by 1e-4 grid units before rounding; a Ritz value plus that offset is an estimate, not a certified
+upper bound; L1a and L1c use it through the level means, and L1b uses exact ends alone), the gap ratios (midpoints of arb enclosures, written in units of
 1e-9), logarithms and rho* (units of 1e-6), and the fits of L1c. Each "Consequence" paragraph is inference.
 
 ## Supports
@@ -29,6 +30,14 @@ above 16 two values. It read 16,153 values (all of draws 1 to 15 and indices 0 t
 repeated indices and dropped one pending byte; draw 17 stays unused. The draws pass a chi-square test of byte
 uniformity (exploratory, p = 0.50 and 0.74 for the high and low bytes).
 
+## Changes after the first output
+
+Review changed how four verdict conditions are evaluated after the first run had been read, each toward the text of the
+predictions: the calibration at n <= 9 requires the exact bracket (it had allowed one grid step on each side), L3c drops
+a band at k = 224 that the predictions do not name, L3d uses the exact upper end of lambda in place of the midpoint, and
+the upper bounds of L4b and L4c read a ceiling in place of a floor. The recomputed record keeps every earlier value and
+all four verdicts, and adds derived fields.
+
 ## Statements
 
 1. **lambda / m across levels (L1, holds).** At m = 2n, twelve supports per level, the level means of lambda / m at the
@@ -39,14 +48,16 @@ uniformity (exploratory, p = 0.50 and 0.74 for the high and low bytes).
    | mean | 2.43 | 2.79 | 3.29 | 3.52 | 3.78 | 3.82 | 4.23 | 4.42 | 4.73 | 4.94 | 4.77 | 5.24 | 5.22 | 5.64 | 5.64 | 5.78 |
    | s.e. | 0.07 | 0.07 | 0.10 | 0.09 | 0.07 | 0.13 | 0.13 | 0.18 | 0.09 | 0.14 | 0.12 | 0.14 | 0.14 | 0.14 | 0.09 | 0.12 |
 
-   Every bracket is one grid step wide. On the 60 supports at n = 5 to 9 the float route contains the exact bracket and
-   exceeds it by at most one step on each side. g(14) - g(8) = 1.42 and g(20) - g(14) = 0.84; the mean of the exact
+   Every bracket is one grid step wide. On the 60 supports at n = 5 to 9 the float route gives the exact bracket. g(14) - g(8) = 1.42 and g(20) - g(14) = 0.84; the mean of the exact
    lower ends at n = 18 to 20, 5.69, exceeds the mean of the exact upper ends at n = 8 and 9, 3.65, by 2.03. The rule
    of L1c: fitted on n = 5 to 14, g = 6.005 - 18.905 / n predicts 4.82 to 5.06 at n = 16 to 20 and lies below g(n) at
    all five levels, and g = -1.413 + 2.366 ln n predicts 5.15 to 5.68; the squared residuals in units of the standard
-   errors sum to 122.2 and 4.6. **On the tested levels lambda / m shows no bound:** it rises through n = 20, and the
-   saturating form fitted on n <= 14 is rejected. The levels cannot exclude a bound reached above n = 20, and growth as
-   ln n fits all sixteen levels.
+   errors sum to 122.2 and 4.6. **On the tested levels lambda / m shows no bound:** the means at n = 18 to 20 lie above
+   every mean at n <= 17, and the saturating form fitted on n <= 14 is rejected. The series is not monotone (the mean at
+   n = 15 lies 0.17 below the mean at n = 14, about one combined standard error). The levels cannot exclude a bound
+   reached above n = 20, nor separate ln n growth from a slow power. The elementary bounds leave the question open:
+   A e_0 = m e_0 (statement 2) gives lambda >= m, and each L_(e_p) is a signed permutation matrix, so ||L_x|| <= m and
+   lambda = ||L_x||^2 <= m^2, hence 1 <= lambda / m <= m, and A / m^2 has its spectrum in [0, 1] (proved).
 2. **Adjacent-gap ratio (L2, holds).** 300 supports of size 2n per level, levels exact:
 
    | n | <r> | standard error | <r> without integer levels | supports skipped there | non-squarefree fourth roots |
@@ -59,22 +70,27 @@ uniformity (exploratory, p = 0.50 and 0.74 for the high and low bytes).
    Every characteristic polynomial is a fourth power (1200 of 1200). <r>(8) lies 0.042 above the large-N GOE value
    0.5307 and 0.027 below the GUE value 0.5996 of Atas, Bogomolny, Giraud and Roux (Phys. Rev. Lett. 110, 084101
    (2013), Table I); the GSE value is 0.6744. The rise from n = 5 to 7 is 0.058, and the step from 7 to 8 is 0.007.
-   Removing the integer levels (m on all 1200 supports, 0 on 161, another integer on 35) leaves means between 0.580 and
+   m is a level of every support, since A e_0 = m e_0 at every level: L_x e_0 = x, the diagonal terms of
+   sum_(p,q) L_p^T e_q give m e_0, and the others cancel in pairs, because L_p^T = -L_p for p > 0 and distinct
+   imaginary units anticommute (proved; `validate` requires it on all 1200 supports). Removing the integer levels (m on
+   all 1200 supports, 0 on 161, another integer on 28 supports with 35 occurrences) leaves means between 0.580 and
    0.592. The levels are the distinct roots, so the fourfold degeneracy does not enter r. A support whose level set
-   leaves fewer than three levels defines no ratio and is skipped with its count; the predictions did not name that
-   case.
+   leaves fewer than three levels defines no ratio and is skipped with its count, which takes the denominator of L2e at
+   n = 5 from 300 to 298; the predictions did not name that case.
    **Surprise.** At n = 7 and 8 the means lie 0.011 and 0.007 below the exploratory means of 1000 literal-seeded
    supports (2.9 and 2.8 combined standard errors); at n = 6 they lie 0.008 above. The exploratory code reproduces this
    record's r on 60 supports per level to 5e-10, and a two-sample Kolmogorov-Smirnov test of the per-support values
-   gives p = 0.75, 0.020, 0.012 and 0.022 at n = 5 to 8. The difference is unexplained; a fresh sample of 1000
+   gives p = 0.75, 0.020, 0.012 and 0.022 at n = 5 to 8 (both checks exploratory, outside the record); with a
+   Bonferroni factor of 4 for the four levels the smallest is 0.048. The difference is unexplained; a fresh sample of 1000
    supports at n = 7 and 8 decides whether it is a fluctuation.
 3. **Truncation degree and normalization (L3, holds).** 24 supports at n = 7 to 9, m = 14, 56, 112 and 2^(n-2), k up
    to 3584; J reaches 2622. At k = 3584 the ratio J m^2 / (k lambda) lies between 2.434 and 2.714 and below e on every
    support, 0.002 to 0.036 below the saddle-point constant rho*(s0) / s0 (2.437 to 2.717), which tends to e as
-   s0 = lambda / m^2 falls. The normalization ratio J ln(M_1 / lambda) / ln N_J lies in 0.984 to 1.129 at k = 112,
-   0.993 to 1.045 at k = 448 and 0.996 to 1.005 at k = 3584: N_J = (M_1 / lambda)^J up to a factor whose logarithm is
+   s0 = lambda / m^2 falls. The normalization ratio J ln(M_1 / lambda) / ln N_J lies in 0.983 to 1.129 at k = 112,
+   0.993 to 1.045 at k = 448 and 0.997 to 1.005 at k = 3584 (lambda at its bracket midpoint, which moves the ratio by
+   less than 1e-5): N_J = (M_1 / lambda)^J up to a factor whose logarithm is
    small against J, because the truncation stops where |t_J| s0^J reaches the tolerance. ln N_J / (k lambda / m^2) is at
-   least 2.80, and M_1 / lambda lies between 0.22 m and 0.45 m.
+   least 2.80 (L3d compares ln N_J with the exact upper end of lambda), and M_1 / lambda lies between 0.22 m and 0.45 m.
 4. **Second moment of the path sampler (L4, fails in two parts).** At n = 8, two supports each of m = 14 and 28, the
    exact block route gives:
 
@@ -89,15 +105,22 @@ uniformity (exploratory, p = 0.50 and 0.74 for the high and low bytes).
    L4a fails: the fixed-space dimension mu is 4 on the support whose differences p xor p_0 span a space of rank 7 over
    GF(2). L4c fails on the third support, at 1 + 1.9e-4 against the bound 1 + 1e-6. Exploratory follow-up (literal
    seed, outside this record): on nine supports at n = 6 drawn inside subspaces of rank 6, 5 and 4, mu is 2, 4 and 8,
-   so mu = 2^(1 + n - rho) with rho the rank of the differences on fourteen supports in all. Hypothesis for the
-   mechanism: a GF(2) functional c that vanishes on every shift p xor q makes the diagonal (-1)^(c . u) commute with
-   every letter, which doubles the fixed space for each independent c; the factor 2 at full rank has no mechanism here.
+   so mu = 2^(1 + n - rho) with rho the rank of the differences on fourteen supports in all.
+
+   **Mechanism of mu (lower bound).** On every support of the record the fixed space splits evenly between the block
+   d = 0 and the block d = 2^(n-1) of the top unit t = e_(2^(n-1)) (`fixed_by_block`). Each letter L_p^T L_q maps e_u
+   to plus or minus e_(u xor p xor q), so a diagonal matrix D that is constant on the cosets of the span H of the
+   differences commutes with every letter; these D fill 2^(n - rho) dimensions of the block d = 0 (proved). The left
+   multiplication L_t commutes with L_0 and L_t and anticommutes with every other L_p (exhaustive at n = 3 to 7,
+   computed), so it commutes with each letter whose two indices lie on the same side of {0, 2^(n-1)}; no letter of the
+   four supports mixes the sides (`letters_mixing_identity_and_top`), so every L_t D is fixed too and lies in the block
+   d = 2^(n-1). Together mu >= 2^(1 + n - rho). Equality on the fourteen supports is computed; its proof is open.
 
 ## Consequence
 
 Statements 1 and 3 move the frontier of the word-contraction route. With m = 2n and lambda / m = g(n), the argument
 x = k lambda / m^2 is k g(n) / (2n), and J is about 2.7 x. The route costs m^(2J) n, which is subexponential when
-J log m = o(n), that is when k = o(n^2 / (g(n) log n)). On the tested levels g grows like ln n, so k of order
+J log m = o(n), that is when k = o(n^2 / (g(n) log n)). On the tested levels g follows a + b ln n, so k of order
 n^2 / log^2 n or more is the regime where that route fails; a polynomial k of lower degree leaves it subexponential.
 Statement 4 sets the cost of the path sampler: its second moment is mu N_J^2 4^(-n) up to the factor of the table, so
 it needs about mu N_J^2 4^(-n) / eps^2 samples for additive error eps, exponential in n only when ln N_J exceeds
@@ -118,5 +141,5 @@ algorithm. **Evidence class:** inference from statements 1, 3 and 4.
 "$PYTHON" -B -W error scripts/cd_gram_moment_levels.py --self-test
 ```
 
-`--out` took 885 s with six workers (4,630 CPU seconds, 1 GB peak memory per process), and `--check` reproduced the
-bytes in 512 s with four workers and one BLAS thread per worker (1,860 CPU seconds).
+`--out` took 567 s with six workers (3,360 CPU seconds, 1 GB peak memory per process), and `--check` reproduced the
+bytes in 762 s with four workers and one BLAS thread per worker (2,410 CPU seconds).
diff --git a/scripts/cd_gram_moment_levels.py b/scripts/cd_gram_moment_levels.py
index 1995e3986..d925fcb13 100644
--- a/scripts/cd_gram_moment_levels.py
+++ b/scripts/cd_gram_moment_levels.py
@@ -83,6 +83,8 @@ GAP_SUPPORTS = 300
 TRUNCATION_LEVELS = (7, 8, 9)
 TRUNCATION_SUPPORTS = 2
 TRUNCATION_DEGREES = (112, 224, 448, 896, 1792, 3584)
+# L3c bands of the normalization ratio, at the degrees the predictions name.
+NORM_BANDS = {"112": (0.95, 1.20), "448": (0.98, 1.05), "896": (0.98, 1.05), "1792": (0.98, 1.05), "3584": (0.99, 1.01)}
 TOLERANCE = Fraction(1, 1000)
 MOMENT_LEVEL = 8
 MOMENT_SIZES = (14, 14, 28, 28)
@@ -464,6 +466,7 @@ def moment_combine(prep: dict[str, Any], blocks: list[tuple[list[int], int]]) ->
         out["degrees"][k_text] = {
             "degree": degree,
             "floor_ratio_nano": int(ratio * NANO // 1),
+            "ceiling_ratio_nano": -int(-ratio * NANO // 1),
             "above_floor": ratio >= 1,
         }
     return out
@@ -550,6 +553,12 @@ def gap_summary(entries: list[dict[str, Any]]) -> dict[str, Any]:
                 "skipped_fewer_than_three_levels": len(level) - len(values),
             }
         out.setdefault("not_squarefree", {})[str(n)] = sum(not e["squarefree"] for e in level)
+    out["integer_levels"] = {
+        "supports_with_m": sum(2 * e["n"] in e["integer_levels"] for e in entries),
+        "supports_with_zero": sum(0 in e["integer_levels"] for e in entries),
+        "supports_with_another": sum(any(a not in (0, 2 * e["n"]) for a in e["integer_levels"]) for e in entries),
+        "other_occurrences": sum(a not in (0, 2 * e["n"]) for e in entries for a in e["integer_levels"]),
+    }
     return out
 
 
@@ -568,6 +577,46 @@ def sources() -> dict[str, str]:
     return {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest() for path in SOURCES}
 
 
+def fixed_by_block(dims: list[int]) -> dict[str, int]:
+    """The fixed-space dimension in the block d = 0, in the block of the top unit d = 2^(n-1), and in all others."""
+    top = len(dims) // 2
+    return {"0": dims[0], str(top): dims[top], "other": sum(dims) - dims[0] - dims[top]}
+
+
+def mixing_letters(n: int, word_letters: list[list[int]] | list[tuple[int, int]]) -> int:
+    """Letters L_p^T L_q with exactly one of p, q in {0, 2^(n-1)}; L_(2^(n-1)) commutes with every other letter."""
+    pair = {0, 1 << (n - 1)}
+    return sum((p in pair) != (q in pair) for p, q in word_letters)
+
+
+def lambda_estimate(c: dict[str, Any]) -> float:
+    return (c["exact_floor"] + 0.5) / GRID
+
+
+def truncation_summary(trunc: list[dict[str, Any]]) -> dict[str, Any]:
+    """The ranges the README states for L3, over the 24 supports."""
+    top = str(max(TRUNCATION_DEGREES))
+    norm = {k: [c["degrees"][k]["norm_ratio_micro"] for c in trunc] for k in map(str, TRUNCATION_DEGREES)}
+    gaps = [c["degrees"][top]["ratio_bracket_micro"][0] - c["rho_ratio_micro"] for c in trunc]
+    return {
+        "norm_ratio_range_micro": {k: [min(v), max(v)] for k, v in norm.items()},
+        "ratio_range_micro": [
+            min(c["degrees"][top]["ratio_bracket_micro"][0] for c in trunc),
+            max(c["degrees"][top]["ratio_bracket_micro"][1] for c in trunc),
+        ],
+        "ratio_minus_rho_range_micro": [min(gaps), max(gaps)],
+        "rho_ratio_range_micro": [min(c["rho_ratio_micro"] for c in trunc), max(c["rho_ratio_micro"] for c in trunc)],
+        "least_log_norm_over_x_micro": micro(
+            min(e["log_norm_micro"] / e["x_micro"] for c in trunc for e in c["degrees"].values())
+        ),
+        "letters_over_lambda_m_range_micro": [
+            micro(min(c["letters"] / (lambda_estimate(c) * c["m"]) for c in trunc)),
+            micro(max(c["letters"] / (lambda_estimate(c) * c["m"]) for c in trunc)),
+        ],
+        "largest_degree": max(c["degrees"][top]["degree"] for c in trunc),
+    }
+
+
 def build_result() -> dict[str, Any]:
     drawn = drawn_items()
     tagged = (
@@ -602,6 +651,8 @@ def build_result() -> dict[str, Any]:
                 "m": prep["m"],
                 "letters": len(prep["letters"]),
                 "difference_rank": prep["difference_rank"],
+                "fixed_by_block": fixed_by_block([dim for _, dim in blocks[i * per : (i + 1) * per]]),
+                "letters_mixing_identity_and_top": mixing_letters(MOMENT_LEVEL, prep["letters"]),
                 **combined,
             }
         )
@@ -618,6 +669,7 @@ def build_result() -> dict[str, Any]:
         "lambda": {"supports": lam, "summary": lambda_summary(lam)},
         "gap": {"supports": gaps, "summary": gap_summary(gaps), "reference": REFERENCE, "surmise_nano": surmises()},
         "truncation": trunc,
+        "truncation_summary": truncation_summary(trunc),
         "moment": moments,
     }
 
@@ -627,8 +679,7 @@ def verdicts(result: dict[str, Any]) -> dict[str, bool]:
     s = lam["summary"]
     mean = {int(n): v for n, v in s["mean_micro"].items()}
     calibration = all(
-        e["rayleigh_floor"] in (e["exact_floor"] - 1, e["exact_floor"])
-        and e["lanczos_ceiling"] in (e["exact_floor"] + 1, e["exact_floor"] + 2)
+        e["rayleigh_floor"] == e["exact_floor"] and e["lanczos_ceiling"] == e["exact_floor"] + 1
         for e in lam["supports"]
         if "exact_floor" in e
     )
@@ -637,9 +688,6 @@ def verdicts(result: dict[str, Any]) -> dict[str, bool]:
     rest = [v["mean_nano"] / NANO for v in gap["without_integers"].values()]
     trunc = result["truncation"]
 
-    def norm_band(k: int) -> tuple[float, float]:
-        return (0.99, 1.01) if k == 3584 else (0.98, 1.05) if k >= 448 else (0.95, 1.20)
-
     l3a = all(
         (c["rho_ratio_micro"] - 70_000) <= c["degrees"]["3584"]["ratio_bracket_micro"][0]
         and c["degrees"]["3584"]["ratio_bracket_micro"][1]
@@ -663,25 +711,30 @@ def verdicts(result: dict[str, Any]) -> dict[str, bool]:
         "L3": l3a
         and all(c["degrees"]["3584"]["ratio_bracket_micro"][1] <= math.e * 10**6 for c in trunc)
         and all(
-            norm_band(int(k))[0] * 10**6 <= e["norm_ratio_micro"] <= norm_band(int(k))[1] * 10**6
+            low * 10**6 <= c["degrees"][k]["norm_ratio_micro"] <= high * 10**6
+            for c in trunc
+            for k, (low, high) in NORM_BANDS.items()
+        )
+        and all(
+            e["log_norm_micro"] >= -int(-Fraction(int(k) * (c["exact_floor"] + 1) * 10**6, GRID * c["m"] ** 2) // 1)
             for c in trunc
             for k, e in c["degrees"].items()
-        )
-        and all(e["log_norm_micro"] >= e["x_micro"] for c in trunc for e in c["degrees"].values()),
+        ),
         "L4": all(c["fixed_dimension"] == 2 for c in result["moment"])
         and all(
-            c["degrees"]["224"]["above_floor"] and c["degrees"]["224"]["floor_ratio_nano"] <= 1_150_000_000
+            c["degrees"]["224"]["above_floor"] and c["degrees"]["224"]["ceiling_ratio_nano"] <= 1_150_000_000
             for c in result["moment"]
         )
-        and all(c["degrees"]["896"]["floor_ratio_nano"] <= NANO + 1000 for c in result["moment"]),
+        and all(c["degrees"]["896"]["ceiling_ratio_nano"] <= NANO + 1000 for c in result["moment"]),
     }
 
 
 def validate(result: dict[str, Any]) -> None:
     """Structure, the supports against the draws, derived fields and the verdicts.
 
-    A value that only the computation decides (a degree, a bracket end, a ratio) is guarded by --check, which recomputes
-    the record and compares bytes.
+    Every value derived from stored fields is recomputed here; a value that only the computation decides (a degree, a
+    bracket end, ln N_J, a second moment, a fixed dimension) is guarded by --check, which recomputes the record and
+    compares bytes.
     """
     require(result["schema"] == "cd-gram-moment-levels-v1", "schema")
     require(result["sources"] == sources(), "source digests")
@@ -708,11 +761,32 @@ def validate(result: dict[str, Any]) -> None:
     for c in result["truncation"]:
         require(c["m"] in truncation_sizes(c["n"]) and len(set(c["support"])) == c["m"], "L3 sizes")
         require(set(c["degrees"]) == {str(k) for k in TRUNCATION_DEGREES}, "L3 degrees")
+        s0 = Fraction(2 * c["exact_floor"] + 1, 2 * GRID * c["m"] ** 2)
+        require(c["rho_ratio_micro"] == micro(rho_star(float(s0)) / float(s0)), "rho*(s0) / s0 at the midpoint")
+        log_letters = math.log(c["letters"]) - math.log(lambda_estimate(c))
         for k, e in c["degrees"].items():
             require(0 < e["degree"] <= int(k) and e["degree"] % 2 == 0, "J is even and in (0, k]")
-            low = int(Fraction(e["degree"] * c["m"] ** 2 * GRID * 10**6, int(k) * (c["exact_floor"] + 1)) // 1)
-            require(e["ratio_bracket_micro"][0] == low, "the ratio bracket follows from J and the floor")
+            scaled = e["degree"] * c["m"] ** 2 * GRID * 10**6
+            low = int(Fraction(scaled, int(k) * (c["exact_floor"] + 1)) // 1)
+            high = -int(-Fraction(scaled, int(k) * c["exact_floor"]) // 1)
+            require(e["ratio_bracket_micro"] == [low, high], "the ratio bracket follows from J and the floor")
+            require(e["x_micro"] == micro(int(k) * float(s0)), "x = k s0")
+            recomputed = e["degree"] * log_letters / (e["log_norm_micro"] / 10**6)
+            require(abs(e["norm_ratio_micro"] - micro(recomputed)) <= 1, "the normalization ratio follows from ln N_J")
+    require(result["truncation_summary"] == truncation_summary(result["truncation"]), "L3 summary follows")
+    for e in result["gap"]["supports"]:
+        require(2 * e["n"] in e["integer_levels"], "m is a level: A e_0 = m e_0")
     require([c["m"] for c in result["moment"]] == list(MOMENT_SIZES), "L4 sizes")
+    for c in result["moment"]:
+        require(sum(c["fixed_by_block"].values()) == c["fixed_dimension"], "the blocks add up to mu")
+        require(
+            c["letters_mixing_identity_and_top"]
+            == mixing_letters(MOMENT_LEVEL, letters(MOMENT_LEVEL, tuple(c["support"]))),
+            "the mixing letters follow from the support",
+        )
+        for e in c["degrees"].values():
+            require(e["floor_ratio_nano"] <= e["ceiling_ratio_nano"] <= e["floor_ratio_nano"] + 1, "a nano bracket")
+            require(e["above_floor"] == (e["floor_ratio_nano"] >= NANO), "above the floor follows from the bracket")
     require(
         all(c["difference_rank"] == difference_rank(tuple(c["support"])) for c in result["moment"]),
         "the difference rank follows from the support",
@@ -752,11 +826,16 @@ def self_test() -> None:
     cursor = Cursor([0x1203, 0x0405, 7])
     require(cursor.support(3, 2) == (2, 3), "high byte first, then the pending low byte")
     require(cursor.index(3) == 4 and cursor.index(9) == 7 and cursor.dropped_bytes == 1, "a pending byte is dropped")
-    for n in (4, 6):
+    for n in (4, 6, 8, 10):
         table = gram_record.sign_table(n).astype(np.int64)
         u = np.arange(1 << n)
         require(all((sign_row(a, u, n) == table[a]).all() for a in range(1 << n)), "the closed-form sign row")
     require(largest_root_floor(fmpz_poly([6, -5, 1]), 2, 9) == 3 * GRID - 1, "the largest root 3")
+    moved = fmpz_poly([-2, 1]) * fmpz_poly([-6145, 2048])
+    require(largest_root_floor(moved, 2, 9) == 3 * GRID, "a root half a grid step above 3 moves the floor")
+    for chosen in ((1, 6, 11, 12, 13, 40), (0, 32, 7, 9)):
+        gram = gram_record.gram(6, gram_record.units(chosen))
+        require([int(gram[i, 0]) for i in range(64)] == [len(chosen)] + [0] * 63, "A e_0 = m e_0")
     witness = ((1, 10), 4)
     bracket = lanczos_bracket(witness[1], witness[0])
     require(bracket["rayleigh_floor"] == 4 * GRID - 1 and bracket["lanczos_ceiling"] == 4 * GRID + 1, "lambda = 4")
@@ -773,10 +852,14 @@ def self_test() -> None:
     q, fixed = block_q(5, word_letters, 2)
     require(q[1] == enumerated_q(5, word_letters, 1) and q[2] == enumerated_q(5, word_letters, 2), "block q_j")
     require(fixed == 4, "the fixed space at this support has dimension 4")
+    parts = [block_item((5, tuple(word_letters), d, 1))[1] for d in range(32)]
+    require(fixed_by_block(parts) == {"0": 2, "16": 2, "other": 0}, "mu splits between the blocks 0 and 2^(n-1)")
+    require(mixing_letters(5, word_letters) == 0 and mixing_letters(5, [(0, 3), (16, 16)]) == 1, "mixing letters")
     flipped = [(p, q2) for p, q2 in word_letters if (p, q2) != word_letters[-1]]
     require(block_q(5, flipped, 2)[0][2] != enumerated_q(5, word_letters, 2), "a dropped letter changes q_2")
     require(surmises()["poisson"] == 386294361, "2 ln 2 - 1")
     require(difference_rank((0, 1, 2, 3)) == 2 and difference_rank((5, 6, 9, 17)) == 3, "difference ranks")
+    require(difference_rank((5, 6, 9, 10)) == 2, "a dependent difference lowers the rank")
     print("self-test passed")
 
 
diff --git a/tests/scripts/test_cd_gram_moment_levels.py b/tests/scripts/test_cd_gram_moment_levels.py
index 5b17cb3d5..1287ede4a 100644
--- a/tests/scripts/test_cd_gram_moment_levels.py
+++ b/tests/scripts/test_cd_gram_moment_levels.py
@@ -94,3 +94,36 @@ def synthetic_levels(law: object) -> list[dict[str, object]]:
 def test_boundedness_rule_takes_each_branch() -> None:
     expect(record.lambda_summary(synthetic_levels(lambda n: -1.4 + 2.4 * np.log(n)))["branch"], "saturation rejected")
     expect(record.lambda_summary(synthetic_levels(lambda n: 6.0 - 19.0 / n))["branch"], "saturation supported")
+
+
+def left_multiplications(n: int) -> list[np.ndarray]:
+    table = gram_record.sign_table(n).astype(np.int64)
+    u = np.arange(1 << n)
+    out = []
+    for a in range(1 << n):
+        matrix = np.zeros((1 << n, 1 << n), dtype=np.int64)
+        matrix[a ^ u, u] = table[a, u]
+        out.append(matrix)
+    return out
+
+
+def test_left_multiplications_by_units_are_skew_and_the_top_unit_anticommutes() -> None:
+    for n in (3, 4, 5, 6):
+        units = left_multiplications(n)
+        top = units[1 << (n - 1)]
+        for p, matrix in enumerate(units):
+            expect(bool((matrix.T == (matrix if p == 0 else -matrix)).all()), True)
+            sign = 1 if p in (0, 1 << (n - 1)) else -1
+            expect(bool((top @ matrix == sign * (matrix @ top)).all()), True)
+
+
+def test_m_is_a_level_and_mu_splits_between_two_blocks() -> None:
+    for chosen in ((3, 9, 17, 30), (0, 5, 6, 12, 24)):
+        gram = gram_record.gram(5, gram_record.units(chosen))
+        expect([int(gram[i, 0]) for i in range(32)], [len(chosen)] + [0] * 31)
+    support = (14, 19, 20, 23, 25, 26, 29, 30)
+    word_letters = record.letters(5, support)
+    parts = [record.block_item((5, tuple(word_letters), d, 1))[1] for d in range(32)]
+    expect(record.fixed_by_block(parts), {"0": 2, "16": 2, "other": 0})
+    expect(record.mixing_letters(5, word_letters), 0)
+    expect(record.mixing_letters(5, [(0, 3), (16, 16), (16, 5)]), 2)

```
