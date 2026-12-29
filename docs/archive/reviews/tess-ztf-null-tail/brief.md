# Review brief: the null tail and the season reach of the ZTF second stage

The change runs check 1 of a landed design, reads the reach of one ZTF season from frame tables, and records both. The
aim of a reader is to break it.

## Claims put to the readers

| Claim | Support | What refutes it |
|---|---|---|
| 3 and 7 of 573 covered null cells lie above the two bars, and the registered rule refutes neither fit | `ztf_second_stage_tail.py read --check` | another count, bar or error, or a rule applied otherwise than registered |
| The jackknife is a fair error for the count, and the text states the rule's power rightly | `block_error` | a derivation or simulation showing otherwise |
| The failed first control stays on record, and its revision was fixed before the run that tested it | `PREDICTIONS-ztf-second-stage-tail.md`, the commit order | a limit chosen from the data it judges |
| The tiles are the first grid's measurement on other sky | class `Moved`, the two controls | a shift applied twice, not at all or with the wrong sign |
| The coverage cut does not bias the null cells | the means by coverage | a computation that it does |
| 99 of 119 places are in reach against a registered 95 | `depth-ccd3.tsv`, `depth-ccd4.tsv` | a recount, or a known answer counted as predicted |
| The margin is no wider than the predictor's error | the results record | a number that differs |
| The results, the design and the README agree | the three files | a sentence that does not |

Look also for the weakest prediction, what the analysis leaves out, and what should be known before images are requested.

## Readers

Named in [the reconciliation](reconciliation.md).
