# The sign-parity law of the four induced slice maps

[slice_map_sign_parity.py](slice_map_sign_parity.py) reads the retained Q(i) records of the induced slice maps of
E8-bar ([A5-598](../e8-induced-slice-map/README.md)), same-sign X ([A5-644](../x-induced-slice-map/README.md)), W8
([A5-724](../w8-induced-slice-map/README.md)) and Iso ([A5-727](../iso-induced-slice-map/README.md)) and writes
[result.json](result.json) (ledger row A5-732). [predictions.md](predictions.md) holds Q1 to Q4, written before the
script existed; the red-team report on pull request 1102 supplied them.

## Mechanism

Each lift G has rows indexed by weight-slice generators and columns by header generators; each generator is a
principal 4-Pfaffian with a quadruple q of {1..9}, an index of the nine-vector kernel frame at the basepoint, not of the
slice coordinates s1..s9. For a set S, p_S(q) = (-1)^|q cap S|. The support of G splits into blocks (`sign_blocks`:
8, 6, 10 and 7 for E8-bar, X, W8 and Iso), and each block carries its own sign freedom.

## Result

| Statement | E8-bar | X | W8 | Iso |
|---|---|---|---|---|
| Q1: G at N+ = diag(r) G at N- diag(c) for some signs r, c (checked block by block) | holds | holds | holds | holds |
| Q1 as predicted, "unique up to (-r, -c)" | fails | fails | fails | fails |
| Q2: G+[i, j] / G-[i, j] = p_{1,3,7}(weight i) p_{1,2,3}(header j), sign +1 | holds | holds | holds | holds |
| Q3 as predicted: conj(G-) / G- = p_{1,3,7}(weight i) p_{4,8,9}(header j) | fails | fails | fails | holds |
| Every entry of G- real or imaginary | holds | holds | holds | holds |
| conj(G-) / G- = p_{1,3,7}(weight i) p_{4,5,8,9}(header j), sign +1, set found after the run | holds | holds | holds | holds |
| Set pairs (S_W, S_H) that fit the transport ratios | 32 | 32 | 64 | 64 |

Q1 holds as existence and fails as predicted: the row and column signs are unique only block by block, so they are
unique up to 2^(blocks - 1) sign choices, not up to one global pair. One sign law of the transport N- -> N+ holds on
all 77 header and 77 weight generators of the four lifts: G+ = diag(p_{1,3,7}) G- diag(p_{1,2,3}) entrywise on the
support. The conjugation law with {4, 8, 9} holds on Iso only, because no Iso header quadruple contains coordinate 5; a
common law holds with {4, 5, 8, 9}, found by intersecting the fitting pairs of the four fibers and therefore post hoc.

**Control (Q4).** The sets are not forced by the selections: of the 512 x 512 pairs (S_W, S_H), 32 or 64 fit each
fiber's transport ratios and 32 fit all four (`common_to_all_fibers`). The 32 common pairs form a five-dimensional
affine space over GF(2) (`transport_pairs_affine_dimension`; the conjugation pairs likewise). Three dimensions are the
evident equivalences: coordinate 4, which no selected weight quadruple contains, and the complements of S_W and S_H
(|q| = 4). The other two come from two gradings of the 15-dimensional frame that act diagonally on both kernel frames
(the red team's characters D_0100 and D_0001 of F_2^4, computed in its report, not in this record); the pair
({1,3,7}, {1,2,3}) against ({1,6,7}, {2,3,4,5}) shows one of them.

**Mechanism (reviewer computations, hypothesis for this record).** Two reviewers of pull request 1110 computed, from the
retained frames and without Singular, that the sign diagonal phi = diag(+1 on e1..e7, -1 on e8..e15), the grading
character chi_8, satisfies phi C(N-) phi = C(N+) and carries the N- frames onto the N+ frames by diagonal matrices.
On the header kernel block its signs give p_{1,2,3} (both reviewers); the red team found p_{1,3,7} on the weight block
as well, so the Pfaffian congruence Pf(D A D)_q = p_S(q) Pf(A_q) forces Q2 with sign +1, and found that conj composed
with the phase diag((-1)^popcount(k)) does the same for the conjugation law. A5-734 settles the name: phi is the
grading character chi_8, the inner doubling sign of A_4, which sends z0(N-) to z0(N+); the A5-013 action chi_16 is
complex conjugation on z and moves the basepoint ([grading characters](../../../structure/README.md#grading-characters-and-the-n---n-basepoint-a5-734)). This record checks the consequence, not the frame action;
the cheapest test of the mechanism compares the two 9 x 9 Schur forms after phi and the diagonal matrices.

## Scope

- Computed from the retained records; no Singular runs. The law is a statement about the four retained lifts.
- The self-test rejects seven tampered inputs: a negated entry of G at N+, the header set {1, 2, 4}, one entry of both
  lifts times 1 + i (which keeps Q1 and Q2 and must fail the conjugation law), G+ -> -G+, both lifts times i, a sign
  change that no diagonal pair can produce, and a weight selection longer than the map.
- The conjugation law is tested on the N- cells; on N+ it follows from Q2.

## Commands

```
"$PYTHON" -B -W error docs/evidence/a5-exceptional-fibers/working/runs/slice-map-sign-parity/slice_map_sign_parity.py --self-test
"$PYTHON" -B -W error docs/evidence/a5-exceptional-fibers/working/runs/slice-map-sign-parity/slice_map_sign_parity.py --check
```
