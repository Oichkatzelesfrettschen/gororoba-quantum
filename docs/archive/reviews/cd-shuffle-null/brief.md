# Review: Cayley-Dickson shuffle null for the shift-and-stack search (branch tess/cd-shuffle-null)

Read ~/Projects/gororoba-workspace/AGENTS.md first. Change no file, start no job, spawn no subagent; use only cat, rg, git log, git diff, git show, python3 for read-only checks of the committed scripts.
Target: `git diff origin/main...HEAD` in this worktree: docs/evidence/tess-tglc-star-model/blind_search_ccd.py (cd_shuffle, apply_cd_shuffle, CD_MODE, the hook in search_core and search_cmd), tests/test_tess_cd_shuffle_null.py, and docs/evidence/tess-tglc-star-model/cd-shuffle-null/ (README, prediction, amendment and result records, t5_two_term.py, t4_analyze.py).

Claims, each with its falsifier:
1. cd_shuffle maps bin q to p XOR q with cd_sign(2^k, p, q) and leaves a bin empty when its partner is past n_bins; apply_cd_shuffle carries the sign on u and f but not w. Falsifier: a bin mapped elsewhere, a sign on w, or a live bin whose partner is not live.
2. The shuffle runs after the background and before GpuStack, so the forward pass is unchanged when the mode is not cdP or cdsP, and the empirical null normalization of the shuffled pass uses the shuffled stack. Falsifier: any change to the forward or reverse code path, or a normalization taken from unshuffled images.
3. RESULT-T1-T3 and RESULT-T5 follow from the code they cite: the sign matrix is Hadamard for dims 2 to 256, every pair {q, p XOR q} carries opposite signs, and the 42 pairs with C != 0 equal the corpus pairs. Falsifier: rerun t5_two_term.py (python3 t5_two_term.py ../../../../gororoba_quantum from its directory) and the T1 check; any count that differs.
4. Each prediction and amendment precedes the result it governs, and RESULT-T4-pilot.md applies the recorded rules: unsigned 21 of 32 (0.656, within 0.1 of the 0.65 edge, inconclusive), signed 18 of 32 (0.562, prediction at or above 0.75 fails). Falsifier: a verdict the recorded rule does not give, or a table value t4_analyze.py would not produce from the runs.
5. The README states no claim the records do not support (in particular, that the shuffle null is valid on data). Falsifier: a sentence asserting validity, or a citation that does not say what the text uses it for (de Marrais, arXiv:math/0011260, the 42 assessors).
Report findings most severe first, with file:line and evidence for each; at most 600 words.
