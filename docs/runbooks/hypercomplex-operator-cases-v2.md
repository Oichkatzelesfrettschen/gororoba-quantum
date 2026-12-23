# Hypercomplex operator cases

The Tuna devices take no new job: transmon hardware runs on IBM or IQM only
([machine routing](../notes/machine-routing.md)). The Quantum Inspire
steps below stay as the record of the retained pilot.

This file succeeds [`hypercomplex-operator-cases.md`](hypercomplex-operator-cases.md) (sha256 `511c275717c29a42492714ac3a5af97a7c3a5d5151bcc9c951c46d2249b97134`), whose bytes stay as the
records that pin them observed. The two differ only in the billing sentence of the Quandela execution paragraph, which here states the
iterated-job charge that `qd_platform.job_billing` applies: 1 credit plus 1e-6 per shot of the smaller of
the shots used and the largest iteration's `max_shots`. A credit figure from the cap is a ceiling.

Run commands from the repository root. Export the intended interpreter and TLS setting:

```sh
export PYTHON="${PYTHON:-python3}"
export GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096
"$PYTHON" scripts/hypercomplex_evidence.py --check docs/evidence/hypercomplex-operators/certificate-diagonal-dephasing-formatted.json
"$PYTHON" scripts/hypercomplex_cases.py --out results/hypercomplex/cases
"$PYTHON" scripts/hypercomplex_campaign.py results/hypercomplex/cases/quantum_inspire/order
```

The last command reads cases and prints a frozen plan; generation and planning submit nothing. Regeneration uses the compiler version recorded in each manifest. A different compiler can produce different bytes; retain a new bundle instead of overwriting an admitted case.

## Quantum Inspire written cases

| Family | Batches | Circuits | Shots per circuit | Modeled execution | Mandatory interbatch pause |
|---|---:|---:|---:|---:|---:|
| Order pilot | 8 | 24 | 16384 | 270.80 s | 840 s |
| Four-site wave and controls | 24 | 72 | 16384 | 812.41 s | 2760 s |
| Fourier inputs and identities | 8 | 24 | 16384 | 270.80 s | 840 s |

The model `2.6+0.00053*shots` estimates each child job at 11.284 s. Queueing, calibration, API latency and collection add wall time. The complete sequence also pauses between families. The live provider limit remains 300 s per circuit and 131072 shots; the plan leaves duration headroom. Empty debit history establishes zero recorded debit for that observation, rather than unlimited credit.

The first approval case descriptively measures Tuna-17 output frequencies for a faithful two-qubit complex order encoding under device noise. The [adversarial preregistration addendum](../design/tuna-order-pilot-adversarial-admission.md) withholds representative equivalence and scientific continuation claims. Ideal simulation cannot measure Tuna readout, crosstalk or drift. Each batch contains two readout references and one science circuit, with one queued hardware batch account-wide. The runner waits until all account hardware jobs finish and the latest finish precedes the next batch by at least 120 s. The rule applies between batches, rather than between children of one approved batch. API hardware classification includes any emulator marked as hardware.

The raw grouped probabilities are primary. Output readout contrast below 0.2 rejects the batch for scientific continuation. Requested and angle-quantized native operators remain distinct. The compiler retains the entire native operator, seed, version and measurement mapping. Stop on partial submission and use the provider runner's read-only reconciliation; repeating submission can duplicate acquisitions.

After the user approves the named plan digest and written case, invoke the existing campaign entry point with `--execute`, `--approval`, `--approved-plan-sha256` and an explicit `--max-wait-seconds`. Approval text records the actual user decision. A nonempty string supplied by an operator is a receipt mechanism, not an independent authorization source.

The generated files live under `results/hypercomplex/cases/quantum_inspire/`. A live acquisition must retain under the provider's canonical `results/quantum_inspire/runs/` tree and enter the usage ledger and research registry together. Copy a complete frozen family to its named acquisition directory, verify the printed plan digest agrees, and execute there. The case filenames and manifests remain unchanged. The case-only tree contains no acquisition.

Execution submits each batch through `qi_platform_leased.submit`, so a hardware batch takes the account's [submit lease](../notes/quantum_inspire/usage.md#submit-lease) first (`QI_SUBMIT_LEASE_COMMAND` names the lease command); a lease refused before any write to the service leaves `preflight-refusal.json`, as every local admission refusal does (below). Execution durably writes `campaign.json`, binding every planned batch manifest without changing the approved plan digest. The provider adapter validates the complete container and enumerates batches with `execution-intent.json`; future planned batches remain distinct from attempted acquisitions. The runner syncs each intent before submission. The submitter syncs `submission-state.json` before its first resource-creating request. A caught local admission refusal receives `preflight-refusal.json`. Expiry after checkpoint creation or initial token refresh records `phase=pre-dispatch-refused` and `resource_requests_dispatched=0` in the checkpoint only when the transport has dispatched zero resource requests. The adapter validates that proof against the manifest and excludes the refused batch from acquisitions. The refused directory remains blocked against repeated submission. Preserve the complete refused directory, copy the original frozen family to a separate named acquisition directory, verify its plan digest, and obtain approval for that separately recorded retry before execution.

