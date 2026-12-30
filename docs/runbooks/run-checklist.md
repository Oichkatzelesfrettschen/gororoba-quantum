# Run checklist

Each question takes yes, no or a number. Each links to its section of the [lessons](run-lessons.md).

## Records
- How many recorded fields does no script read? ([why](run-lessons.md#what-a-job-records-and-who-reads-it))
- Does each reader pair files by index or name, not by position? ([why](run-lessons.md#what-a-job-records-and-who-reads-it))

## Schedule
- Is the played length the planned length plus the usual constant of the backend? ([why](run-lessons.md#played-against-planned-time))
- Does the played schedule keep each factor of the design apart from the others? ([why](run-lessons.md#played-against-planned-time))

## Blind spots
- Does a circuit read the z axis at the start? ([why](run-lessons.md#blind-spots-by-class))
- Do the gate counts include odd counts? ([why](run-lessons.md#blind-spots-by-class))
- Do waits stand before, between and after the gates, set by barriers? ([why](run-lessons.md#blind-spots-by-class))
- Is the phase of the partner read? ([why](run-lessons.md#blind-spots-by-class))
- Are the busy neighbors in a superposition? ([why](run-lessons.md#blind-spots-by-class))
- Is the third level read, or stated as unmeasured? ([why](run-lessons.md#blind-spots-by-class))
- Is the result tied to one calibration, and is a change during shots detected? ([why](run-lessons.md#blind-spots-by-class))
- By how many errors does the reading differ with the shot before? ([why](run-lessons.md#blind-spots-by-class))
- Is the readout error of every read qubit measured and simulated? ([why](run-lessons.md#blind-spots-by-class))

## Controls and verdicts
- Does each control fail under the planted error that it guards against? ([why](run-lessons.md#controls-that-could-not-fail-and-verdict-rules-that-read-wrong))
- Does the pre-send check compare angles and order in the compiled circuits? ([why](run-lessons.md#controls-that-could-not-fail-and-verdict-rules-that-read-wrong))
- Can the rule return a mixed, other-sign, control-failed and not-read verdict? ([why](run-lessons.md#controls-that-could-not-fail-and-verdict-rules-that-read-wrong))
- In how many of the planted draws does the rule read the wrong verdict? ([why](run-lessons.md#controls-that-could-not-fail-and-verdict-rules-that-read-wrong))
- Do the compared programs predict different values? ([why](run-lessons.md#controls-that-could-not-fail-and-verdict-rules-that-read-wrong))
- Are all thresholds committed before any read? ([why](run-lessons.md#controls-that-could-not-fail-and-verdict-rules-that-read-wrong))

## Simulation and errors
- Does the simulation hold pulse faults, readout error and the measured excess noise? ([why](run-lessons.md#simulations-unlike-the-machine-error-bars))
- How many comparisons share the false-reading rate? ([why](run-lessons.md#simulations-unlike-the-machine-error-bars))
- Are shot counts read from the run? ([why](run-lessons.md#simulations-unlike-the-machine-error-bars))

## Cost and custody
- Is the time per shot fitted to retained jobs? ([why](run-lessons.md#cost-custody-and-records))
- How many billed circuits does no analysis read? ([why](run-lessons.md#cost-custody-and-records))
- Does the dry run use the final build? ([why](run-lessons.md#cost-custody-and-records))
- Are the case, the prediction and their digests retained as sent? ([why](run-lessons.md#cost-custody-and-records))
- Is the job entered in every register? ([why](run-lessons.md#cost-custody-and-records))

## Classical searches
- Does code refuse to open targets before the prediction is committed? ([why](run-lessons.md#lessons-of-classical-searches-that-carry-over))
- How many independent readings are there? ([why](run-lessons.md#lessons-of-classical-searches-that-carry-over))

## Code speed
- What are the CPU seconds before and after on one host? ([why](run-lessons.md#code-speed))
- Is the cold pool start timed apart from the warm one? ([why](run-lessons.md#code-speed))
- Do the two forms give equal bytes? ([why](run-lessons.md#code-speed))
- Is a changed statistic or method named as not like for like? ([why](run-lessons.md#code-speed))
