# Review of the seed-provenance range() fix

Pull request 1116 (issue 1115): `ci/seed_provenance.py` accounts each value of a seeds-named `range(...)` with integer
literal arguments, and `ci/reproduction_seeds.json` gains the 64 routing-search seeds of the four producers that
assign seeds this way.

The owner selected no local reviewer (2026-11-30) and approved all 64 rows; the Advisor reviewed last.

## Advisor verdict

The Advisor found the change consistent (scanner edit, insert-only rows in the existing order, the remote checks) and
asked for: this record; a bound on "Closes" by a search for sibling forms (found: `tuple(range(...))` in seven files
and loops over `range(...)` in six; they stay outside this PR's approved scope, are listed in the body and issue
1115 reopens for them after the merge); regression evidence of the new test against main's scanner; the scanned
positions in `ci/AGENTS.md`; "integer literal arguments" in place of "constant arguments"; and the final-head checks
on the compute workstation.

Hosted Codex round on head a20288fcf: clean, no thread.
