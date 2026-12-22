# Wrong routing states of Belenos mesh 29dc6ef8

[`opening_states.py`](opening_states.py) reads every retained qpu:belenos setting that sent one photon into mode 20 of this mesh: 75 settings of 11 jobs.
`--check` recomputes [`result.json`](result.json). Exploratory: written after the runs were read.

The settings fall into two groups. Passing ones lie within 0.165 of the served mesh's ideal distribution and failing ones at 0.619 or
more, with none between.

| Settings | Failing |
|---|---:|
| First setting of a job, no input override | 6 of 8 |
| Later setting before any other mesh was loaded | 1 of 6 |
| Any setting after another mesh was loaded in the job | 0 of 16 |
| First setting of a job that names an input mode in every setting | 3 of 3 |
| Later setting of such a job, after another mesh | 42 of 42 |

## The size of the opening is not the cause

The [first-load note](../../../archive/handoffs/belenos-first-load-hypothesis-2026-10-18.md) held that an opening at 10,000 samples fails and one at 1,500 passes, from
seven openings of October. On 2026-11-28 an opening at 1,500 samples and one at 10,000 reached the same wrong state: their distributions lie 0.044
apart, while failing openings outside the four nearest pairs lie at least 0.397 apart. The one at 1,500 samples belongs to a job with the input override,
and the one at 10,000 to a job without it, so neither the budget nor the override sets that state. Two of the four nearest pairs are jobs that ran back to back. A first setting
therefore appears to read a state that the chip already holds (hypothesis), which the budget rule does not describe. What sets that state is open.

## Rule for a job on this mesh

Open with a setting on another mesh and drop it from the analysis. All 16 settings that followed another mesh without an input override passed. The
rule rests on three jobs (11 settings of belenos_mesh job-16, 4 of its replay, 1 of job-09) and one mesh. In the first two the other mesh ran at 10,000 samples, so a cheaper load
is untested.

## What stays open

All 45 settings of the three jobs that name an input mode in every setting fail, whatever their budget and position. Those jobs also switch
between modes 20 and 22, and their settings from mode 22, on mesh 500c4fab, lie near their own ideal. The [input-override case](../../../design/belenos-input-override-case.md) separates the
field itself from the switching.
