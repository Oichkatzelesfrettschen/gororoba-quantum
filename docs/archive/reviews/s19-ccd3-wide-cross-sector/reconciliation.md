# Review reconciliation: cross-sector records for the CCD 3 core 5,7 peak

## Pre-registration read of the wide record

Brief: [brief-record.md](brief-record.md), on commit c673199f1, before any score, injection or null. Readers: agy on
gemini-4-neon-low (exit 0) and opencode/nemotron-3.5-lightning-free (exit 0; the other Zen free rows refused). The
fixes are the "Amendments before any score: review" sections of both records.

| Finding | Reader | Disposition |
|---|---|---|
| The data are normalized out of sample and each null realization in sample, which shrinks the null tails | agy | survives: leave-one-out normalization over all 1,001 realizations, in both records |
| One-sector members (J = S) mix a heavier-tailed class into max J; single-sector carrying offsets are not excluded | agy, nemotron (as a hypothesis) | survives: J runs over two-sector members; one-sector members form a secondary follow-up statistic; single-sector carrying only raises null maxima (conservative) |
| W-3 lacks an outcome against it; the classes overlap at 0.001 and leave outcomes unclassified; N below 999 makes W-3 undecidable | agy | survives: exclusive, exhaustive outcome classes, the W-3 clause, and the N-below-999 rule |
| The shape rule's quantity is not computed by the method | agy, nemotron | survives: the method names `fit_gaussian` on the maximizing member's stacked stamp and the injection-width interval |
| The narrow member set is not a subset of the wide family | agy | survives: the subset sentence is withdrawn; the consistency clause checks admission of the narrow maximizing member |
| The t0 position region (disk or square) and the speed cut (radial or total) are stated two ways | agy | survives: a square of 1 px per axis; total speed at most twice escape, members with tangential speed above it excluded |
| The density rules lack an order | agy | survives: lattice start, lattice rule, covering acceptance, bound fallback |
| The size-check script clamps instead of excluding, admits on all bins, projects on the t0 basis, and the record misstates the sample count beyond 120 au | agy | survives: the amendment states each approximation and corrects the count (about 12,200 of 40,000); the builder recomputes |
| Strip 59-1-3 has no independent check, the TESScut overlaps cover a small part of each strip's width, and the null samples strip margins the data never enter | agy | survives: a full-frame check (bin 68 from 54 frames read by astropy equals the strip bin exactly for 59-1-3 and 59-1-4; WCS within 0.081 px across the whole width), the sector 73 strips to follow; the margin effect is conservative and listed |
| Limits omits two-body propagation, the admission cut, the covering fallback, one-sector members and stationary sources | agy | survives: a "Limits added" list |
| The record states three distance ranges | nemotron | refuted: the parameter range (15 to 300 au), the first family's admission (25 to 60 au) and the measured admission (20 to about 150 au) are three different quantities, each named as such |
| The existing cross-search code implements a different null | nemotron | boundary: that code serves the CCD 4 candidate; the scorer for these records is new code under review in the same pull request |
| Fewer than 1,000 valid offsets may exist in the narrowest strip | nemotron | refuted: about 12,700 integer offsets of 8 to 64 px exist and the 64 px rule keeps scored tracks inside after any of them (agy's count) |
| The size check cannot be verified from the worktree | nemotron | boundary: the script was exploratory; the builder recomputes every count |
| A reader error could hide in time, WCS or acceptance | nemotron | survives as the full-frame check above |
