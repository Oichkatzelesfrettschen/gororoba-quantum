# Brief: gororoba-quantum PR 1336, real spectral bounds of the signed XOR Gram map

Read first: the workspace AGENTS.md, then AGENTS.md of this repository ("Code Review Rules" and "Grounding and algebra" especially). Work read-only: change no file; never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents. You may run git, rg and python3 (numpy and sympy present; start python with GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096) for checks under 2 minutes each, writing only to a scratch directory outside every repository.

Material: this worktree, branch research/gram-clifford-gap-64 at 98053d58c. The change is `git diff origin/main...HEAD` (saved as docs/local/briefs/pr1336.diff): docs/notes/topics/gram-clifford.md, scripts/gram_clifford.py, tests/gororoba_quantum/test_gram_clifford.py and one link in docs/notes/hypercomplex-libraries.md. It calls scripts/a5_twist_moments.py (phi_row, pairs) and gororoba_quantum/cd_core.py (cd_sign). The formal companion is gororoba-math lean/GororobaMath/CayleyDickson/GramGap.lean and rocq/quantum/GramGap.v at merge commit 67a9c471a, readable with `git -C GOROROBA_MATH show 67a9c471a:PATH`.

## Findings so far (first pass: agy Neon low, Savant, Nemotron)

| Reader | Finding | Disposition | Evidence |
|---|---|---|---|
| acting session | the test sweeps ran serially at 0.43 s and 0.56 s | survives, fixed in 5049d2aae | parallel.ordered_map |
| acting session | the formal citation named an open pull request | survives, fixed in 5049d2aae | paths, sha256 values and the merge commit 67a9c471a |
| Neon 1 | the note reads as if integer eigenvectors were checked at D = 8 | survives, fixed in 82367c7fd | extreme_vectors runs from D = 8 |
| Neon 2, Savant 3 | the ends of B are float-only | survives, fixed in 82367c7fd | integer eigenvectors at both ends of B |
| Neon 3 | no row in docs/README.md | refuted | an inbound link satisfies the rule |
| Neon conjectures 1 to 3, Savant conjecture | moments, full spectrum, quadratic irrationalities, nullity | proved, added in 82367c7fd | section "Full spectrum", compared with native matrices at every t to D = 256 |
| Savant 1 | the citation has no pin | boundary | the acting session computed both digests from the merge commit; ci/gororoba_math.pin serves retained records, and this note is none |
| Savant 2 | "the row bound is not attained" is unchecked as a row-sum statement | survives, fixed in 82367c7fd | the sentence speaks of eigenvalues |
| Savant 4 | the phi_row docstring of a5_twist_moments.py omits the w = 0 term | boundary | outside this change; the block use is correct |
| Savant 5 | the float tolerance could hide a violation | boundary | the whole spectrum matches the exact recursion, and the ends carry integer eigenvectors |
| Savant 6 | the empty dimension-two block does not start the induction | refuted | at D = 2 the only label has no representative, and D = 4 follows with k = 0 |
| Savant 7 | one test restates its function; the count formula has no source | survives, fixed in 82367c7fd | the spectrum comes from the recursion and the native signs separately; the note derives the count |
| Savant, corrected fixture | the note omits the corrected value | survives, fixed in 82367c7fd | the 6.7 standard errors are stated |
| Savant, 227 factor at (128,65) | the factor recurs along t = D/2+1 | refuted | A(128,65) doubles B(64,1), whose new roots solve x^2-x-30 = 0 and whose inherited irrationals are 2x-1 with x = (1+-sqrt 57)/2, so the mixed block carries -1 +- 4 sqrt 57 |
| Nemotron 1 | nonnegative coefficients do not test the gap | refuted | a monic polynomial with nonnegative coefficients has no positive root, and I - M^T M is symmetric |
| Nemotron 2 | the local check covers one dimension | refuted | the reduction embeds the span of three labels in F_2^3 |
| Nemotron 3 to 6 | external data, partition signs, digests, eigenvector uniqueness | refuted | each is checked by the acting session, by check_partition's sign loop, or is not claimed |
| Qwen 1 | the note denies the finite check of B's spectrum | survives, fixed in 98053d58c | the sentence names check_spectra |
| Qwen 2 | the D = 256 comparison runs in the script, not in a gate | boundary | the note names the script; the tests stop at D = 64 |
| Qwen 3 | no A eigenvector is checked at D = 8 | survives, fixed in 98053d58c | the note states D = 16 to 256 for A |
| Qwen 4 | the entry count is stated, not derived | survives, fixed in 98053d58c | derivation from the four-fold copy |
| Qwen 5 | digests unverifiable in the reader's harness | boundary | verified by the acting session at the merge commit |
| Qwen conjecture | border roots are integers exactly for h = 2, 4, 8, 32, 8192 | proved elsewhere (Nagell 1948), added in 98053d58c | first irrational level D = 32, tested |

