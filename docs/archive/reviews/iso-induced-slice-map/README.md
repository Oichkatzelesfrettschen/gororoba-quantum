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

## Open

- The local reviewer selection for this pull request.
- That the computed map is the induced map rests on the prose deduction of A5-598 (T1 of the status note).
