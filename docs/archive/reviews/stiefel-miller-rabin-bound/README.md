# Review record: stiefel_pfaffian_identity twelve-base bound

Tier T1 by `workspace/review_tier.py` (pinned bytes ruled out against gororoba-open and gororoba-math). Workflow of 2026-12-21: local pair (agy on gemini-4-neon-low, opencode-go/subq-savant-1.4-free), the Advisor, then one hosted Codex round when Codex usage allows.

Reviewed head: d72cd62a6.

| # | Finding | Reader | Disposition |
|---|---|---|---|
| 1 | The diff changes only the docstring; 3.18e23 is the twelve-base bound; every call of `is_prime` stays below `PRIME_CEILING` | agy | survives: confirmed |
| 2 | 318665857834031151167461 is the eleven-base record, and the twelve-base bound is 3317044064679887385961981 | Savant | refuted: Sorenson and Webster, arXiv 1509.00864v1 p. 2, give psi_12 = 318665857834031151167461 and psi_13 = 3317044064679887385961981, and record psi_9 = psi_10 = psi_11 (the earlier work of Jian and Deng); measured, 318665857834031151167461 passes the strong test for each base 2 to 37 and fails at base 41 (CPython 3, Linux x86-64), so the twelve bases fail at that number |

| 3 | The record has no map row or inbound link, against root AGENTS.md | Codex (hosted, fbfb8ac) | fixed: rows for this record and for the cd-levels-split-fold and cd-levels-checked-modulus records, which landed without one, added to `docs/archive/reviews/README.md` |

Findings: 3. Survives 1, refuted 1, fixed 1. The Advisor read the pair's findings before the hosted round.

The hosted Codex round waits for the Codex usage reset of 2026-12-21 at about 22:07Z; the remaining usage after it is inferred from the reset time (the newest local reading, 2026-12-18, read 97 percent used), not measured.
