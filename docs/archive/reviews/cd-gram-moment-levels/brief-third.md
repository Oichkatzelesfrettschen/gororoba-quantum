# Brief: gororoba-quantum PR 1394, the Gram-moment levels record, third local pass

Read first: AGENTS.md, scripts/AGENTS.md, ci/AGENTS.md and docs/PYTHON.md in the working directory, which is a checkout of the
branch at commit 507e67366. Work read-only: change no file, spawn no subagents, print your report as your answer. You may run
exactly these two checks, spelled as written:
  python3 -m pytest -p no:cacheprovider tests/scripts/test_cd_gram_moment_levels.py
  python3 -I scripts/cd_gram_moment_levels.py --self-test
Everything else is reading and hand computation. Say for each finding whether you ran, computed by hand or read. If a tool is
refused, say so and go on by reading.

The change is a retained research record: exact linear algebra of left multiplication in Cayley-Dickson algebras. Its files:
- docs/evidence/cd-gram-moment-levels/predictions.md (committed before the producer and the draws)
- scripts/cd_gram_moment_levels.py (producer), tests/scripts/test_cd_gram_moment_levels.py
- docs/evidence/cd-gram-moment-levels/README.md (statements), docs/evidence/cd-gram-moment-levels/result.json (large: search it, do not read it whole)
- docs/README.md (the row "Cayley-Dickson Gram-moment levels"), ci/gates.json (two entries named core-cd-gram-moment-levels*)
- docs/archive/reviews/cd-gram-moment-levels/README.md (27 findings of earlier readers with dispositions)

## Findings so far

The review record holds the table. Check the dispositions of rows 19 to 27 against the fix diff at the end, and report a
resolved finding again only with new evidence that its disposition fails. No reader has seen the edits that answer rows 25 to 27.

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. `validate` recomputes every range the README states for L3 and the calibration count, and recounts M_1 and the mixing
   letters. Status: computed. Support: `truncation_summary`, `lambda_summary`, `letter_counts`, `validate`. Falsifier: a README
   number from the record that neither `validate` nor `--check` would catch if it were edited.
2. The array forms of the sign identities in the tests and `doubled` in the producer state what their names say: s(p, u) s(p,
   p xor u) = -1 for L_p^T = -L_p, the anticommutation of L_t with L_p, and the doubling rule (a, b)(c, d) = (ac - conj(d) b, da + b
   conj(c)). Status: computed at n <= 7. Falsifier: an index or transpose error that still passes, or a control that cannot fail.
3. The self-test compares the closed-form sign row with cd_sign on whole tables at n = 1 to 7 and on 512 pairs per level at n = 8 to
   20. Falsifier: pairs that repeat, or that avoid the branch where the closed form could differ.
