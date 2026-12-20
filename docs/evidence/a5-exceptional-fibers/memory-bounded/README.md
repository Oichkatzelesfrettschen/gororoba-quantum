# Memory-bounded A5 fiber-rank route

This directory separates mathematical size from representation size. The retained W8 degree-6, N = 19 v11
preflight is a correct forecast for that engine's simultaneous float64 arrays, but it is not a lower bound on memory
for the rank problem. The retained engine v14 uses exact uint16 residues, streams generator operators by total degree,
stores only nonpivot echelon coefficients and materializes closure rows one chunk at a time.

## Product-row admission

[`fiber_rank_v15.py`](../replay/engine/fiber_rank_v15.py) succeeds the digest-bound v14 producer with conservative
three-copy product-row accounting. The final stack holds the retained row dictionary, its stacked uint16 matrix and
the boolean-indexed result together. The selected-array term reserves `6 * rows * widest` bytes for those three
copies, where `rows` counts every retained degree level and `widest` bounds a character block. The v14 term reserves
two copies and can admit a limit below this transient; its recorded preflight values remain historical estimates.

The successor preserves v14's executable arithmetic after normalizing that single accounting coefficient.
[`test_a5_fiber_rank_v15.py`](../../../../tests/test_a5_fiber_rank_v15.py) checks source equivalence, cached and
streamed ranks and nonstandard controls, and limits between the two admission estimates. A control that omits an
independent product fails, and an unrelated arithmetic mutation fails the source comparison. The full-scale v15
acceptance is not run; the W8 measurement below belongs to the retained v14 source and launch manifest. New
selected-array admission uses v15, while the historical reproduction command preserves v14's identity.

## Structural zero rows (engine v16)

[`fiber_rank_v16.py`](../replay/engine/fiber_rank_v16.py) succeeds v15 with one change in quotient mode. The operator row
of a generator g at the standard monomial B is NF(g B), and g B lies in m^N once deg B >= N - d_min(g), where d_min(g) is
the least degree in the normal form of g. Such rows are zero. A zero row has only zero children in the order-ideal walk,
so the cached and the streamed operator routes build only the levels of degree below N - d_min(g). Every other line of
arithmetic is v15's, and the preflight terms are unchanged, so they stay upper bounds.
[`test_a5_fiber_rank_v16.py`](../../../../tests/test_a5_fiber_rank_v16.py) checks the level cut and compares the v15 and
v16 ranks on a fixture whose generators skip levels.

Measured on the compute workstation for W8 -> N-, degree 4, N = 12, p = 32009, without a receipt (all products), with
`--stream-products --echelon compact`, four workers, two BLAS threads, a 24 GiB scope, one run each
([`w8-nm-d4-n12-zero-rows/`](w8-nm-d4-n12-zero-rows/), engine stdout and GNU `time`):

| Route | Engine | products | closure | total wall | max RSS | r_12 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| cached operator | v15 | 44.4 s | 156.9 s | 259.8 s | 2.34 GiB | 1,644 |
| cached operator | v16 | 32.3 s | 158.4 s | 248.8 s | 2.27 GiB | 1,644 |
| streamed operator | v15 | 114.7 s | 137.7 s | 308.9 s | 2.41 GiB | 1,644 |
| streamed operator | v16 | 84.3 s | 175.4 s | 317.7 s | 2.36 GiB | 1,644 |

The quotient has dimension 20,384. The four block ranks (425, 415, 402, 402) and the closure ranks (2,772, 2,729, 2,757,
2,757) agree in all four runs. The skip shortens the products stage 1.37 times on both routes, inside the 1.4 to 1.8
range that the quotient degree counts predict for L (A5-263). It leaves the closure untouched, and the closure spread
between runs (137.7 s to 175.4 s) exceeds the products saving, so the total wall time does not improve measurably at this
size. CSR storage of the operator is not implemented and its density is not measured here.

## Run configuration and tool versions

The acceptance run used `GOROROBA_WORKERS=4`, `OPENBLAS_NUM_THREADS=2` and `OMP_NUM_THREADS=1`: independent
sign-mask checks use the repository process pool, tiled dense products use two BLAS threads, and nested OpenMP does
not oversubscribe them. The active exact stack is Python 3.14.7, NumPy 2.5.4, SciPy 1.18.1, python-flint 0.9.0,
SymPy 1.14.0, Singular 4.4.1 and msolve 0.10.1. `msolve -t 4` is the bounded setting for a separate msolve process.

