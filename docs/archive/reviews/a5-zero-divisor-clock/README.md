# Review of the zero-divisor clock record

The change adds [the zero-divisor clock record](../../../evidence/a5-zero-divisor-clock/README.md), its producer
`scripts/a5_zero_divisor_clock.py` and ledger row A5-748 (pull request 1162).

The owner chose one local reviewer. `codex` on `gpt-daybreak-blue-latest` at high effort ran read-only on head
3102ed2ef with [one brief](brief.md) ([review-codex.md](review-codex.md)); its sandbox refused the connection to the
compute host, so each of its computed claims is marked not rerun. The dispositions are in 8b666cc5b. The Advisor
reviewed last, on that head with the report; its findings are in the commit that adds this sentence. The brief and the report are retained with the
worktree and workspace paths written as WORKTREE and WORKSPACE and the compute host named by role.

## Findings and dispositions

| Finding | Disposition |
|---|---|
| 1: the far-mutant control passes when the far table is emptied | fixed. `reversed_products` lists the entries each table reverses, `validate` requires each mutant to reverse its listed products and no other, and the control requires the far table to reverse exactly (2, 4) and (4, 2) |
| 2: `validate` checks Z6 to Z8 and Z10 to Z13 more weakly than the predictions quantify | fixed in part. Z10 is decided on every step count from 1 to 16; Z11 rests on an exact sign conjugacy of the reference blocks; Z12 and Z13 rest on the relation and squares of the probe block and on block equality with `cd_core`. Z6 to Z8 keep one rational rotation and the grid at theta = 1/4, and the README names the identities that give every angle. Z10 beyond n = 16 is listed as open |
| 3: agreement to 1e-60 was recorded as equality | fixed. The key reads `reference_agrees_for_both_operands`, `within` states its meaning, and the README separates the exact conjugacy from the numerical agreement |
| 4: "cannot separate B_1 from B_2" misstates the limit of the echo | accepted. The README states that the word is an evolution at t = +-1 alone, so the two algebras share no echo protocol |
| 5: git cannot show a first complete run | accepted. The README states what git retains (the order of commits, unchanged bytes of predictions.md) and marks the first-run statement as the author's |
| 6: "exact record" covers simulated values | fixed in the README opening and the docs/README row |
| 7: `probe_law` relies on skewness without naming it | fixed. The docstring names it and the record carries `skew` for every table |
| claim audit 4: `decimal` rounds through binary64 | fixed. The midpoint is rounded in rational arithmetic and refused near a rounding boundary; no recorded digit changed |

| Advisor: the product formula was compared with the exact evolution on two of the eight blocks | fixed. `predictions-blocks.md` (Z16 to Z19) entered git before `block_item`, which compares every block of both operands; all four held |
| Advisor: two README sentences (the reference error at t = 1, the decrease in n) had no check | fixed: `validate` requires both at every n from 1 to 16 |

No recorded value of the first record changed; the record gained the step counts 3, 4, 5 and 9 to 15 and the exact
block statements.
