# Justifications: PR 1077 review round

Reviewers: codex gpt-daybreak-blue at high effort (codex.md) and agy gemini-4-neon-low (agy-neon-low.md), one brief (brief.md), head 1616de7d4. Both confirm claim 1 (the circuit and its ideal law), claim 3's pooled numbers and verdicts, and claim 5 (seed rows, inventory, audit, acquisitions).

| Finding | Source | Disposition |
|---|---|---|
| The twins of pair A do not share a compiled skeleton (136 against 117 CZ on ibm_fez), so the twin estimator is not unconditionally visibility-free; both derive the bias under an offset and under unequal visibilities | codex 1, agy claim 2 | Fixed in the readout: a correction section names the CZ counts and both bias formulas. CASE.md keeps its approved bytes. |
| Cheapest discriminating check: regress the per-replica complex contrast on the real one | codex 1 | Done, with the Advisor's discriminator: slopes 1.24 [-0.80, 3.28], 1.27 [0.19, 2.35] and 1.73 [0.73, 2.74] against 3; the per-output visibility of the complex circuits equals their twin's within 0.01, and c_C - 3 c_R reads -0.107 [-0.168, -0.046] on fez. The readout places the deficit in an offset-like term that varies across placements, not in a visibility loss of the complex circuits, and labels the checks post hoc. |
| "The strata order" and "no sign-dependent error" over- and under-state | codex 2 | Fixed: the ordering is stated by paired replica intervals (all above 0); the sign agreement is stated as "no difference resolved at this precision". |
| The intervals used a fixed 2.4 multiplier | codex 3, agy 2 | Fixed: exact two-sided Student t quantiles; every verdict unchanged. |
| Per-replica visibilities and the -i visibilities are missing; kingston replicas 1 and 3 invert pair B | agy 1 | Fixed: per-replica visibilities for pairs A and B on every device, the -i pooled values, and the two inversions in the reading. |
| Rule 2's pooled binomial SE understates the replica spread | agy 2 | Boundary: the rule names the pooled SE; the readout says it understates the spread. |
| `complex_template` has no guard for a missing oracle; no test moves the data-qubit phase; NULLITIES are not checked against cd_core | agy 3 | Fixed: the guard raises on a template without the oracle or the selector H; a test removes the data-qubit phase and sees the contrast move; a test checks NULLITIES against `pathion_kernel_map.nullity` through the complement law. |
| Empty lock files committed under raw/ | agy 4 | Boundary: main tracks 12 `.collection.lock` and 8 `.publication-staging/.lock` files under results/live/*/raw/; raw files are never rewritten. |
