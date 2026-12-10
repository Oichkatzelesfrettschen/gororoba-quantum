# Review record: Cayley-Dickson kernel-nuller limits

Pull request 1211 adds `scripts/cd_astro_nulling.py` and its record `docs/evidence/cd-astro-nulling/`: the exact
sedenion zero-divisor criterion, the octonion identity L_a^T L_a = |a|^2 I, dark, kernel and live counts of
Cayley-Dickson combiners against the four-input kernel nuller, an exhaustive four-term A_5 search over the XOR-closed
index sets, two general samples (a retained Mersenne Twister draw and a draw through the QRNG seed ledger), and a
generic combiner that attains the closure-phase count.

The review is tier T3 (`workspace/review_tier.py`: over 300 changed lines, a `ci/` path, and hard numerics declared
with `--high-risk`). Reviewers: `codex` on gpt-6.2-sol at high effort and `agy` on gemini-4-neon-high, one brief
([brief.md](brief.md)), both reading head 11a57093c. Offered further readers through the question tool on 2026-12-10,
the owner chose the pair alone. Raw output stays in the ignored `docs/local/reviews/cd-astro-nulling/`. The code fixes
are in fc86f1163 and the README fixes in 077574583; the merge of main (a conflict in the seed allocations) is
0b5010b9d.

| # | Finding | Raised by | Verdict | Evidence or fix |
|---|---|---|---|---|
| 1 | `larger_bounds` checks overlap only when the candidate wins; ((2,3),(1,4)) returns (2,3) | codex, agy | survives | overlap of unequal enclosures rejected before the comparison; regression test |
| 2 | `--check` compares decoded text, so a CRLF copy passes | codex | survives | byte comparison; CRLF mutant in `--self-test` and pytest |
| 3 | `--self-test` holds no live or complex item, so the sparse throughput and conjugation checks never run | agy | survives | self-test and pytest slices take live complex items from three index sets and assert live > 0 |
| 4 | The 300 positive vectors are 9 distinct vectors (index enters mod 9) | codex | survives | 300 distinct vectors, distinctness asserted |
| 5 | The criterion needs a nonzero; the zero vector meets all four conditions with nullity 16 | codex, agy | survives | README says nonzero; test of the zero vector |
| 6 | `criterion_disagreements` would miss a nullity of 8 or 12 when the predicate is false | codex | refuted | in A_4 a nullity is 0 or 4 (Biss, Dugger and Isaksen, remark after Proposition 12.1), and the tests assert n in {0, 4} |
| 7 | The criterion predicate has no length guard | agy | boundary | every caller passes 16 entries; no external caller |
| 8 | The 200 integer points cluster near p1 = -2 | agy | survives | evenly spaced positions across the cube; first-coordinate histogram 40, 40, 40, 41, 39 in the record |
| 9 | The QRNG test regenerates the whole sample twice in PR CI | codex | survives | moved to the audit marker; a small generator fixture stays in PR CI |
| 10 | Group 09 is the reserved singleton of the 240 s replay | agy | survives | group 09 restored; the record has its own gate `core-record-check-10` (21 s), since every other group is at 10 s or more |
| 11 | `core-self-test-09` seconds unchanged after adding the self-test | agy | survives | 11.5 to 12.5 s |
| 12 | The octonion corollary overstates: a weighted chi-squared changes (a = e1, weights 1 and 4: 1 to 4) | codex, agy | survives | README scopes it to an unweighted or whitened norm with constant |a| |
| 13 | The throughput maximum 1/4 belongs to the XOR-closed family; the general samples compute no throughput | codex | survives | every maximum scoped to its family; non-XOR throughput stays open |
| 14 | The common-factor paragraph (22 % against 4.3 %) is unsupported, and output budgets differ (7 outputs against 32) | codex, agy | survives | paragraph replaced by the comparison's terms and per-output counts |
| 15 | With dark rows alone, e2 + i e10 + i e18 + e26 would reach throughput 1/2 | agy | refuted | exact: sigma_max^2 = 8 with all rows and with the dark rows alone, throughput 1/4 both ways |
| 16 | 4 of the 16 dark rows lie in blocks with no live kernel | agy | survives | stated in the README |
| 17 | The ordering holds for the incoherent mean only; a coherent field reverses it | codex | survives | exact: row 16 carries 2 + 2i for E_x = (-1)^bit4(x); README residual risk rewritten |
| 18 | The generic combiner's passive throughput is 2(N - 1)/N^2 | codex, agy | survives | computed exactly for N = 4, 5, 6, 8, 12, 32 and recorded (31/512 at N = 32) |
| 19 | Stale text: "last section" links, "one retained general sample", module docstring | agy | survives | fixed |
| 20 | K2 missed its kernel count, C1 changed construction, predictions 1 to 6 entered git with the result | codex, agy | survives | stated in the README; Q1 committed before its run (5aea8dd5e) |
| 21 | The criterion is a published theorem the record calls unproved | codex, agy | survives | Biss, Dugger and Isaksen, arXiv math/0511691, Proposition 12.1 and Corollary 11.2, read in the paper; its Ann(x) is the kernel of L_x |
| 22 | The arbitrary-aperture reference is unnamed and the two citation corrections were not re-opened | codex, agy | survives in part | Laugier, Cvetojevic and Martinache 2020 (A&A 642, A202), Sect. 4.2, read and cited, with its count stated as an observation; the two corrections stay marked as taken from the earlier review |
| 23 | Every four-term operand of the alphabet has at most 8 live kernels and throughput at most 1/2 (a K_{2,2} cycle-space argument) | codex | hypothesis | a hand argument, not checked by the record; pool row MATH-350 |
| 24 | Conjectures: a sign-pattern tally gives the XOR histogram and the cap of 6; the non-XOR maximum is 2; the live bins are multiples of 84 under a PSL(2,7) action; A_4 and A_6 scaling | codex, agy | hypothesis | leads for MATH-350, each with the reviewer's falsifier |
| 25 | The QRNG sample took a new ANU draw while draw 2026-11-30 had unallocated indices | found in reconciliation | boundary | the seed rule admits a new draw; it used one request of the monthly allowance |

## Advisor

The Advisor read the reconciliation last, at head 077574583. It required a read of the fix diff and the pull-request body for lines that
contradict the fixes (two stale lines in the body, fixed); a hosted CI run on the head, which had not started
because the branch conflicted with main (merge 0b5010b9d); the theorem read in the paper itself rather than the
repository note (done, row 21); the arbitrary-aperture source found and opened (row 22); a disposition for every
finding outside the fix list (rows 6, 7, 23 to 25); and the reviewer reports kept out of the record, since they
carry local paths.

## Hosted Codex rounds

| Head | Finding | Verdict | Fix |
|---|---|---|---|
| f032aa850 | The octonion section ran its 12 symbolic substitutions and 48 norm checks serially, against the repository rule that independent CPU-bound items run through `parallel.py` | survives | 0aafaccb7: `octonion_point` maps each point through `parallel.ordered_map`; the record changes only in the producer digest |
