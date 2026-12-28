# Review record: exact surreal core and the valuation laws of zero divisors (PR 1439)

Subject: `docs/notes/topics/surreal-number-core-and-valuation-law.md`, `scripts/surreal_core.py`,
`scripts/surreal_derive.py` and `tests/scripts/test_surreal_core.py`.

Rounds:

1. agy on Neon (high), read-only, at 52fc3c663, on [brief.md](brief.md): eight findings and one conjecture.
2. Fixes in 57e3a135c. Eight mutations of the criterion, the level-5 bound and the core functions were run in a scratch
   copy; each fails a check.
3. A hosted test shard failed on 57e3a135c: the derived checks took 19 s against a budget of 10 s. bf8726b2a assembles
   left multiplication from the sign table; the shard passes on it.
4. opencode on deepseek-v4.1-flash (high), read-only, at 57e3a135c, on [second-brief.md](second-brief.md): verdict
   proceed, one wording defect and one answer to an open question.
5. The Advisor, on 0b561a533 with the reconciliation below: four findings, fixed in the commit after it.
6. Hosted Codex, at 4f5157e36: three findings, each correct, fixed in the commit after it.

| Finding | Source | Disposition |
|---|---|---|
| eight mutations of the controls survive | agy | Fixed in 57e3a135c: witnesses that break one condition alone, a check for each core function |
| a number form needs options that are numbers | agy | Fixed in 57e3a135c |
| D3 needs the real border rank and R inside K | agy | Fixed in 57e3a135c |
| the candidate counts add to 1,119 | agy | Fixed in 57e3a135c: 123 on algebras |
| 255 pairs said to be built, 60 built | agy | Fixed in 57e3a135c |
| a step in the proof of Corollary 3 repeats itself | agy | Fixed in 57e3a135c |
| Moreno states the necessity alone | agy | Fixed in 57e3a135c |
| map row, serial loops, a dead statement | agy | Fixed in 57e3a135c; the pattern, kernel and basis-identity loops, measured at 0.3 to 0.7 s serial, run through the pool as well after bf8726b2a. The census of D1 takes 97 ms and stays serial |
| conjecture: a valuation law at level 5 | agy | Adopted as D5, with constant 4 |
| the search sentence covered D5, which it predates | author | Fixed in bf8726b2a: new searches; the spectrum of Biss, Christensen, Dugger and Isaksen, Corollary 7.3, carries the proof |
| b = (r, s) is not introduced in D5 | opencode | Fixed after bf8726b2a |
| Corollary 7.3 assumes both halves imaginary, and q_0 may differ from 0 | Advisor | Fixed after 0b561a533: Proposition 3.10 of the same paper shifts every eigenvalue by q_0^2 |
| the Lean lemma on the real parts is cited without path and digest | Advisor | Fixed after 0b561a533 |
| the pull-request body and this record lag the head | Advisor | Fixed after 0b561a533 |
| D5 with a singular leading residue is not sufficient | opencode | Adopted after bf8726b2a, with a rewritten proof and exact ranks 20, 32 and 32 |
| the table says that the rank of a surreal tensor is the border rank of its standard part | Codex | Fixed after 4f5157e36: the least rank over all infinitesimally close tensors |
| the level-5 check bounds each of the three terms and not their sum | Codex | Fixed after 4f5157e36: the sum is checked, and an element with terms 0, 4 and 5 against 6 is rejected |
| two batches of 60 items fall below the pool threshold of 64 and run serially | Codex | Fixed after 4f5157e36: min_items=2 |
