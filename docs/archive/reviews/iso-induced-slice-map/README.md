# Review of the induced slice map of Iso

The change adds [the Iso induced-slice-map run](../../../evidence/a5-exceptional-fibers/working/runs/iso-induced-slice-map/README.md),
ledger row A5-727 of [ledger.tsv](../../../evidence/a5-exceptional-fibers/ledger.tsv), the gates
`core-a5-iso-induced-slice-map-records` and `-self-test`, the test file `tests/test_a5_iso_induced_slice_map.py` and
the T1 updates of [the status note](../../../notes/topics/a5-exceptional-fiber-status.md) (pull request 1102).

The owner's question on local reviewers went unanswered for two hours and named no default, so no command-line reviewer
or red-teamer ran; the question stays open, and a later selection runs on the head this record names. The Advisor read
head b3f2b8e88 with the diff, the hosted checks of that head (ten passed) and a rerun of the local suite. Its findings
are fixed in ed029c6d4.

## Findings and dispositions

| Finding | Disposition |
|---|---|
| Advisor: A5-727 says `--self-test` rejects ten tampered copies; `SELF_TEST_CASES` rejected nine. The control "a drifted transport outcome" had a branch in `_mutate` and no entry in the tuple, and its mutation replaced `true` by `false` and back, a no-op | fixed in ed029c6d4: the control sets `"holds": false` and runs; `verify` reports "transport.json: differs from the recomputed outcome"; the self-test passes with twelve cases (ten rejected, two admitted), and the run README says twelve |
| Advisor: the control "a drifted sign vector" rebinds `header_signs` in the worker and never restores it, so a reused worker would fail later cases for the wrong reason | fixed in ed029c6d4: `self_test_case` restores the binding in a `finally` |
| Advisor: the suite count in the pull-request body was 1732 passed and 2 failed under load 14.6 | rerun at load below 5 on b3f2b8e88 with `tests/ci` added: 1822 passed, 15 skipped |
| Advisor: hygiene of the committed logs and scripts | `git diff origin/main...HEAD` holds no home, temporary or worktree path |
| Advisor: row identifier and merge state | A5-727 is the only use on every remote branch; the branch merges cleanly with main and with pull request 1103 |

## Round 2: local reviewers (owner selection of 2026-11-30)

The owner selected `codex` on gpt-daybreak-blue-latest at high effort as reviewer and `agy` on gemini-4-neon-high as
red-teamer. Both read head 8ae6ae664 on one brief per role, MCP servers off (codex kept arxiv and zbmath); both left the
tree clean. The raw reports stay in the session's ignored files. Fixes are in 6fe42c754.

| Finding | Disposition |
|---|---|
| Neon 1: `--verify` accepted a transport outcome that does not hold and a zero or singular lift (attacks A, B, G) | fixed: verify requires P8 to hold and a nonzero determinant of the lift over Q(i), read from the record; control "a zero map, recollected, its scripts and transport regenerated" fails on both |
| Neon 2 and codex 2: `--verify` accepted a contradictory high log, stripped control logs, a prepended FAIL verdict and a control zero in one direction (attacks C to F) | fixed: every reduction log must equal the stated counts line for line, the two cells' logs must agree byte for byte, each stage log must hold its RESULT keys once and in order, and the high log one zero high-weight line; four controls added, seventeen in all (fifteen fail, two pass), each failing for its named reason |
| Neon 2: `transport_identity` dropped the quadric-count check of the W8 module | fixed: the two cells must hold equal numbers of quadrics |
| Neon 3: the README and T1 cited formal targets 4 and 5 for the induced-map step | fixed: the step needs the identity of target 2, a cofactor certificate of the kind target 4 checks, and the local-product step, which no target lists |
| Neon 4 and codex 4: the run README called all twelve copies tampered | fixed: seventeen copies, fifteen tampered and two clean |
| Neon 5: the README cited the header-pair rows of witnesses.jsonl, which bind d4 files, for the convention of the d2 files | fixed: `receipt-d2.json` beside each d2 file names `iso-np.sing` at 32009 and 32029 and `iso-nm.sing` at 32057 (read in this round) |
| Neon 5: "over Q(i) it follows from A5-013" overstates A5-013 | fixed: A5-013 gives the fiber isomorphism, not the frame-dependent vector c |
| Neon 5: one-based labels of c unstated | fixed in the README, the ledger row and the status note |
| codex 1: A5-727 is certified while the induced-map deduction is open | boundary: the row's claim states that the deduction is prose and not machine-checked, as A5-598 and A5-724 do under the same status; the status-note result row now says so too |
| codex 3: "three independent tests" overcounts engine-correlated evidence | fixed: three distinct header files, each computed without this map, from correlated engines |
| codex 5: the ledger falsifier field omitted the span, residual and singular-lift falsifiers | fixed |
| Neon: `header_signs` rebinding of the W8 module on import | no change: the module documents the rebinding, and the W8 module's own runs import it separately |
| Neon conjecture: c(q) = (-1)^\|q cap {1,2,3}\| and r(q) = (-1)^\|q cap {1,3,7}\| on every principal 4-Pfaffian of all four fibers (77 of 77 checked by the red-teamer), and a conjugation-parity law with S_b = {4,8,9} | open, hypothesis: not recomputed here; cheapest test named in the report |
| codex conjecture: c and r as products of diagonal characters d_c, d_r on the nine slice coordinates | open, hypothesis; consistent in form with the Neon subset-parity statement |
| Hosted Codex round on head a4297dc29: one thread, the per-cell loop of `verify` ran serially against the rule that independent CPU-bound loops use `parallel.py` | fixed: `cell_problems` runs each cell through `parallel.ordered_map`; verify, the self-test and the tests pass unchanged |

## Advisor verdict (round 2)

The Advisor read both rounds' findings and dispositions. It confirmed the verify hardening (each new control fails for
its own reason) and asked for: `--run` to fail when P8 fails (done: `run()` records it as a failure); the PR body's
stale "12 controls" and "three independent header files" (rewritten); a note on `predictions.md`, which keeps its
citation of the header-pair rows of `witnesses.jsonl` as committed before the run (left unchanged; this record and the
run README carry the corrected source, the `receipt-d2.json` files); the briefs in this record
([brief-review.md](brief-review.md), [brief-redteam.md](brief-redteam.md), worktree paths written as WORKTREE and
WORKSPACE); and a drift check of the row identifier and merge state before the merge.

## Open

- That the computed map is the induced map rests on the prose deduction of A5-598 (T1 of the status note).
