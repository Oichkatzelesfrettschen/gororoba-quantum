# Review of the twisted invariant-form proofs: reconciliation

Reviewers chosen by the owner: the `codex` command-line agent alone (model: gpt-daybreak-blue, reasoning effort: high), read-only on
[the brief](brief.md), at head 8f58be31e; then the Advisor, last, at head e4190b844. No red-teamer ran.

| # | Codex finding | Class | Verdict | Resolution |
|---|---|---|---|---|
| 1 | the retained checker fails K5 k = 2 real:three_value: it feeds diag(2, 1/2, 1/3) where proofs.md names the H3 twist diag(2, 1/2, 1/2) | computed | confirmed | the checker feeds real:recip:2 = diag(2, 1/2, 1/2), expected 1, and keeps diag(2, 1/2, 1/3), whose 0 the real splitting of Part 2 now derives; the rerun has zero failures |
| 2 | "predictions recorded before the runs" overstates: the level 2 to 4 rank expectations followed a scratch probe | measured | confirmed | predictions.md already marks them (R); the pull-request body now states which predictions were prospective |
| 3 | the mixed block gives N = m I - i A_conj(s), not N = m I - i A_s | proved | refuted | from L_u^* M + M L_u = 0 the mixed block reads N u = m u + i A_u Q^* r = m u - i A_s u with s = Q^* r, and the other mixed block, transposed with N^T = conj(N), gives the same N; Hermitian symmetry then forces A_s = A_conj(s). Part 2 now states that A_s extends complex-linearly in s |
| 4 | proofs.md says no ledger row covers the claims, while A5-752 and A5-753 exist | measured | confirmed | sentence corrected |
| 5 | the recorded runtime disagrees with result.json | measured | confirmed | the Checks section cites the final run's time |
| 6 | the falsifiers of A5-752 and A5-753 cover one direction of an "exactly" claim | proved | confirmed | both rows name the converse falsifier |

Advisor, at e4190b844: confirmed findings 1, 2, 4, 5 and 6 and the refutation of 3, re-deriving both mixed blocks.
It added three items, each resolved: the checker's integer-seeded draws take seeds from a retained QRNG draw
(docs/evidence/anu_qrng/draw-2026-11-30T214535Z.json, indices 20 and 21, registered in
docs/evidence/qrng_seeds/allocations.json); the real-twist
splitting H(Q) = F(Q) + i S(Q) is stated in Part 2, so the level-2 zero is derived rather than observed; and this
record is linked from proofs.md.

Open, not run (Codex hypotheses):

- the level-2 complex classification: every solution with nonzero scalar entry and invertible pure block lies in the
  Moebius family of Part 2, the rest on the singular-block boundary or the zero-scalar component; falsifier, one exact
  solution outside them; cheapest test, a symbolic saturation by m and det(N);
- the slice masking extends exactly to coordinate blocks that are unions of cosets of <1, 2> under XOR; falsifier, a
  preserved block outside them or a coset-union block with scalar compressed Q and nonzero J; cheapest test, the 127
  anchored bipartitions of the eight cosets at level 5.

Hosted Codex round, at 978992f26: two threads, both fixed. The random twists of K4 and K5 still used name-keyed
string seeds; every random input is now drawn first from QRNG indices 22 and 23 of the same draw. The independent
rank cases of K4 and K5 now map through `parallel.py`; the rerun reproduces the previous result.json in every field
but the run time.

Advisor, at b682d3c62: the guard, the up-front draws and the ordered_map mapping hold, the parallel rerun matches the
serial result in every field but the run time, and the real splitting of Part 2 agrees with Part 1. Resolved: the
pull-request body states the final run, hash and seed indices; Part 2 says "non-scalar members" of the reciprocal
family, since its members at mu = +-1 are +-I with H of dimension 4; A5-752 marks the k = 2 to 4 dimensions as
retrospective; the checker cites index 20 and 21 beside the two section draws, and a rerun after that comment
change reproduces the result in every field but the run time.
