# Review record: GPT-Ada preprint crosswalk

Tier T3 by the size rule of `workspace/review_tier.py` in gororoba-infrastructure (over 300 changed lines; 632 added
lines at the reviewed head). Readers on one brief (`docs/local/briefs/gpt-ada-crosswalk-review.md`, ignored) at head
0bc992b6b, static reads only: agy on gemini-4-neon-low, and two free opencode readers through
`workspace/opencode-redteam.sh` on a public brief, opencode/muse-ember-1.1-free#high (Muse) and
opencode-go/subq-savant-1.4-free#high (Savant), both at USD 0. Muse's harness refused reads outside the worktree, so it
took the workspace rules from the repository guide; Savant's harness refused its shell, so it read files and checked
arithmetic by hand. The Advisor read last, on the record and head 90a0798f9. On the owner's choice of one free opencode reader for the
post-review delta (0bc992b6b..fb27367db), hy4-flash, DeepSeek and Muse refused with the Zen free-usage limit, and
opencode-go/subq-savant-1.4-free#high answered at USD 0. The readers saw 0bc992b6b only: the search script, the QRNG
rows, the six-step proof, the exact singularity check and the A_7 volume element came after their reads and carry the
Advisor's review alone. Fixes land in 2bf3f61bc, 2059fb32c, db3623d0b and the commit after the Advisor.

| Reader | Finding | Disposition |
|---|---|---|
| agy | Work-ledger row identifiers in the note and in predictions.md break the workspace rule that keeps pool ids out of other repositories | survives: the note lists its open items by content, and predictions.md names the audit in words (results.md records that one-reference change) |
| agy, Muse, Savant | Home-relative export paths in the note | survives: the note names the owner's 2026-10-27 ChatGPT export without paths |
| Muse | Thread titles of private conversations in the verdict table | survives: titles removed, months kept |
| Muse | Private-repository file paths and sha256 fragments | survives in part: the full sha256 replaces the fragments and the paths go; the repository name stays, the form the documents repositories admit |
| agy, Muse, Savant | The window law q^2/(4pr) is false for unequal exponent spacing | survives: note, results and script state and check it for r = 2q - p only, the script deriving the stationary quadratic and its discriminant symbolically |
| Savant | Witness p, q, r = 1, 3, 4, A = B = 1, C = 0.1 has a positive minimum at A C / B^2 = 0.1 | refuted as a witness (Advisor): that minimum has V about -98; the conclusion survives by the scaling rho -> lambda rho, and the script checks the witness (10, 1000, 4500) at ratio 9/200 |
| Muse | The script labels the window endpoints by comment and does not derive the minimum | survives: the general block derives the stationary quadratic and solves its discriminant for the upper end |
| agy, Muse | The n + 5 proof omits the adjoint identity, the projection that isolates e_(2^n), the rank-one lemma's proof and the base case | survives: results.md carries a six-step proof; the script checks L(e_i)^T = -L(e_i) and L(e_i)^2 = -I on every basis unit through A_7 |
| Savant | The rank-one dichotomy is false: span{E11, E22} shares no column or row | refuted: E11 + E22 has rank two, so that span is no rank-at-most-one space; the proof's step 5 gives the two-line argument |
| Muse | Moreno's doubling convention is applied to cd_core coordinates without a citation | survives: the note and results cite the convention match in docs/notes/papers/math-0404395.md |
| Muse, Savant | "No Cayley-Dickson algebra reaches the Kitaev-Wen family" is false: A_7 carries eleven on R^128 | survives, stronger than stated: the chain volume element omega = L_1 ... L_11 squares to I, commutes with the chain and has trace 0 (Advisor's test, computed), so its eigenspaces are two 64-dimensional halves each carrying the eleven-generator family; the note says the register is half of A_7 |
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
| agy | Conjecture: the non-anticommuting pairs exceed the zero-divisor pairs from A_5 on | refuted through A_6: exact determinants make L(e_i + s e_j) singular for both signs exactly at the non-anticommuting pairs (588 at A_5, 3036 at A_6), confirmed at A_6 by an independent flint rank count |
| Muse, Savant | Conjecture: the coincidence holds at A_5 and A_6 | holds through A_6 (computed, as above) |
| agy | Conjecture: 2^(n-3) maximal basis spans | holds at n = 8 (span 13, 32 spans, `--max-level 8`); a proof stays open |
| Savant | The deficit is positive from n = 6 on | holds: 4a + 2^b - b - 5 for n = 4a + b, as the note states |

| Advisor | Proof step 1 rests on a finite check for "every A_n" | survives: step 1 cites the alternativity of the canonical basis units, with the check as its finite instance |
| Advisor | The seed gate was read under Python 3.13, whose parse failures could hide the new files | survives: under Python 3.14 `check_tree` passes all eight shards and `check_tree_once` passes, read without pytest |
| Advisor | The note still names the manuscripts path and quotes conversation text | survives: the path is gone and the quoted phrase is paraphrased |
| Advisor | P7 ran 12 starts, not the 40 predicted | survives: the committed runs use 40 starts per case, and the deviation is gone |
| Advisor | The tier was inferred, not read | survives: `workspace/review_tier.py --pins` prints T3 on the workstation (its infrastructure checkout could not fetch, so it read the last fetched main) |
| Advisor | The documents filing skipped lint, verify, authors' LaTeX and the fetch-ledger rows | survives in part: the fetch-ledger rows landed in gororoba-infrastructure; neither transcription holds a display block, so the lint has no input; the verify gate, the Marker rebuild with the authors' LaTeX and a page-image spot check stay open in the documents work record |
| Savant (delta) | Claims 1 to 6 of the delta brief hold: the six-step proof, the volume element, the modular determinants, the witness, the seed rows and the record wording | holds; Savant's harness refused its shell, so the read is static, with the arithmetic done by hand |
| Savant (delta) | The A_6 partition has no committed assertion | survives: `two_term_singularity` now requires the criterion at every level it runs, A_6 included, and checks that both moduli are prime |
| Savant (delta) | The note still says "twelve starts" | survives: it says forty |
| Savant (delta) | `RECORD_SEED` is referenced nowhere | boundary: a seed flag's default must be a reproduction seed that ci/reproduction_seeds.json already holds, and that ledger only shrinks, so the constant records the value the runs took and carries the allocation row |
| Codex (hosted, 5bb987a69) | P1: the multi-start loop of `search` runs independent CPU-bound starts serially, against the root rule that maps them through parallel.py | survives: `run_start` holds one start and `search` maps the starts through `parallel.ordered_map` in input order; a rerun of dim 32, k 9 over 40 starts on QRNG index 732 returns the retained defects bit for bit |
| Savant (delta) | The record names `workspace/review_tier.py` of the private infrastructure repository | boundary: the repository name and a tool path carry no address, host or credential, and earlier review records name the same script |

Gate on the final head (compute workstation): the crosswalk tests pass under Python 3.13.18 with sympy 1.14.0, numpy
2.5.5 and scipy 1.18.1; ruff format, ruff check and mypy pass; the seed ledger passes under Python 3.14.10.
