# A_5 ledger quantification and all-2026 five-provider QPU provenance audit

This note records an offline, zero-QPU-spend recount of the A_5 exceptional-fiber ledger and a full-2026
cross-provider provenance join across every retained hardware, simulator, and compute-kernel directory in
`results/` regardless of run date. Every count below is recomputed programmatically by
[scripts/a5_qpu_granular_audit.py](../../../scripts/a5_qpu_granular_audit.py) (`schema: a5-qpu-granular-audit-v4` at the pinned commit; from v5 on it reads the ledger as two files)
and guarded by [tests/scripts/test_a5_qpu_granular_audit.py](../../../tests/scripts/test_a5_qpu_granular_audit.py).

Tags: [E] computed from pinned files; [P] recorded in an existing repository evidence file; [I] repository deduction.

## Pinned inputs (`HEAD 502622cf4b6110dfe3d96d26be9e244377e63140` / `origin/main` `fd9ad9a3d3e90140f793a55c905fffcaf72b8f1d`)

| Input artifact | SHA-256 | Role |
|---|---|---|
| `docs/evidence/a5-exceptional-fibers/ledger.tsv` | `b42a79b2c1e2e95df0f9f4dcca1fd6e5b7f1368c0fde9d07f707dfbd26170cc5` | 715-row A_5 claim ledger |
| `docs/evidence/a5-exceptional-fibers/incidences.tsv` | `2de5d472e1327be45dd04ca31f16d2923a4f973eee4cc807e2a857bded0f48af` | 33-incidence completion table |
| `docs/state/research_state.json` | `ef9611bcfe3bc0b75fac0e64c5a7153fac5db08b4744d3d7e5cd5477e173e4d9` | 678 acquisitions (60 unclaimed), 362 claims |
| `results/live/qpu-job-retention-audit.json` | `34a1e625edbb3fe3435335b1990673608b33bf473b6f1ace155b63db26db0e30` | Primary IBM account (63 jobs, observed `2026-11-30T20:11:32Z`, 9,275,840 pub shots) |
| `results/live/qpu-job-retention-audit.f59f9992321c.json` | `20c501857285fe08f79140181b24bcda157d8f45237d897a80b19c74cc514a7e` | Secondary IBM account (38 jobs, observed `2026-11-08T09:27:34Z`, 8,826,060 pub shots) |

## A_5 ledger and incidence recount [E]

- **Ledger totals**: 715 rows — `proved: 292`, `certified: 151`, `survives: 126`, `refuted: 66`, `superseded: 41`,
  `open: 13`, `stalled: 12`, `boundary: 7`, `rejected: 7`. By kind: `structure: 424`, `equation: 156`, `method: 91`,
  `operational: 44`.
- **Open / stalled / boundary row IDs**:
  - `open` (13): `A5-202`, `A5-250`, `A5-258`, `A5-278`, `A5-283`, `A5-325`, `A5-389`, `A5-632`, `A5-707`, `A5-708`,
    `A5-710`, `A5-718`, `A5-740`.
  - `stalled` (12): `A5-327`..`A5-332`, `A5-404`, `A5-406`, `A5-409`, `A5-605`, `A5-713`, `A5-728`.
  - `boundary` (7): `A5-242`, `A5-264`..`A5-267`, `A5-628`, `A5-646`.
- **Incidence completion (33 incidences)**:
  - `cone`: 33 done.
  - `identification`: 8 partial, 25 n/a.
  - `real_arcs`: 27 done, 6 open (`E8-bar -> VB`, `Iso -> N-`, `Iso -> N+`, `W8 -> N+`, `E8-bar -> N+`, `E8-bar -> N-`).
  - `boundary`: 22 done, 10 partial, 1 open (`E8-bar -> V`).
  - `formal`: 0 done, 33 open.

## All-2026 five-provider provenance join (`v4`, non-empty output-hash-only) [E]

