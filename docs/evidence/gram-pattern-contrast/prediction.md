# Five-job replay and control predictions

The [fresh transfer](../../../results/live/2026-12-13T065549.035203Z/PREFIX.md)
already exposes the two masks and their pattern sensitivity. All five
archives are visible. The following comparisons are exploratory.

- Split each eligible second-moment register in stored order into disjoint
  batches at 16, 32, 64, 128, 256 and 512 shots. Count ties as failures.
  Expect at least one width where both parity decoders beat the original
  in every job. A single job without strict improvement disqualifies that
  width. Report paired losses, individual sites and first batches.
- The two masks agree on equal selectors. Expect a larger absolute common
  than differential sum for each aligned pattern on every job. A single
  reversal or tie falsifies universality. Compare each actual isolated arm
  only to its packed register at the same site.
- For one fixed block with a phase sweep, a constant affine response in
  the ideal mixture predicts equal opposite quarter-turn readings and a
  midpoint at their endpoint average. A coherent phase offset can violate
  the first equality and a curvature term the second. Verify both controls
  against synthetic alternatives and ideal circuit probabilities. Physical
  readings require separate acquisition.
- A standalone short panel gives one decision per site and pattern.
  A tie or error on either parity rule refutes joint transfer. Archive
  prefixes and batches leave this question open.
