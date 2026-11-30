# The map that the slice change induces on the fiber cone of W8, over Q(i)

Ledger rows A5-008 and A5-066 prove the W8 fiber cone F(I) = k[y]/K2 on the header slice modulo 32009 and 32029, and
A5-474 and A5-475 prove F(I) = Q(i)[y]/K on the weight slice of A5-421 at both basepoints. The two presentations use
unrelated generator coordinates. This directory computes the linear map between the two sets of 24 generators that the
change of slice induces, over Q(i), and checks its reductions against the retained W8 header relation files at three
primes (ledger row A5-724). [predictions.md](predictions.md) holds P1 to P6, committed before the producer; every one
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

The header Pfaffians reach weight 24 and the weight-slice generators weight 10; the part of weight above 10 of every
header Pfaffian lies in J + m I by an untruncated standard basis (`header_high_weight_outside 0`). Reduced at a prime
and a root of -1, the transported ideal equals the header ideal in both directions:

| Cell | Prime, root | Header ideal | Transported modulo header, header modulo transported | Controls (identity; one entry raised; header generators 1 and 2 swapped) | Other root |
|---|---|---|---|---|---|
| W8 -> N- | 32009, 10754 | `working/runs/w8_a2/w8_k2.rel` | 0, 0 | 144, 143; 26, 66; 101, 119 | 21255: 132, 134 |
| W8 -> N- | 32029, 9115 | `a5-p2-w8/w8_p2` | 0, 0 | 144, 144; 26, 78; 101, 74 | 22914: 132, 114 |
| W8 -> N- | 32057, 8059 | `third-prime/relations/w8-nm` | 0, 0 | 144, 144; 26, 78; 101, 74 | 23998: 132, 114 |
| W8 -> N+ | 32009, 10754 | sign image of the N- file | 0, 0 | 144, 143; 26, 66; 101, 119 | 21255: 132, 134 |
| W8 -> N+ | 32029, 9115 | sign image of the N- file | 0, 0 | 144, 144; 26, 78; 101, 74 | 22914: 132, 114 |
| W8 -> N+ | 32057, 8059 | sign image of the N- file | 0, 0 | 144, 144; 26, 78; 101, 74 | 23998: 132, 114 |

Each check also reads 144 minimal generators, dimension 6, multiplicity 50 and a nonzero determinant. The reduction at
the other root of -1 of each prime leaves nonzero remainders in both directions, so each header file fixes its root. A
polynomial outside I (the first header Pfaffian plus s2) leaves a nonzero residual against the span.

## Scope

- The three N- header relation files were computed by engines that never saw this map, at three primes. The 32009
  file is the `k2_source` of the W8 k2-span row of `witnesses.jsonl`.
- The N+ reductions rest on the N- files and the sign vector; they test the N+ map and the sign transport together, not
  an independent N+ header computation. The N+ and N- reduction logs agree byte for byte at each prime while their
  scripts differ, which shows equal remainder counts and invariants and no more. The six checks are three independent
  header files, not six.
- The reductions compare ideals. That G is the induced map, and not another equivalence of the two ideals, rests on the
  deduction of the E8-bar README, which is prose.
- With A5-475 this carries the W8 fiber cone over Q(i) on the weight slice to the header presentation, the W8 part of
  T1 in the [status note](../../../../../notes/topics/a5-exceptional-fiber-status.md). Iso is not run.

## Replay

    PYTHON=python3 sh docs/evidence/a5-exceptional-fibers/working/runs/w8-induced-slice-map/run_w8_induced.sh

from the repository root, with Singular on PATH and sympy and python-flint in that interpreter. The driver calls
`w8_induced_slice_map.py --run`, which sends the six Q(i) scripts and then the twelve reductions through
`parallel.ordered_map`, and exits nonzero unless both records pass their internal checks, all six reductions print
`INDUCED VERDICT ... PASS` and all six reductions at the other root print `FAIL` with nonzero remainders in both
directions. The retained run used Singular 4.4.1 and Python 3.14 on an x86-64 Linux host: 51 s wall for the whole run,
148 MiB maximum resident set as `/usr/bin/time` reports it. `w8_induced_slice_map.py --verify` reads the retained
records, logs and digest list and runs no Singular; the on-demand gate `core-a5-w8-induced-slice-map-records` calls
it. `tests/test_a5_w8_induced_slice_map.py` tests the W8-specific parts on constructed inputs.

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
| `sha256.txt` | sha256 of every other file of this directory |
