# Review record: seeds that arithmetic forms

Subject: `ci/seed_sums.py`, `ci/seed_sums.json` and `tests/ci/test_seed_sums.py`.

## Readers of the plan, before the code

| Reader | Findings that changed the plan |
|---|---|
| agy (Gemini Helium, xhigh) | Six producers were missing from the site list and two index sets were wrong. The pull-request checkout holds no record, so a run without records is needed. |
| opencode (Iceman) | Seven more sites. An open row holds a reason, not an empty value list. The fast check and the observed run are separate. |
| Advisor | The first tracer wrapped only listed expressions, so it could not refute the scan; it now also notes what each seed argument takes. A comparison that fails on a removed value was required before the run. |

Both readers advised one ledger, `ci/reproduction_seeds.json`. The rows stand apart: that file only shrinks against
main, and these rows grow with the code.

## Readers of the code

| Reader | Head | Finding | Disposition |
|---|---|---|---|
| agy (Gemini Neon) | 4b5cf4307 | `spawn_key`, counters and parameters of imported functions unread | Read now, with tests; the wider scan also found `rank_locus_local_dimension.py` |
| agy | 4b5cf4307 | Operators, constructors and rebinding untested | One test for each |
| agy | 4b5cf4307 | A record that states no seed of the row passes; a source may be empty | Both fail |
| agy | 4b5cf4307 | `--shared` has no caller | Removed |
| opencode (DeepSeek v4.1 Flash) | 4b5cf4307 | `realize` of `qd_belenos_mesh.py` runs over 16 settings, not 32 | Corrected; the index set is read from the case of job 02 |
| opencode | 4b5cf4307 | Tracked manifests fix the seeds of `qx_check` | Moved from open to sums, ten values |
| opencode | 4b5cf4307 | `False` equals 0; repeated and idle index sets pass | Each fails, with a test |
| opencode | 4b5cf4307 | `mixed` leaves a record unchecked | Replaced by `with`, which names the files whose rows hold the other seeds |
| opencode | 4b5cf4307 | A run without records skips whole rows | It skips only an index set that a record holds |
| opencode | 4b5cf4307 | Deleting the seeds of other rows from a record passes | Kept: those seeds are held by their own rows, and `results/local_compute/verify_evidence.py` binds the bytes |
| vibe (Mistral 5 Flash) | 488731d08 | A counter that a shift, a floor division or a bit operation advances is not read, and the docstring promises it | Read now, with tests; no file of the tree holds one |
| vibe | 488731d08 | The docstring names no quotient, no function defined twice and no loop over two names | Each is stated as outside the scan, with a test |
| Advisor | ce7d5435f | Of 499 seeds outside the rows of their file, samples alone were looked up; the record names no traced commit | All 499 looked up; the commit, the restart and the counts are stated below |
| Codex, hosted | c51fda9f3 | An annotated assignment binds a name unseen | Read now; a loop, a with or a tuple that binds the name again counts too, with tests |
| Codex | c51fda9f3 | Rows are checked in series | They pass through `parallel.ordered_map` |
| Codex | c51fda9f3 | The counter of `scenario_jobs` in `box_kite_analysis.py` stands under `other` and seeds generators | A `sums` row lists its 398 values, and a test builds them from the tracked manifests; the other 37 reasons were read again in the source and hold |

## Observed run

A source transform notes the value of each listed expression, and each value that a generator constructor or a
seed-named argument takes, in every process of a gate command. It is a tool of the review and is not in the repository.
On a ledger with one value removed the comparison fails and names the row.

State at 2026-12-30T22:59Z, on the sources of 8be6ff748: 60 gate commands ran, in two parts after a host restart, and
programs that no gate reaches ran directly. Of the 55 rows of that commit, 33 are seen in full, 6 in part and 16 not at all; no value lies
outside its row. The 16 rest on the check, which evaluates each row from its source, and not on an observed run. They need a
self-test or a full replay that had not ended, or an interpreter with `qxelarator` or the Quantum Inspire packages.

Four places take 499 seeds that no row of their own file lists, and each of the 499 was looked up:

- `cayley_frame` of `moreno_stiefel_nullity.py`: 446, all values of six rows of `d_locus_nullity.py`,
  `wheel_zero_divisors.py` and `rank_locus_local_dimension.py`, which call it.
- `synthetic` of `ascella_coherence_repeat.py`: 3, the first three values of
  `docs/evidence/anu_qrng/draw-2026-10-24T154953Z.json`, which the script names.
- `job_circuits` of `iqm_link_check.py`: 2, both in `docs/evidence/qrng_seeds/allocations.json`.
- `probe_circuits` of the same file: 48, drawn by the generator that `job_circuits` seeds, so no arithmetic forms them.

Three gates fail on that host. core-647 and core-682 fail with and without the transform; core-647 passes there when OpenBLAS
and NumPy keep to their AVX2 kernels, so its record depends on the processor. core-379 recompiles circuits to other gate
counts than its record, and was not run without the transform. One gate ended at the 2 GB limit of the run.

The run covers the files with a `sums` or `open` row alone, so it could not show a wrong `other` row. The counter of
`scenario_jobs` was one; its values come from the test and not from this run.

## Limits

The scan follows a name to one binding in its function. A seed that passes through a second name, a method or a string
is not read. An index set given as values rests on the reading that its source names.
