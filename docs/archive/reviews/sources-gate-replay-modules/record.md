# Review record: cd-projective-supports in a process of its own

Subject: the gate `sources-122` of `ci/gates.json`.

| Reader | Finding | Disposition |
|---|---|---|
| agy (Gemini Neon), opencode (two rows) | The bare import of `four.py` does not make this directory the only one to separate | Accepted: the pull request states a choice, not a necessity |
| agy, opencode | No test names the bare import of this directory | Kept: mypy itself fails on `four.py` when `replay.py` is not beside it, as agy measured |
| agy | `seconds` reads 11.5 against 110 s | Kept: the run of 110 s had other jobs beside it and an empty cache |
| opencode | The list of the known collisions omits `replay` | Kept: the test reads that list as a subset |
| Codex, Advisor | No defect in the change | |

vibe (Mistral 5 Flash) ended without an answer; a free opencode row took its seat.
