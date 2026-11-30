# Justifications: PR 1083 review round

Reviewers: codex gpt-daybreak-blue at high effort (codex.md) and agy gemini-4-neon-low (agy-neon-low.md), one brief (brief.md), head 67e73dac5. Both confirm claim 1 (the derivation system and its GF(p) bound), claim 2 (the extension of g2 under the cd_core doubling; agy derives it for this convention) and claim 3 (the exact H_3 Jordan test and its witness).

| Finding | Source | Disposition |
|---|---|---|
| The note cites `Tower.sum_sq_anticommEntry` for the nullity form, gives no commit or sha256, and states counts no record holds | codex 1, agy 1 | Fixed: the note and README cite `Tower.sum_sq_anticommEntry_eq_finrank` by path, gororoba-math commit 6b83e10c2 and sha256 827ad546; the record adds the anticommutator census (the 8 N identity on every pair, 0, 42, 294 and 1518 noncommuting pairs at D = 8, 16, 32, 64). |
| The e_1 e_2 flip also breaks anticommutativity and the involution, so it is no alternativity control | codex 2, agy 2 | Fixed: the docstring and README name it a smoke check that the Jordan test is not vacuous. |
| "No sedenion row extends the magic square" exceeds the record | codex 3, agy 5 | Fixed: narrowed to the standard H_3-based Tits construction. |
| The D = 32 sentence compresses the two-sided bound | agy 3 | Fixed: the note names the g2 extension as the lower bound. |
| The pinned gororoba-math commit lacks the Lean file | codex 1 | Refuted: the merged scalar-mutation record (36fa79c79) cites `ScalarMutation.lean` by path and sha256 without moving `ci/gororoba_math.pin`, which binds only the Rocq sources records cite (AGENTS.md, "Layout and gates"); the note follows the same form, now with the sha256. |
| The Schafer citation was unopened and decided the novelty wording | Advisor | Fixed: Zbl 0059.02901 resolves (doi 10.2307/2372583) with no review text; the record now computes the lower bound itself (the block-diagonal extensions of the integer octonion derivations solve the D = 16 and 32 systems with rank 14), and the README and PR body call the D = 32 value a check of the attributed result in the cd_core convention, not a new theorem. |
| `compute()` maps the derivation dimensions serially | Advisor | Fixed: `parallel.ordered_map` over the four dimensions. |
| A new evidence replay joins ci/gates.json | Advisor (ci/AGENTS.md:162) | Fixed: `core-cd-derivations-jordan` (the `--check` replay) and `core-cd-derivations-jordan-self-test`. |