## W8 N = 16 acceptance

[`w8-n16-acceptance.json`](w8-n16-acceptance.json) summarizes one run of W8 -> N- at degree 5, N = 16, p = 32009,
whose three records the directory [`w8-n16-acceptance/`](w8-n16-acceptance/) retains: the engine's stdout record
([`w8-nm-d5-n16-p32009.json`](w8-n16-acceptance/w8-nm-d5-n16-p32009.json)), its stderr
([`.err`](w8-n16-acceptance/w8-nm-d5-n16-p32009.err)) and the runner's resource file
([`.resources.json`](w8-n16-acceptance/w8-nm-d5-n16-p32009.resources.json)); the summary lists their sha256.
[`w8-nm-d5-n16-v17/`](w8-nm-d5-n16-v17/README.md) reruns that case with engine v17 (batched reduce, blocked residual
echelon): every rank equal, closure 1,944 s against 5,579 s, peak 4.9 GiB.
[`acceptance_summary.py`](acceptance_summary.py) regenerates the summary from those three records and the retained v11
comparator; `--check` compares the tracked file with a fresh one and verifies all six computation/input files against
the immutable [launch-input manifest](w8-n16-launch-inputs.json). The manifest copies the prelaunch case's digests
for the engine, runner, compact echelon implementation, process-pool implementation, header and degree-two receipt;
the launcher checked them before starting, and in-run and post-run observations matched. Its resource-record digest
binds the completed run, and the summary producer pins the manifest's own bytes. Changed dependency bytes fail the
check; replacing recorded digests with hashes of edited files cannot establish a run of those files. Missing, empty and
withheld rank/control/RSS results fail admission. The launcher settings
that no record holds are constants of the script. The
summary agrees with the retained v11 receipt run: `r_16 = 4116`; block contributions 1,017 / 1,005 / 1,047 / 1,047;
closure ranks 15,364 / 15,264 / 15,315 / 15,315; all 265 nonstandard controls add zero rank. V14 reports four
frontier rounds rather than v11's five because rows are materialized lazily after intervening RREF updates; the fixed
closure space and every final block rank agree.

Provenance of the summary:

- The run executed `fiber_rank_v14.py` through [`rank_cell.py`](../replay/engine/rank_cell.py). The resource file's
  `engine_sha256` (`342ec30537a09ba0...`) equals the digest of the engine file at the head of the branch, as do the
  header and receipt digests of the files the command names; the runner exited 0 with an empty `validation_error`.
- The schema-v4 summary includes the launch manifest's path, digest and six input identities. The launch manifest
  preserves those identities when a checker or a versioned successor changes; a later acceptance needs its own
  manifest. `--skip-engine-digest` omits only the current engine-byte comparison and retains every imported-dependency
  check.
- The run used the cached uint16 operator (`product_operator: uint16-cached`, `operator_cache_gib: 6`). The streamed
  route without the cache, on which the N = 19 model below rests, was not exercised at this size; the unit tests and
  the smaller cells compare it with the dense operator.
- The worker count, BLAS and OpenMP thread settings and the memory scope (a systemd user scope with
  `MemoryMax=16G`, `MemorySwapMax=0`) come from the launch of the run; the resource file records the engine arguments
  and the process-group resident set, not the environment. The summary keeps them in a separate block.
- The maximum sampled process-group RSS is 5,398,753,280 bytes (5.03 GiB), from 0.1-second polling, with a maximum
  sampled count of ten processes and zero unavailable samples. The statistic describes observations at poll times.
- The resource file carries no swap or out-of-memory counter, so the summary reports none; the scope's
  `MemorySwapMax=0` leaves no swap to count.

