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

## Second reader: opencode-go/deepseek-v4.1-flash (first row of the T3 order), on 2bc03d27c

It reran the self-test, the tests and the seed check, recomputed the counts, checked the fourth-power factorization
exactly at n = 4 to 6 and could not falsify the theorem, the corollary, the numbers or the chronology.

| Finding | Disposition | Commit |
|---|---|---|
| H1: `letter_map` is tied to independent signs only at n = 3 and 4, so a sign mutant at n >= 6 that keeps transpose closure and the top-unit commutation passes every verdict | Fixed: the self-test compares `letter_map` with `cd_core.cd_sign` at each of n = 5 to 8 (corrected by the Advisor below) | 5c9d88ba8, 7c51d796b |
| M2: a block route that returns the group route's blocks keeps F1 true | Fixed: a test corrupts the group route and requires F1 to fail, which an aliasing block route cannot meet | 5c9d88ba8 |
| M3: F4 and F5c read wider than the predictions | Boundary: both are stronger checks, stated in the README beside the predictions, which stay unchanged | - |
| L4: two paraphrases (Gyurik, Cade and Dunjko; Berry and coauthors) exceed their abstracts | Fixed: both now follow the abstract wording | 5c9d88ba8 |
| L5: the owned allocation reason calls the 650 draw values indices | Fixed: it counts 1,299 bytes, 1,170 indices, 129 repeats and the unread low byte | 5c9d88ba8 |

## Last reviewer: the Advisor

It signed the five fixes of the first reader and M2, M3 (boundary), L4 and L5 of the second, and found the H1 fix
vacuous: the pairs (37a, 101a) mod 2^n have p = q at n = 5 and 6, since 101 - 37 = 64, so every tied letter there was
the identity. Fixed in 7c51d796b: the tie reads the 30 ordered pairs of six spread indices at each level, and a test
applies the second reader's sign twist at n = 6 and requires the tie to raise.

## Hosted round: Codex, on ff7110992

| Finding | Disposition | Commit |
|---|---|---|
| P1: the 696 independent self-test supports run serially, against the CPU-loop rule of AGENTS.md | Fixed: every independent self-test check maps through `parallel.ordered_map` (`self_test_item`); the self-test takes about 8 s on six workers | cee060cf7 |
| P1: the conjecture's "against" paragraph calls the Gram matrices a finite group of signed translations; A is a sum of letters (at n = 4, S = {1, 10}, A[4,4] = A[4,15] = 2) | Fixed: the letters L_p^T L_q generate the finite group, and the Gram matrices are their sums | cee060cf7 |

The macOS arm leg of that head ended "abandoned" at the runner, with no test failure; it reruns on the next head.
