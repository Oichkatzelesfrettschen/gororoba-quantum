# Signed search and sky calibration review

The T3 review covers numerical interpretation and 1,454 lines on
5283089d1 against 565869cb2. The initial assessment at 21:27 UTC
on December 29 checks the order of score reversal, the 36 and 39
counterexamples, the two central star failures, motion epochs, shifted
controls and the distinction between retained records and raw images.

## Brief

Recount the scores, verify the record manifest, try to falsify each
rank, projection and stellar calibration claim, check how the screen
treats missing tracks and establish which archive observations count.
Read the [measurements](../../../evidence/tess-tglc-star-model/sky-transfer/RESULT.md)
and their tables. Test selection on shared pixels and ask which
measurement distinguishes a chance coincidence from an identification.
The second pass checks the first dispositions on the revised head.

## Reconciliation

Gemini Neon High reads 5283089d1. The seven findings lead to
e9df9f51e. The in-session review checks the following dispositions
against the original rows and new measurements.

1. The lower-tail fraction of one means 1,313/1,313. The original
   phrase permits a first-place interpretation. The revised text
   distinguishes both tails. The independent count of 39 rises
   and 22 unit fractions holds. The proposed need for mode refitting
   fails on draw 38. The fixed projector alone reverses the effect.
2. The crossed normalization surfaces have different scales. The
   means telescope in algorithm output units. Physical sensitivity
   in common noise units remains outside their interpretation.
   Binary verdict coefficients isolate the mode switch. The frozen
   arm separates that conclusion from the planted nuisance fits.
   The revision names the home and auxiliary columns.
3. The annulus 95th percentile hides a 2.584 pixel error. The
   retained peak changes in bin 47. The revision gives the median
   intercept update, reference epoch and sample limitations.
4. Nine tracks remain uncertain, including a double failure for
   2019 UL10. The revision qualifies the coarse filter and the
   references behind five overlapping flags. Distances to references
   alone do not give errors of individual ephemerides.
5. The recount now checks headers, dates, positive key, leader
   identities, flag totals, stellar failures, Gaia parity, mutations
   and missing rows. The separate archive replays the projections.
6. The grid clips the exclusion at the offset site. The two
   denominators are correct. The exported headers omit the query
   and the final date exceeds the acquisition time.
7. The star-model index now links the measurement report.

The second pass on e9df9f51e uses NVIDIA Nemotron 3.5 Super VL
120B after Iceman Contributor and Beam Contributor time out. The
packet contains the report, checker, summary, projection and peak
traces, shift table, veto headers and bin 47. The free Zen allowance
is closed. The packet excludes raw inputs. The following dispositions
refer to files under the measurement directory.

1. The tail choice is exploratory and the sign is known from the
   injection. The amendment precedes the remaining 39 comparisons.
   The revision explicitly rules out using either one-sided rank as
   a two-sided survey threshold. The two statistics use different
   winners. A two-sided blind search requires a joint calibration.
2. The crossed contrasts already have a separate binary interpretation
   and the full 16 cells appear in effects.jsonl for every input.
   The revision gives a concrete interaction check.
3. The full-fit maximum comes from annulus.jsonl. The association
   trace diagnoses the peak change. The revision gives the 99th
   percentile and retains the miss in every quantile.
4. All 36 records remain in movers.json with uncertainty, support,
   interpolation and decision. The one-bin rule only warns. A
   two-bin requirement alone also flags translated tracks. The
   revision preserves the nine exclusions and their reasons.
5. The direct and projected arms already freeze the blank fit.
   Draw 39 changes the positive verdict when other fits change.
   The revision reports both fractions and distinguishes the
   negative verdict.
6. The proposed denominator defect conflicts with the experiment.
   Every signed row uses the center including draws whose earlier
   sites lie elsewhere. Only the offset rows use 1,776 controls.
7. Python 3.14.7 runs the recount. Removing the truncation test
   would weaken it. The expected rejection is a ValueError from
   the date check. An unexpected acceptance must fail the replay.
   The revision names the sibling Gaia table and the digest of
   the separate archive used for the raw reductions.

The clean CPU replay regenerates the two plate samples, track bank,
veto, displaced controls and archive checks. It reads retained
injection rows. Separate runs generate those rows and compare
all 96 negative arms. The test of interest is repeatability on
these inputs. The review grants no population calibration.
