# Reconciliation: the masked read of the sector 20 cutout

Each finding carries a disposition: survives (with the fix), refuted (with the evidence) or boundary.

## Design read of the first record (on `4eaa62c26`, before any masked score)

| Finding | Disposition |
|---|---|
| Twelve of sixteen registered tracks cross masked pixels, so a gain or loss under the mask confounds erased flux with a global action | survives: test places clear of masked pixels added (`clear`), read on both cubes; M-2 split into a local and a global part |
| A masked pixel keeps a matched-filter score from its kernel's unmasked pixels | survives: stated in the record and the docstring |
| 12 of 16 does not compare between masked and unmasked reads at the registered places | survives: the decision count is taken at the clear places |
| M-1 by direction, the sign of M-2, the structure case and the discrete rank of M-4 | survives: restated |
| The mask leaves wings up to several hundred e/s | boundary: one mask is read, stated as a limit |
| Tests miss the strict threshold, growth at the frame and the refusals | survives: tests added |
| Two split masks (columns left of the tracks, and the rest) | boundary: not registered; named in the results as a control not run |

## Results, first reader (on `ffd0ac9ec`)

| Finding | Disposition |
|---|---|
| "The mask changes nothing beyond a track's own pixels" is false: the two score maps correlate at 0.14 and 0.05, and 35 against 34 of 48 is a gain of 3 against a loss of 2 | survives: verified from the tracked tables; sentence withdrawn, facts stated |
| "Scores rise at every place" is false (694 of 2,401 fall forward) | survives: replaced by the counts |
| "The bright pixels on a track explain the ring's losses" is confounded: three of four lost places gained 1.36 to 2.18 and started low | survives: verified from the tables; stated |
| `forced-outcome.txt` follows the first read's rule (0.01, forward ring controls) | survives as a stated limit: M-1 and M-4 are scored from the tables; a threshold option belongs to the next read's tool |
| 0.49 for 0.48; "removes the injected flux in 30 to 98 bins"; 146 for 158 bright pixels outside the tracks' columns | survives: corrected, the last as an erratum of the record |
| A pixel infinite in every bin escapes the mask; a table of places can name one twice | survives: fixed with tests; the fixed scorer writes the same mask and cube |
| `masked_bins` reads the 3 by 3 patch, not the 11 by 11 kernel | boundary: the docstring states the patch |
| Mechanism (modes freed from the bright pixels; null mean and scale; survival of a slow track's flux) | kept as an attributed hypothesis, not rerun |
| Fewer temporal modes would keep more of a slow track's flux | boundary: not read on sector 20 pixels in this change; a sweep of the mode count on sector 19 stand-ins is exploratory and untracked, and belongs to the next read's record |

## Results, second reader (on `a8f958713`)

| Finding | Disposition |
|---|---|
| Every enumerated number recomputes from the tracked tables; the record is unchanged since before the read; M-1 to M-4 are scored as written | holds |
| "The clear places gain 15 of 16 by standing in rows" overstates: the net gain is 3, from five changes | survives: verified; replaced by the five changes and the missing row-matched control |
| "Ranks within one cube stay comparable" is unsafe: null places mix rows | survives: verified; the band ranks are stated (0.174 forward, 0.012 reversed on the masked cube) |
| "Not on a track's own pixels" lacks "only" | survives: fixed |
| The bright-pixel census is not in a tracked table; the README says 939 bright pixels | survives: source stated; README corrected |
| The limits sentence gives M-1 the threshold of M-4 | survives: fixed |
| Source of "the read chosen next"; the mask under the fixed scorer; two wordings | survives: stated |

## Registered path

The scorer of `a8f958713`, the last commit that changes code, rewrites the first read's `forced.tsv`,
`forced-places.tsv`, `forced-members.txt`, `forced-outcome.txt`, `injections1-0.tsv` and `injections1-0.26.tsv`
byte for byte from the pinned unmasked cutout, and writes the same mask, masked cube and table of clear places.

## Last reviewer (on `1bf9b0643`) and the hosted round (on `bd26d5004`)

| Finding | Disposition |
|---|---|
| The sweep of the mode count ran on the unmasked stand-in, which does not test a claim about a masked cube | survives: its numbers are withdrawn from this record; the sweep belongs to the next read's record |
| No byte check backs "the registered path is unchanged" | survives: run at the last code commit, six tables identical |
| Two provenance sentences of the runs are loose | survives: corrected |
| Hosted round: `read_places` accepts a row that the clear column marks 0 | survives: refused, with a test; the tracked table holds sixteen clear rows |

## Read state of the final head

No outside reader other than the hosted round read the commits after `a8f958713`: wording of the results
record, this record, a merge of main, a type repair of two other scripts that the docs type gate needed, and the
fix of the hosted round's finding. The first results reader's run ended with the tree check's exit 5 on branch
tracking entries of a concurrent session; its reviewed tree was unchanged and the run was not repeated.