| Quantity | retained v11 | v14 compact |
| --- | ---: | ---: |
| wall | 7,841.2 s (two workers on a cloud VM, beside a second job) | 7,218.4 s (four workers, two BLAS threads, the build host) |
| products | 2,201.4 s | 914.5 s |
| closure | 4,751.3 s | 5,578.7 s |
| memory statistic | 24.9 GiB (largest single-process RSS, GNU `time`) | 5.03 GiB (maximum sampled process-group RSS at 0.1 s) |
| recorded preflight estimate | 58.9 GiB (sum of every term) | 4.69 GiB (larger of the products and closure stages; the seven terms sum to 5.95 GiB; the final stack copy is omitted) |

The v14 statistic samples a process-group sum that counts pages shared by forked workers once per process;
allocations between polls remain unobserved. The v11 statistic is a single-process high-water mark. The runs use
different machines and worker configurations, and v11 shared its VM with a second job. Those measurements establish
neither a true-peak ratio nor a hardware-neutral speedup. The equality of ranks is a finite-field result at one
prime and does not transfer to characteristic zero.
The v14 Singular/export stage took 431.6 seconds, and closure echelon inserts took 5,324.6 seconds. The wall time
also includes the final fibre-rank and nonstandard-control insertions after closure.

### Reproducing the acceptance run

The retained run completed in about 120 minutes. The command below runs from the repository root and writes the
three records into a new empty `OUT` directory (`rank_cell.py` skips a run whose existing record validates).
It needs Singular 4.4.1 on `PATH` and the interpreter of the CI pins in `PYTHON`. Complete the
[compute-flags checklist](../../../runbooks/compute-flags.md) before launching a new run.

```sh
: "${PYTHON:?Set PYTHON to the interpreter pinned by docs/PYTHON.md}"; export PYTHON
FIB=docs/evidence/a5-exceptional-fibers
ENGINE=$FIB/replay/engine/fiber_rank_v14.py
HEADER=$FIB/working/build/inputs/p32009-r10754/w8-nm.sing
RECEIPT=$FIB/working/distribute/out/a5-w8-receipt-p1/w8_p1/d2/receipt-d2.json
OUT=docs/local/w8-sampled-acceptance-$(date -u +%Y%m%dT%H%M%SZ)
printf '%s  %s\n' \
    342ec30537a09ba0addee77643d106a6731c58fa72d40c155146e1fb9cfe0f29 "$ENGINE" \
    072d28456a6bf7192a64ac8758d24d9563be7ca1f2fdbb8632393d3e6a15b0db "$FIB/replay/engine/rank_cell.py" \
    97ffe60ef3642d4309fb45d59e8bd2e6f6fb48a6cbf2335e5578f1f13a9d6b40 gororoba_quantum/modular_echelon_compact.py \
    90a8ad476841cbc985e911f5f4eba3494e8594e205cbd1710d0d273c530bab48 gororoba_quantum/parallel.py \
    585a946d2d75073e4a90f697417017f2c13f432556c89088aaabfb9dff02a760 "$HEADER" \
    6e464db695bd891e93bfde1689dfab9c0d5bc1afdc17da3df3c3a29bb0f76425 "$RECEIPT" | sha256sum -c -
export GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 PYTHONDONTWRITEBYTECODE=1
export GOROROBA_WORKERS=4 OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=1 MALLOC_ARENA_MAX=2 SINGULAR=Singular
export MKL_NUM_THREADS=1 BLIS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
systemd-run --user --scope -q -p MemoryMax=16G -p MemorySwapMax=0 -p RuntimeMaxSec=10920 \
    "$PYTHON" -B $FIB/replay/engine/rank_cell.py --timeout 10800 --poll-seconds 0.1 --grace-seconds 10 \
    "$ENGINE" "$HEADER" 5 16 "$OUT/w8-nm-d5-n16-p32009.json" -- \
    --quotient --stream-products --operator-cache-gb 6 --echelon compact --chunk 64 --max-gb 12 \
    --dense-tables-gb 0 --k2-receipt "$RECEIPT" --singular "$SINGULAR" </dev/null
```

A rerun is compared with the retained stdout record on `r_N`, `per_block` and `checks`; the `seconds` and `export`
timings vary with the host.

### Read-only evidence checks

The acceptance-summary gate (`core-a5-w8-memory-acceptance-summary`) and selected-array-model gate
(`core-a5-w8-n19-memory-model`) are registered in [the on-demand manifest](../../../../ci/gates.json):