`results/live/` holds IBM Heron r2 runs exclusively; Quandela (`results/quandela/`), Quantum Inspire
(`results/quantum_inspire/`), IQM (`results/iqm/`), and Kaggle compute kernels (`results/kaggle/`) live in sibling
trees (`results/open_quantum/`, `results/ripple/`, `results/hw_estimate/`, `results/hypercomplex/`,
`results/local_compute/`, and `results/local-simulation/` hold proposals, preparation records, or local non-provider
outputs with zero provider `submission.json` files).

**Join contract and scope boundary**: Scanning all five trees across all 2026 dates (`2026-10` and `2026-11`) joins
every job against `docs/state/research_state.json`, `ledger.tsv`, and **3,668** non-empty scientific evidence JSON
files under `docs/evidence/` (filtering `Path.is_file()` to skip 3 `.json` directories, tallying 10 empty 0-byte
`.json` files separately, and excluding two non-scientific account/inventory dumps:
`docs/evidence/quantum_inspire/usage.json` and `docs/evidence/provider-counter-audit/simulator_counter_census.json`)
using:

1. **Provider-scoped `(provider, job_id)` pairs** (rejecting cross-provider ID collisions, boolean IDs, and
   coincidental bare integers in ledger prose),
2. **Normalized exact POSIX path-component containment** via `PurePosixPath.parts` (rejecting `..` traversal and raw
   string prefix matches such as `run-12` against `run-123/results.json`), and
3. **Exact SHA-256 non-empty output artifact hashes** (`results.json`, `collect.json`, `preserved.json`,
   `result_sha256`, `raw_sha256`, and `raw/<job_id>/{index,job_metrics,result_metadata,pub_*}.json` — explicitly
   excluding `SHA256("")`, boilerplate Kaggle worker logs `stderr.txt`/`stdout.txt`/`pip.txt`/`exit.json`/
   `environment.json`, IBM compiled input circuits `isa.qpy`/`submitted-isa.qpy`, and reusable input digests
   `cases_sha256`, `body_sha256`, `wire_sha256`, `run_py_sha256`, and input `.cq` hashes).

Provenance linkage is a **provenance result**, not proof that every linked run has completed scientific analysis or
supports an established claim.

| Provider | All 2026 jobs | `2026-10` | `2026-11` | `joined_claim_and_key` | `joined_evidence_or_claim` | `acquisition_indexed_only` | `unlinked_retained` |
|---|---:|---:|---:|---:|---:|---:|---:|
| `ibm` (`results/live/`) | 101 | 77 | 24 | 97 | 1 | 0 | 3 |
| `iqm` (`results/iqm/`) | 71 | 49 | 22 | 48 | 17 | 6 | 0 |
| `kaggle` (`results/kaggle/`) | 105 | 102 | 3 | 0 | 15 | 0 | 90 |
| `quandela` (`results/quandela/`) | 182 | 158 | 24 | 156 | 18 | 8 | 0 |
| `quantum_inspire` (`results/quantum_inspire/`) | 962 | 450 | 512 | 432 | 431 | 99 | 0 |
| **Total** | **1,421** | **836** | **585** | **733** | **482** | **113** | **93** |

Key findings from the tightened `v4` join:

1. **Zero unlinked completed QPU jobs across all four QPU providers (`1,316` IBM + IQM + Quandela + Quantum Inspire
   jobs).** [E] All three non-Kaggle `unlinked_retained` entries are `CANCELLED` IBM `ibm_kingston` jobs from
   `2026-10-29` (`dbhagjht9uhs73c9rvp0`, `dbhagkpt9uhs73c9rvs0`, `dbhaglote5oc738jqdj0`) with empty `run_dir` and zero
   retained raw files; the single IBM `joined_evidence_or_claim` entry (`dbhkprlep8hs73amc680`) is also `CANCELLED`.
   Every completed IBM run (`97 / 97`) across both accounts (18,101,900 submitted pub shots combined) sits in
   `joined_claim_and_key`.
