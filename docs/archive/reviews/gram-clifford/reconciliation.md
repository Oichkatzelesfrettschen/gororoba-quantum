# Review record: real spectrum of the signed XOR Gram map

Pull request 1336, branch `research/gram-clifford-gap-64`. Tier T3 (over 300 changed lines). First pass: agy on gemini-4-neon-low, Savant and
Nemotron. Second pass, chosen by the owner: Grok, Qwen and a free Nemotron run on `brief.md`. The Advisor read last, at 25fecf550, and found no fault.

## First pass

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

## Second pass

| Reader | Finding | Disposition | Evidence |
|---|---|---|---|
| Qwen 1 | the note denies the finite check of B's spectrum | survives, fixed in 98053d58c | the sentence names check_spectra |
| Qwen 2 | the D = 256 comparison runs in the script, not in a gate | boundary | the note names the script; the tests stop at D = 64 |
| Qwen 3 | no A eigenvector is checked at D = 8 | survives, fixed in 98053d58c | the note states D = 16 to 256 for A |
| Qwen 4 | the entry count is stated, not derived | survives, fixed in 98053d58c | derivation from the four-fold copy |
| Qwen 5 | digests unverifiable in the reader's harness | boundary | verified by the acting session at the merge commit |
| Qwen conjecture | border roots are integers exactly for h = 2, 4, 8, 32, 8192 | proved elsewhere (Nagell 1948), added in 98053d58c | first irrational level D = 32, tested |
| Nemotron b 1 | extreme_vectors checks a few labels only | refuted | the note claims the ends for those eigenvectors; check_spectra covers every nonzero label |
| Nemotron b 2 | the border at k = 0 holds 0 and not 1 | refuted | with no representative the block is the single center coordinate with entry 0 |
| Nemotron b 3 to 5 | the recursion, the intervals and the gap hold | no finding | - |
| Grok 1 | nonnegative values at both ends do not enclose the two border roots | survives, fixed in 25fecf550 | the value -2k at 0 gives the sign change |
| Grok, claims 1 to 9 | recomputed at D = 4 to 64 | no finding | - |
| Grok, not stated: characteristic polynomials, distinct counts, power sums | they follow from the multiset recursion | boundary | the note gives the recursion |
| Grok, not stated: A vanishes at t = 1 on every level | correct | boundary | t = 1 copies the zero channel of D = 4 |
