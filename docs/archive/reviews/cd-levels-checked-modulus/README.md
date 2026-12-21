# Review record: cd_level_folds checked modulus

Tier T1 by `workspace/review_tier.py` (77 changed lines in 2 files, pinned bytes ruled out against gororoba-open and gororoba-math). Readers: agy on gemini-4-neon-low, then the Advisor.

Reviewed head: a3dc22c3e.

| # | Finding | Reader | Disposition |
|---|---|---|---|
| 1 | OddPrime runs the primality test once and every mod-p path reads `.value` | agy | survives: confirmed at the construction and in `_residues` |
| 2 | No `% modulus` or `pow(..., modulus)` remains on the OddPrime path | agy | survives: confirmed |
| 3 | The int path keeps its results and refusals | agy | survives: confirmed |
| 4 | The monkeypatch test fails if the checked path calls `_is_prime`, and its last call shows the patch took effect | agy | survives: confirmed |
| 5 | A module-level frozen dataclass pickles across `ordered_map` workers | agy | survives: confirmed |

Findings: 5. Survives 5, with no defect found.