2. **Kaggle compute/simulation kernels (`105` jobs): `15` linked to scientific evidence, `90` unlinked once empty-file
   hashes and the simulator counter census are excluded.** [E] Removing `SHA256("")` on 0-byte `output/stderr.txt`/
   `stdout.txt`/`pip.txt` logs and excluding the inventory dump
   `docs/evidence/provider-counter-audit/simulator_counter_census.json` (which tracks simulator inventory rather than
   claim-linked scientific evidence) surfaces **90** `unlinked_retained` Kaggle runs (`81` completed: `69 COMPLETE` +
   `12 KernelWorkerStatus.COMPLETE`; `6` errored: `4 ERROR` + `2 KernelWorkerStatus.ERROR`; `3` `submitted`).
3. **Exact reconciliation with `scripts/research_state.py --check` (`60` unclaimed acquisitions = `49`
   `acquisition_indexed_only` + `11` unclaimed Quandela acquisitions with output/path evidence).** [E]
   - `scripts/research_state.py --check` reports **60** unclaimed acquisitions (`ibm: 0`, `iqm: 6`, `quandela: 19`,
     `quantum_inspire: 35`).
   - Under `v4` (after removing reused input circuit/case hashes, `usage.json`, and `simulator_counter_census.json`),
     **49** of those 60 acquisitions (`113` jobs: `66` hardware, `47` mock/simulator/emulator) are
     `acquisition_indexed_only`, while the remaining **11** unclaimed Quandela acquisitions (`3`
     `belenos_offcone_mechanisms`, `4` `ascella_associator`, `2` `ascella_cz_tomography_reference`, `1`
     `ascella_two_photon_character_canceled`, `1` `sim_ascella_signed_coherence`) carry output-hash or exact-path
     evidence in `docs/evidence/` without a claim yet.
   - **Census closure status**: The earlier 14-row IQM+Quandela census, the unmasked Quantum Inspire acquisitions, and
     the 90 unlinked Kaggle compute/simulation kernels remain **open** until claim links or explicit retirements close
     them; no new QPU shots are required.

### Row-by-row census reconciliation (`49` `acquisition_indexed_only` acquisitions, `113` jobs) [E]

#### Part A — Earlier 14-row census (`6` IQM + `8` Quandela; open pending claim links)

