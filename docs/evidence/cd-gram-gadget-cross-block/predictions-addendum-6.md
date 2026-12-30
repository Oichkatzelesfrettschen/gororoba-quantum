# Addendum 6: cost of the symmetry-reduced search toward n = 10

Written 2026-12-26 UTC, measured on the build host, one thread per run.

| n | gadgets (3 to 6 units) | how counted | enumeration time |
|---|---|---|---|
| 8 | 4,755,073 | every root | 13.6 s |
| 9 | about 5.9e7 | 32 of 512 roots, scaled | 21.6 s for the sample |
| 10 | about 7.2e8 | 8 of 1024 roots, scaled | 15.4 s for the sample |

Block closure costs 1.1 to 2.6 ms per gadget at n = 8 (300 gadgets each at roots 1 and 37). The full n = 8 pass is
therefore about 3 CPU hours and runs after n = 7. At n = 10 the unreduced pass is of order 600 CPU hours, past the
four-hour, six-worker bound of prediction C4. The sign-table automorphisms with the translation by 2^(n-1) number 336, so
an orbit-representative pass divides that cost by at most 336, to about 2 CPU hours, and needs a canonical-form test
per gadget that does not exist yet. The written prediction (2e6 to 1e7 gadgets at n = 8) holds.
