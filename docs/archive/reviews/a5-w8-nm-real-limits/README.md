# Review of the W8 -> N- real-limit record

Pull request 1133 (ledger row A5-741) writes out the two-sided real-limit argument for W8 -> N- at the retained
basepoint and replays five exact arc controls on the weight slice. The Advisor reviewed it twice before the reviewer
selection, the owner then chose codex and agy Neon as local reviewers, and the Advisor reviewed last.

## Local review, 2026-12-02 (codex gpt-daybreak-blue high, agy gemini-4-neon-medium)

The owner chose codex and agy Neon (2026-12-02). Both read the brief at head 66342a975 and changed no file. The reports
are [review-codex.md](review-codex.md) and [review-agy-neon.md](review-agy-neon.md). Each finding, checked against the
source:

| Finding | Reviewer | Verdict | Resolution |
|---|---|---|---|
| Leftover diff3 marker `||||||| 00f72508f` in the review index | codex | confirmed (`git diff --check`) | rebuilt from origin/main plus one row |
| The Singular gate exits 77 without `requires`, which run_gates.py reads as FAIL | codex | confirmed (ci/run_gates.py, `classify`) | `"requires": ["singular"]` added |
| Gate duration understated (45 s against 64 s measured) | codex | confirmed | 90 s, after the single limit run measured 83 s |
| Realization passes from the 5-plane ker C_z to the bordered 4-plane without the A5-411 transport | codex, agy (low) | confirmed | new section "Kernels: the 5-plane and the bordered 4-plane" |
| Step 1 called ker C_z the bordered kernel | agy | confirmed | Step 1 now carries ker W -> ker T -> ker C_z, the 5-plane |
| No density bridge from W8 to the rank-10 locus of the germ | agy | confirmed | Step 3 (J_W8 prime, s8 not in J_W8) |
| Volume form for Lambda^4 V* to Lambda^5 V not fixed | codex | confirmed | Step 2 fixes e_1 ^ ... ^ e_9 |
| Fiber of the blowup as Proj F(I) needs the relative-Proj base change and a source | codex | confirmed | Step 4 cites Fulton B.6.3 with B.5.1, as A5-416 does |
| The 24 generate I only locally (Nakayama) | agy, codex | confirmed | Step 4 cites the A5-474 membership paragraph |
| An empty `limits` list passed `verdicts()`; a dead slot in the expectations | agy | confirmed | completeness check, one expectation table, self-test mutant |
| `slice_binding()` did not check distinct pairs or skew mirrors | agy | confirmed | both checked, self-test mutant |
| `b-tangent` missing from the unit test | agy | confirmed | added with arc c |
| minAssGTZ(K) ran once per limit | agy | confirmed | one Singular run for all limits |
| Dimension 6 cited from map-wm-qi.log, which reads 7 (unit variable v) | agy | confirmed | cites relations-wm-qi.log |
| Docstring counts and the prediction-timing sentence | agy | confirmed | corrected |
| No arc exhibits C_30 \ C_20 | agy | confirmed | arc c added (limit on C_30 alone) |
| Tangent-span and order-stratification conjectures | agy, codex | refuted by both | recorded in the README with the normalized-order hypothesis |
| W8 has no exported cofactor certificate, unlike Iso | agy | confirmed, out of scope | scope bullet; PROOF-169 |

Both reviewers judged claims 1 to 5, 7 and 8 sound. They judged claim 6 sound once the sentences above were added, and
judged A5-741 ready for `proved` after these fixes.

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

## Advisor, round 3 (last, after codex and agy Neon)

- **Leak (blocking).** The two retained reports carried local absolute paths, file links and the host alias. They are
  redacted (ce4f8fa46). The owner decides whether the branch is republished so the text leaves the history.
- **Status.** A5-741 moves to `proved` once four reads hold, and all four do:
  - every row it rests on reads `proved` (A5-356, A5-366, A5-474 checked here with the others);
  - A5-421, which reads `survives`, owes nothing the identification uses;
  - Step 1 is derived from the frame construction, without the unretained determinants;
  - the local-generation citation is A5-474 itself, and the characteristic-0 map is its Nakayama reduction, not the
    modular map of A5-416.
- **Housekeeping.** The gates rerun at the final head, the PR body is refreshed, A5-418 gains a pointer to A5-741,
  and the narrowing of A5-418, the W8 -> N- cells of `incidences.tsv` and the status note's "not located" paragraph
  move to one follow-up after the merge (pool row).

## Republication (2026-12-02)

The first branch, a5-w8-nm-real-limits (pull request 1133), carried the reviewer reports unredacted in one commit. The
work was rebuilt on a5-w8-nm-real-limits-v2 from its last clean commit (15742f1e2), with origin/main merged and the
redacted reports, the review fixes and the A5-741 status applied in the merge. Pull request 1133 was closed with a
pointer, and the hosted Codex round runs on the new pull request. The same pull request carries the follow-up that the
Advisor scheduled after the merge: the W8 -> N- cells of incidences.tsv (real_arcs and boundary done through A5-741),
the A5-418 scope note and the status-note counts (real_arcs 27 of 33, boundary 22).
