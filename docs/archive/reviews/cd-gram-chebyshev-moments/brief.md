# Brief: exact record of Gram moments of sparse Cayley-Dickson operands (gororoba-quantum branch cd/gram-chebyshev-moments)

Read first: the workspace `AGENTS.md`, then AGENTS.md and scripts/AGENTS.md. Work read-only: change no file except
your report; never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents. You may run
git and `"$PYTHON"` with `GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 GOROROBA_WORKERS=4`; keep each computation
under 5 minutes, in a scratch directory outside every repository. A random sample takes its seed from
docs/evidence/anu_qrng/draw-2026-12-23T041556Z.json values at indices 800 to 1023; name the indices you use.

Material: worktree the reviewed worktree at 34d6bc2501ddb4ccddf040961e3cd6581db693b3; the change is `git diff origin/main...HEAD` (two commits). Files:
scripts/cd_gram_chebyshev_moments.py, tests/scripts/test_cd_gram_chebyshev_moments.py,
docs/evidence/cd-gram-chebyshev-moments/{predictions.md,README.md,result.json}, ci/gates.json (two entries),
docs/evidence/qrng_seeds/allocations.json (one owned row), docs/README.md (one row), the draw record.
Convention source: gororoba_quantum/cd_core.py (cd_sign); closed form of the sign:
docs/evidence/cd-block-sign-parity/README.md ("The twist in closed form").

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. `bounds_roots` decides "every root <= t" for a real-rooted polynomial with positive leading coefficient by the
   signs of the coefficients of p(x + t), and `largest_root_floor` therefore brackets the largest eigenvalue of
   A = L^T L to 1/16. Status: argued in the docstring. Support: scripts/cd_gram_chebyshev_moments.py
   (shifted_coefficients, bounds_roots, largest_root_floor). Falsifier: a real-rooted polynomial on which the test
   errs, or an error in the scaling by the denominator.
2. `truncation_degree` returns the exact value E = tr T_k(A / m^2) / 2^n and the least J from which every monomial
   partial sum stays within 1/1000 of E. Status: computed. Support: power_sums, chebyshev, truncation_degree.
   Falsifier: an off-by-one in J, a wrong Newton identity, a wrong normalization.
3. `word_sum` and `contraction` compute tr (L^T L)^J exactly: the offsets of the factors, the use of the transpose,
   and the three-term sign rule. Status: computed against dense traces at n = 8 and 10. Falsifier: a support and J on
   which they differ (run one on indices from the brief's range).
4. `aligned_pair_closed_form` implements closedForm of gororoba-math
   lean/GororobaMath/CayleyDickson/AlignedPairClosedForm.lean, and tr A^2 = 4 2^n + 8 N for a pair. Status: computed
   at n <= 7 against dense traces in the tests. Falsifier: a pair where the formula and the dense trace differ.
5. Each statement of docs/evidence/cd-gram-chebyshev-moments/README.md says no more than result.json decides: its
   quantifiers, the "holds" and "fails" marks, the table of statement 6, and the range "2.49 to 2.81".
   Status: computed. Falsifier: a sentence wider than the record, or a number that differs from result.json.
6. The section "Consequence" of that README is labeled a hypothesis and its arithmetic is right: lambda >= m, cost
   m^(2J) words, subexponential when k lambda log m / m^2 = o(n). Status: hypothesis. Falsifier: an error in the
   inequality or the cost count, or a sentence that reads as a result.
7. `validate` and the tests reject wrong records: for each new check, look for a wrong result it would accept
   (AGENTS.md, "Checks that can fail"). Status: computed (8 tests). Falsifier: a mutation of result.json that
   validate accepts and that changes a statement of the README.
8. The draw is consumed as predictions.md states (order, modulus, skipping of repeats), predictions.md was committed
   before the producer and the draw, and the owned row of allocations.json describes the use. Status: computed.
   Falsifier: a mismatch between Cursor, build_result and the "Supports" section, or `git log` order.
9. G3 is reported as failed, and the prediction text was not edited after the result. Status: git history.
   Falsifier: a diff of predictions.md after commit 2cd59d7bb.

## Questions to answer

- Defects: code, claims and records, with file:line.
- Does any loop over independent items stay serial against the parallel rule of ci/AGENTS.md, at a cost above 100 ms?
- Conjecture where nothing is posited: the peak joint state of a word is 2J + 1 at every n tested; the ratio
  J m^2 / (k lambda) drifts from 2.5 to 2.8 as m grows; two of six supports at n = 6 are not generic. Give each
  conjecture its falsifier and cheapest test.
- Remaining work: what computation would move the "Consequence" hypothesis, with its cost.

Report ranked by consequence, every claim tied to a file:line, a command with its output, or a theorem name, each
marked proved, computed, measured or hypothesis. Print it as your answer, under 150 lines.
