# Review record: runtime rows in the seed ledger test

Subject: `ci/seed_provenance.py` (`check_reserved`) and the seeds of `scripts/surreal_derive.py`; pull request 1495.

## Prediction

Written before the run: on new seeds the six statements of the script pass, and the number of zero divisors in D5 is
the one published count that can change. The outcome differs in one point: the number of patterns in D4 changes as well,
since that sample draws until 60 patterns are built.

| Count in the note | Old seeds | New seeds |
|---|---|---|
| patterns of D4, built and excluded | 255 = 60 + 195 | 348 = 60 + 288 |
| zero divisors of D5 with two nonzero halves | 113 | 107 |

## Rounds

1. agy on Neon (high), read-only, at d9e683451.
2. Fixes in 1488b9fc3.
3. opencode on iceman-free (the weekly allowance of deepseek-v4.1-flash was spent), the reader of T3, read-only, at
   1488b9fc3, with the dispositions of round 1: no new defect.
4. The Advisor, at 1488b9fc3.
5. Fixes in the commit that adds this record.

| Finding | Source | Disposition |
|---|---|---|
| the ledger test admits a runtime row that repeats a runtime index, sits on an owned draw, spells its path another way or holds a wrong value | agy | Fixed in 1488b9fc3: `check_reserved` admits every runtime row and refuses an index that an earlier row took. Four mutations of the new code fail the self-test |
| the ledger test runs in `sh ci/pr_checks.sh tests` and nightly, not in `pr.yml` | agy | Correct: the message of 216f8c95e says otherwise and stays, since the branch is never force-pushed; the pull request and 1488b9fc3 state the lanes |
| allocation rows are not admitted again in `check_reserved` | opencode | No action: `check` admits them in the shard tests |
| the form that reads the retained tree had not run on the new code | Advisor | Run at 1488b9fc3: `--check` exits 0. `--runtime` and the audit tests fail on one reference of the Kingston case of 2026-12-26, which main has too; main fails on indices 41 and 42 besides |
| the guides name allocation, owned and reserved rows alone | Advisor | Fixed: `AGENTS.md` and `ci/AGENTS.md` name the runtime rows |

An index that a case fixes in its code before its run stays outside the ledger until the run is retained, so a seed
chosen in that interval can still take it. A draw made for one use alone avoids that.
