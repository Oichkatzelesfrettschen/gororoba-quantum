# Root guide: the skill that holds the CI lane rule

`AGENTS.md` named the skill `triage-automated-review`, which is part of `land-changes-through-pr` now; the sentence names
the latter. Tier T2 (instruction file). Both readers read f50942f78 on one brief with four claims: the sentence still
overrides the local replica of the slowest CI lanes, no other tracked file names the old skill, no record pins the old
bytes, and the diff changes nothing else.

| # | Finding | Reviewer | Verdict |
|---|---|---|---|
| 1 | `docs/SOURCES.json` pins a sha256 of `AGENTS.md` | opencode Savant | refuted; the pin is of an older snapshot that the record itself calls superseded, and the digest of the bytes this change replaces (400738a1...) occurs in no tracked file |

Readers: `agy` on `gemini-4-neon-low` (no finding) and `opencode-go/subq-savant-1.4-free` at high, exit 0 each.

The Advisor read 69538af77 and confirmed the refutation. The owner consented to the merge on green (2026-12-22 UTC).

The hosted Codex round read d05988e76 and posted one finding: this record had no inbound link. It survives; the review
index lists the record.
