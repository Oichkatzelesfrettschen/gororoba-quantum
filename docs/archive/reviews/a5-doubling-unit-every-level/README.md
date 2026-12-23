# Review record: every-level compression law (gororoba-quantum PR 1390)

Tier T3 from `workspace/review_tier.py`: a producer script, its record, the findings ledger and a gate entry. The pair
read head a7161f985 on one [brief](brief.md). Fixes and two new predictions landed as a4d7dbc3b (K14 prediction),
0faaab363, fd293a983 (K15 prediction), 4a6abd546 and eb95c3e4a. Raw reports stay in ignored files.

| Seat | Reader | Model, effort | Commit read | Outcome |
|---|---|---|---|---|
| pair, first | agy | gemini-4-neon-low | a7161f985 | report, 1 defect, two structure leads; tree unchanged |
| pair, second | opencode | opencode-go/subq-savant-1.4-free#high | none | failed attempt: provider.no-route, "Model unavailable" (04:38Z); `opencode-redteam.sh --list` showed no Go or Zen free row |
| pair, second (fallback 1) | agy | claude-sonnet-5-5-high | a7161f985, detached checkout | report, 3 important and 3 minor findings, three structure leads; tree unchanged |
| T3, owner's pick | NVIDIA | nvidia-api/auto, answered by nemotron-3.5-lightning-30b-a3b | fcb3705df, public brief with the sources inlined | report, no defect; the ultra and super-vl rows ended at their length limit with no report text |
| T3, owner's pick | opencode | opencode-go/subq-savant-1.4-free#high, the first Go always-free row of the pick order, on the extended [brief](brief-savant.md) | 6771803c9 | report, 1 important and 8 minor findings, four structure leads; its sandbox refused the interpreter; tree unchanged. The first attempt (04:38Z) and the listing until 09:14Z found no row |
| last | Advisor | advisor tool | fac117b14 with this table | see "Advisor" |
| last, second read | Advisor | advisor tool | eccc147fe, Savant's findings alone | see "Advisor" |

The fallback seat ran twice. The first run read the session worktree while that tree moved under the fixes, so the
session stopped it (04:47Z) and reran the seat on a detached checkout at a7161f985. That run exited 5 because another
session's worktree creation added branch-tracking entries to the shared git config during the run; the runner's state
file shows those entries alone, and the report is complete. The brief's title first carried command output in place
of the pull-request number; both completed reports read the intended head.

## Findings and dispositions

| # | Reader | Finding | Disposition |
|---|---|---|---|
| 1 | agy 1, Sonnet 1 | validate pins the A_7 total and key set, not the six counts; Sonnet adds the first-point labels and the 1,016 / 24 split of K12 | Fixed: exact tally in 0faaab363, labels of both A_7 boxes and the K12 split in 4a6abd546; pytest mutates the A_7 tally, the wide tally and the K12 split |
| 2 | Sonnet 2 | KernelParity.v is absent at `ci/gororoba_math.pin` (53ebc0759), and the citations are prose that `math_sources.py` never reads | Fixed in eb95c3e4a: all 40 cited sources keep their sha256 at ac1345cd6, which holds KernelParity.v with the cited digest and lists it in `_RocqProject`; the pin moves there, and claim `a5-compression-spectral-law` pins KernelParity.v. The ten gates that need gororoba-math and the two kernel-branching gates pass with `GOROROBA_MATH_REQUIRED=1`. CDTowerZeroDivisors.v and LeftMulMatrix.lean lie outside `rocq/quantum`, the one directory `math_sources.py` reads, and stay cited by path, digest and commit (README) |
| 3 | Sonnet 3, agy lead 2 | every A_7 nullity of the K11 box is divisible by 8, so K11 never reads the mechanism at k = 4 mod 8 | Fixed: K14 (predicted in a4d7dbc3b, tested in 0faaab363) scans 32 < b < 41, finds nullity 28 on 144 points and holds the mechanism at the first point of each nonzero nullity |
| 4 | Sonnet 4 | K13 follows from K9 (a): J_K^2 = -I and the irreducible x^2 + 1 force (x^2 + 1)^(k/2) | Fixed in 4a6abd546: README statements 9 and 11 and A5-774 count them as one line of evidence |
| 5 | Sonnet 5 | the K10 controls flip entries that break all three identities, and the opposite algebra passes them | Fixed in 4a6abd546: the self-test requires the opposite algebra to keep the three identities and fail the doubling rule, and a skew-preserving flip of (3, 5) and (3, 6) to break conjugation and anticommutation |
| 6 | Sonnet 6 | the evidence-class sentence names statement 4; statement 9 is silent on y = 0 | Fixed: the sentence names statements 9 and 11 (4a6abd546), and statement 9 names y = 0 as Proposition 3.20 of the eigentheory paper for pure w |

The owner chose, at the T3 offer, another OpenCode Go always-free reader and the NVIDIA route. The NVIDIA report
confirms each of the six claims of its [brief](brief-nvidia.md) and names no defect. Its structure items repeat open
items of the README: generic squarefreeness away from the listed points, the divisibility by 8, the two sources outside
`rocq/quantum`, the written step and the width scan past n = 11. Its second item reads nullity 28 as a contradiction
of the divisibility by 8, which the README confines to the box with b < 32; no change.

## Savant findings and dispositions

