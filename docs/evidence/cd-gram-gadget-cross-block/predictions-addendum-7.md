# Addendum 7: the canonical-representative test is blocked on the automorphism search

Written 2026-12-26 UTC.

- The translation u -> u xor 2^(n-1) changes algebra dimensions (8 of 53 classes at n = 5, 25 of 67 at n = 6), so it is
  excluded from any reduction; the usable group is the 168 sign-table unit permutations, and the reduction toward n = 10
  is at most 168-fold, from about 600 CPU hours to about 3.6.
- A per-gadget canonical test (keep a gadget when its sorted unit set is least in its orbit) costs 168 permutation
  images per gadget. Its timing did not complete: the timing script ran past 280 s at n = 6 and past 10 minutes at n = 8.
  It printed only at its end, so the stage that took the time is not shown; the automorphism search is the suspect.
- Next step: lift the 168 permutations once from n = 4 (where they are found in seconds) to every n by their action on
  the low four index bits, check the lift against the full search at n = 5, then time the canonical test at n = 8.
