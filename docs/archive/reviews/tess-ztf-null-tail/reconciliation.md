# Reconciliation: the null tail and the season reach of the ZTF second stage

## First reader (agy, Gemini Neon high, on `f3cb5d659`)

Each finding was recomputed before it changed anything.

| Finding | Disposition |
|---|---|
| S falls with coverage above the cut, by 0.13, and the tile means span 0.54 | survives for the tiles: `tail.txt` holds their means and the counts at cuts of 0.3 and 0.4; the dependence on coverage was stated and then withdrawn, see the second reader |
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
| Tests miss the shift, the unequal blocks and the depth tables | survives for the shift and the scale, now tested; the depth tables first took a boundary, which the last reviewer reversed |

## Second reader (`opencode-go/deepseek-v4.1-flash`, high, on `6c4d3d755`)

| Finding | Disposition |
|---|---|
| The dependence on coverage is an effect of the tiles: on each tile's own scale 3 and 6 cells pass at every cut | survives, and is the best finding of the review: recomputed, now in `tail.txt`, and the text is rewritten |
| Offset-only fits are refuted, so the verdict rests on pooling the reversed cells | survives: stated as one of four weaknesses; the registered fit stays |
| The analysis of variance at p = 0.01 does not reproduce | survives: its blocks crossed the edges of tiles; aligned blocks give a ratio of 5.1 at 9 and 58, now computed by the script |
| Three hits are not the lowest count that passes, since 2 in one block pass | survives: the claim is replaced by the rule's dependence on clustering; a test holds both cases |
| Three places with nights of 166 to 168 images were left out | survives: added |
| T-1b brackets what the first control showed | survives: the record already calls it no independent test |
| Four tile centers are covered below half, not three | survives |
| D-1's sentence lost its condition on the path | survives: restored |
| The night cap, sizes by date, the far family, the floor and the contamination flag come before a fetch | boundary: listed as open work of the stack that would read the images |

## Last reviewer (the Advisor, from a fresh session with a packet, on `cd974ba6f`): proceed after fixes

| Finding | Disposition |
|---|---|
| Tile and coverage are collinear, so "not to coverage" says too much | survives: the slope inside tiles is computed (0.33, error 0.20, above the cut) and the text claims an effect of whole tiles, sky and weight floor not told apart |
| Two of the exponential's three hits lie within 0.04 of its bar | survives: stated, with the count's range |
| The check of two hits in one block held one hit, since it used the target's cell | survives: the statement was right and its check void; a test now holds it |
| Two of the four calibration stacks share their images; the count without crowded nights was missing | survives: 93 of 119 with every night of more than six images left out |
| The figures for new places were not in the record | survives: in the table and `reach.txt`; two near places share sky, stated |
| The counts had no replay in the tree | survives: `held-ccd3.tsv.gz`, `held-ccd4.tsv.gz` and `reach --check`, in the gate |
| The prices by date assume cutouts no code has read | survives: prediction C-1 replays the body's stack at those sizes from retained images, and holds |
| What a request to the owner has to state | outside the change: carried to the question |

## Hosted round (Codex, on `a16b7de31`)

| Finding | Disposition |
|---|---|
| The leave-one-out scale ran a serial loop of over 100 ms at each cut | survives: a closed form gives the same values to 6e-15 in 2 ms; the slope beside it had the same defect and is fixed; the whole reading takes under 20 ms |
