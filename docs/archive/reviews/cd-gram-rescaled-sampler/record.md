# Review record: the Chebyshev-rescaled path sampler

Tier T3 (`workspace/review_tier.py`). Brief: [brief.md](brief.md). Each finding carries its disposition.

## agy, gemini-4-neon-high, on 183fdb7dd

1. **Fatal: the Pauli-grouped Chebyshev expansion beats the rescaled one inside the measured cells.** Confirmed by its own
   alpha_P computation on the 16 supports. Fixed: [predictions-addendum.md](../../../evidence/cd-gram-rescaled-sampler/predictions-addendum.md)
   (ed8b5755e) stated R5 and R6 before any second moment of that sampler; the producer computes its exact second moment by a
   group-algebra block route (enumeration controls at n = 4 and 5); the README names the best of the two per cell. R6 fails on
   the tie support, recorded as statement 4. The exploratory numbers are labeled as means over n = 7 to 9 at k = 3584.
2. **Serious: wrong producers pass the self-test, tests and validate.** Fixed for the named mutants: a support with m - h < 0
   (n = 5) joins the self-test, with an abs check on the identity weight; N is checked against sum |gamma_l| |T_l(i alpha)|
   by an independent recurrence; E[X^2] / N^2 from enumerated q is checked inside the proved bound; the Pauli strings must
   rebuild A; validate checks h / m, both rates and the best field; tests tamper six fields. A wrong h or a disabled truncation
   still passes validate alone; --check recomputes them, and the record states that computed fields rest on --check.
3. **Serious: serial summary loop.** Fixed: summary rows run through parallel.ordered_map and monomial_cells is cached.
4. **Sloppy: S(eps) undefined; L grows as eps falls.** Fixed in the README (proved-bound paragraph and Consequence).
5. **Sloppy: undocumented differences from the exploratory script.** Fixed: the README states the h choice, the top eigenvalue
   of B up to 1 + 2 / exact_floor, the same L as h = lambda / 2 on all cells (the reader's measurement), and the omission of L_sup.
6. **Sloppy: R2 and R3 certify 57 cells.** Fixed: statement 2 names the 57 cells and the five k = 8 cells below x = 1.
