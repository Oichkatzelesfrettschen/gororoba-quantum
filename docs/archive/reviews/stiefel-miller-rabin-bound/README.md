# Review record: stiefel_pfaffian_identity twelve-base bound

Tier T1 by `workspace/review_tier.py` (pinned bytes ruled out against gororoba-open and gororoba-math). Workflow of 2026-12-21: local pair (agy on gemini-4-neon-low, opencode-go/subq-savant-1.4-free), the Advisor, then one hosted Codex round when Codex usage allows.

Reviewed head: d72cd62a6.

| # | Finding | Reader | Disposition |
|---|---|---|---|
| 1 | The diff changes only the docstring; 3.18e23 is the twelve-base bound; every call of `is_prime` stays below `PRIME_CEILING` | agy | survives: confirmed |
| 2 | 318665857834031151167461 is the eleven-base record, and the twelve-base bound is 3317044064679887385961981 | Savant | refuted: measured, the number passes the strong test for each base 2 to 37 (CPython 3, Linux x86-64), so the twelve bases cannot decide below it; the eleven-base and twelve-base records are the same number, and 3317044064679887385961981 is the thirteen-base record |

Findings: 2. Survives 1, refuted 1.
