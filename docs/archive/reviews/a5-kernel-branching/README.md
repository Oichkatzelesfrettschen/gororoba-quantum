# Review record: kernel-branching record (gororoba-quantum PR 1383)

Tier T3 from `workspace/review_tier.py`: 9 files, 1,280 changed lines and a path under `ci/`. The pair read head
bc1cc72dc on one [brief](brief.md); the fixes landed as 89658cd58. The owner chose no further readers at the T3 offer.
The Advisor read last and found the mechanism of the spectral law; K9 was predicted (eceebdf28), tested, and the
owner chose to land the record with the mechanism. Raw reports stay in ignored files.

| Reader | Model, effort | Commit read | Outcome |
|---|---|---|---|
| agy | gemini-4-neon-low | bc1cc72dc | report, 4 defects, two conjectures; tree unchanged |
| opencode | opencode-go/subq-savant-1.4-free#high | bc1cc72dc | report, 11 findings, three conjectures; its sandbox denied the interpreter and the workspace guides, so it read files alone; tree unchanged |
| Advisor | advisor tool | 89658cd58 with this table | see "Advisor" |

## Findings and dispositions

| # | Reader | Finding | Disposition |
|---|---|---|---|
| 1 | agy 1 | README statement 3 said values 2 and 3 from n = 3; result.json has only 2 at n = 3, and validate did not pin the value sets | Fixed in 89658cd58: prose reads value 2 at n = 3, validate requires the value set per level |
| 2 | agy 2, opencode 5 | square_form discards the factorization content, so 2 (x^2 + 1)^2 reads square | Fixed in 89658cd58: the content must be a positive rational square; self-test and pytest cover 2 and -1 |
| 3 | agy 3 | validate does not pin the A_6 kernel dimensions or the nullity set 4 to 40; the self-test tamper check exercised require, not validate | Fixed in 89658cd58: requires on kernels 16, 24 and on the first-point nullities; pytest mutates the retained record four ways and validate rejects each |
| 4 | agy 4 | the classical-contraction sentence needs "fixed support and fixed polynomial degree" | Fixed in 89658cd58: the sentence carries the qualifier, the bound (3 m)^(2 d) and the case of a growing degree |
| 5 | opencode 1 | the A_6 census has 8 C(62, 3) = 302,560 points, not 317,688 | Fixed in 89658cd58: README and a require read 302,560; the deviation section records the wrong count in predictions.md, whose tally falsifier is unaffected |
| 6 | opencode 2 | the three-state bond argument omits the low-bit parity (witness cd_sign(8, 1, 2) = +1, cd_sign(8, 1, 6) = -1) | Refuted: the closed form makes the sign a product of one factor per bit pair, so the low-bit sign multiplies the low tensor factor and the rank across the cut counts states, not signs; the witness pair differs by that scalar. The README now states the step (89658cd58) |
| 7 | opencode 3 | "k/4 distinct eigenvalues each four times" fails if s(0) = 0 | Refuted: each root r of a squarefree s gives the eigenvalue r of C^2 with multiplicity 4, r = 0 included, since x^2 divides s(x^2) exactly twice in s(x^2)^2 |
| 8 | opencode 4 | the retained sign census is never read; A5_TALLY is a literal | Fixed in 89658cd58: validate compares the literal with the census file, whose digest joins the sources |
| 9 | opencode 6 | A5-771 is an exact computation, and ledger.py defines certified as matching bounds | Fixed in 89658cd58: status proved; the falsifier names the listed points, and the statement for every w is open |
| 10 | opencode 7 | the Q-commutant cannot exclude a Q(i) or conjugate-linear symmetry | Fixed in the mechanism commit: the finding survives in a sharper form. The 31-unit anticommutant is zero only because e_16 is among the units; its compression J_K anticommutes with the other 30 (anticommutant dimension 4, 1, 2, 4, 1, 1, 1), and statement 9 derives the doubling from it. The first disposition (Refuted) was wrong |
| 11 | opencode 8 | statement 4 lists four A_5 points; the record holds seven | Fixed in 89658cd58: statement 4 and A5-771 name all seven |
| 12 | opencode 9 | the sources require cannot fail within one --out run | Boundary: it guards a mid-run edit; drift against the committed digests is the --check comparison that the gate runs |
| 13 | opencode 10 | the -O self-test is listed but not gated | Fixed: the README no longer lists it; the producer checks through explicit raises, so one mode covers every control, the convention of the zero-divisor clock gate (89658cd58 gated both modes; the mechanism commit returns to one) |
| 14 | opencode 11 | the revision chronology was unverified | Refuted: agy read commit times 7cb8f5403, 762b44aef and 20be020fc before the producer commit bc1cc72dc |

## Conjectures from the readers

- Lie-closure doubling (agy A): refuted at the type-R point by the nullity-transitions record, statement 13, which gives
  the closure so(8), whose generic elements have simple spectra. The doubling belongs to the linear pencil.
- A square law at generic rational y on each stratum (agy B) and charpoly = minpoly^2 (opencode M1; agy computed
  minpoly(M_w1) = s(x^2) at e_1 + e_10 + e_3 + e_20): open, the next tests of the README's open item.
- A Kramers structure (opencode M2): confirmed in the linear form of statement 9; J_K is a complex structure that
  anticommutes with every compression except its own.

## Advisor

The Advisor read head 1fda7db1e with the table above and confirmed dispositions 1 to 5, 8, 9 and 11 to 14, and the
refutations 6 and 7.

| # | Finding | Disposition |
|---|---|---|
| A1 | the doubling unit J anticommutes with every other unit (strata operator identity 1, nullity-transitions statement 10), so ker L_y is J-stable, J_K C_(w') = -C_(w') J_K and each nonzero eigenspace of C_(w')^2 is quaternionic: the law holds for every pure w, and statement 6's inference is wrong | Fixed in the mechanism commit: K9 written before its test (eceebdf28) and held at all nineteen points; statement 9 states the argument, statement 6 and A5-771 are corrected, finding 10 flips |
| A2 | the ledger check ran behind a pipe that hid its exit status, and the gate-manifest tests were not rerun after the gate edit | Fixed: ledger.py --check exits 0 and 192 gate and index tests pass on 89658cd58; both rerun on the mechanism commit |
| A3 | (3 m)^(2 d) bounds no general degree-d polynomial, since the bond dimensions of the powers add | Fixed in the mechanism commit: B has bond dimension at most (3 m)^2 and a degree-d polynomial at most the sum over j <= d of (3 m)^(2 j) |
| A4 | "favors the quantum filter" is wider than any record decides | Fixed in the mechanism commit: the README says the question is not decided here |
| A5 | the PR body carries the old point count, the four named points and no tier line | Fixed: the PR body is rewritten on the mechanism head |

## Hosted round

One Codex round on cc5d48321.

| # | Finding | Disposition |
|---|---|---|
| H1 | the workflow test calls validate on the retained record, whose source-digest require fails after any behavior-preserving edit of cd_core.py or parallel.py; the guide keeps digest checks in the on-demand gates | Fixed in the commit that files this row: the test replaces the stored digests with the current ones before validate, so it checks the content requires and the gate keeps the digest check; with a comment appended to parallel.py the previous test fails and the fixed one passes |
