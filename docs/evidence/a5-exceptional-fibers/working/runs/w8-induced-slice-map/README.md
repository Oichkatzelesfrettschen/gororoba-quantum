# The map that the slice change induces on the fiber cone of W8, over Q(i)

Ledger rows A5-008 and A5-066 prove the W8 fiber cone F(I) = k[y]/K2 on the header slice modulo 32009 and 32029, and
A5-474 and A5-475 prove F(I) = Q(i)[y]/K on the weight slice of A5-421 at both basepoints. The two presentations use
unrelated generator coordinates. This directory computes the linear map between the two sets of 24 generators that the
change of slice induces, over Q(i), and checks its reductions against the retained W8 header relation files at three
primes (ledger row A5-724; [review record](../../../../../archive/reviews/a5-w8-induced-slice-map/README.md)). [predictions.md](predictions.md) holds P1 to P6, committed before the producer; every one
held on the first complete run.

## Mechanism

The construction is the one of [the E8-bar directory](../e8-induced-slice-map/README.md) (A5-598), whose README holds
the argument, as [the X directory](../x-induced-slice-map/README.md) (A5-644) applies it to same-sign X: where the two
pivot Pfaffians are units, the header-frame and weight-frame families of 126 principal 4-Pfaffians generate one ideal I,
and the header frame's selected Pfaffians, restricted to the weight slice, are constant combinations of the weight-slice
generators modulo J + m I. `w8_induced_slice_map.py` imports the Singular stages and the header frame of
`induced_slice_map.py` and the Singular runner, the reduction reader and the digest and record checks of
`x_induced_slice_map.py`; both keep their bytes. It names what is W8: the closure equations of the weight-slice
producer's source `w8` at each basepoint, the 24 header generators of each incidence in
`nullity16-rees-fibers-result.json`, and the counts 24, 144, dimension 6 and multiplicity 50 from the count table of
the weight-slice producer and the nullity-8 import record. A cell is keyed by its basepoint (`wm` for N-, `wp` for
N+), since the one source key `w8` spans both.

No header relation file of W8 -> N+ is retained. The N+ header ideal is the image of the N- header ideal under
y_j -> c_j y_j, with c the `G_signs` of the two W8 sign-isomorphism rows of
[`witnesses.jsonl`](../../../witnesses.jsonl) (32009 and 32029, equal vectors; A5-025, A5-013). The producer requires
the two rows to agree.

## Result

| Cell | Header Pfaffians in the span | Map | Weight relations over Q(i) |
|---|---|---|---|
| W8 -> N- | 24 of 24, residual 0 | 24 x 24 over Q(i), constant entries, invertible | 144, digest of the retained record |
| W8 -> N+ | 24 of 24, residual 0 | 24 x 24 over Q(i), constant entries, invertible | 144, digest of the retained record |

The header Pfaffians reach weight 24, and the weight-slice Pfaffian stage truncates at weight 10 (the selected
generators have weights 3 to 8); the part of weight above 10 of every header Pfaffian lies in J + m I by an untruncated standard basis (`header_high_weight_outside 0`). Reduced at a prime
and a root of -1, the transported ideal equals the header ideal in both directions:

| Cell | Prime, root | Header ideal | Transported modulo header, header modulo transported | Controls (identity; one entry raised; header generators 1 and 2 swapped) | Other root |
|---|---|---|---|---|---|
| W8 -> N- | 32009, 10754 | `working/runs/w8_a2/w8_k2.rel` | 0, 0 | 144, 143; 26, 66; 101, 119 | 21255: 132, 134 |
| W8 -> N- | 32029, 9115 | `a5-p2-w8/w8_p2` | 0, 0 | 144, 144; 26, 78; 101, 74 | 22914: 132, 114 |
| W8 -> N- | 32057, 8059 | `third-prime/relations/w8-nm` | 0, 0 | 144, 144; 26, 78; 101, 74 | 23998: 132, 114 |
| W8 -> N+ | 32009, 10754 | sign image of the N- file | 0, 0 | 144, 143; 26, 66; 101, 119 | 21255: 132, 134 |
| W8 -> N+ | 32029, 9115 | sign image of the N- file | 0, 0 | 144, 144; 26, 78; 101, 74 | 22914: 132, 114 |
| W8 -> N+ | 32057, 8059 | sign image of the N- file | 0, 0 | 144, 144; 26, 78; 101, 74 | 23998: 132, 114 |

Each check also reads 144 minimal generators, dimension 6, multiplicity 50 and a nonzero determinant. A third
control negates the sign of header generator 1 in the N+ transport and must fail: it leaves 36 and 70 remainders at
32009 and 36 and 43 at 32029 and 32057 (`signflip-wp-*`). The reduction at
the other root of -1 of each prime leaves nonzero remainders in both directions, so each header file fixes its root. A
polynomial outside I (the first header Pfaffian plus s2) leaves a nonzero residual against the span.

## Scope

- The three N- header relation files were computed by engines that never saw this map, at three primes. The 32009
  file is the `k2_source` of the W8 k2-span row of `witnesses.jsonl`.
