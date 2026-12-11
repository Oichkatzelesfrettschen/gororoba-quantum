# Review: cite the Lean spectral bound

The change adds to the boundary of the claim `cd-alternativity-spectral-bound` in `docs/state/research_state.json` a
citation of `CayleyDickson.sum_sq_le_of_spectrum` in gororoba-math (`lean/GororobaMath/CayleyDickson/MomentSpectrumBound.lean`,
sha256 3eefc558, gororoba-math commit 321ac8077). Tier T2 (review_tier.py). codex (gpt-6.2-sol, medium) and agy
(gemini-4-neon-medium) read d7e8d0462 from one brief; the Advisor read last.

| # | Reader | Finding | Outcome |
|---|---|---|---|
| 1 | codex | "The vertex step is machine-checked" overstates the theorem, which proves the upper inequality and no attainment | Fixed in 411c3acfd, an amend that changes only that sentence: Lean proves the upper bound from the four facts, takes them as hypotheses and proves no attainment |

agy reported no findings. It confirmed the digest and the commit, the theorem's hypotheses against the claim's
statement and assumptions, the citation form of the `cd-random-defect-moments` boundary, and the unchanged status and
evidence class, which stay a repository-written mathematical claim because the four facts and the identification with
the spectrum of M_a are unformalized. Both readers ran `python3 scripts/research_state.py --check` (exit 0).

## Advisor

The Advisor read 411c3acfd last and found the sentence matches the theorem's type. It asked for this record in the
repository with both heads named, and for a search of the alternativity records for a stale "no machine-checked proof"
line. The only match, in `docs/evidence/cd-alternativity-four-block/README.md`, concerns the four-block proof of the
A_5 maximum, which stays unformalized, so it is accurate and unchanged.
