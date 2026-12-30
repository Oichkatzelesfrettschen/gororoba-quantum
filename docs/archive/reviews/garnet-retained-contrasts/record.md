# Review of the retained Garnet contrasts and the offset dispersion

## Brief

Two claims: the wait subtraction recovers the reported contrasts, and one contrast leaves level-two leakage and a gate offset unparted; a common shift
cancels in the median-centered dispersion at fixed variances. The falsifiers are a number that differs from the replay and an inference wider than those terms.

## First pass

| # | Finding (first reader) | Disposition |
|---|---|---|
| 1 | SS-8 is not invariant under a common shift | Fixed in 14898e3f1: the table gives it before and after centering |
| 2 | early and QB16 pass the same Garnet check | Boundary: the page makes no claim on them |
| 3 | ratio labels and the error of level 2 | Fixed in 14898e3f1 |
| 4 | the shift control adds 1 alone | Boundary: the invariance is algebraic at fixed variances |
| 5 | hypothesis: bins 20 to 49 sit below 1 | Boundary: recorded as a hypothesis outside this change |
| 6 | hypothesis: the wait-lift covariance of QB8 at -3.5 standard errors | Boundary: recorded as a hypothesis outside this change |

## Second pass

Iceman, Iceman contributor and Mistral 5 Flash answered "proceed" on 14898e3f1.

| # | Finding | Disposition |
|---|---|---|
| 1 | "as high" is wider than the table: two fields drop slightly | Fixed: 6.15 or more in every field |
| 2 | the error ratio can be read as a bound on one bin | Fixed: a median over bins, per field |
| 3 | the replay does not print that ratio | Fixed: it does |
| 4 | the printed table is compared by eye | Boundary: the invariants fail closed, and the page gives the command |
| 5 | hypothesis: a joint fit could part leakage from an offset | Boundary: the page claims only that one contrast cannot |
| 6 | hypotheses on the later bins and the wait-lift cell | Boundary: outside this change |

## Replay

The Python block of the page prints the values of both tables and the ratio.