| Row | Provider | Backend | Category | Acquisition ID | Job ID | Date (UTC) | Analysis / claim status |
|---:|---|---|---|---|---|---|---|
| 1 | `iqm` | `garnet:mock` | Mock pre-flight | `iqm-garnet-mock-grover-plane-mirrored-101` | `01a20936-7042-7619-89bd-fdc02fc06fd0` | `2026-11-23` | Pre-flight mock (`analyze` refuses mock by design); no claim link |
| 2 | `iqm` | `garnet` | **Hardware run (analyzed; missing claim link)** | `iqm-garnet-grover-plane-mirrored-101` | `01a2093b-2503-756c-ab56-6621c703e128` | `2026-11-23` | **Analyzed** at `results/iqm/grover_plane_mirrored_101_analysis.json` (gated by `core-iqm-grover-plane-run-replay`) and `docs/design/iqm-garnet-grover-plane-run.md`; **missing `research_state.json` claim link** |
| 3 | `iqm` | `garnet:mock` | Mock pre-flight | `iqm-garnet-mock-a5-complex-kernel-6500` | `01a21f93-4ace-717b-b6a9-df6ffbcab8bc` | `2026-11-28` | Pre-flight mock; no claim link |
| 4 | `iqm` | `garnet:mock` | Mock pre-flight | `iqm-garnet-mock-a5-complex-kernel-6000` | `01a22014-6ce3-70f2-9907-7a3d5dc7ba49` | `2026-11-28` | Pre-flight mock; no claim link |
| 5 | `iqm` | `garnet:mock` | Mock pre-flight | `iqm-garnet-mock-a5-complex-kernel-5800` | `01a2203f-b49d-70c4-aa68-55c36366f6ca` | `2026-11-28` | Pre-flight mock; no claim link |
| 6 | `iqm` | `garnet:mock` | Mock pre-flight | `iqm-garnet-mock-a5-complex-kernel-replicate-3800` | `01a22e54-22ed-76f8-9cf6-f7c3fd1dda40` | `2026-11-30` | Pre-flight mock; no claim link |
| 7 | `quandela` | `sim:ascella` | Simulator pair | `qd-ascella-predecessor-acquisition-pair-sim-ascella` | `2ead603b-7d19-4fb1-b0a0-987d88a226ff` | `2026-11-14` | Pre-flight billing-rule sim; no claim link |
| 8 | `quandela` | `sim:belenos` | Simulator pair | `qd-bdsc-diagnostic-acquisition-pair-sim-belenos-b1-j1` | `544e010f-d0f2-4681-999a-789ebb4e2d13` | `2026-11-14` | Diagnostic sim; no claim link |
| 9 | `quandela` | `sim:belenos` | Simulator pair | `qd-bdsc-diagnostic-acquisition-pair-sim-belenos-b1-j2` | `fa2da727-b659-4f69-b0c8-e86342e403e8` | `2026-11-15` | Diagnostic sim; no claim link |
| 10 | `quandela` | `sim:belenos` | Simulator timing | `qd-bdsc-timing-sim-belenos-slot1-p1` | `7266d221-2155-45a7-97fe-985301c89c0f` | `2026-11-20` | Timing sim; no claim link |
| 11 | `quandela` | `sim:belenos` | Simulator timing | `qd-bdsc-timing-sim-belenos-slot2-p2` | `04d355e3-ed7f-4bdd-8efe-ad432f522b5a` | `2026-11-20` | Timing sim; no claim link |
| 12 | `quandela` | `sim:belenos` | Simulator timing | `qd-bdsc-timing-sim-belenos-slot3-p2` | `0c0e22c7-7182-4d08-8b81-6a3e4e049c29` | `2026-11-20` | Timing sim; no claim link |
| 13 | `quandela` | `sim:belenos` | Simulator timing | `qd-bdsc-timing-sim-belenos-slot4-p1` | `f141e80d-64b6-4a75-a81e-db41a587fe2e` | `2026-11-20` | Timing sim; no claim link |
| 14 | `quandela` | `qpu:belenos` | **Hardware run (analyzed; missing claim link)** | `qd-belenos-job16-replay` | `a3eb02eb-26e4-4ffc-af3c-b64ea9631b6b` | `2026-11-28` | **Analyzed** at `docs/design/belenos-job16-replay-case.md#findings-run-of-2026-11-28` (preregistered reading `neither`); **missing `research_state.json` claim link** |

#### Part B — Separate 2026-11-24 Quantum Inspire capability probes (`3` acquisitions, `8` jobs)

Kept separate from Part A and from the campaign runs in Part C; surfaced once `usage.json`, unscoped job IDs, and
reused input `.cq` hashes (such as `ry-x-baseline.cq` on job `1757907`) were excluded:

| Acquisition ID | Backend | Category | Jobs | Retained review / status |
|---|---|---|---:|---|
| `qi-provider-probe-qx-2026-11-24t0710` | `QXsinglenodesimulator` | Emulator capability probe | 3 (`1757903` failed, `1757904`–`1757905` completed) | Retention review `docs/archive/reviews/retain-qi-probes-2026-11-24/README.md`; no claim link |
| `qi-provider-probe-rydberg-2026-11-24t0710` | `Rydberg` | 9-qubit Ry emulator probe | 2 (`1757906`–`1757907` completed) | Retention review `docs/archive/reviews/retain-qi-probes-2026-11-24/README.md`; no claim link |
| `qi-provider-probe-tuna-17-2026-11-24t0710` | `tuna_17` | Hardware capability probe (separate) | 3 (`1757985`–`1757987` completed, 256 shots each) | Tiny capability probes (`tuna-idle.cq`, `tuna-gate-cover.cq`, `tuna-x-q11.cq`); no separate analysis file or claim |

