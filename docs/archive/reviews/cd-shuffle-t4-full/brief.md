First read ~/Projects/gororoba-workspace/AGENTS.md (the workspace guide).

Adversarial read of gororoba-quantum PR 1363, branch tess/cd-shuffle-t4-full in a local worktree (diff against origin/main in in a local worktree). Change no file, start no job, run no GPU or network command, spawn no subagent. Report findings only, each with file:line, the claim it breaks and the evidence; under 700 words.

Target files: docs/evidence/tess-tglc-star-model/cd-shuffle-null/{RESULT-T4-full.md, t4_full_analyze.py, README.md, AMENDMENT-T4-full.md, ERRATUM-T4-full.md, PREDICTION-T4-full-2adic.md, RESULT-T7-associator-theorem.md, t7_associator.py, AMENDMENT-T7-control.md, PREDICTION-T7-associator.md}.

Claims, each with its falsifier:
1. t4_full_analyze.py computes exactly the statistic AMENDMENT-T4-full.md defines (k_c = count of the 4 unit maxima strictly below the core's reversed rank-1 snr; mean of k_c/4 over the 56 cores i != j; bands 0.5 +- 0.094 hold, outside 0.5 +- 0.141 fail). Falsifier: any difference in cores, units, comparison direction, tie handling, reference file or band edges.
2. Every number in RESULT-T4-full.md follows from the script's printed output (cd 0.7143, histogram 4,5,6,21,20, per-unit 0.714,0.625,0.786,0.732, corr -0.103 over 84 pairs; cds 0.7232, 2,6,13,10,25, 0.661,0.750,0.768,0.714, corr 0.061) and the stated sd. Falsifier: an arithmetic or transcription error, a wrong sd count (4.6 and 4.8 sd from 0.047).
3. The reading follows the pre-registered records: the 2-adic prediction's two counts (mean at or above 0.594; no unit below 0.366) and the amendment's direction reading (above 0.5 means null maxima lower). Falsifier: a verdict that contradicts a record's text, or a claim the records did not pre-register stated as confirmed.
4. The consequence (neither family serves as a larger null) and the open item (rescaling needs fresh data) are no stronger than the evidence. Falsifier: an overclaim, or a missed alternative explanation for low null maxima (for example a defect in how cdP/cdsP runs choose their maxima versus the reversed pass).
5. The T7 records describe card_associates (gororoba-math lean AssociatorSpace.lean) without overclaiming. Falsifier: a statement the cited theorem does not carry.
6. Records keep prediction-before-score order (timestamps) and pinned bytes untouched. Falsifier: an edit to a record written before the score that changes a threshold.
