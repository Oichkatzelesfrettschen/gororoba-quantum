# Review of the joint width prediction for eight known bodies

Scope: [PREDICTIONS-po175-joint-width.md](../../../evidence/tess-tglc-star-model/PREDICTIONS-po175-joint-width.md), its two scripts, tests and records, pull request 1662. Tier T3, by 3,366 changed lines. None of the eight bodies was read before or during the review.

| Pass | Reader | Commit read | Verdict |
|---|---|---|---|
| 1 | agy, Gemini 4 Neon high | 522e688b1 | fix first |
| 2 | vibe, Mistral 5 Flash max | 6ec09a1f8 | fix first |
| 2 | opencode, DeepSeek V4.1 Flash high | 6ec09a1f8 | fix first |
| 2 | andorra, Qwen 4 35B | 6ec09a1f8 | no report: provider error, "Authentication cancelled" |
| 2 | opencode, Iceman free, in place of andorra | 6ec09a1f8 | fix first |
| 3 | Advisor | 6ec09a1f8 and the dispositions of pass 2 | rules below |

The launcher of pass 1 ended with the status for a changed tree. The change was a branch and a worktree entry of another session in the shared repository; the reviewed tree was clean.

## Pass 1

| Finding | Disposition |
|---|---|
| Planted stars on the old rows read narrower than beside the body | Fixed in 3f1da8249: those of 2003 VS2 stand around it. The shift is 0.03 px on sector 86 (controls.json) |
| Star cores differ by 0.063 px between the sectors | Refuted: the comparison mixes columns. By quarters of the columns they differ by 0.01 to 0.04 px (stars-old.json) |
| Bright planted stars saturate, and the height rule passes a biased match | Fixed in 3f1da8249: planted stars of 2.8 times the light, and a rule with planted stacks on both sides |
| The height rule can silence the veto | Fixed in 3f1da8249: the veto reads the raw verdict |
| Leaving out bodies raises "stands" on blurred stacks from 1.1 to 2.2 percent | Boundary: 4 and 8 of 360 stacks that reuse 36 places |
| mypy errors in the new files | Fixed in 3f1da8249 |
| The height rule divides by another height than the text | Fixed in 3f1da8249: the rule is replaced |
| A wrong ratio and percentage, numbers without a source, undisclosed choices | Fixed in 3f1da8249, 6ec09a1f8 and 94f06dde5 |
| Distinct places share pixels where their boxes overlap | Boundary: stated in PREDICTIONS-po175-body-width.md |
| README row, missing --strip, missing tests | Fixed in 3f1da8249 |
| compared and measure can raise on degenerate input | Boundary: the sums are saved before the judgment, which can be repeated |

The claims on places (no stack is compared with one that shares a place) and on the order of mark and read held.

## Pass 2

| Finding | Readers | Disposition |
|---|---|---|
| J-3 and J-5 keep ends of the first rehearsal | vibe, DeepSeek | Fixed in 94f06dde5, with the rehearsal row of each |
| The shift of the two fainter bodies is not stated | vibe, DeepSeek | Fixed in 94f06dde5 |
| mypy errors in two unchanged files | vibe, DeepSeek | Refuted: the types lane finds none on main in the pinned environment; they come from other stubs |
| The test of shared places repeats the formula it tests | vibe | Fixed in 94f06dde5: the places come from planted_stacks |
| Labels in reserve.json and controls.json | vibe | Fixed in 94f06dde5 for reserve.json; the 30 places of controls.json are those of that run |
| The factor 0.87 covers one body, and "lowered by" reads as a subtraction | vibe, Iceman | Fixed in 94f06dde5 |
| No retained source for the star cores, the overlapping boxes and the byte count; two commands missing | all three | Fixed in 94f06dde5 |
| The stars of sector 59 are not measured on the rows read | DeepSeek, vibe | Boundary: stated as the largest risk. A command after the verdict measures them and changes no verdict |
| Twice the light counts double for sector 86 alone | DeepSeek | Fixed in 94f06dde5; descriptive entries only |
| The recorded call of the stack without 2003 VS2 is not the one the veto reads | DeepSeek | Fixed in 94f06dde5: both are recorded |
| The places kept for a later test follow the path in sector 86 | DeepSeek, Iceman | Fixed in 94f06dde5: on the path in sector 59 the read touches 480 of 1,967, 24 percent as before |
| Leaving out 2011 UH413 could turn a wide stack into "stands" | DeepSeek | Boundary: left out before any read, since its place is unknown |
| Sixteen slow bodies on the rows, not twelve | Iceman | Refuted: four of the sixteen are off the columns read; the text now names the columns |

## Advisor

It upheld the dispositions but for three, which changed as follows: the star fit stays out of the read and the judgment; the count of places follows the path in sector 59; the type check is compared between main and the head. It added that the share of light in the core be recorded beside the core.

It set two conditions on the read:

- The whole sequence of commands runs on made-up strips first. Done at 94f06dde5, with the real headers and frame times: both reads of sector 86, its judgment, the read of sector 59, the joint judgment, the stars and both checks end without an error, and a second read, a second judgment and a late rehearsal are refused.
- The read runs from a clean checkout of the merge commit.

## Checks in place of the hosted ones

GitHub starts no job on the account at present. The lanes `lint` and `types` of ci/pr_checks.sh run on a build host in the pinned environment. Both pass on main at 8fc39e17b. At 94f06dde5 `lint` passes and `types` finds one error, in the new test file; it is fixed in 4b908bc66. Both lanes pass on 4b908bc66 merged with main at 8fc39e17b. In that tree the tests of both width scripts give 30 passes and one failure by time alone: a test of the five bodies takes 15 s on a busy host, over the limit of the repository, and 11 s on main. Both `check` commands pass.

None of the modules that the read or the judgment imports differs between the base of this branch and main at d193f71f1.

On 4b908bc66 the Advisor confirmed the fixes against these dispositions and asked for three more, which the commit that adds this line holds: an error and a least number of stars for the flag on the star cores, the rule for a read that fails twice, and the rehearsal row of J-5.

## The hosted round

Codex reads bad0ba605.

| Finding | Disposition |
|---|---|
| The judgments of the rehearsal run in one process | Fixed in the commit that adds this row: they go through parallel.ordered_map. On one host the record comes out byte for byte the same, in 14 s where it took 39 s. The read and the judgment of the bodies do not use this loop. |