#### Part C — Unclaimed Quantum Inspire campaign families unmasked by removing input-hash joins (`32` acquisitions, `91` jobs)

Previously masked in `v1`/`v2` by reused `cases_sha256` / `.cq` input hashes; all three families match
`scripts/research_state.py --check`'s unclaimed-acquisition list and already hold alternate analysis/design files:

| Campaign family | Backend | Acquisitions | Jobs | Existing alternate analysis / design files (missing claim links) |
|---|---|---:|---:|---|
| `qi-pathion-null-rotation-scan-tuna-17-2026-11-15t001929-batch-{00..20}` | `tuna_17` | 21 | 52 | **Analyzed** at `results/quantum_inspire/pathion_null_rotation_scan_tuna_17_phase_refit.json`, `docs/evidence/qi-null-rotation-scan-line-phase/line_scan.json`, and `docs/notes/quantum_inspire/tuna17-null-rotation-scan-*.md` |
| `qi-pathion-null-rotation-scan-qx-2026-11-15t001929-batch-{00..03}` | `QXsinglenodesimulator` | 4 | 10 | Emulator twin of the null-rotation scan above |
| `qi-pathion-one-cz-null-bracketed-qx-2026-11-15t184810-batch-{00..03}` | `QXsinglenodesimulator` | 4 | 20 | **Analyzed** at `results/quantum_inspire/pathion_one_cz_null_bracketed_qx_local_counts.json` and `docs/design/bracketed-executed-order-analysis.md` |
| `qi-replicated-q11-tuna-17-2026-11-24t{0630,0700,0850}-rep-00` | `tuna_17` | 3 | 9 | Documented in `docs/design/tuna17-matched-response-replicated.md` and `docs/archive/reviews/retain-qi-probes-2026-11-24/README.md` |

### Claim-link disposition after the Part A and Part C review [E][I]

`scripts/research_state.py --check` exits 0 and reports **31** unclaimed acquisitions (`iqm: 6`, `quandela: 19`,
`quantum_inspire: 6`) against the 60 above. Three claims in `docs/state/research_state.json` take 29 Quantum Inspire
acquisitions; each cites its pinned analysis record and a replay gate.

| Provider | Acquisitions | Linked | Claim | Unclaimed (reason) |
|---|---:|---:|---|---|
| `quantum_inspire` null rotation scan, `tuna_17` | 21 | 21 | `qi-tuna17-null-rotation-scan-phase-refit` (exploratory reanalysis) | 0; the preregistered series label stays `unresolved_none`, so the claim is exploratory and leaves A5-186 unchanged |
| `quantum_inspire` null rotation scan, QX | 4 | 4 | `qi-pathion-null-rotation-scan-qx-emulator-control` | 0 |
| `quantum_inspire` bracketed 6-CZ null, QX | 4 | 4 | `qi-pathion-one-cz-null-bracketed-qx-emulator-control` | 0 |
| `quantum_inspire` replicated q11, `tuna_17` | 3 | 0 | none | 3: each retains one replicate (`rep-00`) of a series whose verdict needs the stage-1 and stage-2 replicates; no analysis record exists, and the design note's findings come from the local emulator |
| `quantum_inspire` 2026-11-24 probes (Part B) | 3 | 0 | none | 3: capability probes with a retention review and no analysis |
| `iqm` Grover plane run, `garnet` | 1 | 0 | none | 1: the replayed analysis reads the registered departure as "not evaluated" because the reading depends on one mirror pair, so the primary decision is inconclusive; the fits (rotation `eps` -0.00305 +- 0.00256 per iteration, `rotation_adequate` false) stay in `results/iqm/grover_plane_mirrored_101_analysis.json` |
| `iqm` mocks | 5 | 0 | none | 5: pre-flight mock jobs; `analyze` refuses a mock run by design, and the Grover mock twin follows its hardware run |
| `quandela` Belenos job-16 replay | 1 | 0 | none | 1: the preregistered reading is `neither`, and the findings table lives in the design note without a retained analysis record or replay gate; a claim needs both |
| `quandela` other (simulators, Ascella, off-cone) | 18 | 0 | none | 18: outside this review; Part A rows 7 to 13 are simulator pre-flights |

