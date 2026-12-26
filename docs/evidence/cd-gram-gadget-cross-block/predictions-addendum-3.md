# Addendum 3: so(8) blocks at n = 5 and 6

Written 2026-12-26 UTC, before any producer of this record. Block closure of addendum 2: the gadget dimension is exact
modulo 1000003 and 999983, and each coset block's image dimension is computed modulo 1000003 alone; exhaustive over every
gadget of the whole defect graph. Perfectness, rank and irreducibility are checked on one gadget only (addendum 2).

| n | gadgets | classification time, 6 workers | gadgets with an 8-dimensional block whose image has dimension 28 |
|---|---|---|---|
| 5 | 9261 | 22 s | 504 |
| 6 | 69277 | 601 s | 6972 |

Each of those blocks is a candidate for so(8) in its vector representation, by the argument of addendum 2 (dimension 28,
perfect, rank at most 4, irreducible). That argument is checked on one gadget; a record checks perfectness, rank and
irreducibility on every such block. No block of size 16 or more reaches dimension 28 or more at n = 5 or 6. 504 = 3 * 168
suggests three orbits of the 168 unit permutations of the sign-table group at n = 5; the orbits are not computed.

n = 7 runs on this host (the workstation answered "no route to host" at 2026-12-26T17:30Z).
