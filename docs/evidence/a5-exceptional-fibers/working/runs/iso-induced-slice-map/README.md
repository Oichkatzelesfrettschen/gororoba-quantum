# The map that the slice change induces on the fiber cone of Iso, over Q(i)

Ledger rows A5-007, A5-058 to A5-060 and A5-067 give the Iso fiber cone F(I) = k[y]/K2 on the header slice modulo
32009 and 32029. The weight-slice producer gives its presentation on the weight slice of A5-421 over Q(i). The two
presentations use unrelated generator coordinates. This directory computes the linear map between the two sets of 17
generators that the change of slice induces, over Q(i). It checks the map's reductions against the retained Iso header
relation files at three primes (ledger row A5-727). [predictions.md](predictions.md) holds P1 to P8, committed before
the producer; every one held on the first complete run.

## Mechanism

The construction is that of [the W8 directory](../w8-induced-slice-map/README.md) (A5-724), which is the one of
[the E8-bar directory](../e8-induced-slice-map/README.md) (A5-598), whose README holds the argument.
`iso_induced_slice_map.py` imports the W8 module, rebinds its source to `iso` and its cells to `im` (N-) and `ip` (N+),
and reuses its Singular stages, record collection and digest and log readers; the W8 module keeps its bytes. Iso needs
two additions, the header conventions and the convention control.

**Header conventions.** The canonical Iso headers at the two basepoints, `working/build/inputs/p32009-r10754/iso-nm.sing`
and `iso-np.sing` and their 32029 counterparts, share the slice ring (t2..t7) and the one equation J. Their 17
generators agree up to a sign vector c with no slice variable negated: G_nm[j] = c_j G_np[j], c_j = -1 for j = 6 to 15
(one-based generator labels; `transport.json` lists c from index 0).
`header_signs` reads c from the canonical files at both primes and requires the two readings to agree. The vector is
the `NEGATED` set of [quadric_lift.py](../../../../a5-char0-transfer/quadric_lift.py).

A retained header relation file names its generators in one convention:

| Prime, root | Header relation file (under `a5-exceptional-fibers/`) | Convention | Source of the convention |
|---|---|---|---|
| 32009, 10754 | `working/distribute/out/a5-iso-d4/iso_p1/d2/relations-upto-d2.rel` | iso-np | `receipt-d2.json` beside it names `iso-np.sing` |
| 32029, 9115 | `working/distribute/out/a5-p2-iso/iso_p2/d2/relations-upto-d2.rel` | iso-np | `receipt-d2.json` beside it names `iso-np.sing` |
| 32057, 8059 | `third-prime/relations/iso-nm/d2/relations-upto-d2.rel` | iso-nm | its receipt names `iso-nm.sing` as input |

The header ideal of a cell is the file, or its image under y_j -> c_j y_j when the conventions differ. The convention
control applies the other convention and must fail.

## Result

| Cell | Header Pfaffians in the span | Map | Weight relations over Q(i) |
|---|---|---|---|
| Iso -> N- | 17 of 17, residual 0 | 17 x 17 over Q(i), constant entries, invertible | 68, digest of the retained record |
| Iso -> N+ | 17 of 17, residual 0 | 17 x 17 over Q(i), constant entries, invertible | 68, digest of the retained record |

The part of weight above the Pfaffian stage's truncation of every header Pfaffian lies in J + m I by an untruncated
standard basis (`header_high_weight_outside 0` on both cells). Each reduction at a prime and a root of -1 reads:

| Kind | Remainders (transported modulo header, header modulo transported) | Controls (identity; one entry raised; header generators 1 and 2 swapped) |
|---|---|---|
| check, both cells, three primes | 0, 0 | 68, 68; 18, 53; 50, 50 |
| other root of -1, both cells, three primes | 53, 43 | 68, 68; 53, 58; 66, 66 |
| other sign convention, both cells, three primes | 53, 61 | 68, 68; 58, 64; 63, 63 |

Each check also reads 68 minimal generators, dimension 5, multiplicity 23 and a nonzero determinant for the
transported ideal and the header ideal alike, the Hilbert data of A5-059.

[transport.json](transport.json) records P8: G_ip = diag(r) G_im diag(c) for one sign vector r, and diag(r) carries each
of the 68 N- weight-slice quadrics onto an N+ quadric up to sign. The N+ checks are therefore the images of the N- checks,
which explains why the reduction logs of the two cells agree in every count.

## Scope

- The three header files came from engines that never saw this map. The 32009 and 32029 files share one pipeline
  (`a5-iso-d4`, `a5-p2-iso`) and the iso-np convention. The 32057 file came from the canonical iso-nm header through
  `fiber_cone_driver.py` (A5-560). By P8 the six cells carry three ideal-level tests, not six: three distinct header
  files, each computed without this map, from correlated engines.
- The reductions compare ideals. That G is the induced map, and not another equivalence of the two ideals, rests on the
  prose deduction of the E8-bar README. A machine-checked version is open: it needs the Pfaffian identity of the status
  note's formal target 2, a cofactor certificate for the lift modulo J + m I of the kind target 4 checks, and the
  G_2(C) x C^* local-product step, which no listed target covers.
- With the weight-slice record this carries the Iso fiber cone over Q(i) from the weight slice to the header slice: two
  named slices. Independence from the transverse slice (T1 of the
  [status note](../../../../../notes/topics/a5-exceptional-fiber-status.md)) rests on the same deduction.
- The sign vector c is a finite comparison of the two canonical header files at 32009 and 32029, read with the
  expanded-monomial grammar of `fiber_rank_v8.parse_poly`. A5-013 gives an isomorphism of the sign-paired fibers but not
  this frame-dependent vector; `transport.json` checks the same c at the map level over Q(i).

## Files

- `iso_induced_slice_map.py`: the producer. `--run` writes every script, log and record; `--verify` rereads them
  without Singular, requiring every reduction log to hold exactly the counts above, the two cells' logs to agree, the
  lift to have a nonzero determinant over Q(i) and P8 to hold; `--self-test` builds seventeen copies, of which fifteen
  tampered ones must fail and two clean ones must pass.
- `run_iso_induced.sh`: the run from the repository root, about 10 s wall with Singular 4.4.1.
- `map-*`, `relations-*`, `high-*`: the Q(i) stages of each cell. `check-*`, `control-*`, `convention-*`: the reductions.
- `induced-im.json`, `induced-ip.json`: the collected records. `transport.json`: P8.
- `sha256.txt`: the digest of every other file.
