# Review record: cd_level_folds checked modulus

Tier T1 by `workspace/review_tier.py` (77 changed lines in 2 files, pinned bytes ruled out against gororoba-open and gororoba-math). Readers: agy on gemini-4-neon-low, then the Advisor.

Reviewed head: a3dc22c3e.

| # | Finding | Reader | Disposition |
|---|---|---|---|
| 1 | OddPrime runs the primality test once and every mod-p path reads `.value` | agy | survives: confirmed at the construction and in `_residues` |
| 2 | No `% modulus` or `pow(..., modulus)` remains on the OddPrime path | agy | survives: confirmed |
| 3 | The int path keeps its results and refusals | agy | survives: confirmed |
| 4 | The monkeypatch test fails if the checked path calls `_is_prime`, and its last call shows the patch took effect | agy | survives: confirmed |
| 5 | A module-level frozen dataclass pickles across `ordered_map` workers | agy | decided by the hosted pytest run of `test_checked_modulus_agrees_with_the_int_modulus` |
| 6 | The PR body named `dataclasses.replace` as a bypass, though it runs `__post_init__`; the unchecked routes are `object.__setattr__`, unpickling and `copy` | Advisor | fixed in the PR body |

Findings: 6. Survives 4, decided by the hosted run 1, fixed 1. The Advisor read last and found no defect in the code.
