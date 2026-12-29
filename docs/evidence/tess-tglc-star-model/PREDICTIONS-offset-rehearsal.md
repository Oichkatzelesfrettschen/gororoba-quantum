# Saturated-column rehearsal on sector 19

The centered window at row 135 puts the saturated column at 59.
A column offset of +51 should put it at 8 while leaving the projected
tracks centered. The earlier sector 20 read recovers seven of sixteen
clear injections at 0.26 electrons per second. Keep those pixels closed.

Use the retained sector 19 family for camera 3 CCD 2, with 84 members,
and its 201 time bins. Project the members over sector 20 from BTJD
1842.5035 to 1868.8299 using the existing sector command. A shifted
window changes the sampled pixels alone. Verify the window, member IDs,
parameter order and clear-site count. Reject missing or substituted
members, repeated places or a partial grid. The window still includes
the original candidate. Its pixels can influence the background fit.

Use the original 1,000 electrons per second median mask grown by two
pixels before fitting ten temporal modes. Take the first sixteen
clear placements by the existing rule. Count one injection per run
at 0.26 electrons per second with the original rank threshold of 0.01.
Predict fewer than twelve recoveries. Twelve or more refute the
prediction. Require at most two blank alerts per direction and all
sixteen clear placements for an interpretable power check. Compare
0.40 as a brighter control. Keep the same sites for comparisons
against thirty modes, unmasked input, masking after mode subtraction
and masking outside the bundle columns. Check opposite offsets at
the same rows separately. A favorable comparison cannot replace the
primary rule. Each comparison reuses the same sector 19 data.

This rehearsal tests noise and recovery on an existing cutout.
The independent decision on another sector requires a separate design.

## Interpretation after the rehearsal

The existing rule at c3ca575af is the default greedy command
`clear DIR 16`, which writes clear-places.tsv. Fewer than sixteen
clear placements leave the primary prediction undecided. The later
`clear DIR 16 --assign` writes assigned-places.tsv. Its results are
exploratory and cannot satisfy the primary rule. Equal-cost optima
may differ across solver versions. Preserve the table, input directory
and SciPy version together for replay. The member field indexes rows
of the local family. The member array in family.npz maps those rows
to original IDs.