- The N+ reductions add no ideal-level test beyond the N- ones. Over Q(i) the N+ map is a signed image of the N- map,
  G_wp = diag(r) G_wm diag(c), with c the header signs and r a sign vector on the weight-slice generators that carries
  the 144 N- weight-slice quadrics onto the N+ ones (`transport_identity`, checked by `--verify`; found by the
  red-team review below). The N+ check is therefore the image of the N- check under y_j -> c_j y_j, which explains why
  the two cells' reduction logs agree byte for byte while their scripts differ. The checks rest on three independent
  N- header files, not six. The sign-flip control shows that the quadrics see a relative sign of c; the global sign
  -c fixes every quadric and would pass. No W8 -> N+ header relation file is retained. None is needed. The `sign-isomorphism`
  rows of `witnesses.jsonl` (built by `witnesses.py` `sign_iso` on the canonical header inputs at 32009 and 32029)
  check that t9 -> -t9 carries the N- germ J and each of the 24 header generators onto their N+ counterparts with the
  signs c. The substitution fixes m, so it carries J + m I^2 onto its N+ counterpart, and the N+ degree-2 relation ideal
  is the image of the N- one under y_j -> c_j y_j. A degree-2 run of `w8-np.sing` (about 2 h, 6.8 GiB, A5-560) would
  test only that Singular respects this symmetry (second red-team review below).
- The three header files share one header construction (the `nullity16_basepoints` selection) and one engine
  (Singular 4.4.1). They were computed at three primes by engines that never saw this map. The quadric ideals
  themselves are recomputed in Macaulay2 by A5-608 (Q(i), weight slice) and A5-609 (32009, header).
- The reductions compare ideals. That G is the induced map, and not another equivalence of the two ideals, rests on the
  deduction of the E8-bar README, which is prose.
- With A5-475 this carries the W8 fiber cone over Q(i) from the weight slice to the header slice: two named slices.
  The independence from the transverse slice that T1 of the
  [status note](../../../../../notes/topics/a5-exceptional-fiber-status.md) names rests on the same prose deduction.
  Iso is not run.
- `emit`, `collect` and `check_script` restate the X module's functions with the cell keyed by basepoint, since the X
  module binds its source table, header table and directory at module level and takes them as no parameters. `--check`
  takes no header path, because the header follows from the prime.
- Map structure, computed with SymPy from `induced-wm.json` and `induced-wp.json` on the compute workstation: each
  24 x 24 map has 50 nonzero entries, each real or purely imaginary. Its bipartite nonzero graph has ten components with
  row counts 1, 1, 1, 1, 2, 2, 2, 4, 5, 5. det G_wm = -i 2^464 and det G_wp = i 2^464, so every odd prime reduces
  the map invertibly. The red-team review also reports that no block mixes weight parity, which is not reproduced here.
  `hypothesis` (red-team review): the blocks are the characters of a diagonal sign subgroup of the basepoint
  stabilizer. The test is to compute that subgroup's action on G and on the header Pfaffians; an entry that couples two
  characters refutes it. Iso -> N- over Q(i) (about 5 s) tests whether the same law holds on the next family.

## Replay

    PYTHON=python3 sh docs/evidence/a5-exceptional-fibers/working/runs/w8-induced-slice-map/run_w8_induced.sh

from the repository root, with Singular on PATH and sympy and python-flint in that interpreter. The driver calls
`w8_induced_slice_map.py --run`, which sends the six Q(i) scripts and then the fifteen reductions through
`parallel.ordered_map`, and exits nonzero unless both records pass their internal checks, the three sign-flip reductions fail, all six reductions print
`INDUCED VERDICT ... PASS` and all six reductions at the other root print `FAIL` with nonzero remainders in both
directions. The retained run used Singular 4.4.1 and Python 3.14 on an x86-64 Linux host: about 50 s wall for the whole run on the
build host before the sign-flip reductions were added (48.8 s with them), 148 MiB maximum resident set as
`/usr/bin/time` reports it. `w8_induced_slice_map.py --verify` runs no Singular:
it regenerates every script and compares bytes, collects each record again from its logs, reads every log for error
lines, its end marker and nonzero controls, rejects a repeated or missing digest line and a subdirectory, checks the
transport identity and the cross-cell log agreement, and is the on-demand gate
`core-a5-w8-induced-slice-map-records`. `--self-test` (gate `core-a5-w8-induced-slice-map-self-test`) runs ten
controls through `parallel.ordered_map`, each on its own temporary copy: two must pass and eight tampered copies must
fail. Seven of them are the red-team's
mutants, which the first `--verify` passed. `tests/test_a5_w8_induced_slice_map.py` tests the W8-specific parts on constructed inputs.

| File | Content |
|---|---|
| `w8_induced_slice_map.py` | script generator (`--emit`), reduction check (`--check`), the whole run (`--run`) and the check of the retained files (`--verify`) |
| `run_w8_induced.sh` | the replay command: `w8_induced_slice_map.py --run` |
| `predictions.md` | P1 to P6, committed before the producer |
| `map-CELL-qi.sing`, `.log` | the induced map over Q(i) |
| `relations-CELL-qi.sing`, `.log` | the weight-slice producer's script for the cell and its 144 relations |
| `high-CELL-qi.sing`, `.log` | the membership test of the high-weight parts of the header Pfaffians |
| `induced-CELL.json` | the record: map, relations, selections, digests, verdict |
| `check-CELL-pPRIME-rROOT.sing`, `.log` | one reduction check |
| `control-CELL-pPRIME-rROOT.sing`, `.log` | one reduction at the other root, which must fail |
| `signflip-wp-pPRIME-rROOT.sing`, `.log` | one N+ reduction with the sign of header generator 1 negated, which must fail |
| `sha256.txt` | sha256 of every other file of this directory |
