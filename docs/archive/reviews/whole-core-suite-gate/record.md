# Review of the repairs to the whole core suite gate

## Brief

Five claims: an address-space cap set inside one test process failed later tests; the conftest fails a phase that ends with a changed limit; nine tests bound
to the libm of the runner image run in one gate; a failing gate keeps its whole output; the rebound digests follow their sources. Each reader gets the
diff and the falsifier of each claim.

## First pass

Gemini read b7fb93720 and answered "fix first".

| # | Finding | Disposition |
|---|---|---|
| 1 | the guard test accepts a guard whose hook is disabled | Fixed in 5fd008d06: each case runs pytest in a subprocess |
| 2 | the guard misses setup, teardown, import and xfail | Fixed in 5fd008d06 and a2288a926 |
| 3 | the partition check misses directory ignores, the working directory and trailing arguments | Fixed in 30afc8541 |
| 4 | output outside UTF-8 is lost before it is written | Fixed in d373f873b |
| 5 | an unusable --logs path or gate name stops the run midway | Fixed in c0dcc8bab: refused before any gate |
| 6 | the image gate names no podman requirement | Boundary, documented in eeec95108: `requires` lists Python distributions |
| 7 | core-615 has not run whole after the repairs | Open at that head: see "Whole runs" |

## Second pass

The T3 reader of the free order and Mistral 5 Flash read a2288a926. Both answered "fix first".

| # | Finding | Disposition |
|---|---|---|
| 1 | the gate of the weight-slice record compares an input digest that its test leaves out by design | Fixed: the gate skips that digest too. Eleven records bind the bytes of this record, so it keeps them |
| 2 | both: an unwritable directory, a directory in the place of a log or a long gate name stops the run midway | Fixed: each log is opened before the first gate, and a log lost later costs that log alone |
| 3 | both: a second gate or a workflow could run the image tests unseen | Fixed: the partition test rejects either |
| 4 | both: the guard compares limits at the end of a phase, so "whatever changes a limit" is too wide | Fixed: the texts say so |
| 5 | two texts contradict the marker split | Fixed |
| 6 | hypothesis: a limit lowered and restored inside one phase can fail a thread | Boundary: no test does this |
| 7 | hypothesis: other records exempt a stale input digest | Boundary: the reader's scan of the directory found this one alone |

## Whole runs

| Host | Result |
|---|---|
| Workstation, 14 workers, before the last repairs | 14 failed and 13,466 passed in 1518 s; each failure has its repair in this change |
| Desktop at load 26 to 47, 5 workers, a2288a926, stopped at 45 percent | 10 failed and 6,148 passed. Every failure is the call-time budget of the pull-request lane, and no assertion failed. The behavioral gates now lift that budget |
