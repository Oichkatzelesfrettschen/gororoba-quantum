Read the workspace AGENTS.md first, then AGENTS.md and ci/AGENTS.md in this repository.

Role: code reviewer (codex, gpt-daybreak-blue-latest, medium effort). Find correctness defects. The red-teamer (agy, gemini-4-neon-medium) received the same brief with the role: construct inputs and code shapes that defeat the seed-provenance check, so an unregistered seed passes or a registered one is miscounted.

Subject: gororoba-quantum pull request 1176, branch seed-provenance-range-loops, head 5468f7cb17875f02cefc8a212ef56fd2facbe7f2, against origin/main. Read the diff with `git diff origin/main...HEAD` and `gh pr view 1176` for the stated mechanism.

Mechanism under review: ci/seed_provenance.py counts each integer a seed-named for loop, comprehension, or map/ordered_map into a seed-parameter module function takes from range(...), including bounds that name module integer constants; ci/reproduction_seeds.json gains value rows and two constant rows (THEOREM_EFFECTS 0..512, CENSUS_EFFECTS 0..128 in scripts/bdsc_certificate.py) that expand into counts; constant_row_problems checks those rows; scripts/preflight_check.py keeps constant rows out of its value-only admission.

Known open item, not a finding: ci/AGENTS.md line 558 still says a loop over range stays outside the scan; its update waits for the owner.

Attack in this order: (1) a seed-consuming loop or comprehension shape the rule misses or wrongly counts (ordinary loop counters falsely counted as seeds, nested loops, tuple targets, step arguments, negative or non-literal bounds, shadowed constants); (2) whether constant rows can admit a value the code does not take, or hide a change of the constant's value; (3) whether the shrink-only baseline comparison against main still holds with constant rows; (4) preflight admission widening; (5) test assertions that pass vacuously.

Rules: change no file, create no commit, run only read-only commands and the repository's tests if needed (`sh ci/pr_checks.sh tests tests/ci`). For each finding give file:line, the concrete input that fails, the expected and observed behavior, and severity (blocker, important, nit). State "no findings" for an attack you ran that found nothing.