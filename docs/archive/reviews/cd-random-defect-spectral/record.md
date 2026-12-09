# Review record: random-element defect moments (gororoba-quantum PR 1204) and the Gram-defect lemma (gororoba-math PR 197)

Tier T3 (over 300 lines; numerics and a proof). The standing pair read one brief and fixed heads: gororoba-quantum
c4617def5 and gororoba-math ec672f671. Reviewer: `codex` on gpt-daybreak-blue-latest at high effort (read-only
sandbox, every MCP server disabled). Red-teamer: `agy` on gemini-4-neon-high (MCP servers disabled). Both left both
trees unchanged. The Advisor reviewed last. Raw reports stay in the session's ignored files.

## Brief

Read-only review of both pull requests with nine claims, each with its status, support and falsifier: (1) the
pointwise identity a(ab) - (aa)b = (abs(a)^2 I - L_a^T L_a) b and its Lean form; (2) the alternativity moment; (3) the
associator moment 4 N(d)/d^3; (4) the norm-defect relation 2 E abs(alt)^2/(d + 2); (5) the record's replay, z verdicts
and probe values; (6) the Gram eigensolver in place of np.linalg.svd; (7) the comparison with the audit's table;
(8) the numbers and citations of section 5 of the topic note; (9) the Lean theorems and the claims-ledger row. The
reviewers also named defects, novelty boundaries, a conjecture with its falsifier and the remaining work. No reviewer
ran Python or Lean; each checked arithmetic by hand and named commands for the rest.

## Findings and dispositions

| Finding | Reviewer | Verdict against the source | Disposition |
|---|---|---|---|
| SEED = 20261209 is an unallocated literal; seed provenance rejects it | both | confirmed: the hosted tests and arm lanes failed in `test_code_seeds_are_accounted` | fixed in 03f0f395d: ANU draw of 2026-11-30, index 24, value 43800, allocated |
| The closed forms are false at d = 1 without a domain | both | confirmed: 2(d-2)(d-4)(d+6)/d^3 = 42 and the alternativity form = -7 at d = 1 | fixed: the claim in 03f0f395d, the README and the note in 0af91637e, the script docstring and the gororoba-math ledger row in the follow-up commits |
| "Within four standard errors" covered the zero controls vacuously (z written as 0) | codex | confirmed at `sample_dimension`, record.json | fixed in 03f0f395d (verdict `control_below_tol`, and the claim's wording) and 0af91637e (README) |
| "The same top singular pair" overstates a degenerate eigenspace | both | confirmed for the docstring wording; the value is unique, the vector is not | fixed in 03f0f395d: "a right singular vector"; a generic-matrix parity test against np.linalg.svd |
| Squaring L_a loses precision | codex (hypothesis) | refuted for this use: only the top value is used, and each start now checks abs(ab) against it within 1e-9 | guard added in 03f0f395d |
| Host names and a venv name in the public README | agy | confirmed against the workspace rule on hosts | fixed in 0af91637e; both pull-request bodies rewritten without them |
| The README's reason for shrinking norm maxima (M_a near I) is false | agy | confirmed: E abs(alt)^2, the mean of (1/d) tr (M_a - I)^2, rises toward 1 | fixed in 0af91637e: b^T M_a b averages the spectrum, variance about 2/d |
| Serial loops over independent items | agy | confirmed against the repository rule on parallel.py | fixed in 03f0f395d: `parallel.ordered_map`, one SeedSequence child per item; the record replays with one worker and with the pool |
| The gororoba-math pin names a commit of an open pull request | agy | confirmed as a fact; a merge-commit landing keeps d48a5ab3e reachable, so the pin needs no change | boundary: gororoba-math PR 197 merges only after this pull request |
| "McKinnon" | agy | confirmed: the first page names Ian D. R. Mackinnon | fixed in 0af91637e |
| [E] on the three moments and on the audit's figure reading | agy | confirmed: `scalar_zpe_audit` computes neither | fixed in 0af91637e ([R], and the averaging law alone carries [E]) |
| The cascade alpha range is returned but not checked | agy | confirmed | fixed in 0af91637e |
| "Bounds the speed of gravity to -3e-15 ... of c" | agy | confirmed: Abbott et al. bound the fractional speed difference | fixed in 0af91637e |
| The probe's upper falsifier sqrt(d/8) is unasserted | agy | confirmed | fixed in 03f0f395d |
| PREDICTIONS.md line 52 states the four-standard-error falsifier for every d, the zero moments included | codex | confirmed | fixed by a dated amendment appended to PREDICTIONS.md; the committed predictions keep their text |
| `compare` tolerance is loose near zero | agy | refuted: zero controls and the identity gap are held below 1e-11 inside the build before `compare` runs; a tighter compare of float-noise values would fail across platforms and detect nothing | none |
| Rounding prose of the alternativity comparison | agy | confirmed: 0.52, 0.74, 0.87 sit below the rounded RMS values | fixed in 0af91637e, whose new sentence put all five below the RMS; the Advisor found 0.94 and 0.97 above 0.938 and 0.969, and the follow-up commit states both sides |
| Docstring "D = 2 to 256" and AUDIT called means | agy | confirmed | fixed in 03f0f395d |
| The proof citation lacks sha256 and commit, in the README and the research-state claim | agy | confirmed against the workspace rule on proof citations | README fixed in 0af91637e; the claim's boundary text cites both in the follow-up commit |
| Commit 1acf4bd9f has an unwrapped body line; gororoba-math 7f952568a omits a proof-evidence sentence | both | confirmed | boundary: history stays as pushed (force-push is prohibited); the pull-request bodies carry the evidence |
| Mypy error in the new persona test | hosted `types` lane | confirmed | fixed in 0af91637e |
| Gate core-241 declared its record in `replays` with neither a runner-image binding nor an exemption | hosted arm lane on 50c60f89e | confirmed: the record's floats are compared at a tolerance, not byte for byte | fixed by an exempt entry that states the tolerance comparison |

## Conjecture carried forward

Both reviewers propose that the empirical spectral law of M_a for random unit a tends to Marchenko-Pastur with ratio 1
(normalized moments 1, 2, 5, 14; support [0, 4]). The record fixes the first two normalized moments, 1 and
1 + E abs(alt)^2, which tends to 2. The untwisted group algebra of (Z/2)^n, whose L_a the Walsh transform
diagonalizes, gives a chi-square law with normalized second moment 3, so the sign cocycle already separates the two
laws at second order; that comparison is the session's own derivation (Parseval for the Walsh transform makes the
eigenvalues of M_a the squares of d nearly independent Gaussian coefficients), not yet checked by computation. The
red-teamer derives E tr M_a^3 = d + 12 S(d)/(d (d + 2)) - 6 T(d)/(d (d + 2)(d + 4)) with
T(d) a sum over triangles of anticommutators, T(16) = 0; that derivation is unchecked. Falsifier: (1/d) E tr M_a^3
bounded away from 5 as d grows, or lambda_max(M_a) above 4 + epsilon. The test lives in the workspace's open-work pool.

