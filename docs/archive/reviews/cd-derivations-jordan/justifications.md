# Justifications: PR 1083 review round

Reviewers: codex gpt-daybreak-blue at high effort (codex.md) and agy gemini-4-neon-low (agy-neon-low.md), one brief (brief.md), head 67e73dac5. Both confirm claim 1 (the derivation system and its GF(p) bound), claim 2 (the extension of g2 under the cd_core doubling; agy derives it for this convention) and claim 3 (the exact H_3 Jordan test and its witness).

| Finding | Source | Disposition |
|---|---|---|
| The note cites `Tower.sum_sq_anticommEntry` for the nullity form, gives no commit or sha256, and states counts no record holds | codex 1, agy 1 | Fixed: the note and README cite `Tower.sum_sq_anticommEntry_eq_finrank` by path, gororoba-math commit 6b83e10c2 and sha256 827ad546; the record adds the anticommutator census (the 8 N identity on every pair, 0, 42, 294 and 1518 noncommuting pairs at D = 8, 16, 32, 64). |
| The e_1 e_2 flip also breaks anticommutativity and the involution, so it is no alternativity control | codex 2, agy 2 | Fixed: the docstring and README name it a smoke check that the Jordan test is not vacuous. |
| "No sedenion row extends the magic square" exceeds the record | codex 3, agy 5 | Fixed: narrowed to the standard H_3-based Tits construction. |
| The D = 32 sentence compresses the two-sided bound | agy 3 | Fixed: the note names the g2 extension as the lower bound. |
