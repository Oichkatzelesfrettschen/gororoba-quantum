# Review record: GPT-Ada preprint crosswalk

Tier T3 by the size rule of `workspace/review_tier.py` in gororoba-infrastructure (over 300 changed lines; 632 added
lines at the reviewed head). Readers on one brief (`docs/local/briefs/gpt-ada-crosswalk-review.md`, ignored) at head
0bc992b6b, static reads only: agy on gemini-4-neon-low, and two free opencode readers through
`workspace/opencode-redteam.sh` on a public brief, opencode/muse-ember-1.1-free#high (Muse) and
opencode-go/subq-savant-1.4-free#high (Savant), both at USD 0. Muse's harness refused reads outside the worktree, so it
took the workspace rules from the repository guide; Savant's harness refused its shell, so it read files and checked
arithmetic by hand. The Advisor reads last. Fixes land in 2bf3f61bc, 2059fb32c and db3623d0b.

| Reader | Finding | Disposition |
|---|---|---|
| agy | Work-ledger row identifiers in the note and in predictions.md break the workspace rule that keeps pool ids out of other repositories | survives: the note lists its open items by content, and predictions.md names the audit in words (results.md records that one-reference change) |
| agy, Muse, Savant | Home-relative export paths in the note | survives: the note names the owner's 2026-10-27 ChatGPT export without paths |
| Muse | Thread titles of private conversations in the verdict table | survives: titles removed, months kept |
| Muse | Private-repository file paths and sha256 fragments | survives in part: the full sha256 replaces the fragments and the paths go; the repository name stays, the form the documents repositories admit |
| agy, Muse, Savant | The window law q^2/(4pr) is false for unequal exponent spacing (Savant: p, q, r = 1, 3, 4, A = B = 1, C = 0.1 has a positive minimum at A C / B^2 = 0.1) | survives: note, results and script state and check it for r = 2q - p only, the script deriving the stationary quadratic and its discriminant symbolically |
| Muse | The script labels the window endpoints by comment and does not derive the minimum | survives: the general block derives the stationary quadratic and solves its discriminant for the upper end |
| agy, Muse | The n + 5 proof omits the adjoint identity, the projection that isolates e_(2^n), the rank-one lemma's proof and the base case | survives: results.md carries a six-step proof; the script checks L(e_i)^T = -L(e_i) and L(e_i)^2 = -I on every basis unit through A_7 |
| Savant | The rank-one dichotomy is false: span{E11, E22} shares no column or row | refuted: E11 + E22 has rank two, so that span is no rank-at-most-one space; the proof's step 5 gives the two-line argument |
| Muse | Moreno's doubling convention is applied to cd_core coordinates without a citation | survives: the note and results cite the convention match in docs/notes/papers/math-0404395.md |
| Muse, Savant | "No Cayley-Dickson algebra reaches the Kitaev-Wen family" is false: A_7 carries eleven on R^128 | survives: the note states that Cl(0,11) = M_16(H) + M_16(H) splits R^128 into two 64-dimensional invariant subspaces, so the family appears only as a restriction that no Cayley-Dickson product singles out |
| Savant | "Equals rho(2^n) exactly at n = 3, 4, 5" contradicts n = 2 | survives: every statement reads "among n >= 3", and n <= 3 holds trivially |
| Muse | "Irreducible Cl(0,9) module" is asserted | survives: the note cites Cl(0,9) = M_16(C), whose irreducible module is C^16 = R^32 |
| Muse | The script never checks L(e_i)^2 = -I | survives: `units_are_complex_structures` in every level row |
| Muse, Savant | The identity L(e_i + s e_j)^2 = -2I + s{L_i, L_j} does not by itself give singularity | survives: the note separates the identity (non-alternative) from the computed set equality (A_4) and the paper note's finite observation (A_5, 342 = 2 x 171) |
| Muse | The pair coincidence reads only the t = +1 half of the zero-divisor corpus | survives: the check reads every signed row of `sedenion_zero_divisor_corpus`; the equality holds |
| Muse, Savant | The P7 search is not retained; 40 starts became 12 without code or seeds | survives: `scripts/gpt_ada_general_subspace_search.py` and its test are committed, the seeds come from a QRNG draw through allocation rows, and the four run records sit in docs/evidence/gpt-ada-crosswalk/p7-search/; the 12-start deviation stays recorded |
| Savant | A collapsed generator costs 256 at dim 64, not 1 | refuted: each Clifford term carries 2 g_ij I with g_ij = 0 for the collapsed generator, so only the Gram term (0 - 1)^2 = 1 remains; every refused case floors at 1.0 to 14 digits |
| Muse, Savant | The test stops at level 6 while results.md tabulates level 7 | survives: the test asserts the table through level 7 |
| Muse, Savant | The Stasheff test checks a literal False | survives: the function returns the computed associator (2 e_7) and the test reads it; the reduction itself is the stated argument [T] |
| Muse | cd_span_a6 is the literal 6 + 5 | survives: it comes from the level-6 row and the register check requires it below eleven generators |
| Muse | --max-level below 2 returns an empty table | survives: the table refuses it, with a test |
| Muse | The wall-flux and Casimir exponents lack their arithmetic or source tag | survives: the note gives rho^(-10 - (1 + 2(5/2 + 1))) and tags the length assignment and the -11 as the paper's [P] |
| agy, Savant | Width 1/49 in the prediction against 1/48 in the results; the left end of [192/49, 4) is closed | survives: results.md explains the two normalizations and records the closed end as the prediction's error |
| Savant | "Limit 11/8" is loose | refuted in substance: with the simultaneous update both coordinates tend to 11/8; the record now says so |
| Muse | The archive counts, the notation filter and "densest threads" have no retained script or definition | boundary: the counting scripts read the private export and stay with it; the records define the recurrence threshold and "densest" and mark the counts as unreplayable from the public tree |
| Muse | The E8 trace record does not say how it was run | survives: the note says the cross-check ran from a clone on 2026-12-21 and the Lean build did not |
| agy | Conjecture: maximal basis spans double by placing a span in either half | open: the count 2^(n-3) at n = 8 is an open item |
| agy | Conjecture: the non-anticommuting pairs exceed the zero-divisor pairs from A_5 on | refuted at A_5 by record: the paper note finds the 342 alternative two-term elements equal to the full-rank ones, so every non-anticommuting pair gives zero divisors there; A_6 is an open item |
| Muse, Savant | Conjecture: the coincidence holds at A_5 and A_6 | holds at A_5 by the same record; open at A_6 (1518 pairs, exact ranks) |
| Savant | The deficit is positive from n = 6 on | holds: 4a + 2^b - b - 5 for n = 4a + b, as the note states |

Gate on the final head (compute workstation, Python 3.13.18): the ten tests of the two crosswalk test files pass;
ruff format, ruff check and mypy pass; `tests/ci/test_seed_provenance.py` outside its audit marker fails the same two
literal-scan shards on this branch as on origin/main, where the 3.13 interpreter cannot parse two unrelated scripts
written for 3.14; the reserved and allocation rows validate.
