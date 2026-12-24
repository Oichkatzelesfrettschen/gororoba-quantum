# Reconciliation: Cayley-Dickson shuffle null review

Readers: agy gemini-4-neon-low and opencode-go/subq-savant-1.4-free (high), one brief ([brief.md](brief.md)), on head c3ce0dc64. agy confirmed claims 1 to 5 by rerunning the tests, the T1 check and t5_two_term.py; the opencode reader read only, since its harness denied python3, rg and git log.

| Finding | Reader | Disposition |
|---|---|---|
| No committed script reproduces T1 and T3; the pair-sign test stops at p = 127 and 140 bins | opencode | survives: t1_t3_sign_table.py checks Hadamard and balanced rows for dims 2 to 256 and pair signs and leakage for every unit at 140 and 128 bins; the pair test covers every unit at both bin counts |
| T5 prints the spectrum of one pair only | opencode | survives: t5_two_term.py now collects the A A^T eigenvalue set of every pair and sign: {0, 1, 2} for all 42 zero-divisor pairs and {1} for all 63 others |
| Threshold arithmetic: one score against the largest of 64 null maxima crosses with chance 1/65 | opencode | refuted: the CCD-level test compares the largest of 64 forward core maxima with the largest of M null maxima, so the chance under exchangeability is 64/(64 + M), 0.5 at M = 64; the README now states the comparison and M = 10,176 |
| "the background of each bin stays the forward one" misstates the shuffle | opencode | survives: the README says the background estimate is the forward one and bin q carries the subtracted images of bin p XOR q |
| No inbound link to the directory | opencode | survives: the tess-tglc-star-model README links it |
| Git history orders only the T4 prediction before its result | agy, opencode | survives as wording: the README states which order the history shows and which rests on the write time |
| CD_MODE comment gives P < 128; the mode error omits cdP and cdsP | agy, opencode | survives: the comment gives 1 <= P < 128 at 140 bins, the range check admits 1 to 255 for dimension 256, and the half-bin refusal then rejects 128 to 255 (corrected after the second-round read, which found the earlier text "P < 2^k (255 at 140 bins)" stale); the error lists both modes |
| A unit past 2^k fails only after the background and filter run | opencode | boundary: cd_shuffle rejects it with SystemExit before any score is written; the cost is wasted work |
| The mover test passes for the wrong reason (the shuffle moves the mover off the track) | opencode | survives: the test now uses a mover of one pixel per two bins, which the unsigned unit 1 keeps (128) and the signed unit cancels (0); with the sign dropped from apply_cd_shuffle it fails |

Validation: `python3 -m pytest -q tests/test_tess_cd_shuffle_null.py` (5 passed); t1_t3_sign_table.py and t5_two_term.py rerun from their directory with the outputs above.
