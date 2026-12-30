# Review record: TESS self-exclusion geometry, Walsh diagnostic and CD scaling (PR 1310)

Tier T2. Readers on one brief (docs/local/briefs/tno2-dyadic-calibration.md, ignored): agy on gemini-4-neon-low read
head 8c3f6e84f; opencode-go/subq-savant-1.4-free read head c78a6beec; the Advisor read last. The hosted Codex round
is omitted (owner, 2026-12-18; Codex usage spent until 2026-12-21). Fixes land in c78a6beec, 4eeb3c7aa and the commit that adds the matched_patch agreement test; a short agy pass reads c78a6beec..HEAD.

## agy (gemini-4-neon-low)

| Finding | Disposition |
|---|---|
| The band ignores the track angle (ED138 sector 104 at -38.3 deg) | survives: superseded by the exact pixel predicate (Savant 1) |
| The clearing value is an infimum, can fall below t_min | survives: tested as an infimum, clamped at t_min |
| A constant bias enters W[0] and cancels in the controls; shared background bins correlate the amplitudes | survives: the docstring states the scope and a test pins the bias case |
| Unequal weights and zero padding leak a constant signal into the controls | survives: stated in the docstring |
| The sequency labeling is correct | refuted as a defect (agrees with Savant 5) |
| Cayley-Dickson code sits in the TESS package with a cross-domain docstring | survives: cd_scaling.py at the top level; the TESS docstring names no CD connection |
| Statuses of the CD laws; tautological horizon test | survives: the docstring gives each law's evidence class; exhaustive checks replace the tautology |
| NaN low-sequency scatter unguarded | survives: guarded |

## Savant (opencode-go/subq-savant-1.4-free)

| Finding | Disposition |
|---|---|
| 1. Off-line corner pixels blank the patch beyond the on-line reach (r 3.1, 35 deg) | survives: exact count over the (2w + 1)^2 pixels; the counterexample is a test |
| 2. The clearing value still kills at equality; r = 10 returns t_min | survives: tested as an infimum (kills below, clears above); t_min returned when nothing blanks |
| 3. The snr fields read a bias as signal | boundary: the docstring and a test state it; the names stay because PR 1311 consumes them, and the paired offset and reversed controls carry the detection decision there |
| 4. Restricted flips are not orthogonal; gaps compress | survives: docstring corrected |
| 5. Sequency partition correct | holds |
| 6. "Every linear twist at D(D-1)/2" is false | survives: distances (D^2 -+ D)/2, minimum D(D-1)/2 |
| 7. The associator mean is already proved (A5-649) | survives: cited with the Lean census theorem |
| 8. Bentness computed only to n = 6 | survives: the test reaches n = 7; the proof for every n is open in gororoba-math |
| 9. Cariow count proved only at D = 16 | survives: docstring states it |
| 10. visibility_ratio is a probability ratio | survives: annotated |
| fwht_1d and _walsh_sequencies untested | survives: checked against the Hadamard matrix and its sign-change counts |
| linear_twist_mismatches untested; row-sum test tautological | survives: the distance multiset follows from the spectrum, and row sums come from cd_sign directly |
| The Statevector test duplicates tests/gororoba_quantum/test_coherent_algebra_probes.py | survives: removed here |
| No test calls matched_patch | survives: a synthetic track compares the predicate with matched_patch on five rates and angles |
| The correlated-background case is untested | boundary: the docstring states it; the paired offset and reversed controls of PR 1311 measure it on data |
| Serial loops, duplicated window constants, separate PRs | boundary: the loops are O(N log N) bit operations and a 128 x 128 table; the window constants mirror path_photometry.py defaults; the PR scope follows the owner's handoff |

## Advisor

| Finding | Disposition |
|---|---|
| The predicate never met matched_patch | survives: the synthetic-track test, agreement on all five cases |
| The discrete-lag sentence is reversed; the pixel-centred limit is unstated | survives: docstring corrected |
| Undisposed Savant items, unread repair commit, stale PR body, missing inbound link | survives: dispositions above, an agy pass on the repair diff, the body rewritten, an index row in docs/archive/reviews/README.md |

## agy on the repair diff (gemini-4-neon-low)

| Finding | Disposition |
|---|---|
| The predicate matches matched_patch; the threshold is an infimum | holds (proved by the reader) |
| A pool id names the open proof in a tracked file | survives: removed from cd_scaling.py and the record |
| The associator law lacks its n >= 2 domain | survives: stated |
| The t_min early exit tolerates 1e-12 | survives: the check uses the next float above t_min |
