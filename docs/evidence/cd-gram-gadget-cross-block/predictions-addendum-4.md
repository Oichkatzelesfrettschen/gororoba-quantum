# Addendum 4: the missing 3-unit cycles

Written 2026-12-26 UTC, before any producer of this record. It corrects addenda 2 and 3.

## The defect

The depth-first enumerator closed a cycle only from a path of 3 or more units, so it never emitted a 3-unit cycle (a
triangle). The n = 4 control could not see this, because the sedenion defect graph has no triangle. From n = 5 on the
graph is too dense to be triangle-free (Mantel: more than N^2 / 4 edges on N units forces one; G_5 has 294 edges on 32
units). G_5 holds 1092 triangles and G_6 holds 19236, and the earlier counts missed all of them.

## The fix and its control

A cycle now closes from a path of 2 or more units. At n = 5 the fixed enumerator matches a brute-force count over every
subset of 3, 4 and 5 units on every shape: 1092 cycles of 3, 3822 cycles of 4, and 2226, 1890 and 1134 paths of 3, 4 and
5 units. At n = 6 it finds all 19236 triangles, and at n = 4 it still reproduces the 875 gadgets of the size-2 record.

## Corrected counts (block closure; gadget and block dimensions both exact modulo 1000003 and 999983)

| n | gadgets | largest | largest algebra dimension | gadgets with an 8-dimensional block of image dimension 28 |
|---|---|---|---|---|
| 4 | 875 | 6 units | 14 | 0 |
| 5 | 10353 | 6 units | 49 | 504 |
| 6 | 88513 | 6 units | 64 | 6972 |

The triangles add no so(8) candidate: the counts 504 and 6972 stand, now with every block dimension computed under both
primes. Each counted block remains a candidate until the exact rational check of perfectness, rank and irreducibility
covers it.
