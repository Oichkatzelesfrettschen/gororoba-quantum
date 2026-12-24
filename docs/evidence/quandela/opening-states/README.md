# Wrong routing states of Belenos mesh 29dc6ef8

[`opening_states.py`](opening_states.py) reads every retained qpu:belenos setting that sent one photon into mode 20 of this mesh: 78 settings of 13 jobs.
`--check` recomputes [`result.json`](result.json). Exploratory: written after the runs were read.

The settings fall into two groups. Passing ones lie within 0.165 of the served mesh's ideal distribution and failing ones at 0.619 or
more, with none between.

| Settings | Failing |
|---|---:|
| Opening at 10,000 samples, no input override | 6 of 6 |
| Opening at 1,500 samples, no input override | 0 of 2 |
| Later setting before any other mesh was loaded, no override | 1 of 6 |
| Any setting after another mesh was loaded in the job, no override | 0 of 16 |
| Opening at 1,500 samples of a job that switches between two named input modes | 3 of 3 |
| Later setting of such a job, after another mesh | 42 of 42 |
| Setting after another mesh in a job that names one input mode throughout (2026-12-22) | 0 of 3 |

## Two open explanations of a bad opening

The [first-load note](../../../archive/handoffs/belenos-first-load-hypothesis-2026-10-18.md) holds that the opening's sample budget decides. Without the override the
record agrees with it, eight openings of eight. The three failing openings at 1,500 samples belong to jobs in which every setting from mode 20 fails.
Of these, the opening of job-00 came before its job had switched an input, and naming
one input was harmless on 2026-12-22 (job 3733c348). It counts against the rule only if the service prepares settings one by one and the chip has not changed since 2026-11-28;
neither is shown, so the rule stays open.

One pair speaks about the wrong state itself. On 2026-11-28 the opening at 1,500 samples of an override job and the opening at 10,000 of the replay, which has no
override, lie 0.044 apart, while failing openings outside the four nearest pairs lie at least 0.397 apart. A failed opening therefore lands in a state that
neither its budget nor the override sets, which suggests one that the chip already holds (hypothesis). The pair does not show what makes an opening fail.

## Rule for a job on this mesh

Open with a setting on another mesh and drop it from the analysis. All 16 settings that followed another mesh without an input override passed. The
rule rests on three jobs (11 settings of belenos_mesh job-16, 4 of its replay, 1 of job-09) and one mesh. In the first two the other mesh ran at 10,000 samples, so a cheaper load
is untested.

## What stays open

All 45 settings of the three jobs that name two input modes fail, whatever their budget and position. Those jobs also switch
between modes 20 and 22, and their settings from mode 22, on mesh 500c4fab, lie near their own ideal. The [input-override case](../../../design/belenos-input-override-case.md) cleared
the field itself for a job that opens on another mesh: three settings that name mode 20 without a switch pass. The [input-switching record](../input-switching/README.md) finds that neither
the switching nor the chip of that day is enough alone.
