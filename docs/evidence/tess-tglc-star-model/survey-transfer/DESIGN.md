# Survey transfer tests

The [sky anchors](../sky-anchors/RESULT.md) constrain a location,
projected motion and a set of possible disk poles. Each test changes
one source of information. The archival target and the sign counts
have already been seen. All comparisons below are exploratory.

## Data flow and gaps

- TESS images supply the discovery and the detector problem. The
  [full detector control](../detector-controls/RESULT.md) translates
  one motion. Its conditional sign orbit never changes the empty sky.
  The later [ZTF stages](../ztf-second-stage-results.md) introduce
  selection and correlated offsets. The accepted family must include
  every motion, position, operator and downstream selection.
- [Joint stamps](../blind_s19_ccd4_joint_orbit.py) preserve the
  numerator, weight and six orbital derivatives of each image. PS1
  and ZTF help define the expansion point. The
  [SDSS test](../blind-s19-ccd4-sdss-results.md) selects a position
  with both bands before reporting scores at that position. Green
  light contributes to its own localization. Separate the bands
  and preserve the shared historical prior.
- [MaNGA](../sky-anchors/depth.py) fixes a projected velocity axis.
  External imaging changes the measurement of dust and arm geometry.
  It cannot assign a depth without a dust or arm model.

## Discriminating checks

1. Use the prior SDSS positions and offsets. Choose a draw using r
   alone, transfer it once to g and reverse roles. Require both
   transferred scores above 2.5 and above the corresponding displaced
   values. Include failed support in the accounting. An input mutation
   in the test band must leave the selected draw unchanged.
2. With a red-only orbital objective on the fixed stamp arrays,
   compare the green score at zero with a fixed 0.23 arcsecond west
   displacement. Report each instrument separately. Predict positive
   green scores. Leave a transfer claim open if the instruments
   disagree or a required coordinate leaves its stamp. The reference,
   spline grid and data selection precede the split.
3. Reverse the east coordinate in a logarithmic spiral control.
   Require the winding sign to reverse. Compare external g, r and z
   winding over two radial ranges. Require agreement across all six,
   a peak away from either frequency boundary and consistent
   redder-side contrasts for a conditional pole candidate. The
   hypotheses of trailing arms and near-side reddening remain explicit.
4. Coarsen the nine ZTF nights by calendar and by detector reuse.
   Recompute every sign choice with fixed support. Expect the fixed
   upper rank to change under at least one coarsening. Test whether
   any observed advantage survives freeing location. Compute exact
   one-sided binomial limits for whole-search empty trials, with
   no credit for permutations or a new identifier on reused pixels.
5. Check the public observation inventory for new epochs and flag
   quality, footprint and duplicate exclusions separately. Empty
   responses and incomplete queries cannot count as negative images.
