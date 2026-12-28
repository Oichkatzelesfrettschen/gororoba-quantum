# Review record: type annotations for sixteen evidence scripts

The change repairs the 30 errors the on-demand docs type gate reported on main, in sixteen scripts under
`docs/evidence` and in the gate command of `ci/gates.json`.

## First reader

agy on Neon high, read at `08b873317`. Its five claims-under-test survived (behavior preserved on the pinned
stack, annotations sound, gate exit 0 against exit 1 with 30 errors on main, one file excluded, no pinned file
changed). The run reported a change of the shared git directory during the read: configuration files of other
review worktrees appeared, and no tracked file changed.

| # | Finding | Disposition |
|---|---|---|
| 1 | An explicit `allow_pickle=True` in `np.savez_compressed` becomes an array of that name on a numpy without the parameter | survives; fixed: the call keeps its arguments and the mapping passes through `cast(dict[str, Any], kept)`, which changes nothing at run time on any numpy |
| 2 | Excluding the pinned bench script drops every check on it, and the pattern was unanchored | survives; fixed: the exclude is anchored to the full path, and a further invocation checks the file with the one error code `var-annotated` switched off |
| 3 | `known_body_scores.py` fails `ruff check` on two docstring lines over 120 columns, which main carries | survives; fixed: both lines wrapped |
| 4 | The annotation `dict[str, np.ndarray]` on `store` would fail at `np.savez(**store)` once the enclosing function is checked | survives; fixed otherwise than proposed: `dict[str, Any]`, so the save call is untouched |
| 5a | `store` of the two narrow-census scripts is keyed by `str`, not `Any` | survives; fixed |
| 5b | `hits` could be `list[tuple[float, float, float, str]]` | refuted: under a tuple element type the checker reports 12 errors, because the script reuses `h` and `a` for other types at module level; `list[Any]` stays |
| 5c | An annotation inside the read loop registers itself on every line of the catalog | survives; fixed: `de: float` is declared once before the loop |

Lens answers. Most risk of a silent change: the save call of finding 1, now free of any keyword. Mechanism for
the pinned file: finding 2. Missing validation: eleven scripts need image data or a card and were not run; the
reader ran the four offline `cd-shuffle-null` scripts (`t5_two_term.py`, `t6_levels.py`, `t6c_partners.py`,
`t6d_perpair.py`), and each exited 0.

## Second reader

A free seat of the OpenCode pair (`opencode-go/beam-contributor` at high effort), read at `e57d1e1a8` on a brief
that carried the dispositions above. Both seats of the first free pair refused the run (the free allowance and a
missing high-effort variant), so this seat stood in for them. It reran the gate command (exit 0), compiled the
sixteen scripts, ran `ruff check`, confirmed that each rename leaves no reference to the old name, that both
starred sequences hold exactly two elements at their producers, that the anchored exclude matches one tracked path,
and that no digest file records a changed script; it ran three of the offline scripts, each exit 0. All five
claims survived and it reported no finding. Its limits, as it states them: the gate on main was not rerun in
that pass, and the eleven scripts that need image data or a card stay unexecuted.

## Last reviewer

The Advisor read both passes and the pull-request text at `022c8d848` and asked for no change to the code.

| # | Finding | Disposition |
|---|---|---|
| 1 | The text placed the single-test run "on main"; it ran on this branch | survives; fixed in the pull-request text |
| 2 | Five changed scripts are offline, the passes ran four, and the text said "the offline scripts ran" | survives; fixed: `t4_analyze.py` ran in its main and its branch version on one retained stage-two run directory and printed byte-identical output (11 lines, exit 0 both) |
| 3 | The pull-request checks leave the readers of `ci/gates.json` unrun | survives; run: `tests/ci/test_gate_derivations.py` and `tests/ci/test_manifest.py`, 11 passed |

The gate on main is rerun after the merge, since main moved while this branch stood.

## Hosted round

Codex read `71bc80ee8` and reported one finding.

| # | Finding | Disposition |
|---|---|---|
| 1 | This record had no inbound link, against the rule that a new document gets its map row or an inbound link in the same change | survives; fixed: a row of `docs/archive/reviews/README.md` names it |
