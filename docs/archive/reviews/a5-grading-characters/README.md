# Review of the grading characters and the N- -> N+ basepoint

Pull request 1125 (ledger row A5-734) settles the naming dispute of the pull request 1110 reviewers: the transport
diagonal is the grading character chi_8, not the A5-013 action. The owner selected no local reviewer (2026-12-01); the
Advisor reviewed last.

## Advisor verdict

The Advisor found two gaps and asked for fixes before the hosted round. First, the automorphism check multiplied both
sides by the same cd_sign factor, so it reduced to the character identity; it now compares cd_core.cd_multiply_exact
products. Second, the record compared basepoints only, while the text claimed the conjugation of C; it now checks
chi_m C(z0(N-)) chi_m = C(z0(N+)) on build_slice's C basis (true for chi_8 and chi_12) and says chi_8 is unique up to
chi_4. It also asked for pinned mypy on the producer (added to the types lane; clean), a check of the sign-parity README
wording, this record, and the A5-734 identifier re-read before the push and the merge.