```sh
"$PYTHON" -B -W error docs/evidence/a5-exceptional-fibers/memory-bounded/acceptance_summary.py --check
"$PYTHON" -B -W error docs/evidence/a5-exceptional-fibers/memory-bounded/w8_n19_memory_model.py --check
```

The commands read the retained files and leave their bytes unchanged. Bounded
[receipt tests](../../../../tests/test_a5_memory_evidence_receipts.py) admit a complete fixture and reject changed
engine/header/receipt/output bytes, each imported implementation, missing or withheld launch manifests, empty records
and withheld results. The manifest's resource binding is checked separately. The model check accepts its
bounded fixture and rejects an altered selected-array result. Historical wall-time fields receive a documented
timing-metadata exemption in [the replay ledger](../../../../ci/runner_image_records.json); the summary gate
recomputes the derivation from those fixed measurements, rather than acquiring new timings.

## Exactness invariants

- The prime is an odd prime below 2^15 (`PMAX` in `modular_echelon.py`). The engine refuses a larger prime when
  `--stream-products` or `--echelon compact|gpu` is set, and `CompactEchelon(..., "compact")` of
  `modular_echelon_compact.py` refuses it at construction. The uint16
  residues alone admit p <= 2^16 and the 4,096-term float64 tiles admit p <= 1,482,911; the shared bound is the one the
  device backend already needs.
- Products upcast only a bounded inner tile to float64. `tiled_mod_product` and the compact echelon check
  `tile * (p - 1)^2 < 2^53` before each product, reduce modulo p after every tile and refuse a product outside that
  bound.
- A compact echelon row has an implicit unit pivot. Only its nonpivot coefficients are stored, in 1,024-column
  uint16 panels. Insertion takes an exact FLINT RREF on the free columns and rebuilds each panel modulo p, releasing
  the old panel before the next one is touched, so the basis never exists twice; the transient beyond the basis is
  a few panels (`insert_panel_bytes`).
- The standard-monomial receipt restricts the product rows. Its nonstandard controls must add zero rank.
- The cell runner binds the engine and header hashes, field, degree and truncation order, and through its resource
  record the engine arguments (repeated options keep their order, since the engine's parser keeps the last one; an
  existing file, named with or without a slash, is bound by the SHA-256 of its contents wherever it lies, a path that
  does not exist inside the checkout by its repository-relative path; `--option=VALUE` is split at the first `=` for
  both rules and for the path stored in the resource record). It publishes JSON by flush and
  atomic rename only after engine exit 0 and record validation, and it terminates the engine's process group on
  SIGTERM, SIGINT or `--timeout`, and any group member still alive when the engine exits, successfully or not. Each
  output holds an exclusive `flock` on `OUTPUT.lock` from the existing-record check through publication, so two
  invocations never share a `.part`, stderr or resource file; the second prints a message, touches no record file and
  exits 75. A record or resource file whose JSON is not an object fails validation like any other malformed record.

Small exact tests compare streamed and cached uint16 operators with engine v13's dense operator on a two-block
fixture with a nonzero variable character, compare v14's closure with v13's on a four-round, four-block cell, and
compare the compact echelon with FLINT `nmod_mat.rref` across a reduced tile width and panel width
(`tests/test_modular_echelon_compact.py`; every matrix comes from integer arithmetic, so no random draw is consumed).
One test traces the allocations of an insertion into an 800-row basis and requires the peak to stay below half the
basis, which fails when old panels are retained; one audit test crosses the default 4,096-term tile.

## N = 19 selected-array bound

[`w8_n19_memory_model.py`](w8_n19_memory_model.py) regenerates
[`w8-n19-memory-model.json`](w8-n19-memory-model.json) from the retained v11 terms and quotient degree counts. The
model describes v15's three-copy admission; it corrects the preceding two-copy forecast while preserving the v14
run records. The block-size bound does not assume equal character blocks: from D = sum c_b and Q = sum c_b^2,
Cauchy gives
`max c_b <= ceil(D/4 + sqrt(3 (Q - D^2/4) / 4)) = 59,123`.
The model's target memory limit is 16 GiB, the `memory_limit` of the script.

