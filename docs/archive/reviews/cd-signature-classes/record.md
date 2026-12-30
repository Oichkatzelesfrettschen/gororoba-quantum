# The signature classes of A_4 over F_3: review

Pull request 1378, tier T3 by its `ci/` paths. Two readers read 9b3ee9cca on one [brief](brief.md) of seven claims:
`agy` on gemini-4-neon-low, and opencode on subq-savant-1.4-free at high effort, which had no shell. Both confirm all
seven claims.

| # | Finding | Raised by | Disposition |
|---|---|---|---|
| 1 | The README's substitution for g_4 = e^2 and the script's differ | Advisor, before the pair | Fixed: u = c + e conj(d), w = c - e conj(d), with the derivation |
| 2 | "Sampling noise" for 14 against 5 elements is a claim without a check | Advisor, before the pair | Fixed: a replay of the seeded sampler gives equal product tables and 6,000 equal ranks; the text states the tail probability 0.004 |
| 3 | The section on rank 6 reads as if a nonsquare g_4 excluded it in general | Advisor, before the pair | Fixed: the sentence is limited to the count over F_3 |
| 4 | `ranks` drops an entry 2 without an error | agy | Fixed: the docstring states the domain -1, 0, 1, which every caller uses |
| 5 | "B + Bv is the double of B" fails for a noncommutative B | Savant | Refuted: the middle Moufang identity gives (bv)(dv) = v(conj(b) d)v = g conj(d) b; the finding computes with the associative law |
| 6 | The dimensions 6 and 2 at nonzero norm are in no script | Savant | Fixed: `rank_six_elements` computes them on all 1,458 elements |
| 7 | "Two classes" for Brown's theorem names no t | Savant | Fixed: the sentence names A_4 |
| 8 | The comparison with `rank_mod` takes 400 elements for each signature | Savant | Boundary: the self-test also pins the 210 two-term ranks and rejects a negated sign, and the norm totals bind the whole count |
| 9 | The commutant dimensions of 2,186 octonions run in a serial loop | hosted Codex | Fixed: `commutant_dimensions` goes through `parallel.ordered_map`, and so do the sixteen isomorphisms |

Findings: 9. Fixed 7, refuted 1, boundary 1.
