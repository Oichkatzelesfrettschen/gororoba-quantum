# Review record: the p-adic section of the ChatGPT-archive note and its exact checks

Tier T3 by `workspace/review_tier.py` on the cumulative diff from `a84e14662`, which holds pull request 1437 (merged without
this review during an owner window with gates and review suspended) and its follow-up 1443. Route: pull request, merge commit
on the owner's word. The readers worked from one [brief](brief.md), given here in its last form with neutral paths. Raw reports
stay in ignored files. The private export was outside the review: the recorded tool calls of every reader were searched for its
directory, and none opened it.

## Readers

| Pass | Reader | Commit | Result |
|---|---|---|---|
| 1 | agy, gemini-4-neon-high | `01734858b` | fix first |
| 2 | opencode, deepseek-v4.1-flash (high) | `129965c9b` | ended by the kernel's out-of-memory killer (exit 137), no report |
| 2 | opencode, iceman-free | `129965c9b` | same exit, no report |
| 2 | opencode, nemotron-3.5-lightning-free | `129965c9b` | proceed; restates the claims with no independent derivation, so it counts for little |
| 3 | opencode, deepseek-v4.1-flash (high) | `3b4e30182` | fix first |
| 4 | Advisor | `3a9730135` | no blocker in the code; two small defects and the missing rows below |
| 5 | Advisor | `b874a8fb5` (code), `9da625eb0` | proceed to the hosted round |
| 6 | Codex, hosted round | `d7e5985bf` | one finding |

## Evidence

| Check | Class | Result |
|---|---|---|
| `"$PYTHON" -m pytest -q tests/scripts/test_chatgpt_archive_padic_checks.py` | measured, Linux x64 | 3 passed |
| `ruff format`, `ruff check`, `mypy` on the script and its test | measured, Linux x64 | clean |
| `"$PYTHON" scripts/check_markdown_links.py` | measured, Linux x64 | every relative link and anchor resolves |
| Eigenvalues of the Vladimirov operator, derived again by two readers (character sums; shell counts) | proved, computed | agree with the closed form, further parameter sets included |
| Constant, tail and scale index against Kozyrev, arXiv math-ph/0012019, equation (1) and Theorem 2 | read in the source by both readers and the session | agree |
| `sh ci/pr_checks.sh` | not run locally | the hosted `pr.yml` run on the head is the verdict |

## Findings of the first pass (fixes in `ef57d99eb`, `9e8bdec1f`, `129965c9b`, `3b4e30182`)

| Finding | Disposition |
|---|---|
| The bound on C_n / n^beta is false for negative integer beta | Fixed: beta >= 0 |
| The carry lemma count left out 63 pairs with Phi f = 0, and the shift was unnamed | Fixed: exact failure set and closed count checked; the shift is named |
| `excess = 0` at the start made "equality reached" untested | Fixed: it starts below every value |
| "as every doubling does" contradicts an earlier line of the note | Fixed |
| Cl_(n+1) against Cl_n + Cl_n as algebras holds for some n | Fixed: "not in general" |
| Vladimirov: the order alpha and the constants were unstated | Fixed |
| Five functions had no pinned value | Fixed |
| Constant-only checks and a loose tolerance | Fixed |
| Times without a host role | Fixed |
| Missing conditions: n >= 1 for exp(9), n >= 2 and m != 0 for the Connes distance, nu != 0, multiplicity 1, m <= 4 for the periods, a positive golden ratio, nonzero x | Fixed |
| "covering" means a partition; the residue fact modulo 8 is one step of the quaternion proof; (2 - K)/3 was unchecked | Fixed |
| Negative powers need bounded digits | Refuted at first, since base-p digits are bounded by definition; the third pass raised it again and the sentence now says so |
| Sentences tagged [T], [P] or [R] have no computed check | Boundary: [E] alone marks a computed sentence |
| Conjectures: recurrence of the cut counts, closed count of carry violations, complex f, averaging form of L | Adopted with checks |

## Findings of the third pass (fixes in `3a9730135` and `b874a8fb5`)

