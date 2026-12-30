# Review record: Lean citations of the two-term doubling rule

The change corrects rows A5-177 and A5-262 of the [findings ledger](../../../evidence/a5-exceptional-fibers/ledger.tsv):
A5-262 cites the Lean proofs of its recursion, and both rows hold in characteristic other than 2 (`odd`) instead of
over every field (`any`). Tier T2 (structured data).

## Readers

| Reader | Commit read | Findings |
|---|---|---|
| agy, gemini-4-neon-low | 31e58b03b | 3; it confirmed the digests and the `odd` label |
| opencode, subq-savant-1.4-free (Go), high | 31e58b03b | 4; its sandbox refused `sha256sum`, so it left the digests unverified |

## Findings

| # | Reader | Finding | Disposition |
|---|---|---|---|
| 1 | agy | The bound D/2 - 4 fails for zero counts at D = 1, 2 and 4; the theorem assumes a nonzero count | Fixed in d163840eb |
| 2 | agy | The falsifier of A5-262 names pairs below D = 512, a range its basis already covers | Fixed in d163840eb |
| 3 | agy, Savant | Further rows marked `any` state nullities that fail in characteristic 2: A5-206, A5-207, A5-234, A5-243 and A5-317 | Boundary: a recomputation over F_2 confirms them and adds A5-208, A5-209, A5-210, A5-212 and A5-213; the owner chose one audit of every `any` row over a partial fix here |
| 4 | Savant | The claim of A5-262 does not state the same-half rule | Fixed in d163840eb: the basis names it and points at A5-261, which states it |
| 5 | Savant | The row does not cite the file that proves the maximum counts 84, 252, 684 and 1740 | Fixed in d163840eb |
| 6 | Savant | The nullity theorem for e_i - e_j needs i != j | Fixed in d163840eb |

Finding 3 counts once for both readers. The brief also covered work-tracking rows of another repository; findings on
those are resolved there.

## Advisor, on adcd85427

It confirmed the six dispositions against the Lean text and raised two points on this change.

| # | Finding | Disposition |
|---|---|---|
| 7 | A5-262 is labeled `odd`, and its basis did not carry the cd_core ranks over Q to odd characteristic, as A5-177 does | Fixed in f4b8285ca |
| 8 | This record had no Advisor section, and the pull-request text omitted the later fixes | Fixed in the commit that files this section, and in the pull-request text |

It also asked for a search for other statements that the proof is pending: three archived reviews hold such a sentence as
their finding of that date, and no current note does.

## Validation

`ledger.py --check` exits 0. Over F_2, `rank_mod` of `scripts/a5_nilpotent_idempotent_counts.py` gives nullity 8 at
D = 16 and 16 at D = 32 for every e_i + e_j. The three SHA-256 values are those of the files on gororoba-math main.
