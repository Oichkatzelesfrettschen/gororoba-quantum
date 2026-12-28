# Review brief: checks 2 to 5 of the ZTF second stage and the size of a cutout

The change runs four checks that a landed design registered, corrects that design where the results contradict it,
and fixes a prediction record before frame tables are read. The aim of a reader is to break it.

## Claims put to the readers

| Claim | Support | What refutes it |
|---|---|---|
| `ztf-second-stage/checks.txt` is what the script writes from tracked tables | `ztf_second_stage_checks.py --check` | a difference, or a figure of the record that the file does not give |
| Check 5's rule treats forward and reversed lists alike and omits no place at 6.0 | `places`, `truncated`, `floor_edge_audit.keep` | a place dropped from one list alone, a truncated list, a wrong catalogue |
| A failure of check 3 closes the 5 by 5 cutout and leaves the 9 by 9 grid | the standard-error formula and the 80 cells a place | an error in the formula, or a reason the 80-cell bar is no steadier |
| The cutout size follows the stack's code | `cutout_side` against `prepare_stage` and `frame_maps` of `blind_s19_ccd3_ztf_stack.py` | a term missing or in the wrong unit |
| The reference orbit at a place's own trial distance is the right path for the depth and the displacement | `geometry` | a wrong distance range, a sign, a frame |
| The reach rule and its three predictions can fail, and were committed before any frame table was read | `PREDICTIONS-ztf-second-stage-depth.md` | a prediction that cannot fail or whose outcome was known |
| The design now contradicts neither the results nor itself | `DESIGN-ztf-second-stage.md` | a sentence that still does |

Look also for the weakest prediction, what the analysis leaves out, and a simpler argument for the same result.

## Readers

Named in [the reconciliation](reconciliation.md).
