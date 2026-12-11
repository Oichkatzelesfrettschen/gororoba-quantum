# Review of the germ falsifier replays of A5-283 and A5-325

The change retains two falsifier runs of 2026-12-11 and updates two ledger rows of
[ledger.tsv](../../../evidence/a5-exceptional-fibers/ledger.tsv). Four claims carry the review:

1. The quotient lengths q_N of the X- header and the E8-bar -> VB header agree at N = 2 to 12 (p = 32009, dp), so the
   falsifier of A5-325 does not fire on those cases.
2. Singular's slimgb with degBound = N returns the same sorted reduced basis as the unbounded run on J + m^N of
   E8-bar -> VB at N = 9 to 13 under option(redSB). The later rounds showed this equality cannot discriminate on this
   input (the interreduction of the input with no S-pair is already the reduced basis); the bound is honored without
   redSB and by std. std with degBound = N equals std unbounded at N = 9, 10 and 11, and the N = 15 certificate stays
   unrun.
3. `germ_quotient_lengths.py --check` and `slimgb_degbound.py --check` replay the retained records and fail on a
   record that differs or a run that falsifies the claim.
4. The records state their prediction and rerun provenance and overclaim nothing beyond the listed cases.

Two readers ran on the branch head ff31aad2f: codex (gpt-6.2-sol, medium) and agy (Gemini 4 Neon, medium). Each finding
was checked against the source. Ten findings arrived; two pairs are the same defect, and every finding holds. The fix of the
degree-bound evidence turned up an eleventh: bounds of 1, 3 and 4 return the same slimgb bases, and a known-bad run
showed that std honors the bound on this input while slimgb under redSB returns the unbounded basis (the second read
corrected the first account of why, in findings 14). The dispositions of this first read are
in the commits the table names; the row dispositions come before the hosted round.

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
| 11 | known-bad run of the fix round | the equal slimgb bases of finding 10 mean the comparison does not discriminate, not that the bounded basis is complete: std at degBound = 1 and 3 returns 1595 generators against 510, vdim 981 in both, while slimgb at degBound = 1 and unbounded std equal unbounded slimgb | accepted | fixed in fe902a414 (control mode, gate) and 68855a9cf (row, README, record), whose explanation "slimgb does not honor degBound" the second read refuted and 398d94320 and 48019c6fd replaced (finding 14): the control mode records the cases with expected equalities and fails when one contradicts its expectation; the gate `core-a5-slimgb-degbound-control` replays it |

Checks that held: the five digests and byte lengths match the scratch dumps; `germ-checks-n2-12.jsonl` matches
`germ-checks.jsonl` at N = 2 to 7 and the first run at N = 2 to 10; neither edited file is sha256-pinned; the ledger
check, the link check and the path guard pass.

## Second read

The first read ran at medium effort because the review tier was read late; the second read at high effort covers the
tier. Readers: codex (gpt-6.2-sol, high) and agy (Gemini 4 Neon, high), both on head c2574a48b. Each finding was checked
against the source; all hold. The fixes are in 398d94320 (scripts, retained control and digest records, gates) and
48019c6fd (ledger rows, structure README); this record follows in its own commit.