Scope of this disposition: the 60 acquisitions listed above. Every acquisition left unclaimed lacks an analysis or
carries an inconclusive one, and linking the 29 needed no shot submission. Cases that have not run (the Tuna-17
bracketed series is one) were not examined here.

## Epistemic gates enforced on raw-shot and residual analysis

### Row `A5-242` remains closed as unresolved (`boundary`) [P][E]

`A5-242` (`status: boundary`, updated `2026-12-02`) stays closed as unresolved unless a genuinely new observable
separates the competing mechanisms:

- The merged-diagonal `ibm_kingston` rerun (`results/live/2026-11-28T053047.595383Z`, job `dc56efeq4uuc73a9r0i0`)
  rejected 0 of 16 preregistered tests (minimum nominal `p = 0.037` vs Holm threshold `0.003125`), with control gaps
  indistinguishable from zero (`-0.049 +- 0.044` on `e1 + e26`, `-0.015 +- 0.038` on `e1 + e18`).
- In `docs/evidence/pathion-kernel-map/bit4-idle-phase/fez_scan.json`, a single static coherent idle phase of
  `5 kHz` reproduces the original `2026-11-06` `ibm_fez` sign pattern across all five regions, demonstrating that the
  existing nullity-dependent sign does not distinguish algebra from coherent idle error.

### Tuna-17 50 Hz spectral feature remains strictly exploratory [E][P]

The timing gate in `scripts/a5_qpu_granular_audit.py` strictly separates **acquisition metadata** (such as
`runtime_ms`, durations, or file-level timestamps) from **validated per-shot timing** (a per-shot timestamp series
with at least two valid non-null non-negative or timezone-qualified ISO timestamps that are monotonic non-decreasing
with strictly positive total span, aligned to a shot list of length `>= 2`) or **independently established cadence**
(a finite positive cadence value on `>= 2` shots accompanied by non-placeholder clock/calibration provenance).

Direct inspection of all **557** Tuna-17 hardware raw shot JSON files under `results/quantum_inspire/runs/`
(counting **23,224,976** individual hardware shots; **393** emulator raw files from `QXsinglenodesimulator` and
`Rydberg` are explicitly excluded from the Tuna-17 hardware timing gate so simulator metadata cannot flip the
hardware status) finds:

- `files_with_acquisition_metadata: 0`
- `files_with_validated_per_shot_timing: 0`
- `files_with_verified_cadence: 0`
- `frequency_50hz_status: exploratory_no_validated_per_shot_timing_or_cadence`

Every `raw/*.cq.json` file stores bare bitstring arrays. While raw shot order supports shot-index lag and
cycles-per-shot analysis (`0.019-0.021 cycles/shot` in `results/quantum_inspire/tuna_17_shot_record_line.json`),
converting that lag period to `50.38 +- 3.99 Hz` rests solely on an indirect wait-sweep slope across eleven
`2026-10-17` batches. Without validated per-shot timestamps or independently established cadence, shot order alone
cannot verify a physical 50 Hz signal, and 50 Hz remains strictly exploratory.

## Cross-references

- Status and open theorems: [a5-exceptional-fiber-status.md](a5-exceptional-fiber-status.md)
- Hardware-algebra synthesis: [a5-hardware-algebra-synthesis.md](a5-hardware-algebra-synthesis.md)
- Offline audit producer: [scripts/a5_qpu_granular_audit.py](../../../scripts/a5_qpu_granular_audit.py)
- Burgundy-team review record: [a5-qpu-provenance-audit/README.md](../../archive/reviews/a5-qpu-provenance-audit/README.md)
