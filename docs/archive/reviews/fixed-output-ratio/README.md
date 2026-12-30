# Review record: a fixed output correction on Belenos

Subject: [fixed-output-ratio](../../../evidence/quandela/fixed-output-ratio/README.md), pull request 1637, tier T2. Brief: recompute
every number, try to break the ideal shares and the scoring rule, and name what else could explain the gap.

| Reader | Commit read | Finding | Disposition |
|---|---|---|---|
| agy, Gemini Helium medium | 606d64826 | the margin rests on one choice of test | six other choices tabulated in 05d6874ef |
| free opencode readers, on the resolved head | 05d6874ef | mesh error could make the October weights lose | named as a hypothesis in 0248cdd53, with the test it needs |
| free opencode readers | 05d6874ef | settings are grouped by equal ideal shares, which also joins two pairs inside one job | taken as disclosed and of small effect, without a test; that was wrong, see the next row |
| Codex, hosted, one round | 0248cdd53 | the two pairs are different circuits; with 22 circuits P1 is undecided and not refuted | recomputed and confirmed; fixed in eac7410f7 |
| Advisor | eac7410f7 | the sentence on cancelling errors is unchecked | checked by setting: true for one pair of the two; reworded |
| Advisor | eac7410f7 | equal parameters mean one circuit only if circuit file and input agree | both jobs use one circuit file; the three pairs with other stored operators have equal ideal shares and equal `column` |

The verdict on the first prediction changed under review, from refuted to undecided. The second prediction holds in both versions.

Not run: the full gate, the Mistral reader, and a second hosted round on the corrected head.
