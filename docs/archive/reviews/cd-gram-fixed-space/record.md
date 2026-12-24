# Review record: Gram-sampler fixed space, the fourth-power law and the DQC1 conjecture

Tier T3 (`workspace/review_tier.py`: a path under `ci/` and over 300 changed lines). Brief: [brief.md](brief.md).

## First reader: agy, gemini-4-neon-high, on 14b09fdfb

The run exited 5 because another session's branch-tracking entries changed the shared git configuration during the
run; the worktree itself was unchanged, so the report stands. The reader reran the self-test, the tests, the linters,
the link and seed checks, recomputed all R5 and R6 entries bit for bit, enumerated G and N directly on every support at
n = 2 and 3 and on ten boundary supports at n = 4, and checked the fourth-power argument numerically at n = 2 to 6. It
could not falsify the theorem, the corollary, the counts, the fourth-power paragraph, the chronology or the seeds.

| Finding | Disposition | Commit |
|---|---|---|
| The exponent of Apers and coauthors is 1 / sqrt(gamma), not 1 / gamma | Fixed: the OpenAlex abstract drops the radical; the arXiv abstract carries it | a22f033a0 |
| Three attributions exceed the abstracts read (Gyurik, Cade and Dunjko; Knill and Laflamme; "inverse-polynomial precision") | Fixed: each attribution states what its abstract states, and the reading scope says so | a22f033a0 |
| Wrong producers (unsigned letters, a dropped defect pair, a bypassed block route) pass all seven verdicts | Fixed: the self-test checks both routes against the commutant solved from `cd_core` matrices on 696 supports at n = 4, which rejects the unsigned and dropped-pair producers; two tests show that a wrong or bypassed block route fails F1 | a22f033a0 |
| `letters` has no independent tie | Fixed: the self-test ties it to matrix defects for every pair at n = 3 and 4 and on a support of twelve units at n = 6 | a22f033a0 |
| F5c and F4 read wider than the predictions | Fixed: the README states both evaluations beside the predictions, which stay unchanged | a22f033a0 |