4. mu >= 2^(1 + n - rho) on every support, and equality fails at n = 2 with {1} and n = 4 with {1, 10} (README, "Mechanism of
   mu"). Status: proof in prose; counterexamples computed. Falsifier: a gap in the proof.
5. N_J = (M_1 / lambda)^J F with |ln F| at most 10.7, |ln F| / J falling from 0.45 to 0.02 (README statement 3 and the map row).
   Falsifier: a cell that contradicts it, or a sign or midpoint error in `log_factor`.
6. The verdicts match predictions.md: L1, L2 and L3 hold, and L4a and L4c fail and are reported as failures. Falsifier: a
   threshold, level set or direction that differs from the text and is not listed under "Changes after the first output".
7. Every sentence of the README and the map row stays within its evidence class. Falsifier: a sentence that claims more.

## Questions to answer

- Which supports reach mu = 2^(1 + n - rho)? A conjecture with its falsifier and cheapest test.
- What did no earlier reader find: code, claims, tests, ledger rows, with file:line?

Report ranked by consequence, under 150 lines, each finding with file:line and a class: proved, computed, measured or
hypothesis. End with a verdict per claim.

## Fix diff 0480ab14d..507e67366 (producer, tests, README)

```diff
diff --git a/docs/evidence/cd-gram-moment-levels/README.md b/docs/evidence/cd-gram-moment-levels/README.md
index 33cabb2b0..24e43ae0e 100644
--- a/docs/evidence/cd-gram-moment-levels/README.md
+++ b/docs/evidence/cd-gram-moment-levels/README.md
@@ -32,10 +32,13 @@ uniformity (exploratory, p = 0.50 and 0.74 for the high and low bytes).
 
 ## Changes after the first output
 
-Review changed how four verdict conditions are evaluated after the first run had been read, each toward the text of the
-predictions: the calibration at n <= 9 requires the exact bracket (it had allowed one grid step on each side), L3c drops
-a band at k = 224 that the predictions do not name, L3d uses the exact upper end of lambda in place of the midpoint, and
-the upper bounds of L4b and L4c read a ceiling in place of a floor. The recomputed record keeps every earlier value and
+Review changed how three verdict conditions are evaluated after the first run had been read, each toward the text of
+the predictions: L3c drops a band at k = 224 that the predictions do not name, L3d uses the exact upper end of lambda in
+place of the midpoint, and the upper bounds of L4b and L4c read a ceiling in place of a floor. The calibration keeps its
+rule: a float value inside the exact bracket [F, F + 1] / 1024 rounds, after the outward offset, to a lower end F or
+F - 1 and an upper end F + 1 or F + 2, and F + 2 is reached when lambda lies on the grid. The rounded ends cannot
+separate a lower end inside the bracket from one up to a step below it, so the rule is necessary for the prediction
+and not sufficient; on the 60 supports the float route gives the exact bracket itself. The recomputed record keeps every earlier value and
 all four verdicts, and adds derived fields.
 
 ## Statements
@@ -88,8 +91,9 @@ all four verdicts, and adds derived fields.
    support, 0.002 to 0.036 below the saddle-point constant rho*(s0) / s0 (2.437 to 2.717), which tends to e as
    s0 = lambda / m^2 falls. The normalization ratio J ln(M_1 / lambda) / ln N_J lies in 0.983 to 1.129 at k = 112,
    0.993 to 1.045 at k = 448 and 0.997 to 1.005 at k = 3584 (lambda at its bracket midpoint, which moves the ratio by
-   less than 1e-5): N_J = (M_1 / lambda)^J up to a factor whose logarithm is
-   small against J, because the truncation stops where |t_J| s0^J reaches the tolerance. ln N_J / (k lambda / m^2) is at
+   less than 1e-5): N_J = (M_1 / lambda)^J F with |ln F| at most 10.7 on every cell,
+   so |ln F| / J falls from 0.45 at k = 112 (n = 7, m = 112, J = 6) to 0.02 at k = 3584; the truncation stops where
+   |t_J| s0^J reaches the tolerance. ln N_J / (k lambda / m^2) is at
    least 2.80 (L3d compares ln N_J with the exact upper end of lambda), and M_1 / lambda lies between 0.22 m and 0.45 m.
 4. **Second moment of the path sampler (L4, fails in two parts).** At n = 8, two supports each of m = 14 and 28, the
    exact block route gives:
@@ -111,17 +115,24 @@ all four verdicts, and adds derived fields.
    d = 0 and the block d = 2^(n-1) of the top unit t = e_(2^(n-1)) (`fixed_by_block`). Each letter L_p^T L_q maps e_u
    to plus or minus e_(u xor p xor q), so a diagonal matrix D that is constant on the cosets of the span H of the
    differences commutes with every letter; these D fill 2^(n - rho) dimensions of the block d = 0 (proved). The left
-   multiplication L_t commutes with L_0 and L_t and anticommutes with every other L_p (exhaustive at n = 3 to 7,
-   computed), so it commutes with each letter whose two indices lie on the same side of {0, 2^(n-1)}; no letter of the
-   four supports mixes the sides (`letters_mixing_identity_and_top`), so every L_t D is fixed too and lies in the block
-   d = 2^(n-1). Together mu >= 2^(1 + n - rho). Equality on the fourteen supports is computed; its proof is open.
+   multiplication L_t commutes with L_0 and L_t and anticommutes with every other L_p: with (a, b)(c, d) =
+   (ac - conj(d) b, da + b conj(c)) and t = (0, 1), L_t (c, d) = (-conj(d), conj(c)), and the two orders of L_t L_p
+   differ by a sign for p in the lower half and for p = t + e alike (proved from the doubling rule, which gives the
+   `cd_sign` table at n = 1 to 7 in the self-test; exhaustive at n = 3 to 7 in the tests, computed). So L_t commutes with each letter whose two indices
+   lie on the same side of {0, 2^(n-1)}. A pair across the sides has zero defect, since L_p^T = -L_p for p > 0 gives
+   L_0^T L_q + L_q^T L_0 = 0 and L_t^T L_q + L_q^T L_t = -(L_t L_q + L_q L_t) = 0, so no letter mixes the sides
+   (`letters_mixing_identity_and_top` is 0 on all four supports). Every L_t D is then fixed and lies in the block
+   d = 2^(n-1), and mu >= 2^(1 + n - rho) on every support (proved). Equality holds on the fourteen supports
+   (computed) and fails in general: at n = 2 the support {1} gives mu = 16 against 8, and at n = 4 the support
+   {1, 10} gives 64 against 16, with fixed vectors in other blocks (computed).
 
 ## Consequence
 
 Statements 1 and 3 move the frontier of the word-contraction route. With m = 2n and lambda / m = g(n), the argument
 x = k lambda / m^2 is k g(n) / (2n), and J is about 2.7 x. The route costs m^(2J) n, which is subexponential when
-J log m = o(n), that is when k = o(n^2 / (g(n) log n)). On the tested levels g follows a + b ln n, so k of order
-n^2 / log^2 n or more is the regime where that route fails; a polynomial k of lower degree leaves it subexponential.
+J log m = o(n), that is when k = o(n^2 / (g(n) log n)). If g keeps the form a + b ln n above n = 20 and J
+stays near 2.7 x above n = 9, both untested, k of order n^2 / log^2 n or more is the regime where that route fails, and
+a polynomial k of lower degree leaves it subexponential.
 Statement 4 sets the cost of the path sampler: its second moment is mu N_J^2 4^(-n) up to the factor of the table, so
 it needs about mu N_J^2 4^(-n) / eps^2 samples for additive error eps, exponential in n only when ln N_J exceeds
 n ln 2, and ln N_J is at least 2.8 x on the measured supports. Neither route is a lower bound on any classical
@@ -129,8 +140,9 @@ algorithm. **Evidence class:** inference from statements 1, 3 and 4.
 
 ## What the record does not decide
 
-- Whether lambda / m is bounded above n = 20, and the law of g(n) between ln n and a slow power.
-- The cause of the gap-ratio offset against the exploratory sample, and the mechanism of mu at full rank.
+- Whether lambda / m is bounded: the levels n = 5 to 20 do not decide it. They reject the saturating form c - d / n
+  fitted on n <= 14, and the law of g(n) between ln n and a slow power stays open.
+- The cause of the gap-ratio offset against the exploratory sample, and which supports give mu = 2^(1 + n - rho).
 - The second moment above n = 8 and for x much below n, where the identity-reducing words carry the mass.
 - Any hardness statement for the one-clean-qubit model.
 
@@ -141,5 +153,5 @@ algorithm. **Evidence class:** inference from statements 1, 3 and 4.
 "$PYTHON" -B -W error scripts/cd_gram_moment_levels.py --self-test
 ```
 
-`--out` took 567 s with six workers (3,360 CPU seconds, 1 GB peak memory per process), and `--check` reproduced the
-bytes in 762 s with four workers and one BLAS thread per worker (2,410 CPU seconds).
+`--out` took 567 to 1,096 s with six workers over four runs (3,360 to 3,880 CPU seconds, 1 GB peak memory per
+process), and `--check` reproduced the bytes in 741 to 1,083 s with four workers and one BLAS thread per worker.
diff --git a/scripts/cd_gram_moment_levels.py b/scripts/cd_gram_moment_levels.py
index d925fcb13..2180c4b0e 100644
--- a/scripts/cd_gram_moment_levels.py
+++ b/scripts/cd_gram_moment_levels.py
@@ -43,6 +43,7 @@ sys.path.insert(0, str(ROOT / "scripts"))
 
 import cd_gram_chebyshev_moments as gram_record  # noqa: E402
 
+import cd_core  # noqa: E402
 import parallel  # noqa: E402
 
 DRAWS = (
@@ -199,6 +200,19 @@ def sign_row(a: int, b: np.ndarray, n: int) -> np.ndarray:
     return 1 - 2 * parity
 
 
+def doubled(table: np.ndarray) -> np.ndarray:
+    """The sign table one level up, by (a, b)(c, d) = (ac - conj(d) b, da + b conj(c)) on basis units."""
+    conj = np.where(np.arange(len(table)) == 0, 1, -1)
+    return np.block([[table, table.T], [conj * table, -conj * table.T]])
+
+
+def letter_counts(item: tuple[int, tuple[int, ...]]) -> tuple[int, int]:
+    """M_1 and the number of letters that mix {0, 2^(n-1)} with the other indices."""
+    n, support = item
+    word_letters = letters(n, support)
+    return len(word_letters), mixing_letters(n, word_letters)
+
+
 def largest_root_floor(poly: fmpz_poly, low: int, high: int) -> int:
     """The largest N with N / GRID below the largest root of a real-rooted poly whose roots lie in (low, high]."""
     lower, upper = low * GRID, high * GRID
@@ -535,6 +549,12 @@ def lambda_summary(entries: list[dict[str, Any]]) -> dict[str, Any]:
         "holdout_sum_logarithmic_milli": round(sum_logarithmic * 1000),
         "saturating_below": below,
         "branch": branch,
+        "calibration_supports": sum("exact_floor" in e for e in entries),
+        "calibration_exact": sum(
+            (e["rayleigh_floor"], e["lanczos_ceiling"]) == (e["exact_floor"], e["exact_floor"] + 1)
+            for e in entries
+            if "exact_floor" in e
+        ),
         "lower_mean_18_20_micro": micro(float(sum(top_low) / len(top_low))),
         "upper_mean_8_9_micro": micro(float(sum(mid_high) / len(mid_high))),
     }
@@ -584,7 +604,7 @@ def fixed_by_block(dims: list[int]) -> dict[str, int]:
 
 
 def mixing_letters(n: int, word_letters: list[list[int]] | list[tuple[int, int]]) -> int:
-    """Letters L_p^T L_q with exactly one of p, q in {0, 2^(n-1)}; L_(2^(n-1)) commutes with every other letter."""
+    """Letters L_p^T L_q with exactly one of p, q in {0, 2^(n-1)}; L_(2^(n-1)) commutes with each of the others."""
     pair = {0, 1 << (n - 1)}
     return sum((p in pair) != (q in pair) for p, q in word_letters)
 
@@ -598,7 +618,22 @@ def truncation_summary(trunc: list[dict[str, Any]]) -> dict[str, Any]:
     top = str(max(TRUNCATION_DEGREES))
     norm = {k: [c["degrees"][k]["norm_ratio_micro"] for c in trunc] for k in map(str, TRUNCATION_DEGREES)}
     gaps = [c["degrees"][top]["ratio_bracket_micro"][0] - c["rho_ratio_micro"] for c in trunc]
+    log_factor = {
+        k: [
+            (
+                c["degrees"][k]["log_norm_micro"] / 10**6
+                - c["degrees"][k]["degree"] * math.log(c["letters"] / lambda_estimate(c)),
+                c["degrees"][k]["degree"],
+            )
+            for c in trunc
+        ]
+        for k in map(str, TRUNCATION_DEGREES)
+    }
     return {
+        "largest_abs_log_factor_micro": micro(max(abs(f) for v in log_factor.values() for f, _ in v)),
+        "largest_abs_log_factor_over_degree_micro": {
+            k: micro(max(abs(f) / degree for f, degree in v)) for k, v in log_factor.items()
+        },
         "norm_ratio_range_micro": {k: [min(v), max(v)] for k, v in norm.items()},
         "ratio_range_micro": [
             min(c["degrees"][top]["ratio_bracket_micro"][0] for c in trunc),
@@ -678,8 +713,11 @@ def verdicts(result: dict[str, Any]) -> dict[str, bool]:
     lam = result["lambda"]
     s = lam["summary"]
     mean = {int(n): v for n, v in s["mean_micro"].items()}
+    # A float value inside the exact bracket [F, F + 1] / GRID rounds, after the outward offset, to a lower end F or
+    # F - 1 and an upper end F + 1 or F + 2; F + 2 is reached when lambda sits on the grid (the self-test witness).
     calibration = all(
-        e["rayleigh_floor"] == e["exact_floor"] and e["lanczos_ceiling"] == e["exact_floor"] + 1
+        e["rayleigh_floor"] in (e["exact_floor"] - 1, e["exact_floor"])
+        and e["lanczos_ceiling"] in (e["exact_floor"] + 1, e["exact_floor"] + 2)
         for e in lam["supports"]
         if "exact_floor" in e
     )
@@ -775,15 +813,14 @@ def validate(result: dict[str, Any]) -> None:
             require(abs(e["norm_ratio_micro"] - micro(recomputed)) <= 1, "the normalization ratio follows from ln N_J")
     require(result["truncation_summary"] == truncation_summary(result["truncation"]), "L3 summary follows")
     for e in result["gap"]["supports"]:
-        require(2 * e["n"] in e["integer_levels"], "m is a level: A e_0 = m e_0")
+        require(2 * e["n"] in e["integer_levels"], "m is a level of every support")
     require([c["m"] for c in result["moment"]] == list(MOMENT_SIZES), "L4 sizes")
+    counts = parallel.ordered_map(letter_counts, drawn["truncation"] + drawn["moment"], 1)
+    require([c["letters"] for c in result["truncation"] + result["moment"]] == [m1 for m1, _ in counts], "M_1")
+    mixing = [mixed for _, mixed in counts[len(drawn["truncation"]) :]]
+    require([c["letters_mixing_identity_and_top"] for c in result["moment"]] == mixing, "the mixing letters")
     for c in result["moment"]:
         require(sum(c["fixed_by_block"].values()) == c["fixed_dimension"], "the blocks add up to mu")
-        require(
-            c["letters_mixing_identity_and_top"]
-            == mixing_letters(MOMENT_LEVEL, letters(MOMENT_LEVEL, tuple(c["support"]))),
-            "the mixing letters follow from the support",
-        )
         for e in c["degrees"].values():
             require(e["floor_ratio_nano"] <= e["ceiling_ratio_nano"] <= e["floor_ratio_nano"] + 1, "a nano bracket")
             require(e["above_floor"] == (e["floor_ratio_nano"] >= NANO), "above the floor follows from the bracket")
@@ -826,10 +863,17 @@ def self_test() -> None:
     cursor = Cursor([0x1203, 0x0405, 7])
     require(cursor.support(3, 2) == (2, 3), "high byte first, then the pending low byte")
     require(cursor.index(3) == 4 and cursor.index(9) == 7 and cursor.dropped_bytes == 1, "a pending byte is dropped")
-    for n in (4, 6, 8, 10):
-        table = gram_record.sign_table(n).astype(np.int64)
+    table = np.ones((1, 1), dtype=np.int64)
+    for n in range(1, 8):
+        table = doubled(table)
         u = np.arange(1 << n)
+        require(bool((table == gram_record.sign_table(n)).all()), "the doubling rule gives cd_sign")
         require(all((sign_row(a, u, n) == table[a]).all() for a in range(1 << n)), "the closed-form sign row")
+    for n in range(8, LAMBDA_LEVELS[-1] + 1):
+        b = np.array([(2654435769 * i) % (1 << n) for i in range(64)])
+        for a in ((2654435761 * i) % (1 << n) for i in range(1, 9)):
+            direct = [cd_core.cd_sign(1 << n, a, int(v)) for v in b]
+            require(sign_row(a, b, n).tolist() == direct, "the closed-form sign row above the full tables")
     require(largest_root_floor(fmpz_poly([6, -5, 1]), 2, 9) == 3 * GRID - 1, "the largest root 3")
     moved = fmpz_poly([-2, 1]) * fmpz_poly([-6145, 2048])
     require(largest_root_floor(moved, 2, 9) == 3 * GRID, "a root half a grid step above 3 moves the floor")
diff --git a/tests/scripts/test_cd_gram_moment_levels.py b/tests/scripts/test_cd_gram_moment_levels.py
index 1287ede4a..a6a27e47e 100644
--- a/tests/scripts/test_cd_gram_moment_levels.py
+++ b/tests/scripts/test_cd_gram_moment_levels.py
@@ -45,6 +45,7 @@ def test_brackets_on_known_roots() -> None:
     entry = record.lambda_item((5, (3, 12, 20, 27)))
     expect(entry["exact_floor"], 8 * record.GRID - 1)
     expect(entry["rayleigh_floor"] in (entry["exact_floor"] - 1, entry["exact_floor"]), True)
+    expect(entry["lanczos_ceiling"], entry["exact_floor"] + 2)
 
 
 def test_gap_ratio_and_its_skip() -> None:
@@ -96,25 +97,21 @@ def test_boundedness_rule_takes_each_branch() -> None:
     expect(record.lambda_summary(synthetic_levels(lambda n: 6.0 - 19.0 / n))["branch"], "saturation supported")
 
 
-def left_multiplications(n: int) -> list[np.ndarray]:
+def unit_identities(n: int, t: int) -> tuple[bool, bool]:
+    """L_p^T = -L_p for p > 0, as s(p, u) s(p, p xor u) = -1; L_t anticommutes with L_p for p outside {0, t}."""
     table = gram_record.sign_table(n).astype(np.int64)
-    u = np.arange(1 << n)
-    out = []
-    for a in range(1 << n):
-        matrix = np.zeros((1 << n, 1 << n), dtype=np.int64)
-        matrix[a ^ u, u] = table[a, u]
-        out.append(matrix)
-    return out
+    p, u = np.indices(table.shape)
+    square = table * table[p, p ^ u]
+    signs = np.where((p == 0) | (p == t), 1, -1)
+    skew = bool((square == np.where(p == 0, 1, -1)).all())
+    return skew, bool((table[t][p ^ u] * table == signs * table[p, t ^ u] * table[t]).all())
 
 
-def test_left_multiplications_by_units_are_skew_and_the_top_unit_anticommutes() -> None:
-    for n in (3, 4, 5, 6):
-        units = left_multiplications(n)
-        top = units[1 << (n - 1)]
-        for p, matrix in enumerate(units):
-            expect(bool((matrix.T == (matrix if p == 0 else -matrix)).all()), True)
-            sign = 1 if p in (0, 1 << (n - 1)) else -1
-            expect(bool((top @ matrix == sign * (matrix @ top)).all()), True)
+def test_unit_left_multiplications_are_skew_and_the_top_unit_anticommutes() -> None:
+    # The whole loop is array arithmetic on tables of at most 2^14 signs, under 100 ms: 15 ms measured.
+    for n in range(3, 8):
+        expect(unit_identities(n, 1 << (n - 1)), (True, True))
+    expect(unit_identities(4, 1), (True, False))
 
 
 def test_m_is_a_level_and_mu_splits_between_two_blocks() -> None:
@@ -127,3 +124,30 @@ def test_m_is_a_level_and_mu_splits_between_two_blocks() -> None:
     expect(record.fixed_by_block(parts), {"0": 2, "16": 2, "other": 0})
     expect(record.mixing_letters(5, word_letters), 0)
     expect(record.mixing_letters(5, [(0, 3), (16, 16), (16, 5)]), 2)
+
+
+def test_the_two_families_need_not_exhaust_the_fixed_space() -> None:
+    for n, support, mu in ((2, (1,), 16), (4, (1, 10), 64)):
+        word_letters = record.letters(n, support)
+        parts = [record.block_item((n, tuple(word_letters), d, 1))[1] for d in range(1 << n)]
+        expect(sum(parts), mu)
+        rank = record.difference_rank(support) if len(support) > 1 else 0
+        expect(sum(parts) > 2 ** (1 + n - rank), True)
+
+
+def test_the_doubling_rule_gives_the_sign_table() -> None:
+    for n in (1, 2, 5):
+        lower = gram_record.sign_table(n).astype(np.int64)
+        expect(bool((record.doubled(lower) == gram_record.sign_table(n + 1)).all()), True)
+    expect(bool((np.block([[lower, lower], [lower, -lower]]) == gram_record.sign_table(6)).all()), False)
+
+
+def test_letter_counts_and_the_log_factor_range() -> None:
+    support = (14, 19, 20, 23, 25, 26, 29, 30)
+    expect(record.letter_counts((5, support)), (44, 0))
+    entry = record.truncation_item((5, support))
+    summary = record.truncation_summary([entry])
+    for k, e in entry["degrees"].items():
+        ratio = e["norm_ratio_micro"] / 10**6
+        expected = abs(1 - ratio) * e["log_norm_micro"] / e["degree"]
+        expect(abs(summary["largest_abs_log_factor_over_degree_micro"][k] - expected) < 10, True)
```
