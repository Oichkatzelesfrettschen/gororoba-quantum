# The sign-parity law of the four induced slice maps

[slice_map_sign_parity.py](slice_map_sign_parity.py) reads the retained Q(i) records of the induced slice maps of
E8-bar ([A5-598](../e8-induced-slice-map/README.md)), same-sign X ([A5-644](../x-induced-slice-map/README.md)), W8
([A5-724](../w8-induced-slice-map/README.md)) and Iso ([A5-727](../iso-induced-slice-map/README.md)) and writes
[result.json](result.json) (ledger row A5-729). [predictions.md](predictions.md) holds Q1 to Q4, written before the
script existed; the red-team report on pull request 1102 supplied them.

## Mechanism

Each lift G has rows indexed by weight-slice generators and columns by header generators; each generator is a
principal 4-Pfaffian with a quadruple q of {1..9}. For a set S, p_S(q) = (-1)^|q cap S|. The support of G splits into
blocks (`sign_blocks`: 8, 6, 10 and 7 for E8-bar, X, W8 and Iso), and each block carries its own sign freedom, so a
row-and-column sign pair (r, c) is not unique; the law is therefore tested entry by entry.

## Result

| Statement | E8-bar | X | W8 | Iso |
|---|---|---|---|---|
| Q1: G at N+ and G at N- share their support and every ratio is plus or minus 1 | holds | holds | holds | holds |
| Q2: G+[i, j] / G-[i, j] = p_{1,3,7}(weight i) p_{1,2,3}(header j) | holds | holds | holds | holds |
| Q3 as predicted: conj(G-) / G- = p_{1,3,7}(weight i) p_{4,8,9}(header j) up to sign | fails | fails | fails | holds |
| Every entry of G- real or imaginary | holds | holds | holds | holds |
| conj(G-) / G- = p_{1,3,7}(weight i) p_{4,5,8,9}(header j), set found after the run | holds | holds | holds | holds |
| Set pairs (S_W, S_H) that fit the transport ratios | 32 | 32 | 64 | 64 |

So one sign law of the transport N- -> N+ holds on all 77 header and 77 weight generators of the four fibers:
G+ = diag(p_{1,3,7}) G- diag(p_{1,2,3}) entrywise on the support. The conjugation law that the red team found on Iso
with {4, 8, 9} does not transfer; a common one does, with {4, 5, 8, 9} in its place, found by intersecting the fitting
pairs of the four fibers and therefore post hoc.

**Control (Q4).** The sets are not forced by the selections: of the 512 x 512 pairs (S_W, S_H), 32 or 64 fit each
fiber's transport ratios and 32 fit all four (`common_to_all_fibers`). The fitting pairs differ by the equivalences
the selected quadruples allow: a coordinate that no selected weight quadruple contains (4) may join S_W, and S_H may be
replaced by its complement, since |q| = 4. The 32 common pairs are one law written 32 ways, the pair ({1,3,7}, {1,2,3})
among them.

## Scope

- Computed from the retained records; no Singular runs. The law is a statement about the four computed lifts, and its
  mechanism, a diagonal frame congruence between the N- and N+ Schur frames induced by the involution of A5-013, is a
  hypothesis that this run does not test.
- The conjugation law is tested on the N- cells; on N+ it follows from Q2.

## Commands

```
"$PYTHON" -B -W error docs/evidence/a5-exceptional-fibers/working/runs/slice-map-sign-parity/slice_map_sign_parity.py --self-test
"$PYTHON" -B -W error docs/evidence/a5-exceptional-fibers/working/runs/slice-map-sign-parity/slice_map_sign_parity.py --check
```
