# Bright TESS trajectory findings

The acting review at 3c9902e14 checks how the phase assignment reaches
workers and tests the raw and clipped alternatives. The first Neon high
and agy Sonnet high reads time out. Iceman reaches a rate limit. Flint
and Nemotron Lightning time out without a verdict. These attempts supply
zero votes. Neon high reads the revised public comparison at 5ab231c53
with the numerical outcomes supplied as a table. A separate Codex reader
checks the original JSON and the paired decisions. Both readers examine
the same observations. Their checks add verification of the arithmetic.
The observations remain a single experiment.

## Acting Advisor reconciliation

| Reader | Finding | Ruling and evidence |
|---|---|---|
| Acting review | Mutating a global in the parent need not set the workers' phases. | Fixed in 3c9902e14. Explicit arguments reproduce both assignments and both original schedules on two workers. |
| Acting review | A raw score passes the original synthetic unclipped fixture. | Fixed in 3ad710d9d. One high-variance bin changes only the raw winner. |
| Neon 1 | Velocity hides a constant position error. | Fixed in 3c9e8d18d. A moving track with unequal weights checks a 0.375 pixel fitted residual and excludes a corrupted, masked epoch. Reversed epochs and a shifted origin fail. |
| Neon 2 | Removing frame scale or fitting can hurt. | Confirmed. The experiment reports paired gains and losses. The fitted velocity loses two and three hits. Path counts tie for the exchanged assignment, which rules out a loss on every measure. |
| Neon 3 and independent recount | The full saturation count can change silently. | Fixed in 3c9e8d18d. The score kernel multiplies the clipped value by the same square root. The recount compares each winner to its own ceiling. Exchanging two flags preserves the totals and now fails. The tested ceiling tolerance applies to the retained data. |
| Neon 4 | A patch could overlap a control or omit a contributing time. | Refuted for both schedules. All control centers come from pixel_localization.SITES, excluded in centers. Direct schedules now also check spacing. Only the contributing epochs and reference enter the path test. |
| Neon 5 | A changed score or control could pass a rank check. | Fixed in 3c9e8d18d. The audit checks the peak score. The recount checks the common vector at complete sites. The 41 controls limit empirical resolution and cannot certify exchangeability. Existing guarded velocity tests cover unsupported paths. |
| Neon 6 | Offsets can broadcast silently. | Fixed in 3c9e8d18d. Three malformed arrays now fail before image access. The phase and motion constants in position_transfer are immutable tuples. Distance and direction remain coupled. |
| Neon 7 | Nested workers, mutable scores or serialization could change replay. | Refuted for the tested environment. Workers get one nested slot. The analytical case uses read-only arrays. Both public callbacks reproduce exact bytes with the documented thread limits. Arbitrary callbacks and other numerical environments remain outside the test. |
| Iceman 1 at 3c9e8d18d | The callback uses undefined variables. | Refuted. The diff omits unchanged lines. In guarded_velocity.py lines 171 and 180 assign live and use before line 188 passes both positionally. The two phase replays execute the branch. |
| Iceman 2 at 3c9e8d18d | The bank slice contains only the reference. | Refuted. Lines 301 and 308 concatenate 56 binned times, 335 native epochs and the reference, then drop only the first 56. A new test in d0af67ef3 distinguishes the two origins and checks both vetoes. |

Iceman reads at its available effort. The acting Advisor accepts the
finite comparison. The [brief](brief.md) links the measurements.
The pinned interpreter passes 51 focused cases with warnings fatal.
The four image replays use two workers. These checks leave independent
false-alarm calibration and population recovery open.
