# Review of the per-incidence claim table

Pull request 1130 adds `docs/evidence/a5-exceptional-fibers/incidences.tsv`, which splits the completion of the 33
tracked incidences into five claims (cone, identification, real_arcs, boundary, formal), and the `ledger.py` check
that rejects a done cell resting on an undecided row. The owner selected no local reviewer (2026-12-01); the Advisor
reviewed last.

## Advisor verdict

The Advisor found two boundary notes that the ledger contradicts. A5-415 carries the limits along every approach and
the fiber to every point of the boundary orbit, which its G_2(C) x C^* orbit fills, and A5-411 records that the complex
coordinates parametrize the real doubly pure space; the first draft called the real limit set off the basepoint
unstated and marked 27 cells partial. The 21 cells whose real statement holds at the basepoint are now done, and the six
Iso, W8 and E8-bar cells into N+ and N- stay partial behind their open real statement. The four VB cells now cite the
three sampled boost values of A5-419. The fix is commit 01538a288, which also narrows "not yet in the tree" to the
search that was run (the ledger, the four slice-map run READMEs and `docs/`).

Outside the pull request, the Advisor asked to keep FC-034 open (only unstructured cubic enumeration is retired), to
have MATH-315 retain the record of the W8 colon run rather than close it, and to record that `ci/check.sh` of
gororoba-infrastructure fails collection in a session worktree without `GOROROBA_QUANTUM` (INFRA-325); all three
landed in gororoba-infrastructure 1d76422.

## Counts after the fixes

`ledger.py --incidences`: cone 33 done; identification 8 partial, 25 n/a; real_arcs 26 done, 7 open; boundary 21 done,
11 partial, 1 open; formal 33 open.
