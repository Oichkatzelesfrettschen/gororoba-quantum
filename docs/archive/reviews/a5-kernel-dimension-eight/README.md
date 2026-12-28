# Review record: nullity divisible by 8, and zero divisors where s has a repeated root (gororoba-quantum PR 1395)

Tier T3 from `workspace/review_tier.py`: a producer script, its record and the findings ledger. Raw reports stay in
ignored files.

| Pass | Reader | Model | Commit read | Outcome |
|---|---|---|---|---|
| pair, first | agy | gemini-4-neon-low | caaa73247 | 4 findings; branch-tracking entries of the shared git config changed during the run, the tree did not |
| pair, second | opencode | opencode-go/subq-savant-1.4-free#high | caaa73247 | 7 findings |
| later | NVIDIA | nvidia-api/auto, answered by nemotron-3-nano-omni-30b-a3b-reasoning | d60058994, public brief | restates the earlier findings and stops in mid-sentence; no new finding. Three larger models gave no report |
| later | grok | grok-4.7 high | d60058994 | 3 findings |
| later | vibe | mistral-5-0-flash | d60058994 | 3 findings; its own mutant run was inconclusive |
| delta | agy | gemini-4-neon-low | 80fa64dbe, on the merge f99f03fa8 | 1 finding |
| full pass | agy | gemini-4-neon-high | 95a6acd85 | 7 findings; the config of the shared clone gained branch-tracking entries during the run, the tree did not change |
| full pass | opencode | opencode-go/deepseek-v4.1-flash#high, paid | 10382653a | 2 findings; confirms statements 12 and 13, the scope of the Lean theorem and the agreement of the texts |
| last local | Advisor | advisor tool | ab3601779 | no finding in the change; asked for the self-test time, the source digests and the pin decision |

vibe and grok each derived statements 12 and 13 step by step and recomputed points of every case from the
multiplication table; both confirm them.

## Findings and dispositions

| # | Reader | Finding | Disposition |
|---|---|---|---|
| A1 | agy | a value function that returns 0 passes the tests and the self-test: every tested case had nullity 0 | Fixed in d60058994: p = e_1 + 2 e_10 at q = e_2, e_16, e_17, nullity 8 each |
| A2 | agy | the scalar, nonzero case of repeated_root_item has no test and no self-test control | Fixed in d60058994 |
| A3 | agy | e_(2h) e_s = -e_(2h + s), so "p + e_(2h) q" and (p, q) differ by the sign of q | Fixed in d60058994: README and proof state the sign; the value is the same for q and -q |
| A4 | agy | case q = e_h omits the step <z, p> = 0; "q in A_6" should read A_5; the README's commit list stops at K15 | Fixed in d60058994 |
| S1 | opencode | row A5-786 reads `proved` for a written argument | Refuted: docs/evidence/a5-exceptional-fibers/ledger.py defines `proved` as "a complete argument or exact computation decides it over the stated fields"; the row's basis and falsifier say that no proof checker has verified it, and rows A5-770 and A5-785 use the word the same way |
| S2 | opencode | V = W is asserted for q = e_h | Fixed in d60058994 (the step of A4) |
| S3 | opencode | the block forms and dim U_1 = dim ker L_((p, r)) are stated without proof | Fixed in d60058994: derived in nullity-eight-proof.md |
| S4 | opencode | the clause at \|p\| = 1 with p not orthogonal to q has no control | Fixed in d60058994: validate pins 450 departures, and a test reads all 15 points |
| S5 | opencode | the box sentence includes c = 64, where q = e_0 | Fixed in d60058994 |
| S6 | opencode | repeated_root_item does not recheck the doubling-unit facts its conclusion uses | Fixed in d60058994: field "doubling_unit" |
| S7 | opencode | the order of prediction and run cannot be read without history | Boundary: git log shows a1f9407a1 and 9b85b7af4 before 9380550fd, and agy read it |
| G1 | grok | a value formula wrong only at \|p\|^2 = 3 passes the self-test | Fixed in 80fa64dbe; the mutant now fails |
| G2 | grok | the power identity behind fact 3 of the proof needs x in span(1, u) | Fixed in 80fa64dbe: the fact follows from the skewness of R_u |
| G3 | grok | row A5-786 speaks of two conditions, and one case has three | Fixed in 80fa64dbe |
| V1 | vibe | validate pins neither the unit-norm tally nor the control row of K18 | Fixed in 80fa64dbe |
| V2 | vibe | "q only through L_q^2" does not give the invariance under q -> -q | Fixed in 80fa64dbe: S^2 with S = L_q R_p does |
| V3 | vibe | the self-test omits two fields of the scalar row | Fixed in 80fa64dbe |
| V4 | vibe | possible surviving mutants: a scalar test without squares, and e_h among the forms | The first survived and is fixed in 80fa64dbe; the second fails the self-test through the doubling-unit field |
| D1 | agy, delta | the \|p\|^2 = 3 control reads one case of q | Fixed in the commit of this record: the test reads all three |
| H1 | agy high | the third value passes both checks with max in place of the sum | Fixed: p = e_1 + e_2 + e_9 at s = 50 has both kernels nonzero, nullity 16 |
| H2 | agy high | nothing fails when the doubling-unit test is replaced by true | Fixed: `doubling_unit_holds` reads false on a reflection and on a form that commutes |
| H3 | agy high | three further value and form mutants fail in the tests and pass the self-test | Fixed: the self-test holds the same points and the A_5 control |
| H4 | agy high | fields of `mechanism_item` and the squarefree flag have no failing control | Fixed: with e_8 or e_15 in place of e_16 each field fails, and a shift on e_1 changes the flag |
| H5 | agy high | statement 12 writes r for an index and for an element | Fixed |
| H6 | agy high | facts 2 and 3 of the proof leave out "nonzero" and the left-handed identity | Fixed |
| H7 | agy high | "for no w" lacks "pure"; row A5-773 lacks the scope of the Lean theorem | Fixed |
| P1 | opencode | the commutant and the anticommutant can swap unseen | Fixed: `pencil_symmetry` reads 2 and 0 at diag(1, 2) |
| P2 | opencode | the doubling-unit field of a repeated-root row can be a constant | Fixed: with e_8 or e_15 in place of the doubling unit the field is false |
| C1 | Advisor | the added controls may exceed the 2 s of the self-test gate; the source digests may lag the merge of main; the pin is undecided | Checked: 0.8 to 1.0 s; the digests equal the files; `ci/gororoba_math.pin` stays, since `math_sources.py` reads `rocq/quantum` alone and the Lean file is cited by path, commit and sha256 |

Eight mutants of the script, among them those of H1 to H4, fail the self-test; the unchanged script passes it in the same
directory.

## Open questions from the readers

At nullity 8, s has a repeated root for every pure w exactly when every C_u C_v + C_v C_u, u and v outside {0, h}, is
scalar (vibe, grok). Both conjecture that A_5 holds no such zero divisor. The families the record reads hold none; a
point outside them, tested by `repeated_root_item`, would refute it. grok asks whether some pure p of norm 1 has
8 dividing the nullity of (p, q) for every basis unit q.