## Advisor

The Advisor (the `advisor` tool), given every finding above with its verdict against the source, agreed with each
confirmed row and with both refutations. It blocked the hosted round on five items:

1. Read every CI lane of the new head. Item 1 is read on the final head before `gh pr ready`.
2. A false sentence that 0af91637e introduced into the alternativity comparison. Fixed in the follow-up commit.
3. Corrections to this record: pool identifiers, the pin disposition, the PREDICTIONS.md finding, the claim's proof
   citation, commit attributions and the label on the Walsh comparison. Fixed in the follow-up commit.
4. The gororoba-math record of the round, the merge order of the two pull requests, and a run of
   `ci/claims/expected_sources.py`, which CI does not run. These are handled in gororoba-math.
5. The offer of further readers that tier T3 requires. That offer goes to the owner before the hosted round.

The Advisor's non-blocking items stay open:

- Three steps of the plan did not run: the M_a spectra on the sedenion diagonals and the A_5 representatives, the
  results-store rows, and a paper note for the newest openai/math family. Each stays recorded as `not run`.
- The script docstring wrongly placed the zero controls. Fixed in the follow-up commit.
- The gororoba-math ledger row lacked the domain d >= 8. Fixed there.
- Cleanup of the session's scratch copies.

## Heads

Reviewed: gororoba-quantum c4617def5, gororoba-math ec672f671. Fixes: gororoba-quantum 03f0f395d, 0af91637e and the
commit that adds this record. The gororoba-math record of the same round lives in that repository under
`docs/archive/reviews/cayley-dickson-alternativity-defect/`. Hosted Codex review follows this record.
