# Segment conjecture ledger identity

The review asks which meaning of A5-803 reached main first and whether
any live citation uses A5-803 for the segment conjecture. It checks the
old ledger failure and the corrected ledger with both splits present.

Helium medium and Sonnet 5.5 high independently read 057483c59. Both
confirm that only the segment row ID changes and that A5-802's citation
still resolves to the torsion result. Both run the A5 ledger checker
successfully. The free OpenCode routes return quota refusals or time
out without a verdict.

The merge history puts the torsion result first in PR 1514 and the
segment conjecture second in PR 1510. A5-804 occurs only on the repaired
segment row. The ledger checker combines both files before detecting
duplicate IDs. It fails on A5-803 at the base and passes with A5-804.
