# Review reconciliation: expected failure of the second actor batch

Change: `test_actor_second_batch_is_admitted_after_the_first_charge_settles` in
`tests/gororoba_quantum/test_readout_actor_family.py`, a strict expected failure for issue 656. Tier T3. The first reader
read `01b346d01`; the second read `f27920191`, which carries the fix of finding 1.

| # | Reader | Finding | Disposition |
|---|---|---|---|
| 1 | agy, Neon high | `raises=AssertionError` also matches the setup precondition and a refusal of the first batch, so a later regression there would read as the expected failure. | Fixed in `f27920191`: the precondition raises `RuntimeError`, and only the budget refusal after one sent batch becomes an `AssertionError`. Control: a 9 s start balance, which refuses the first batch, fails under the mark. |
| 2 | agy, Neon high | The reason leaves out the reserve that the rule adds to the ceiling sum. | Boundary: the reserve stays required under a settled-charge rule, and the defect is the repeated ceiling sum that the reason names. |
| 3 | opencode, DeepSeek V4.1 Flash high | Same omission as finding 2. | Boundary, as for finding 2. |

Both readers confirmed the four claims of `brief.md`: the test fails at the second batch alone; it passes, and the strict
mark then fails the run, once the rule reserves only the unsent ceilings; it opens no connection and reads no credential;
and the reason matches the source. Both verdicts: proceed.

Not run: the Advisor (the tool is absent from the session) and the full test suite.
