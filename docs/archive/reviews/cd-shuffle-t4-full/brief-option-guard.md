# Adversarial read: gororoba-quantum PR 1372

Rules: read AGENTS.md at the repository root first. Change no file, start no job, spawn no subagent, use no network. Report findings as a numbered list: claim, file:line, the evidence you read or ran, and whether it is a defect, a risk or a question. A finding with no file, command or value behind it carries no weight.

Target: `git diff origin/main..HEAD` on branch cd-shuffle-null/t7-exclusive-flags (two commits): docs/evidence/tess-tglc-star-model/cd-shuffle-null/t7_associator.py and docs/archive/reviews/cd-shuffle-t4-full/reconciliation.md.

Claims, each with its falsifier:
1. With one table option or none, sign_table returns the same table as on main, so every retained count holds (M = 16: 0, 0, 29, 0, 191 for none, --transpose, --flip35, --twist, --random). Falsifier: a single-option run that differs (`python3 docs/evidence/tess-tglc-star-model/cd-shuffle-null/t7_associator.py . 16 --flip35`).
2. Two or more table options exit 2 before any table is built, with a message naming the options given. Falsifier: a combination that runs, or exits with another status.
3. The usage docstring and the reconciliation section state the behavior and the reader's findings exactly. Falsifier: a sentence that overstates or contradicts the code or the reader's report.

Push on: whether an argument that merely contains an option string (for example a path) can trip the check, and whether exit 2 collides with an exit status the script already uses (0 agreement, 1 mismatches).
