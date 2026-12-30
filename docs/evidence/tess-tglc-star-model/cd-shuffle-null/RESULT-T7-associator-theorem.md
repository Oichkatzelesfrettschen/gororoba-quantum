# T7 result: the associator count is a theorem of gororoba-math

The count tested in T7 is proved. For nonzero distinct basis indices a and b of the Cayley-Dickson algebra of
dimension 2^k, the number of basis indices c with (e_a e_c) e_b = e_a (e_c e_b) equals 2 alignedPairCount(k, a, b) + 4,
which is 4 + d(a, b) because d = 2 alignedPairCount ([RESULT-T6e-proof-map.md](RESULT-T6e-proof-map.md)).

| Statement | gororoba-math source | sha256 prefix | Last commit |
|---|---|---|---|
| `associates a b c`: (e a * e c) * e b and e a * (e c * e b) carry the same sign | lean/GororobaMath/CayleyDickson/AssociatorSpace.lean:111 | 0686d5678d65 | d8d606437 |
| `card_associates`: #{c : associates a b c} = 2 alignedPairCount k a b + 4 | AssociatorSpace.lean:151 | 0686d5678d65 | d8d606437 |
| `finrank_assocSpace_e`: the associator space of (e_a, e_b) has that dimension | AssociatorSpace.lean:304 | 0686d5678d65 | d8d606437 |
| `finrank_ker_mixed_eq_antiAssocSpace`: the straddle nullity equals the anti-associator dimension | lean/GororobaMath/CayleyDickson/AntiAssociator.lean:79 | 1526eeb7b9a2 | |

`associates` places the free index c in the middle, the triple order that [t7_associator.py](t7_associator.py)
tests, and its hypotheses (a, b nonzero, a != b) are the script's. The file contains no sorry, admit, axiom or
native_decide (rg, at gororoba-math main 6b1982f56). The Lean build was not rerun for this record.

What T7 shows, given the theorem: the 0 mismatches at M = 16 to 1024 (1,045,506 pairs at M = 1024) replay the count
on the table of `cd_core.cd_sign` across those levels. They do not identify its sign convention. The count is
invariant under transposition (AMENDMENT-T7-control.md) and under a basis sign change, s(a, b) -> eps_a eps_b
eps_(a xor b) s(a, b): `t7_associator.py --twist`, which negates e_3, e_5, e_6, e_9 and e_12 and so changes 138
table entries at M = 16 and 858 at M = 64, also gives 0 mismatches (exploratory, run after the record). The flip35
control (29 mismatches, `t7_associator.py --flip35`) shows that the check rejects a table that is not such a twist;
the random-table control first ran from a scratch copy with seed 0 (182 mismatches); its tracked rerun, `--random` with QRNG seed 43195 (index 519 of docs/evidence/anu_qrng/draw-2026-12-21T200802Z.json), gives 191 mismatches at M = 16. The per-a checks run through parallel.ordered_map, and the M = 256, 512 and 1024 replays on that path give the retained pair counts (64770, 260610, 1045506) with 0 mismatches.
M = 256 lay inside the exploratory range of the prediction; the fresh levels are 512 and 1024. T7 is a replay of a proved
statement, not evidence for an open one.

## Corrections to earlier records of this directory

Each line below called the count open or unproved. The lookup behind them searched AnticommutingAssociator.lean
alone; the theorem lives in AssociatorSpace.lean.

| Record | Line | Now reads |
|---|---|---|
| RESULT-T6e-proof-map.md | 34 ("Exploratory, unproved: ... 4 + d") | proved: `card_associates` |
| RESULT-T6f-closed-form-and-associator.md | 1, 12, 13, 15, 16, 17 ("open lemma", "conjecture") | proved: `card_associates`, `finrank_assocSpace_e` |
| PREDICTION-T7-associator.md | 2 ("Claim (conjecture)") | the claim is a theorem; the run is a replay |
| AMENDMENT-T7-control.md | 16 ("It is unproved") | proved; the control result stands |

The earlier records keep their bytes; this record supersedes those lines.
