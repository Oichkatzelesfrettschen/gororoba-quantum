# Readers of the case on the phase and the gate behind a cz

The [case](../../../evidence/kingston-cz-settling/case.md), its circuits and its rule. No job is sent.

## Advisor, on the design, before any code

| Finding | Disposition |
|---|---|
| The reading pulse would follow the last cz at the rest under test, which is the fault in question | every circuit with a cz waits 310 dt behind the last one |
| A change to the old family would break the replay of its result | a new module and rule |
| Whether 2 and 4 dt can be played is not shown | granularity 1, shortest pulse 2 dt, from the retained plan; the check before the send compares each delay |
| Compute the power before the predictions, for the fitted laws too | done; two planted laws that contradicted the last job were set to it again |

## Advisor, on 8e88ef5a1

| Finding | Disposition |
|---|---|
| With every D under its bound, waits can still add 0.17 rad to G, all of it with 118 in 1 | confirmed; the fit runs with and without that share, and the verdict names both rests where they differ |
| The gate is tested only on the law that the rule fits | a step, two times and an overshoot planted. The step was read as "uneven"; a step now competes. Two times are misread, and the case says so |
| "No arrangement of short pulses" claims too much: plain rests see the frequency | reworded here and in the report of the last job; there the change of the gate stands in the way |
| The errors behind the bounds came from a script that is not kept | the record holds the scatter of the drawn jobs |
| The admitted plan had another ceiling | planned and checked again |
| Seeds 979 to 983 may be taken on another branch | none of the remote branches holds them |
