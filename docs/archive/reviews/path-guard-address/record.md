# Home segments of web addresses, and record replays on demand

Tier T3. `ci/local_path_guard.py` passes a home segment in the path of a web address, and the tests that recompute a
whole retained result carry the `audit` mark. The rule for the mark: a test is a replay when it recomputes a retained
analysis, table or verdict from retained data and compares the whole of it. A test that uses a record as a fixture,
changes one, recomputes one cell of it, checks rules on its stored values, or rebuilds a registered request from its
builder keeps running in the tests lane.

## First reader

Gemini Neon high reads 4b3e19660. The runner ended with status 5, since the shared git configuration changed during the
run: another session removed the tracking entries of its own branch. The review worktree itself was unchanged, and the
report is taken as it stands; each finding was checked against the source.

| Finding | Disposition |
|---|---|
| A user name before a loopback host, `home` as the host, `*.localhost`, numeric hosts, a backslash and a scheme inside a longer word each hid a local path | Fixed. An address needs a dotted host that ends in a letter-led label outside eight local domains, no user name and a start that follows no word character; the match must lie in the path. |
| `localhost.example.org` and `127.example.org` were refused | Fixed by reading the whole host. |
| An address with a colon, a semicolon or a parenthesis before its home segment is refused | Kept. The rule fails closed: a path after such a character may be a local one. |
| `hits()` takes quadratic time in a line of many addresses | Fixed. One cursor walks the addresses; a line of 20,000 addresses and 20,000 paths is a test. |
| Nine mutants of the rule pass its tests | Fixed. Of 40 mutants one passes, and it is equivalent. |
| Thirteen marked tests were the one unmarked check of the code they call | Fixed. Each keeps a bounded unmarked check; those of the digest-bound files stand in `tests/scripts/test_bound_replay_commands.py`. |
| `test_development_replays_original_peaks` compares two retained files | Agreed; it lost the mark. |
| A renamed file, or a file named beside one of its tests, slips past the check of `BOUND_REPLAYS` | Fixed for a renamed file, and for every file but the one named by a single test. That file is collected in part, so a missing name proves nothing there; no lane names single tests. |
| Eight unmarked tests still replay records | Four are marked (two of the early label maps, the fixed-track summaries, the teleportation pair and run analyses), and so is the interleaved reanalysis. The mutation test of the fixed tracks uses its record as a fixture. The two request rebuilds of Belenos are source checks. |

## Second reader

DeepSeek V4.1 Flash high reads b6f6120fc and confirms the guard rule, its linear time, the marks and the splits.

| Finding | Disposition |
|---|---|
| Three mutants of the guard pass | Fixed: an address that ends at its home segment, and five characters before the scheme, are cases. |
| One mutant of each of the four bounded TESS tests passes | Fixed. The inputs are uneven, and the expected rows come from separate solutions of the logistic and Huber equations. Nineteen mutants of the four functions each fail an unmarked test. |
| The marked replays leave the nightly lane | The stated policy of the mark (`pyproject.toml`): gate `core-615` runs them on demand. |

## Advisor

The Advisor reads e599843d3 and rules the guard ready. It holds that seven marks leave the criterion of the task unmet,
and asks for an enumeration by what a test compares. That enumeration reads the bodies of 1077 test functions that
opened a retained file in a traced run, filters them by a comparison with a retained value (185) and by name, and
finds 21 more replays. The filter can miss a comparison hidden in a helper of another module.

## The tests lane

The lane (`not audit`, contract suites aside) ran whole on a host at a load of 66 to 114 on 12 threads: 12839 pass and 54
fail, 52 of them on the call-time budget and one on a time limit of 60 s for node. The last is a defect of main:
`test_profile_imports_only_numeric_stack` passes `sys.path` as one variable, and a worker that has loaded many test
modules holds enough repeated entries to pass the 128 KiB limit of one string. Its version on main passes with a
string of 119184 bytes and fails with that error at 138984, of which 483 bytes are distinct; the version that drops
repeats passes there. That the worker of the lane crossed the limit by repeats is inferred from this. The other 53 stand in files this change leaves alone; their rerun on an idle
host waited for its slot when the change landed.

## Collection against main

| Set | main | this change |
|---|---|---|
| tests lane (`not audit`, contract suites aside) | 12937 | 13006 |
| `audit` | 1005 | 1034 |

The 29 new audit IDs are the replays; no audit ID of main is lost. The lane gains 75 guard cases
and 22 bounded checks.

## Hosted round

Codex reads 795e21e1d and reports no finding; lint, types and spelling pass on that head. The commit after it completes
this record alone. The scheduled run of 2026-12-29 on main (cd77deb60) read red on four tests. Three pass at this head,
which holds the later commits of main, and the fourth, which needs the REBOUND package, now skips without it.
