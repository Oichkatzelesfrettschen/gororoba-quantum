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

## Last local seat

The Advisor timed out three times on 2026-12-30 and then refused the session, so the fallback list filled the seat. Its earlier routes gave no
report: a spent pool, a free limit, a reader that ruled on no row and a time limit. DeepSeek v4.1 Flash at high effort read ecf518e71 and answered "fix first".
It let all 12 dispositions stand.

| # | Finding | Disposition |
|---|---|---|
| 1 | the record has no map row | Fixed |
| 2 | the second pass names no commit | Fixed: its fixes stand in 18d4f60a9 |
| 3 | the ratio range is rounded past its lower end | Fixed: 4.45 to 27.96 |
| 4 | commit 94b3278a3 specifies the controls and holds no runnable block | Fixed: "specified in" |
| 5 | hypothesis: an offset shared by all contrasts leaves held and overlap above three errors | Boundary: a joint fit would test it, and the page claims nothing on it |

## Replay

The Python block of the page prints the values of both tables and the ratio.
