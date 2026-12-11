# Review of the germ falsifier replays of A5-283 and A5-325

The change retains two falsifier runs of 2026-12-11 and updates two ledger rows of
[ledger.tsv](../../../evidence/a5-exceptional-fibers/ledger.tsv). Four claims carry the review:

1. The quotient lengths q_N of the X- header and the E8-bar -> VB header agree at N = 2 to 12 (p = 32009, dp), so the
   falsifier of A5-325 does not fire on those cases.
2. Singular's slimgb with degBound = N returns the same sorted reduced basis as the unbounded run on J + m^N of
   E8-bar -> VB at N = 9 to 13. The fix round showed this equality uninformative (slimgb does not honor degBound on
   this input), so the falsifier of A5-283 cannot fire for slimgb; std with degBound = N equals std unbounded at
   N = 9, 10 and 11, and the N = 15 certificate stays unrun.
3. `germ_quotient_lengths.py --check` and `slimgb_degbound.py --check` replay the retained records and fail on a
   record that differs or a run that falsifies the claim.
4. The records state their prediction and rerun provenance and overclaim nothing beyond the listed cases.

Two readers ran on the branch head ff31aad2f: codex (gpt-6.2-sol, medium) and agy (Gemini 4 Neon, medium). Each finding
was checked against the source. Ten findings arrived; two pairs are the same defect, and every finding holds. The fix of the
degree-bound evidence turned up an eleventh: bounds of 1, 3 and 4 return the same slimgb bases, and a known-bad run
showed why: slimgb does not honor degBound on this input while std does. The dispositions are in the two commits
below; the row dispositions come before the hosted round.

## Findings and dispositions

| # | Reader | Finding | Verdict | Disposition |
|---|---|---|---|---|
| 1 | codex | `slimgb_degbound.py --check` returned `0 if same else 1`, so rows that differ and match the retained file exit 0 | accepted | fixed in 783759761: the exit requires equal bases in the rerun and in the retained file; the self-test rejects a differing basis |
| 2 | codex | the germ `--check` projected rows onto file and results, so a retained rc 1 or error line passed | accepted | fixed in 783759761: every field but `seconds` compares; self-test cases for a retained rc and a retained error line fail against the old projection and pass now |
| 3 | codex | neither replay is in `ci/gates.json` and neither verdict has a bounded fixture | accepted | fixed in 783759761: gates `core-a5-germ-quotient-lengths-self-test`, `core-a5-slimgb-degbound-self-test` and the two Singular replays; both replays pass under the pinned interpreter with `GOROROBA_SINGULAR_REQUIRED=1` |
| 4 | codex | the records say "run on 2026-12-11" without the baseline, the two predictions or the rerun source of the timing and isSB fields; the ticks of the original run differ from the retained ones | accepted | fixed in 8d11235f7: the README and both rows name the control (N = 2 to 7), the first prediction (N = 8 to 10), the second (N = 11, 12 and the slimgb sweep), and the rerun as the source of ticks and isSB |
| 5 | codex | "no proof for larger N" understates A5-325: the equal cone Hilbert series force equal q_N at every N | accepted | fixed in 8d11235f7: checked arithmetically (cumulative sums of both series agree through N = 12; the numerators differ by the factor 1 - t over one more variable); the row says the equal q_N follow from the cone computation and the sweep checks it against Singular without a second line of evidence |
| 6 | agy | same defect as 2 | accepted | fixed in 783759761 (see 2) |
| 7 | agy | the aggregate rc is `max`, so a signal exit (negative) after a result hides; stderr is never scanned for error lines | accepted | fixed in 783759761: the first nonzero rc is kept, and both streams are scanned in both producers; the self-test covers an rc of 1 and an error line |
| 8 | agy | "the rtimer ticks are too coarse to show a saving" misreads (3, 3), (5, 4), (10, 8), (15, 18), (36, 37), and the five degrees ran concurrently | accepted | fixed in 8d11235f7: the row and the README say the ticks show no saving, give the pairs and name the concurrency |
| 9 | agy | same defect as 1 | accepted | fixed in 783759761 (see 1) |
| 10 | agy | no known-bad control for the equality detector | accepted | fixed in 783759761: a self-test with fixture rows, and `--control` ran degBound = 1 and 3 at N = 9 and 4 at N = 11 with slimgb; all three equal the unbounded basis (see 11) |
| 11 | known-bad run of the fix round | the equal slimgb bases of finding 10 mean the bound is inert for slimgb, not that the bounded basis is complete: std at degBound = 1 and 3 returns 1595 generators against 510, vdim 981 in both, while slimgb at degBound = 1 and unbounded std equal unbounded slimgb | accepted | fixed in fe902a414 (control mode, gate) and 68855a9cf (row, README, record): the control mode records nine cases with expected equalities (slimgb inert, std known-bad, slimgb against std unbounded) and fails when one contradicts its expectation; the gate `core-a5-slimgb-degbound-control` replays it; A5-283 and the README state that the falsifier cannot fire for slimgb, that the row's retained timings (48.3 against 54.8 s at N = 13, 225.7 against 339.2 s at N = 15) measure no effect of the bound on slimgb by inference from the inert bound and need repeated timings, and that the informative test is std at degBound = N, byte-equal to std unbounded at N = 9, 10 and 11 |

Checks that held: the five digests and byte lengths match the scratch dumps; `germ-checks-n2-12.jsonl` matches
`germ-checks.jsonl` at N = 2 to 7 and the first run at N = 2 to 10; neither edited file is sha256-pinned; the ledger
check, the link check and the path guard pass.

## Open

- The degree-bound question of A5-283 stays open: the slimgb comparison cannot fire, and the std comparison holds at
  N = 9, 10 and 11 only. N = 12, 13 and the N = 15 certificate are not run, and the timings of the row need a repeated
  rerun before any saving is claimed.
- One prime and one germ per run.