| # | Reader | Finding | Verdict | Disposition |
|---|---|---|---|---|
| 12 | codex 1 | the three new gates list JSONL files under `replays`, which the replay contract admits only as bound or float-free `.json` records; the unmarked test rejects them | accepted | fixed in 398d94320: the gates no longer list `replays` (their commands use no `--out`, which is what requires a listing); `tests/ci/test_runner_image_records.py` passes in the unmarked lane |
| 13 | codex 2, agy 1 | the Singular gates omit `requires`, so the skip status 77 reads as FAIL, and `test_every_repository_gate_that_prints_a_skip_line_exits_with_the_skip_status` rejects them | accepted | fixed in 398d94320: each declares `requires: ["singular"]`; run without the opt-in variable the runner reports SKIP for the three, and with it PASS |
| 14 | codex 3, agy 3 | "slimgb does not honor degBound", "the falsifier cannot fire for slimgb" and the reading of the laptop timings overstate the controls; agy shows slimgb honors the bound without redSB and that interreduction alone yields the reduced basis | accepted | verified by rerun (N = 6 without redSB: 217 generators, vdim 246 unbounded against 1733 and 696 at degBound = 1; under redSB `interred(J + m^N)` equals the unbounded basis at N = 9 and 13) and retained as control cases in 398d94320; the ledger row, the README and the producer docstring in 48019c6fd report the observed equality, state that the comparison cannot discriminate on this input, leave the timing effect open and give the std comparison its own claim and falsifier |
| 15 | codex 4, agy 2 | the structure README holds two accounts of the control and a duplicated block (from an anchor that matched an earlier paragraph in the replacement of 68855a9cf) | accepted | fixed in 48019c6fd: the section is rebuilt from the state before the duplication with one account of the twelve cases (nine with an expected equality, three recorded without); the review record keeps its inbound link there |
| 16 | codex 5 | the README names N = 2 to 7 of `germ-checks.jsonl` as the control, but the producer never reads it, and a complete fixture of `RESULT N -1 0` passes | accepted | fixed in 398d94320: every run compares N, vdim and size at N = 2 to 7 with that file, and the verdict requires the two headers in order with positive, strictly increasing lengths; self-test cases fail without each condition |
| 17 | codex 6, agy 5 | `--check --self-test` returns success without a rerun in both CLIs; `--out` is ignored by `--control` | accepted | fixed in 398d94320: `--self-test` refuses every other option, and `--control` reads and writes the path of `--out`, defaulting to the control record |
| 18 | codex 7, agy 4 | the prediction prose omits when each prediction entered, that the std result (size 1595, vdim 981) failed the predicted signature (size below 510 or another vdim) while the predicted inequality held, and which cases were added beyond it | accepted | fixed in 48019c6fd: the README and the A5-283 row date the predictions (00:49Z, 00:51Z, 02:32Z), state the deviation and mark the slimgb cases at degBound = 1, 3 and 4 (run before the 02:32Z prediction) and every other control as exploratory; the A5-325 row names the control and the two stages |
| 19 | codex 8, agy 6 | "Singular's local standard bases" misnames the ordering: both headers declare dp, a global ordering | accepted | fixed in 48019c6fd: the row says dp standard bases of J + m^N, and the producer docstring says why the quotient is supported at the origin |
| 20 | agy 5 | `control_problems([])` and `problems` on rows without an equal flag return no problem; the control set is not checked against CONTROLS | accepted | fixed in 398d94320: the verdicts require the CONTROLS cases in order with their expectations, an equal flag that agrees with the two digests, and `equal is True` for the main rows; self-test cases cover empty, dropped, duplicated and inconsistent sets |
| 21 | agy 7 | this record named two fixing commits where the table names four, and the A5-325 row lacks the control and stage dates | accepted | fixed in this record and in 48019c6fd (see 18) |
| 22 | agy 8 | "the cone Hilbert series (above)" points at a section that sits below | accepted | fixed in 48019c6fd: the text names the section "Tangent cones" |
| 23 | agy 9 | the rows keep the unbounded byte length only although the README says each basis | accepted | fixed in 398d94320: rows carry `bytes_bounded`, and both records were regenerated with the same digests |
| 24 | agy 10 | stdout and stderr concatenate into one line when stdout has no trailing newline, and no case covers a negative return code in the aggregate | accepted | fixed in 398d94320: each stream splits on its own, the aggregate is `first_nonzero`, and self-test cases cover a signal status and the line split |

Checks that held in the second read: the earlier exit-code, retained-error and unequal-basis fixes; the cone-series
arithmetic through N = 12; the five digest pairs against the original exports; both self-tests; the ledger check.

## Advisor

The Advisor (advisor tool) reviewed last, after both readers, and its verdict is dispositions accepted.

| # | Reader | Finding | Verdict | Disposition |
|---|---|---|---|---|
| 25 | Advisor (advisor tool) | the first control reading "slimgb does not honor degBound" was too strong | accepted | already fixed in 398d94320 and 48019c6fd (finding 14): the redSB and interreduction account replaces it |
| 26 | Advisor (advisor tool) | the byte equality of std at degBound = N is stated as observed, with the interreduction caveat: the unbounded basis equals `interred(J + m^N)` at N = 9 and 13, so the equality may follow from the generator degrees alone, and the open test is whether `interred(J + m^N)` equals `std(J + m^N)` at every N, an N where it does not making the bounded comparison informative | accepted | fixed in the commit that carries this section: the A5-283 row and the structure README say "observed equal", carry the caveat and the open test, and no longer call the std comparison the informative test |

## Open

- The degree-bound question of A5-283 stays open: the slimgb comparison cannot discriminate on this input, and the std
  comparison holds at N = 9, 10 and 11 only. N = 12, 13 and the N = 15 certificate are not run, and the timings of the
  row need a repeated rerun before any saving is claimed. A test of slimgb's bound needs an input whose reduced basis
  is not reached by interreduction.
- One prime and one germ per run.
