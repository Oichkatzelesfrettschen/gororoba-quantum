# Review reconciliation: two Heron case designs

Tier T3. First reader: agy, Neon high, on `2746bebdd`. Both cases leave this review marked not ready for approval.

| # | Finding | Disposition |
|---|---|---|
| 1 | Arm F has no positive control of its x, so a failed x reads as a carrier the x does not move | Survives; open item 1 of the read-gap case. |
| 2 | Thermal excitation gives the Part W verdicts of a level-1 carrier | Survives; open item 2 of the read-gap case. |
| 3 | `msq_screen_null.py` does not compute the statistic of `carryover_reader` | Survives; open item 1 of the screen case, and the design note states the difference. |
| 4 | Both outcome tables omit outcomes of their own rules | Survives; open items 4 and 3. |
| 5 | `lifetime` accepts curves that do not decay and leaves fast decays unresolved | Survives; open item 3 of the read-gap case. |
| 6 | Part W uses binomial errors where the prediction states a jackknife | Survives; open item 5 of the read-gap case. The reviewer measured no change of power under independent shots. |
| 7 | Slope offset of `chain`, swapped readout names, reset failure of ibm_kingston, `init_qubits` time | Survives; open items 5 and 2. |
| 7 | `msq_screen_null.py --check` differs in the last digit under another NumPy | Boundary: records replay under the pinned interpreter of `requirements.txt`. |

The reviewer confirmed that no text authorizes a job or claims a device result, and that both plan receipts of
`2746bebdd` are true. The findings change a decision rule, so their repair takes a new prediction and a fresh seed; the
retained power records keep their bytes as the output of the rule they simulate.

Not run: the Advisor (the tool is absent from the session).
