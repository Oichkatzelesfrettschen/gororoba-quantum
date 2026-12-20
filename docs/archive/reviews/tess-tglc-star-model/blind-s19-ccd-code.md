# Sector 19 CCD search code review

The T3 brief (`docs/local/briefs/blind-s19-ccd-code.md`, ignored) hands agy on Neon low the stage 2 search code at
4be56f403 and 28f8e56fd: the GPU star fit against the CPU route, the grouped and batched stack against shift_sum, the
first-maximum tie rule, the window medians, and the admission arithmetic of `admit`. The report exits 0 and stays in
the ignored review directory.

| Finding | Disposition |
|---|---|
| F1: a kept pixel with zero flux fails the whole frame in the GPU fit's weight | survives; fixed in 49d01c8d1 (a nonfinite weight drops its row). All 225 tiles had completed, so no tile carried the fault |
| F2: injection pixels extrapolate the frame WCS beyond the CCD | refuted: every injection pixel lies on the science area; the slice only shifts CRPIX, and a test holds the sliced WCS to the frame WCS |
| F3a: a peak that fails the orbit split is labeled a new candidate | survives; fixed in 49d01c8d1 (label "unvetted") |
| F3b: KA-3 prints ratios of bodies without a peak | survives; fixed in 49d01c8d1 |
| Claim 5: torch.max over a batch keeps the first maximal track | measured on the workstation build (torch 2.16.0+cu132): first index, as the sequential strict update keeps |
| Claim 2: the gelsy rank cutoff never bites | open: stage 1's rank records show about 8 decades of margin; a direct check on stage 2 frames is pending |
| Conjecture: the reversed null is not uniform over cores | tested after the passes: the 50 highest reversed peaks fall in 23 cores (chi-squared 144.6 on 63 degrees of freedom); the mechanism is in detection-budget.md |

The fused kernel and the stage 3 detector postdate the brief. gpucheck holds the fused kernel to the batched route
with identical track indices on a synthetic cube, and the timing run reproduces stage 2's peak lists for cores 2,2
and 4,1 row for row (value gaps at most 2e-4, the TSV's printed precision). The deeper read on Carbon medium takes the
reconciled open items and the stage 3 results.
