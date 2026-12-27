# Adversarial review: gororoba-quantum pull request 1519

Read first: the repository's own AGENTS.md (this directory is a detached worktree of the reviewed head).

You may run git (read-only), python3, pytest and the repository's own checks (set PYTHON to a python3 with numpy, scipy and pytest; GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096). Edit no tracked file (mutation tests go in a copy outside the tree), start no provider job, fetch nothing, spawn no subagent, open no credential file. Report findings only.

## Target

git diff origin/main...HEAD (4 commits, head e88baddda): "tess: cross-survey stack statistic along one orbit". Files: docs/evidence/tess-tglc-star-model/cross-survey-stack/ (cross_survey_stack.py, PREDICTION.md, RESULT.md, tables/), tests/test_tess_cross_survey_stack.py, two lines of docs/evidence/tess-tglc-star-model/README.md.

Background: a shift-and-stack search sums image samples along the track of a trial orbit. For one survey N = sum w d / v and D = sum w^2 / v (sample d, PSF weight w, noise variance v), so z = N / sqrt(D). The change combines several surveys that see the same orbit.

## Claims, each with its support and what would refute it

1. z_J = sum c_s N_s / sqrt(sum c_s^2 D_s) is the likelihood-ratio statistic of a common source of reference flux F seen at c_s F in survey s, and N_J / D_J estimates F with variance 1 / D_J. Refute: a derivation error, or a case (zero D, a negative scale, broadcasting over a family) where the code departs from the formula.
2. Q = sum z_s^2 - z_J^2 is nonnegative and chi-square with S - 1 degrees of freedom under noise alone and for a common source of any flux, and equals sum (f_s - c_s F_hat)^2 D_s. Refute: a counterexample, a wrong count of degrees of freedom when a survey has D = 0 or c = 0, or a numerical case where the code's Q differs from the second form.
3. ln B = ln 2 - (1/2) ln(1 + tau^2 D_J) + g z_J^2 / 2 + ln Phi(z_J sqrt(g)), g = tau^2 D_J / (1 + tau^2 D_J), is the Bayes factor of a common positive source under a half-normal prior of scale tau on F against noise. Refute: redo the integral (numerically, by quadrature, at three parameter sets) and show a difference.
4. level(): every pairing of independent per-survey controls is a null draw of z_J; the level is (b + 1) / (m + 1); the pairings share draws, and min_s(controls) + 1 bounds what they resolve. Refute: a bias (is the level valid, conservative or anticonservative when pairings share draws? give a small simulation), or an off-by-one.
5. family_level(): the family maximum of z_J against the family maxima of paired control translates. Refute: a misuse of axes, or a case where the wide survey's broadcast makes the control maxima not exchangeable with the observed maximum.
6. gather() and stamp(): weights are PSF values at pixel centers within 3 sigma of the track position; a frame whose stamp leaves the image contributes nothing. Refute: an edge or half-pixel error (pixel centers at integers), a silent partial stamp.
7. The synthetic world and the predictions P1 to P6 of PREDICTION.md were committed (f3a09d09c) before the first controls run; RESULT.md reads each as written. PREDICTION.md replaces an earlier proposed interval for P4 (0.55 to 0.90) by one derived from the noncentral chi-square law (0.952 within three binomial standard errors) and says so. Refute: a prediction whose interval was moved after an outcome (check the commit order and the text), a derivation error in P4 or P5 (0.67 against 0.16) or P6 (3.2e-5 for z 4.0), or a table value that RESULT.md misquotes.
8. P6 is weak by construction: 160,000 pairings of 400 + 400 controls resolve a level near 1 / 401, and the outcome is 2 / 160,001. Is "holds" a fair verdict, and does RESULT.md say plainly what the test can and cannot show?
9. The AB309 application (tables/ab309-inputs.tsv, ab309.tsv, ab309-tess.tsv) is labeled as arithmetic on numbers read before the record, not a blind test, and the ZTF sigma as a flux-scale systematic. Refute: a sentence that reads the joint z of 4.11 or ln B 6.49 as detection evidence, or an arithmetic error (recompute flux, z_J, Q, the tail probabilities).
10. need_table(): for a wide survey T and a sharp survey Z with rho = c_Z^2 D_Z / (c_T^2 D_T), z_J = (z_T + sqrt(rho) z_Z) / sqrt(1 + rho). Refute: an algebra error or a table cell that departs from it.
11. The tests fail on a mutation of each formula. Try five mutations of your own in a copy and report any that leave the 19 tests green.
12. Seeds: the world draws from the registered CCD3_NULL_TRACK_SEED through SeedSequence.spawn; no new seed constant is added. Text: no local path, host name, session or agent wording or work-ledger id in added lines; American English, no emoji; comments state constraints only.

## Further questions

What is the weakest of the six predictions (the one that would hold for a wrong implementation)? What is missing that a user of this statistic on real TESS and ZTF sums needs (for example the treatment of a color-dependent scale, of correlated noise, of trials over a family)?

## Output

A list of findings, each with file, line, the defect, the command or failing scenario that shows it, and severity (blocking, should-fix, nit). Then one line: findings N. A claim you could not check is listed as "not checked" with the reason.