| Finding | Disposition |
|---|---|
| The valuation is an exponent, not a power | Fixed in `3a9730135` |
| The cut counts hold for 0 < L < 2^D | Fixed in `3a9730135` |
| The rearrangement x = 1 + p/x was an identity that uses no root | Fixed in `b874a8fb5`: the positive root is substituted |
| A chained comparison held two literals | Fixed in `3a9730135` |
| The minimum-norm check restates abs_p(0) = 0 | Boundary: the vanishing of that norm at the unit 1 is the whole counterexample |
| The message on the indicator of a point said the opposite | Fixed in `3a9730135` |
| `constant_rescaling` checks less than its sentences | Fixed in `3a9730135`: the item says which two sentences are computed |
| The weighted series checked three terms and never phi | Fixed in `3a9730135`: phi^n = F_(n-1) + F_n phi replayed to n = 300 |
| -1 as a sum of four squares in Q_2 was unnamed | Fixed in `3a9730135`: the sentence gives x^2 + 2^2 + 1 + 1, which is the check that w conj(w) = 0 |
| The docstring called all arithmetic exact, and its times were not reproduced | Fixed in `3a9730135`: three exceptions named, ranges from two sessions |
| Removing the eigenvector check left the tests green | Fixed in `3a9730135`: the test applies the operator to its own vectors and to a sum of two levels |
| Partial pins (composition defect, digits of 1/5, distances, product formula) | Fixed in `3a9730135` and `b874a8fb5`: whole values pinned |
| The cover count was not compared with every partition | Fixed in `3a9730135` at depths 3 to 5 |
| The script requires the count of depth 3 alone | Boundary: the recurrence ties depths 3 to 10 in the script, and the test pins each count |
| The check \|1/n^2\|_3 >= 1 follows from the definition and backs no sentence | Fixed: removed after the final Advisor pass |
| The product of p^(-n) is computed at p = 2, 3 and n = 10 alone | Boundary: the partial products p^(-n(n+1)/2) tend to 0 for every p, and p^(-55) is the value the note quotes |
| -1 as a sum of two squares is computed for five odd primes | Boundary: the sentence carries its proof for every odd p, the count of squares modulo p and Hensel's lemma ([T]) |
| Finite ranges behind general sentences: exp(9), Connes, x^2 = 1 for odd p | Fixed: a one-line proof stands in the note or the docstring ([T]) |
| log(1 + x) is tested at p = 7, x = 1 alone | Boundary: one point refutes the quoted general claim |
| Effective resistance is computed for C_5 to C_7 | Boundary: it is the series-parallel formula of d and n - d unit resistors |
| 4,032 pairs exclude f = 0; the four finite sums agree to their stated digits; the recurrence needs an integer p >= 1 | Fixed in `3a9730135` |
| Conjecture: the carry count for every b | Adopted in `b874a8fb5` with a proof |
| Conjecture: equality case of the Connes bound | Adopted in `b874a8fb5` from the sum-of-squares form of the first reader |
| Conjecture: the cut recurrence for every D | Open: replayed at D = 6 to 10. The first reader gives a three-state automaton with characteristic polynomial x^3 - x^2 - 2x + 1; its derivation is not checked here. Falsifier: a depth above 10 that breaks it |

## Advisor

| Finding | Disposition |
|---|---|
| The four-squares check added in `3a9730135` repeated the line above it | Fixed in `b874a8fb5`: removed |
| The first paragraph said that no paper was opened | Fixed in `b874a8fb5`: Kozyrev's is excepted |
| Several findings of the third pass had no disposition | Fixed: the table above |
| Final pass on `b874a8fb5` (code) and `9da625eb0` (this record): the carry count, the sum-of-squares form and the root check hold; three leftovers of the third pass had no row | Fixed: the three rows above |

## Hosted Codex round

| Finding | Disposition |
|---|---|
| The limit of the lattice sum is stated as computed, while the script evaluates R = 200 against a typed decimal and a closed form from memory | Fixed in `8b5474891`: the docstring derives K = pi gamma + 4 beta'(1) by partial summation, the script computes it from Stieltjes constants and compares it with the closed form at 30 digits, and the typed decimal is gone |
