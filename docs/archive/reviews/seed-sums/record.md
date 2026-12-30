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

## Observed run

A source transform notes the value of each listed expression, and each value that a generator constructor or a
seed-named argument takes, in every process of a gate command. It is a tool of the review and is not in the repository.
On a ledger with one value removed the comparison fails and names the row.

State at 2026-12-30T22:31Z, partial: 45 gate commands have run. Of the 55 rows, 17 are seen in full, 4 in part and 34 not at
all; no value lies outside its row. Those 34 rest on the check, which evaluates each row from its source, and not on an
observed run. The four partial rows are `run` of `census_frequency_design.py` (2 of 210 values), `run` of
`design_c_cubic_noise.py` (2 of 360) and the two of `frame_norms` in `d_locus_nullity.py` (180 of 200 each).

Four places take seeds that no row of their own file lists, and each is accounted for. `cayley_frame` of
`moreno_stiefel_nullity.py` takes values that rows of its callers list. `job_circuits` of `iqm_link_check.py` takes two values of
`docs/evidence/qrng_seeds/allocations.json`. `synthetic` of `ascella_coherence_repeat.py` takes three values of the draws under
`docs/evidence/anu_qrng/`. `probe_circuits` takes 48 values that a seeded generator draws, which is no arithmetic on a
constant.

Two of the gates fail on that host, with and without the transform: core-647 and core-682. core-647 passes there when
OpenBLAS and NumPy keep to their AVX2 kernels, so its record depends on the processor. The run of core-682 on those kernels
is not finished.

## Limits

The scan follows a name to one binding in its function. A seed that passes through a second name, a method or a string
is not read. An index set given as values rests on the reading that its source names.
