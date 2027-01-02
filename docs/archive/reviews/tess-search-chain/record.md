# Review of the planted bodies through the whole CCD 4 chain

Pull request 1697, tier T3. Every reader had the same [brief](brief.md) and worked in a worktree of its own.

| Reader | Head | Verdict |
|---|---|---|
| agy, Gemini 4 Neon high | `83e05dcca` | fix first |
| Andorra Code | `5a45fe76f` | proceed |
| vibe, Mistral 5 Flash max | `5a45fe76f` | proceed |
| opencode, DeepSeek V4.1 Flash high | `5a45fe76f` | fix first |

All four recomputed the table of the page and got its numbers, and none found a place where the true path reaches the measured reading.

## Findings

| Finding | By | Disposition |
|---|---|---|
| The median members at a measured peak are 6 and 3; the page said 10, the value without the lone nearest members | agy | Fixed in `5a45fe76f` |
| 8 and 10 peaks have no member on the chip in sector 73 | agy | Fixed in `5a45fe76f` |
| The pooled limits hide that chip 4 alone could lose 25 percent or more, where the earlier test took each chip | agy | Fixed in `5a45fe76f`: the page gives both chips and the scorer prints them. The verdicts stay, since the predictions pool the chips |
| The price of the peak with the Sun moving was not given | agy | Fixed in `5a45fe76f`: 16.4 percent, upper limit 24.6; over the found bodies alone 17.1 and 25.6 |
| Lost less gained is a yield and no measure of the right orbit; no gained body passes by its own member | all four | Fixed: the page says so and gives the losses alone, 18.0 and 25.0 percent |
| The read at the true path counts only where sector 59 has a peak; without that the peak costs 15.6 percent, upper limit 23.5 | agy, vibe, DeepSeek | Fixed: stated beside the loss |
| The false-alarm rate at a measured peak is not measured, and gained bodies lean on it | all four | Taken up: [chain_null.py](../../../evidence/tess-tglc-star-model/injections-moving-sun/chain_null.py), predicted before it ran. The rate is 0.84 and 0.76 percent, upper limits 1.05 and 1.04. The run first failed on a group with one track, which the kernel of `best_member_batched.py` could not take; fixed with a test that fails on the earlier form |
| The limits take the bodies as independent, though one held image a chip lies under all of them | Andorra | Fixed: in the scope line |
| S5 rests on three bodies, and at the true path the order is the other one | vibe, DeepSeek | Fixed: stated |
| S1 and S2 could hardly fail | all four | Fixed in `5a45fe76f`: stated |
| One peak of 244 may be noise | all four | Fixed in `5a45fe76f`: stated; its body does not pass |
| The scorer changed after the record in more than names | Andorra, vibe, DeepSeek | Correct for `5a45fe76f`, which answers agy's findings: the control compares missing scores too, and losses by chip are printed. Both forms give the same six verdicts. The claim in the brief was true of the head that agy read |
| The comparison of a missing score in S0 could not fail | agy | Fixed in `5a45fe76f` |
| The scorer did not check that both arms hold the same bodies | DeepSeek | Fixed |
| A line over 120 characters | agy | Fixed in `5a45fe76f` |
| `search_chain.py` computes the members of every body again for each body | DeepSeek | Refuted: the call is an argument of `zip` and runs once an arm |
| The window of a peak is centered on the rounded place, so a peak could lie 2.5 pixels off | agy | Boundary: the farthest in the record lies 1.9 pixels off |
| The run time stood under the wrong section; the limits lacked those that allow for skew; `chain_null.py` and the change of the kernel came after the heads that the readers saw | Advisor | Fixed: time and limits. The added code goes to a reader of its own, below |
| `snr59` is read at the true place | Andorra | Boundary: a reported field that no verdict reads |
| The predictions say that no score had been seen, while earlier scores are on record | DeepSeek | Refuted: they say so of the scores at 1.0 e/s in sector 59 and at a measured peak, and list the earlier ones |
