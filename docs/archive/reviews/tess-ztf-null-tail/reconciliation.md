# Reconciliation: the null tail and the season reach of the ZTF second stage

## First reader (agy, Gemini Neon high, on `f3cb5d659`)

Each finding was recomputed before it changed anything.

| Finding | Disposition |
|---|---|
| S falls with coverage above the cut, by 0.13, and the tile means span 0.54 | survives: both stated; `tail.txt` holds the counts at cuts of 0.3 and 0.4, the tile means and a count on each tile's own scale |
| Fits on the offset cells alone set bars that 0 and 1 cells pass | survives: in `tail.txt` and the results; they err on the safe side |
| The verdict counts the 80 cells the fits were made on, and the unseen 493 are unread | survives: stated; the design registers the count over all covered cells |
| The weight floor follows the center of each grid | survives: stated as an untested contribution and as a need of the pooled stack |
| Pin the crop corners and rerun | boundary: the tiles run as the first grid did, by the registered text |
| The rule rarely refutes a heavier tail | survives: a doubled tail is refuted in about a third of cases, stated |
| The jackknife should weigh blocks by their cells and use tiles | refuted for the verdict: weighted errors are 1.70 and 2.89 on blocks and 1.57 and 2.80 on tiles, against 1.71 and 2.92; every phase of the blocks gives 2.54 to 3.22 for the Gumbel fit |
| The bytes count forward cutouts sized by date alone | survives: a table gives one size, the size by date and distinct quadrants |
| Code the stack needs before a fetch: crowded nights, the far family's end, the contamination flag, absent images | survives: listed under what is open |
| A shift of 0.05 mag leaves 93 places, not 94 | survives: 94 came from rounded limits |
| Seven places have a night of 202 or 203 images | survives: stated |
| A smooth law for a crowded night lowers the ordinary stacks by 0.15 mag | boundary: that law then reads those stacks 0.17 to 0.19 mag shallower than their injections, and the cap does not; the results name the untested range |
| T-1b reuses images and most cells, after the first control was read | survives: the record says it is no independent test |
| The first control's 72 cells and 0.147 against 71 and 0.149 | survives: a remark; the first text stays |
| The rank bar takes the fifth highest cell and should take the sixth | refuted: a score just above the fifth has p = 5 / 574 = 0.0087, one above the sixth 6 / 574 = 0.0105 |
| The README says five checks precede a fetch, and frame tables were read before | survives: a request for images |
| Tests miss the shift, the unequal blocks and the depth tables | survives for the shift and the scale, now tested; boundary for the depth tables, whose frame tables stay outside the tree and are bound by sha256 |
