# Review of the W8 -> N- real-limit record

Pull request 1133 (ledger row A5-741) writes out the two-sided real-limit argument for W8 -> N- at the retained
basepoint and replays five exact arc controls on the weight slice. The Advisor reviewed it in two rounds before the
reviewer selection; the local reviewers and the hosted round wait on the owner.

## Advisor, round 1

- **Exclusion was conditional.** The first draft called both directions a complete deduction, while it named the
  transversality of the weight slice as an open premise. The producer now binds the 105 C(s) assignments to the frame
  of `build_slice("N-")` and checks the joint rank 15 of the orbit tangent and the nine normal vectors.
- **Rows read in full.** The identification now cites A5-475 and A5-447, both weight-slice records. Its one open step
  is the characteristic-0 equality of the closed-graph fiber with Proj F(I), which A5-416 records at two primes and
  pool MATH-56 names. A5-421 drops out of the conditions.
- **One home.** A5-741 states that it is A5-418 restricted to W8 -> N-, at the same status. MATH-309 stays open
  until A5-418 is narrowed after pull request 1130.
- **Gate shape.** The producer validates before it writes and gains `--self-test`, with a second gate. Both gates pass
  through `ci/pr_checks.sh gates` on the compute workstation.
- **Smaller fixes.** The rank holds for all small r != 0, from the minors. The tangent line of arc b is a recorded arc.

## Advisor, round 2

- **Tangent group.** The transversality check used the boost, which the local product of A5-415 does not. The tangent
  from g_2 and the scaling alone has rank 6 and joint rank 15, and the producer now uses it.
- **X+ and X-.** The exclusion now cites the closure-membership patterns of the A5-366 representatives
  (a5-strata-regularity result.json). Those place Iso in the W8 closure and X+ and X- only in the E8-bar closure and
  their own. The earlier reading of A5-002 named X+ only.
- **Owner questions.** The two questions of this topic did not reach the owner, so the deviation (new arcs, not the
  earlier controls) leads the report, and the coordinates of the earlier controls are asked for again.
