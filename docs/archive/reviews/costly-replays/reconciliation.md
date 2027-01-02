# Reconciliation: faster replays of retained records

Pull request 1693, tier T3. The second pass read [brief.md](brief.md); the first read its claims on 5091aecde.

| Pass | Reader | Head | Result |
|---|---|---|---|
| 1 | agy, gemini-4-neon-high | 5091aecde | twelve findings, fix first |
| 2 | andorra, qwen4-35b | bfdf0706b | three findings, proceed |
| 2 | vibe, Mistral 5 Flash | bfdf0706b | four findings, fix first |
| 2 | opencode, deepseek-v4.1-flash | bfdf0706b | four findings, fix first |

The first runs of vibe and andorra ended without a report; the rows name their second runs.

## First pass

| Finding | Disposition |
|---|---|
| Fusion moves a density-matrix probability by up to 9.7e-17, and 811 of 818 added pairs are unread under it | tested: all 818 added pairs come back bit for bit with fusion, on two machines. Slices 0 and 1 ran at 46e49574a, slices 2 and 3 at 4e6950e14, whose `scripts/ghost_run.py` differs by one docstring and whose imported modules are the same; slice 2 came back again at 46e49574a and slice 3 at a7c389f2f, which changes none of these files |
| `tree_state` missed cache directories, directory links, empty directories, modes and an edit that is reverted | survives: change time, mode and directories are read; only the caches of Python, mypy, ruff and pytest stay out |
| A nested `.git` stayed visible, and a separator in the cache path was not refused | survives: hidden, and refused |
| `growing_rank` is wrong after an in-place change, after an error, or for entries above 2^53 | survives for the last two; boundary for the first: neither caller changes a row, and the docstring asks for it |
| `may_drop_rank` overflows in int32 and fails for fewer rows than columns | survives: int64, and the case is handled |
| `structure_item` returns 2 of 12 entries | refuted as a defect: its one caller reads those two, and a test compares them |
| `reduce_by_lead` returns another remainder | refuted as a defect: `group_route` reads only what the span fixes |
| The environment chose the program over the command line | survives: only a spawned worker reads the environment |
| `conv2_stack` differs from `conv2` on 0 times infinity | boundary: finite entries, said there |
| The seconds of a gate are processor seconds while `--max-seconds` reads like wall time | boundary: the gate guide asks for processor seconds, and the field says so now |
| Text on fusion above 7 qubits, on what a shard is, and one docstring | survives: corrected |
| No test spawns a pool, samples a zero row or calls `structure_item` | survives: tests added |

## Second pass

| Finding | Reader | Disposition |
|---|---|---|
| The pinned function returns 12 keys and the test demands 2 | andorra | refuted: as above, the test states the two that are read |
| An empty mask and a zero vector are untested in the reduction | andorra | survives: tests added |
| A gate is named that does not exist | andorra | refuted: the name is the reader's |
| A `.git` that appears during the run is not seen | vibe | survives: the run is refused |
| Files of a hidden cache directory are copied back | vibe | survives: they stay out |
| An int64 bound is not stated | vibe | survives: stated |
| The threshold of fusion is claimed without a measurement | vibe | refuted: measured at 7 and at 8 qubits |
| A test sets a variable that it then reads | vibe | boundary: a comment says what it guards |
| Modes of directories are not compared | opencode | survives: compared |
| No test compares `conv2_stack` bit by bit | opencode | survives: in the self-test of the program |
| A pool test fails on a host with one processor | opencode | survives: skipped there |
| The seconds of the Riccati gate are an upper bound | opencode | boundary: wall time by six workers, said in the commit |

## Advisor

| Finding | Disposition |
|---|---|
| Two slices ran on a head before the last change of the replays | survives: both came back again here on later heads |
| The seconds booked for the four slices are older than the fusion and stand far too low | survives: processor seconds of the build host, 6,573 to 7,803 |
| The fixes after the second pass were read by no reader: a `.git` that appears, cache files, directory modes | survives: the pull request says so; each has a test |
| The branch adds loops of its own, and the rule wants a pool or a measured time under 100 ms | survives: the walk of `tree_state` took 0.78 s for 63,091 entries and takes 0.32 with `scandir`. It finds its own items, so it stays in one process, with its time in the docstring. The other loops run inside pool workers |

## Hosted round

Codex read `4bb4b231d` and found nothing.