| Representation or stage | Selected arrays |
| --- | ---: |
| v11 float64 generator blocks | 103.34 GiB |
| one full uint16 generator operator | 25.84 GiB (does not fit) |
| two adjacent streamed operator layers | at most 8.664 GiB |
| v15 products stage (layers, three uint16 row copies, walk and tile temporaries) | at most 14.034 GiB, plus the accumulate-line arrays below |
| v15 closure stage (compact basis, conservative three-copy rows, chunk temporaries, one insertion's panels) | at most 12.157 GiB |
| selected-array headroom inside 16 GiB | at least 1.966 GiB before the accumulate-line arrays |

The last three bounds are stage-local. Summing the operator and echelon terms would count arrays that are never live
together. Conversely, the 1.966 GiB is not guaranteed RSS headroom: sparse tables, Python objects, the FLINT entry
lists of each insertion and allocator state are outside the model. A cgroup memory-limit stop falsifies successful
execution under the 16 GiB cap. Sampled process-group RSS counts shared pages once per process and supplies neither
a cgroup peak nor guaranteed headroom. The model is arithmetic on named arrays under the Cauchy block-size bound;
it is neither a measurement nor a proof that an N = 19 run fits.

Closure stage. `CompactEchelon._insert_compact` replaces one panel at a time and drops each old panel before the next
is touched, so one basis is live. Beyond it an insertion holds the old panel, its column-selected copy and the grown
panel (3 x 1,024 columns x about 59,187 rows x 2 bytes), the reduction coefficients and the rebuilt panels of a mixed
state (at most `block x chunk` uint16 beyond the final basis, because `(r + k)(n - r - k) <= n^2 / 4` for r rows, k new
pivots and n columns), and the float64 tiles of the update: 0.391 GiB in all (`insert_panel_bytes`). Holding every old
panel until the last replacement is built would have added one block copy, at most 1.628 GiB at the 59,123-column
bound.

Products stage. The product-row term reserves three uint16 copies for the retained dictionary, the final stack and
its boolean-indexed result. Earlier operator construction needs two row copies: prefix rows and new rows occupy
distinct dictionary entries, so the dictionary, inputs and outputs of one call fit inside that allowance. The
accumulate line of `streamed_generator_product`,
`((outputs.astype(uint32) + contribution) % p).astype(uint16)`, holds per element of one call's contribution the
contribution (2 bytes) and two uint32 temporaries (4 + 4 bytes) beside the old output; the gathered input and the
contribution under construction in `tiled_mod_product` need 4 bytes per element and lie below that maximum. The term
is `10 x prefix_rows x block_size` bytes, where `prefix_rows` is the largest row count of one generator call
(`streamed_prefix_peak` of the engine: the wanted tuples of a level whose extension is wanted one level up, taken from
the receipt). The retained v11 terms do not carry that count, so the figure above omits the term (hypothesis: the
N = 19 receipt keeps `prefix_rows` small enough); the model reports that the stage stays inside 16 GiB for
`prefix_rows <= 3,570`. The v15 preflight computes the term from the receipt before any product is built, lists it
as `streamed_loop_arrays` in `preflight_terms` and refuses a run whose stage exceeds `--max-gb`, which settles the
hypothesis for the N = 19 cell. Walk temporaries (`streamed_walk_temporaries_bytes`, 0.147 GiB) are in the figure.

Cached-operator route. Building the cached uint16 operator (`compact_generator_blocks`) holds, per slice of `chunk`
rows and per element of a chunk x widest array, the gathered parent rows (2 bytes), the contiguous copy of their
transposition that scipy flattens (2), its float64 cast (8), the float64 sparse product (8), its modulo (8) and the
uint16 result (2): 30 bytes, bounded by 32 (`sparse_row_chunk_bytes`). The engine lists the bound as
`operator_build_temporaries`; the operator is complete before any tiled product runs, so the products stage adds the
larger of it and `tiled_product_temporaries` beside the operator and the product rows.

The W8 degree-6 rank itself is a diagnostic, not a missing theorem: A5-066 already gives the all-degree presentation,
and A5-291 rejected the old 129--223 GiB v11 rerun as mathematically redundant. The memory-bounded route remains useful
for falsifying the engine forecast and for unresolved E8 closure cells.