An attempted transport request whose response is uncertain retains `phase=creating` and requires read-only reconciliation. A received HTTP 401 for the first `POST /projects` establishes that the request was not applied under [RFC 9110 section 15.5.2](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.5.2). If token refresh consumes the remaining window before retry, the checkpoint records `phase=resource-request-rejected`, one dispatched request, zero applied requests, and its method, path and 401 status. That receipt preserves the attempted request and stays distinct from zero-dispatch proof and `preflight-refusal.json`. The adapter excludes a validated rejection from acquired jobs. Read-only reconciliation reports the known rejection; preserve the directory and obtain separate approval for a newly recorded retry. Remote artifacts without an intent, missing receipts after attempted creation, and inconsistent refusal records fail validation. Raw acquisitions and intent records remain immutable.

The campaign propagates one absolute monotonic deadline into collection. Every job-status, terminal-result, failure-log and paginated transaction request checks that deadline after token refresh and immediately before logical transport dispatch. Poll sleeps consume the remaining interval. The deadline bounds local request initiation; an already dispatched request or server operation can finish afterward. Expiry preserves the acquisition checkpoint for a separate read-only collection and grants no fresh collection interval.

Collect the complete primary wave before producing measured art:

```sh
"$PYTHON" scripts/hypercomplex_campaign.py ACQUISITION_WAVE_DIRECTORY --measured-wave MEASURED_RECORD.json
"$PYTHON" scripts/hypercomplex_evidence.py --render MEASURED_RECORD.json --out NEW_MEASURED_EVIDENCE_DIRECTORY
```

Replace uppercase command arguments with the retained acquisition paths. The collector requires seventeen distinct times, counts, matching submission/circuit digests and raw job identities. The plot shows nominal IID Wilson sensitivity intervals; temporal dependence and calibrated coverage remain separate analyses. Phase is unmeasured.

## Quandela written cases

The [Ascella instrument-readiness and packed-test design](../design/ascella-instrument-readiness-and-packed-tests.md)
records the input-port configuration incident, tested static reproducer, full-output
successor cases, finite capability frontier and the approved five-job Belenos repeat programme.

The fixed single-photon meshes implement complete 4-mode order or 8-mode wave/Fourier operators. Every iteration requests at most 8192 detected samples and 16384 shots, under a 180 s job duration cap. The existing Quandela runner checks the complete operator for this schema. The order, wave and transform jobs contain 8, 24 and 8 iterations respectively.

Use `scripts/qd_platform.py` with the generated `cases.json` through the [Quandela guide](../notes/quandela/README.md). Obtain a fresh estimate for each supported platform before choosing Ascella, Belenos or their cloud simulators. A job bills 1 credit plus 1e-6 per shot used, capped at its largest iteration's shot limit (`qd_platform.job_billing`); where the recorded tariff applies, the cap sets a ceiling of `1+0.000001*16384 = 1.016384` credits per job. Backend tariff, duration charge and remaining account balance require fresh read-only checks. Cloud simulator execution still requires a written case and may carry a per-job charge.

The device question concerns measured photonic mesh conformance, loss and drift. Local SLOS/Naive computation validates synthesis; it cannot measure the cloud device. Preserve raw counts and filtering/loss metadata. Obtain case approval before any provider job, upload or other charged operation, as [AGENTS.md](../../AGENTS.md#hardware-services) requires.

## Frozen approval identities

Quantum Inspire order plan SHA-256: `43e0b67a8aaaa1203eacd5f0be9e4c74ac5f4f55576dc16f96591245864dc8a2`. Maximum native operator approximation error: 0.003996 in spectral norm.

Quantum Inspire wave plan SHA-256: `621bafd5f0f96afc7d1c78330646bd50f9621430770310a2a19583627b9da059`. Maximum native operator approximation error: 0.165745 in spectral norm.

Quantum Inspire transform plan SHA-256: `51ba12723273c0fe564899ecf47d8b94e662c0d426ddc0bb7eaa32358e25920d`. Maximum native operator approximation error: 0.117699 in spectral norm.

These identities bind the generated compilation, rather than authorizing execution. The pilot asks for 24 child jobs and 393216 total shots. Its modeled execution plus seven mandatory pauses is 1110.80448 s, before queue and calibration delay.
