# Review record: rational cohomology of the unit zero divisors of A_5

Tier T3. The change adds `docs/evidence/a5-zero-divisor-cohomology/`, its script and test, and row A5-801.

| Finding | Reader and commit | Verdict | Disposition |
|---|---|---|---|
| The fibers over F_5 are counted in one process | Advisor, on bd96d1b32 | survives | they run through `parallel.py`; the record is byte for byte the same |
| The product with h from degree 13 to 15 rests on Frobenius eigenvalues read from alternating sums | Advisor, on bd96d1b32 | survives | replaced by the Lefschetz numbers of the involution v -> -v |
| The committed files do not check the Betti table | Advisor, on bd96d1b32 | survives | the test recomputes the unit sections from the Gysin sequence, the Mayer-Vietoris Euler characteristic and the counts |
| The cone r.r = 0 has one class because of its link, not only its quadric | Iceman contributor, on bd96d1b32 | survives, wording | the link is named |
| The integrals 2 a and 4 a do not name their spaces | Iceman contributor, on bd96d1b32 | survives, wording | the spaces are named |
| A wrong derivation with right counts would pass the script | Iceman contributor, on bd96d1b32 | survives | stated under Limits |

Both readers derived the table again and agree with it, the nonzero differential on the intersection among the steps. DeepSeek did not run: its weekly allowance was spent.
