# Addendum to the predictions: an enumeration defect behind the path counts of G2

Written 2026-12-25 UTC, after predictions.md (commit 4228e2f88) and before the producer exists or any record value is
computed. predictions.md is unchanged.

The exploratory search behind G2 grew each path from its least unit upward. It finds a path only when that least unit is an
endpoint, so it misses every path whose least unit is interior. Its cycle counts are unaffected: a cycle passes through its
least unit and was traversed from it in one direction.

The record enumerates every subset of each coset of 16 units, so its path counts can exceed 105, 105 and 70. G2 stays as
written. A larger path count fails G2 and is reported as that failure, with this defect as its recorded cause; any other
deviation, and every deviation in G1, G3 and G4, has none.