| # | Finding | Disposition |
|---|---|---|
| S1 | the A_7 first-point rows are pinned by label, not by their recomputed kernel, and the family's `kernel 8` count is never required | Fixed in eccc147fe: validate requires each first point's kernel and the family count, and pytest mutates both |
| S2 | the squarefree-constant flag of K15 follows from the shift, since a translate keeps squarefreeness | Fixed in eccc147fe in the README: one line of evidence; the flag stays as a restatement |
| S3 | y_0 = 0 is Lemma 9.4 of [DDD], not 9.5 | Refuted on the page: Lemma 9.5 of the hashed v1 PDF (sha256 3caddaf6d09b32b76ac4e4081ca0ebd0115d41aff0e94a77581fca85fab9c9a5) states "Every zero-divisor in A_n is orthogonal to C_n", which is y_0 = y_h = 0, and Lemma 9.4 (every zero divisor is imaginary) is a step of its proof. eccc147fe cited both, from the reading note's pairing; the next commit restores Lemma 9.5 alone |
| S4 | conjugation reversal is neither (i) nor (iv) | Fixed in eccc147fe: statement 9 names it as the anti-automorphism property of the involution |
| S5 | at w_h = 0 the kernel block has the single eigenvalue 0 | Fixed in eccc147fe: the block's characteristic polynomial is written for every w_h |
| S6 | Proposition 3.20 needs nonzero w; the claim's statement omits y = 0 | Fixed in eccc147fe: README and claim |
| S7 | the step from even multiplicities to rational s is not written | Fixed in eccc147fe: statement 9 adds the monic square root and the pairing of +- i beta; the Advisor's second read added the eigenvalue-0 case and renamed the root r, apart from statement 11's q |
| S8 | "squarefree for generic w" reads wider than the points with a witness | Fixed in eccc147fe: statement 11 restricts it to those points |
| S9 | the claim says `math_sources` cites two files it never reads | Fixed in eccc147fe: the claim's boundary cites them itself |

Savant's leads stay open: the b = 32 boundary, a conjugation structure on ker L_y that would force 8 | dim E when
L_y L_(w') K = 0, the A_6 reduction, and a second complex structure at the wide points. An exploratory census outside the
record reads b = 31 as nullities 0, 8 and 16, b = 32 as nullity 0 on all 512 points, b = 33 as 0, 16, 24 and 28, and
b = 41 as 0, 8, 12, 16, 24, 28, 32 and 40.

## Structure leads from the readers

- **Commutant split (agy lead 1).** The 30-unit anticommutant had the commutant's dimension at all seven named points.
  Adopted with a proof: conjugation by J_K splits the 30-unit anticommutant into the 31-unit anticommutant and the
  operators that commute with J_K, onto which X -> J_K X carries the commutant. Statement 6 states it, and validate
  requires the dimension identity (0faaab363).
- **Divisibility by 8 (agy lead 2, Sonnet H2).** agy proposed that y sits in a subalgebra with bit 5 clear when
  c < 96. An exploratory run, outside the record, refutes that as the cause: 96 <= c < 128 gives the same nonzero tally
  as 64 < c < 96, and the nullity is not invariant under c -> c xor 32 (4,096 of 7,424 points differ). Sonnet reduces
  ker L_y for y = (a, +- e_m) to the kernel of (L_(e_m) R_a)^2 + I on A_(n-1) (400 of 400 sampled points agree) and
  conjectures that a in A_(n-2) forces a second quaternionic structure. Open; the README names it, and one point with a
  in A_5, y in A_7 and nullity 4 mod 8 refutes the conjecture.
- **Squarefree locus (Sonnet H1).** The roots of s are -(alpha_j^2 + w_h^2), so D_y depends on w' alone. Adopted as
  K15 (predicted in fd293a983, tested in 4a6abd546): s_t(u) = s_0(u + t^2) for four values of t at eight points, and
  the same check on e_15 fails (self-test).
- **Second complex structure (Sonnet H3).** L_(e_32) and L_(e_96) anticommute with only part of the other units, and
  ker L_y is not stable under L_(e_32) at the five K11 first points; Sonnet reads L_(e_64) as the only unit
  anticommuting with all others. Recorded, not replayed.

## Advisor

The Advisor read fac117b14 with the dispositions above. It re-derived the commutant split of statement 6, the root
shift and discriminant argument of statement 11 and the y = 0 case, and found no gap. Its items:

| # | Item | Disposition |
|---|---|---|
| A1 | the pytest mutants for finding 1 add 1 to one count, which the older total check already rejects | Fixed: a new test moves one count between two nullities of each A_7 tally and renames one first point, and each mutant fails on the new require's own message |
| A2 | `ledger.py --check`, the gate-manifest and results-index tests and the hosted fast checks have not run since the last edits | Run after the last edit; results in the pull request's validation section |
| A3 | the y = 0 case restates Proposition 3.20 of the eigentheory paper for pure w | Fixed: statement 9 and the novelty bound say so |
| A4 | the gate count in finding 2, the client-configuration detail in the opencode row, the placeholders of the pull-request validation line, and the missing NVIDIA and Advisor rows | Fixed in this record and the pull-request body |
| A5 | the claim pins result.json, which embeds the script digest, so any later script edit regenerates the record and updates the claim | Recorded for the hosted round |

The Advisor's second read (eccc147fe, Savant's findings alone) held S1, S2 and S4 to S9, found that S3 rested on the
reading note, and asked for the page check above. The other items were applied: the 07:37 PT resume job deleted once the
OpenCode row returned, the pull-request body brought to the current head, this record's rows, and the extended brief
archived. It also read the local `qet_chain_reference` failure, which is host-dependent: the hosted `tests (core)`
and `tests (scripts)` shards pass on origin/main 263f18be7 (run 51285444247).

## Hosted Codex round

One round on df58702b6 (usage 79 percent remaining, live read). Every hosted check on that head passed.

| # | Finding | Disposition |
|---|---|---|
| C1 (P1) | the `docs/README.md` map row states generic squarefreeness without its scope and "not for every w" without nullity at least 8 | Fixed in 3aafc9b09: the row restricts the first clause to the points with a witness and the second to w = e_h at nullity at least 8 |