Check each fixed row against the source, test the evidence of each refuted row, then read the whole resolved change for what no earlier reader found. Report a resolved finding again only with new evidence that its disposition fails.

Order of work: write your first draft of the report within 10 minutes of starting, then improve it. Read at most 12 files. Run at most 6 short commands. The run is stopped after 40 minutes, and a run without a report counts for nothing. End with the full report as your final message.

Priority: section "Full spectrum" of docs/notes/topics/gram-clifford.md with spectrum, native_ends, difference_low, extreme_vectors and check_spectra of scripts/gram_clifford.py. Falsifier: a wrong multiplicity, or a level where a statement fails (k = 0, h = 4, t = h).

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. For the map of the note, ||H||_F <= ||Phi(H)||_F <= (D-2)||H||_F on symmetric H, both ends attained, D = 2^n >= 4. Status: written proof plus finite checks. Falsifier: a direct computation of Phi from its definition at small D, a missing invariant subspace, or a weighting that breaks the Frobenius statement.
2. With v_i = s(i,t), -{L_i,L_d}[j,b] = 2 v_i v_j A_ij = Phi_t[i,j] and [L_i,L_d][j,b] = 2 v_i v_j B_ij. Status: written, checked entrywise through D = 64. Falsifier: a sign, order or index that fails for some i,d,j,b.
3. The local doubling lemma (matrices A' and B', epsilon = 2z-1, the swap (X,Y) = (A,B) or (B,A), the center) holds at every level, by reduction to spans of at most three labels and 128 line orientations. Status: finite check plus a dimension-free reduction argument. Falsifier: a case the reduction omits (equal representatives, a partner that is not a representative, h = 1 or 2, t = h), an ordering the finite check does not cover, or a check that holds for another reason.
4. A and B have no eigenvalue in (0,1), by the induction as written. Falsifier: an eigenvector of B' or A' outside the listed invariant subspaces, or a base case that fails.
5. New section "Extreme eigenvalues of the mixed blocks": for D >= 8, spec A in [-(D/4-2), D/2-4], spec B in [-(D/4-1), D/2-2], mixed blocks in [-(D/2-3), D-9], every end attained by the vectors named. Status: written induction, float64 at every t to D = 256, two integer eigenvectors per D. Falsifier: a step of the induction that loses an eigenvalue or an end, a wrong label t for a vector, a tolerance that hides a violation.
6. At (64,33) the factor x^2-2x-227 appears and comes from 1 +- 2 sqrt(57). Falsifier: the transport through 4 lambda - 1 or k = 7 is wrong.
7. The Tuna-17 paragraph: the archived fixture (2,13) has XOR 15 and is off the support of (1,10); the ideal probabilities follow 1/2 + eta Phi_t[i,j]/4; the raw contrast 0.041504 is pooled bright minus dark; the fixture supplies no measurement of B. Sources: results/quantum_inspire/runs/2026-10-16T221133Z-zero_divisor_tuna_17/cases.json and results/quantum_inspire/secondary/zero_divisor_tuna_17.md. Falsifier: another normalization or case content in those files, or an older record of this repository that reads the fixture otherwise and stays uncorrected.
8. The formal citation: the sha256 values, the merge commit, the theorem names and what the note says those theorems prove. Falsifier: any mismatch, or a sentence that credits the provers with the native reindexing.
9. The checker rejects each mutant its tests name for the reason the test gives, and no check is a recomputation by the same code of the value it guards. Falsifier: a mutant that passes, or a check that cannot fail.

## Questions to answer

- Which sentence of the note is wider than its proof or check?
- Conjecture where nothing is posited: what does the A/B recursion determine that the note does not state (multiplicities, characteristic polynomials, the number of distinct eigenvalues, moments)? Give each its falsifier and cheapest test.
- Defects in code, claims and records, with file:line.

Print the report as your answer, ranked by consequence, every finding tied to a file:line or a command with its output, each marked proved, computed, measured or hypothesis. Under 130 lines.
