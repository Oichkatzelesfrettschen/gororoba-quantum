# Justifications: PR 1059 review round 2 (head 3fd06eeec)

Reviewers: codex gpt-daybreak-blue at high effort (codex-round2.md) and agy gemini-4-neon-low (agy-neon-low-round2.md), one brief (brief-round2.md). Both confirm claim 1 (16 circuits up to global phase, 8 real and 8 complex), claim 2 (W^* and the complement count over C), claim 3 (derived counts scoped as the weighted pattern census) and the seed rows and inventory of claim 5.

| Finding | Source | Disposition |
|---|---|---|
| `pathion_gram_moment.py` changed after 882f78998, the bytes the kingston run ran with (sha256 4b58d6c3 to 8e3841e0) | codex 1 | Fixed: the file returns to the 882f78998 bytes (sha256 4b58d6c3). The round-1 summary changes it carried (per-block first moments, no NaN for an empty class) live in the general `_group` of `pathion_gram_moment_tower.py`. `live_run.experiment_digest` hashes the whole source manifest, so each run reproduces at its recorded commit, not at a later head; the restored bytes make the module's "keeps its bytes" true as well. |
| The marrakesh comparison cites intervals that include the void replica | codex 2 | Fixed: `CASE-approval.md` recomputes every value and interval over the 15 non-void replicas and says that the retained `summary_interval` pools all 16. |
| The readout omits rule-2 misaligned comparisons, the implied r and its bound, and visibilities; replica 11 is misdescribed | codex 3, agy 1 | Fixed: every field for every device; replica 11 reads aligned 0.216, misaligned 0.143, 8 of 16 misclassified. The recomputation finds one deviation the first readout missed: on ibm_fez the complex aligned patterns read 0.004 below the real ones (interval -0.0065 to -0.0009), which rule 2 records as a phase-dependent device error. |
| The successor duplicates constants, `law` and `selectors_zero` of the predecessor | codex 4, agy 3 | Boundary: `pathion_gram_moment_tower.py` is now itself the producer that the three basis runs bind (commit ca967e2d2), so it keeps its bytes too; an import refactor lands in a successor if one is ever needed. |
| The basis test does not guard the eight complex representatives | codex 5 | Fixed: the test counts eight representatives with t = +-i. |
| The acquisition rows are missing | agy 2 | Fixed in this round, after PR 1076 (merged as 47c39821e) let `research_state.py --add-acquisition` run again. |
