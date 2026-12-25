# Quandela Cloud

Quandela Cloud serves Quandela's photonic QPUs (Belenos, Ascella) and
photonic simulators through one REST API, https://api.cloud.quandela.com,
and one portal, https://cloud.quandela.com (dashboard, tokens, jobs,
platforms, Jupyter notebooks, Quantum Toolbox, QRNG, Usage Explorer). The
account, hub, community and training sites share one login at
https://account.quandela.com. The repository reaches the cloud through
Perceval, Quandela's SDK, installed as Arch packages, through
`scripts/qd_platform.py` for account reads and through
`scripts/qd_mcp_server.py`, an MCP server this repository owns, since
Quandela publishes none. The live pages stay the authority because they
change; the captures below record what they said when read. Article 10.2 of the
cloud terms forbids reverse engineering of the console, so no script reads the
portal's script files. To read a guide, the terms or the plan again, open its page
in the browser and quote it with the date; the offer record is also public JSON at
`https://api.account.quandela.com/api/public/offer/list`.

| Path | Content |
|---|---|
| `removed-copies.json` | page address, date and sha256 of the 32 guide pages, the cloud terms and privacy policy of 2022 and the offer texts, whose copies left the repository on 2026-12-24 because they came from the portal's script files, and of the legal terms and privacy policy of www.quandela.com, whose copies left on 2026-12-25 because section 7 of those terms forbids reproduction without written authorization or an applicable legal exception (`sha256` is the digest of the removed copy, `html_sha256` that of the page as fetched); read the pages where they are served |
| `perceval/` | the 18 Perceval 1.3 pages on remote computing, providers, the runtime and the noise model (`scripts/capture_qd_docs.py --perceval`) |
| `api/` | the OpenAPI descriptions of the cloud API, its QRNG API and the account API (`--api`) |
| `pypi/` | release metadata and file sha256 of perceval-quandela, exqalibur, perceval-interop and scmver (`--pypi`) |
| `../../evidence/quandela/catalogue.json` | the account snapshot: Explorer platforms, processor records, job limits, token usage (`scripts/qd_platform.py snapshot`) |
| `platform-specifications.md` | each QPU and simulator: modes, photons, inputs, commands, performance figures at the snapshot and live, the chip architecture, the contradictions in the record, the vendor product pages and the Perceval constraint checker |
| [ascella-foundations-and-architecture.md](ascella-foundations-and-architecture.md) | Ascella QPU hardware dissection, foundational axioms of LOQC, quantum dot microcavity source physics, Perceval/exqalibur Python stack, and comprehensive literature catalog |
| [roadmap-2026-03.md](roadmap-2026-03.md) | the March 2026 Quandela roadmap and the Quandela-Welinq interconnect announcement: every networking, interconnect and modular-system statement with its page and target year |
| [platform-surface.md](platform-surface.md) | the field surface the server presents per platform on 2026-11-27, the absent and changed fields against the retained catalogue, the runner paths that depend on them and the one-command watch (`scripts/qd_surface.py`; baseline `../../evidence/quandela/platform-surface-2026-11-27.json`) |
| [perceval-native-integration.md](perceval-native-integration.md) | the Perceval-native tools beside our Belenos code: live-figure noisy simulation, cross-checks of the mesh and the postselected CZ, offline mitigations, unseeded generators |
| `calibration.md` | each QPU's calibration state, the Belenos history from the QPU run records, the gating rules and their enforcement, open items |
| `setup-verification.md` | installed versions, token and MCP configuration, the approval policy, the verification record and what was not run |
| `../../evidence/ascella-associator-predecessor/README.md` | Ascella two-photon octonion associator predecessor-conditioning benchmark (job e13e5ed0): massive non-associative contrast (+1.6127, > 204 sigma), strict physical null control (+0.000136), in situ closure, and fail-closed TOST |

## Installation

Perceval is a system package on the build host, so the repository's Python
3.14 imports it directly and no separate environment exists. The AUR carries
no Perceval package; `~/Github/PKGBUILDs` holds the local recipes, built and
installed with `makepkg -si` in each directory, dependencies first.

| Arch package | Version | Source | Note |
|---|---|---|---|
| python-scmver | 1.10 | PyPI wheel, sha256 786b4e6b...a539 | makedepend: Perceval's setup.py reads its version from the git tag through scmver |
| python-exqalibur | 1.4.2 | PyPI cp314 manylinux x86_64 wheel, sha256 d1cec30b...a4f7 | Quandela's compiled simulation core; binary only, CC BY-NC-ND 4.0, installed unmodified |
| python-perceval-quandela | 1.3.1 | `git+https://github.com/Quandela/Perceval.git#tag=v1.3.1` (commit 64ed82f9) | check() runs 836 tests, the long and rendering marks deselected |
| python-pytest-responses | 0.6.0 | PyPI wheel | checkdepend: activates the `responses` HTTP mock the RPC tests assume |
| python-multipledispatch, python-latexcodec, python-drawsvg | 1.0.0, 3.0.1, 2.4.2 | AUR through `paru` | runtime dependencies |

perceval-quandela 1.3.1 declares `sympy~=1.12`, `numpy>=1.26,<3`,
`scipy~=1.13`, `tabulate~=0.9`, `matplotlib<4`, `exqalibur~=1.4.2`,
`multipledispatch<2`, `drawsvg>=2.0`, `requests<3`, `networkx>=3.1,<4`,
`latexcodec<4`, `platformdirs<5` and `tqdm`, plus `qhub-api>=2,<3` for its
`kipu` extra (`pypi/perceval-quandela.json`). The build host satisfies them
with:

| Arch package | Version | Role |
|---|---|---|
| python-sympy, python-numpy, python-scipy | 1.14.0, 2.5.4, 1.18.1 | symbolic parameters, linear algebra |
| python-tabulate, python-matplotlib, python-networkx | 0.10.0, 3.11.2, 3.7 | display and graph algorithms |
| python-requests, python-platformdirs, python-tqdm | 2.34.2, 4.13.0, 4.70.1 | cloud calls, persistent data directory, progress |
| python-protobuf | 7.36.1 (pkgver 36.1) | exqalibur's serialization runtime |
| python-drawsvg with python-cairosvg, python-cairocffi | 2.4.2, 2.9.1, 1.7.1 | circuit drawing |
| python-mcp, python-pydantic, python-anyio | 1.29.0, 2.13.5, 4.15.1 | the MCP server |

Facts the recipes encode:

- exqalibur's wheel metadata pins `protobuf==7.34.1`; the system's protobuf
  runtime is 7.36.1, the same major version, which runs code generated for
  7.34. Its import and a local SLOS run are the proof.
- Perceval's tests save and chmod `PersistentData`, whose default directory
  is platformdirs' user data directory (`~/.local/share/perceval-quandela`).
  check() sets `XDG_DATA_HOME` inside srcdir, which also isolates
  `test_remote_config_env_var_vs_cache` from proxy state that earlier tests
  persist; run against the user directory, that test fails and the
  directory ends at mode 0777.
- perceval-interop 1.3.0 (Qiskit, myQLM, QuTiP and cQASM converters) is not
  installed: its `qiskit` extra pins `qiskit~=2.1.2`, while the repository
  runs qiskit 2.5.2. Its PyPI record is retained for the day a release
  accepts 2.5.

Acceptance: `"$PYTHON" -c "import perceval as pcvl; print(pcvl.__version__)"`
prints 1.3.1, and a Hong-Ou-Mandel run on `pcvl.Processor("SLOS", pcvl.BS())`
with input `|1,1>` gives probability 0.5 on each of `|2,0>` and `|0,2>`.

## Credential

Every API call carries a job token as `Authorization: Bearer TOKEN`
(`api/cloud-openapi.json`, `securitySchemes.BearerAuth`). A job token is
created on the portal's Tokens page with a name, a duration and per-platform
permissions; a call on a platform the token does not grant raises an
exception ([guide](https://cloud.quandela.com/webide/guide/user-guide/03-token-and-job-management)). It spends the
account's QPU time, so it is a credential.

The account service runs an OAuth 2.0 authorization endpoint
(`GET https://api.account.quandela.com/oauth/authorize` with `client_id`,
`redirect_uri`, `response_type`, `state`; `POST /oauth/token` with `code`;
`api/account-openapi.json`). It signs users into Quandela's own sites and
takes no scope, PKCE or device flow, and Quandela publishes no client
registration, so a third-party tool authenticates with a job token. The
browser login itself, including SSO, is that OAuth flow.

The token file is named by path through `QUANDELA_TOKEN_FILE`, so the token enters no MCP
registration, command line, log or record. Perceval code passes it
explicitly, for example
`QuandelaCommunicationLayer(name, token=Path(os.environ["QUANDELA_TOKEN_FILE"]).read_text().strip())`.
Perceval also reads `PCVL_CLOUD_TOKEN` and its persistent configuration;
`RemoteConfig.save()` writes the token in plain text to the Perceval user data directory,
and `RemoteConfig.get_url()` takes the API URL from that file, so the
repository never calls `save()`. The token's location, modes, duration and
permissions are recorded in the private gororoba-infrastructure repository.

A token reaches the job and token routes only. `GET /api/platforms`,
`/api/user` and the offer, notebook and credit routes the portal calls
answer 401 "Invalid token" or 404 to it; they take the portal session.

## Hosts, versions and related projects

| Host | Role |
|---|---|
| https://cloud.quandela.com | portal; `/webide` is the application (dashboard, tokens, jobs, platforms, notebooks, Quantum Toolbox, QRNG, Usage Explorer), `/pricing` the plan page, `/terms-of-service` and `/privacy-policy` the cloud terms |
| https://api.cloud.quandela.com | the cloud API; `/openapi.json` and `/redoc` describe it without a token |
| https://account.quandela.com, https://api.account.quandela.com | the shared login (password, MFA, SSO providers) and its OAuth endpoints for Quandela's own sites |
| https://hub.quandela.com, https://training.quandela.com, https://community.quandela.com | hub, training center and community, behind the same login |
| https://perceval.quandela.net/docs/v1.3/ | Perceval documentation; the portal's `docs.quandela.com` link does not resolve |

Versions at capture: portal bundle "Quandela Cloud v2.5.1", cloud API
v2.10.1-rc1, account API v2.6.0-rc6, platforms reporting perceval-quandela
1.3.0 or 1.3.1 and a minimum client version of 0.10.0 (`catalogue.json`).
`sim:ascella` describes itself as the "Arcturus simulator" and runs the
`mosaiq-arcturus` software; `sim:belenos` runs on OVHcloud computing power.

Related projects, none installed: Perceval also ships Scaleway and Kipu
providers (`perceval.providers.scaleway`, `perceval.providers.kipu`, the
latter needing `qhub-api`); Quandela's GitHub organization publishes
Perceval_Interop (converters), QDMI-Perceval (the Quantum Device Management
Interface) and the Ascella application notebooks; MerLin is Quandela's
photonic machine-learning framework. Quandela publishes no MCP server; the
one third-party repository found (`TonyPansera/merlin-perceval-mcp`, no
stars, no release) serves library documentation and is not used.

## Interfaces

| Interface | Entry | Reach |
|---|---|---|
| REST API | `https://api.cloud.quandela.com/api/...` | jobs (create, status, result, data, cancel, rerun), job availability, token management and usage report, QRNG bytes and integers |
| Perceval | `pcvl.RemoteProcessor` (legacy), `QuandelaCommunicationLayer` with `RemoteComputer` (1.3 runtime) | platform specs, compilation, sampling, probabilities, job groups, error mitigation |
| MCP | `"$QD_PYTHON" -I scripts/qd_mcp_server.py` | the tools below |
| Account reads | `scripts/qd_platform.py snapshot` | the catalogue |
| Portal | https://cloud.quandela.com/webide | tokens, jobs, platforms, notebooks, Quantum Toolbox, QRNG, Usage Explorer, plan |

Routes (`api/cloud-openapi.json`, cloud API v2.10.1-rc1 at capture):

| Route | Use | Perceval 1.3.1 |
|---|---|---|
| `GET /api/platforms/public`, `/api/platforms/public/explorer` | platform list, Explorer platforms with price and limits; no token | not used |
| `GET /api/platforms/{name}/processor` | processor record: specs, constraints, perfs, status | `fetch_platform_details` |
| `GET /api/jobs/availability` | running and queued jobs against the token's limits | `get_job_availability` |
| `POST /api/jobs` | create a job | uses the deprecated `POST /api/job` |
| `GET /api/jobs/{id}/status`, `/result`, `/data` | job state, result, submitted payload | uses the deprecated `/api/job/status/{id}`, `/api/job/result/{id}` |
| `POST /api/jobs/{id}/cancel`, `/rerun` | cancel or rerun | uses the deprecated `/api/job/cancel/{id}`, `/api/job/rerun/{id}` |
| `GET /api/tokens/usage/report` | jobs and usage per token | not used |
| `GET /qt/qrng/bytes`, `/qt/qrng/ints` | quantum random bytes and integers (`api/cloud-qt-openapi.json`); GETs an offer can price per byte, so gated like jobs | not used |

### MCP tools

`scripts/qd_mcp_server.py` runs on the interpreter `QD_PYTHON=${QD_PYTHON:-/usr/bin/python3}`, the system Python that carries
mcp 2.3 (MCPServer), perceval-quandela and exqalibur. It registers as
`quandela`; `-I` keeps the user site and `PYTHONPATH` out, and the server
puts its own directory on `sys.path`. The registration (launcher, environment
and approval settings) is recorded in the private gororoba-infrastructure repository.

Properties of the server that its code and gate hold:

- Every network call goes through `qd_platform.request`, which sends the
  token to `https://api.cloud.quandela.com` only and refuses redirects,
  because urllib's redirect handler copies the Authorization header to the
  redirect target. A 401, 403 or 404 answer names its usual cause.
- Each tool is a coroutine that runs its HTTP call or simulation in a worker
  thread, so a slow call never stalls the event loop that serves the other
  requests.
- The JSON-RPC stream owns a private duplicate of standard output, and
  descriptor 1 points at standard error. exqalibur's console logger, which
  Perceval uses by default, writes warnings to descriptor 1 from C++, so
  without the split any Perceval warning corrupts the protocol stream.
- `qd_simulate_local` takes a unitary as JSON numbers. A serialized Perceval
  circuit is refused by design: `perceval.serialization.deserialize` parses
  parameter expressions with `sympy.S`, which evaluates Python.
- Parameters carry schemas: a platform name matches `(qpu|sim):...`, a job
  id is hexadecimal with dashes, so a path such as `../../api/tokens` fails
  validation before any request.
- The protocol validates JSON types and rejects undeclared arguments before
  the SDK compatibility conversion: `ContractMCP.call_tool` validates each
  call against the advertised schema with jsonschema. Boolean photon counts
  and JSON-string matrices therefore fail at the protocol boundary. The HTTP adapter bounds
  responses to 64 MiB; an oversized or unusable JSON acknowledgment reports an
  unknown outcome, which requires reconciliation before a mutation retry.

| Tool | Parameters | Effect | Claude / Codex approval |
|---|---|---|---|
| `qd_platforms` | none | Explorer platforms with status, seconds per job, credits per shot, daily availability, next maintenance; the public list | allow / approve |
| `qd_platform` | `name`, `include_bulk` | processor record with a `bulk_fields` map (`present`, `empty` or `absent` per serialized chip and HTML documentation, as the server sent them); a default read replaces a present bulk value with `{"stripped": true, "chars": N}` and `include_bulk` keeps the values; a `record_fields` map reports the same three states for the specs fields Perceval reads (`commands`, `available_commands`, `default_mitigations`, `known_mitigations`, `architecture`, `type`) and `record_type` for the top-level `type`; the record is scrubbed of `FORBIDDEN_KEYS` at any depth | allow / approve |
| `qd_availability` | none | the token's job limits and occupancy; an explicitly unknown platform queue count and an offer to open the authenticated dashboard | allow / approve |
| `qd_usage` | none | jobs and usage per token, token ids removed | allow / approve |
| `qd_plan` | `case_dir` (under `results/quandela/`), `platform`, optional `max_credits`, `expected_seconds`, `per_job_credits` | `qd_platform.plan` without the job body: payload version (1 or 2), `mitigations` key and policy, `payload_version_basis`, shot and credit estimates, body sha256; sends, reserves and uploads nothing | allow / approve |
| `qd_job_billing` | `job_id`, optional `per_job_credits` | the job's charge under the measured rule (per-job price plus price per shot times shots) from its job data: `charge_used` and `charge_ceiling`; the cloud reports no per-job charge | allow / approve |
| `qd_job_status` | `job_id` | one status read | allow / approve |
| `qd_job_result` | `job_id`, `include_raw` | the result; string fields truncate at 8000 characters without `include_raw` | allow / approve |
| `qd_simulate_local` | `real`, optional `imag` (a square unitary), `input_photons` (0 or 1 per mode), `backend` (SLOS, Naive) | local output probabilities over at most 24 modes and 1000000 output states, the 256 most probable; no credits | allow / approve |
| `qd_cancel_job` | `job_id` | cancels a job | ask / prompt |

The server submits nothing and exposes no QRNG route. A submission is a
reviewed case run through Perceval, never a tool call. Gate core-502 loads
the server with `mcp` replaced by recorders and requires exactly the tools
of this table, every one read-only except `qd_cancel_job`; it also parses the
server and fails when a tool other than `qd_cancel_job` names `request`, when
any string names a `/qt/` route, or when the server imports a network module
of its own.

`qd_availability.platform_queue` separates the dashboard's pending-job count
from token occupancy. Its `count` stays null and its `status` reads
`requires-dashboard-session`; its action offers to open
https://cloud.quandela.com/webide/ for sign-in and a platform-card read.
The MCP server neither opens a browser automatically nor copies browser
credentials. The [API audit](../../evidence/quandela/input-port-api-audit/README.md#dashboard-queue-and-accounting-boundaries)
records the dashboard route, browser probe and limits of the available count.

## Explorer plan, credits and notebooks

The free Explorer plan (offer record of 2026-11-30) gives 600 QPU seconds a month, shared by
`qpu:belenos` and `qpu:ascella`, and credits no longer pay for jobs. The
[billing guide](../../runbooks/quandela-credit-optimization.md#the-free-plan-in-seconds)
holds the rules, the sources and how many jobs a month fits. The credit figures
below describe jobs up to 2026-11-28.

The [Belenos gauge cases](../../runbooks/quandela-credit-optimization.md#belenos-gauge-cases)
record two December jobs that used 248 s and no credits.

The [22 October token-usage and API audit](../../evidence/provider-api-audit/README.md) distinguishes
free-credit consumption from purchased-credit consumption and from an unavailable remaining balance.
Its Belenos simulator rows consume free credits despite the zero per-shot tariff. The report preserves
the disagreement between public availability and the detailed Belenos calibration status, and leaves
unreadable per-job/notebook offer fees unknown. Historical plan and catalogue observations below retain
their own source dates; they are neither a live balance nor an execution authorization.

The account holds the free Explorer offer. Its plan, monthly allowance and reset, job limits, per-job seconds, earlier credit prices and priority are recorded in the private gororoba-infrastructure repository.

The public offer list answers since at least 2026-12-22 and states a notebook price of 0
per second ([extract](../../evidence/quandela/explorer-offer-2026-12-22.json)). Before that, the
Explorer offer's per-job price, its QRNG price and its notebook price
were not readable here. The portal renders them from the offer record
(`price_per_job`, `price_notebook_per_sec`), which the logged-in session
reads; the public offer list the pricing page calls,
`/api/public/offer/list`, answered 404 on 2026-10-17. A notebook is
therefore metered per running second whenever its offer sets
`price_notebook_per_sec` above zero, and the portal shows "free" otherwise.
The Usage Explorer page showed the credits each job and notebook session
took. The price now reads 0, and a notebook that calls a QPU still spends QPU time, so a
notebook session is spent compute: it waits for the same written case and
approval as a job, and it is stopped as soon as its work ends.

### Simulator billing reality and observed usage

The public catalogue (`catalogue.json`) and platform specifications list 0 base credits
and 0 credits per shot for cloud simulators such as `sim:ascella`. In practice, execution
is not completely unmetered. The token usage report (`/api/tokens/usage/report`) records
that retained `sim:ascella` runs incremented account `free_credits` by exactly 1.0 credit
per completed job (e.g. 2.0 to 3.0 credits across job 00 despite 160,002 requested shots),
rather than drawing fractional credits at the physical shot rate (1e-06 credits/shot) or
billing zero credits. The same report gives `qpu:ascella` 36.6056 free credits across 38
jobs (0.963 per job), so no per-job base of 1.0 plus a shot tariff fits the physical
platform's total either. The precise contractual simulator tariff remains
unresolved for that period; the offer record of 2026-11-30 marks simulators as consuming no time.

## Platforms

`qd_platform.py facts docs/evidence/quandela` renders this table from the
snapshot; gate core-502 holds the marked body here equal to
it:

<!-- quandela-facts:begin -->
| platform | kind | description | modes | photons | photon-source input modes | native commands | detector | max s per job | credits per shot |
|---|---|---|---|---|---|---|---|---|---|
| `qpu:ascella` | qpu | Ascella QPU | 1..12 | 1..6 | 0, 2, 4, 6, 8, 10 | probs, samples, sample_count, entropy | threshold | 300 | 1e-06 |
| `qpu:belenos` | qpu | Belenos QPU | 1..24 | 1..12 | 0, 2, 4, 6, 8, 9, 12, 13, 16, 18, 20, 22 | probs, samples, sample_count, entropy | threshold | 300 | 1e-06 |
| `sim:ascella` | simulator | Arcturus simulator | 1..12 | 1..6 | 0, 2, 4, 6, 8, 10 | probs, samples, sample_count | threshold | 300 | 0 |
| `sim:belenos` | simulator | Belenos simulator | 1..24 | 1..12 | 0, 2, 4, 6, 8, 9, 12, 13, 16, 18, 20, 22 | probs, samples, sample_count, entropy | threshold | 300 | 0 |
| `sim:gpu:medium` | simulator | Clifford on GPU | - | 2..24 | - | samples, sample_count | - | 300 | 0 |
| `sim:gpu:small` | simulator | Clifford on GPU | - | 2..24 | - | probs, samples, sample_count | - | 300 | 0 |
| `sim:sampling` | simulator | Boson sampler simulator with Clifford&Clifford 2017 backend | - | 2..12 | - | probs, samples, sample_count | - | 300 | 0 |
| `sim:slos` | simulator | Simulator with SLOS backend | - | 2..12 | - | probs, samples, sample_count | - | 300 | 0 |

Token job limits (/api/jobs/availability): 1 running, 1 queued, 10 running Quantum Toolbox jobs.

Known error mitigations: CompilationAveraging, DetectorBalancing, DistinguishablePhoton, PhotonRecycling.

Decommissioned at the snapshot: `sim:gpu:medium`.
<!-- quandela-facts:end -->

Reading it: a QPU's photon count equals its count of photon-source input
modes, one photon per source, and the compiler routes a circuit's input
state onto those modes ([guide](https://cloud.quandela.com/webide/guide/user-guide/04-compilation)). The
`sim:belenos` and `sim:ascella` simulators mirror their QPUs' chips and
input modes, so a circuit compiled there replays on the QPU from the
result's `computed_circuit` and `computed_input` without a second
compilation, according to the guide. The measured behavior is narrower: the
service re-transpiled an architecture-form body, and an iterated body
returned different meshes on the QPU than on the simulator
([strategy.md](strategy.md#4-circuits-from-first-principles), sections 2
and 4).
`sim:slos`, `sim:sampling` and `sim:gpu:small` take any interferometer and
accept multi-photon inputs. The detector column reads `threshold`, while
the Belenos documentation states that some detectors are quasi
number-resolving.

Status, performance figures, availability statistics and maintenance live
in `catalogue.json` and change between reads. At the 2026-10-17
snapshot, in commit `bfcfda2`, `qpu:belenos` reported HOM 94.2 %, a 4.94 MHz
clock and a weekly maintenance window, and `qpu:ascella` reported `available`.
The catalogue retrieved 2026-10-20 08:51 UTC reads `qpu:belenos` as
`calibration`, with its chip architecture carried from 2026-10-17. The two live processor reads of 2026-10-20 04:09 UTC are retained
under `docs/evidence/quandela/`, and [platform-specifications.md](platform-specifications.md)
and [calibration.md](calibration.md) cite them and hold the Belenos history. The Belenos
documentation gives the n-photon coincidence rate as
`Clock [MHz] x (Transmittance x Brightness)^n`, which sets how long a
sampling job on n photons runs against the 300 s limit; a case computes it
from a fresh `qd_platform` read.

Platform status on QPUs and simulators is observed as `available`, `running` or
`calibration`. A status of `running` indicates the hardware or simulator
instance is online and actively executing workloads; it is an acceptable and
admissible platform status alongside `available`. When a platform is `running`,
newly submitted jobs enter the provider queue rather than being rejected. The
runner accepts `running` via `--admit-status running` (or `--admit-status
available running`).

## Terms and data

| Item | Rule | Source |
|---|---|---|
| Ownership | the user retains copyright and every other right in submitted Content (circuits and parameters) | terms of 2022, read 2026-10-17 (digest in `removed-copies.json`), 1.3, 11.2 |
| License to Quandela | limited, royalty-free, non-exclusive, to store, reproduce, transmit, adapt and publish Content "in order to provide you with the Services" | 11.3 |
| Retention | Content is stored only to provide the Services and is not retained beyond them; not used to improve the Services | 4.7, 11.4 |
| Privacy policy, cloud | computation data "is not stored permanently and not shared"; raw data and output are stored only to generate the computation | cloud privacy policy, read 2026-10-17 (digest in `removed-copies.json`), 10 |
| Privacy policy, www | computation data stays in the user workspace, is destroyed on account removal, and "Quandela might process the raw data for statistics reason and improvement of the quality of the processing" | website privacy policy, read 2026-10-17 (digest in `removed-copies.json`), 10 |
| Personal data | Content carries no personal data | terms of 2022, read 2026-10-17 (digest in `removed-copies.json`), 7.9 |
| Attribution | no citation or acknowledgement clause in either text | both terms texts |

The table and its article numbers follow the terms "Last Updated: November 1st,
2022", read on 2026-10-17 (digest in `removed-copies.json`). The terms that the signed-in portal
showed on 2026-12-23 carry "Last updated: November 15, 2026"; they change and
renumber articles, those on results and confidentiality among them, and no copy
is retained here. Read the current terms in the portal before relying on a row.
The two privacy texts differ on processing raw data for quality, so an
unpublished method enters a Quandela job only with that use accepted.

## Use in this repository

- Every remote job, on a simulator or a QPU, every QRNG read and every
  notebook session waits for the user's approval of a written case, as an IBM, Quantum
  Inspire or Open Quantum run does: what it measures, why a local Perceval
  simulation cannot answer it, the platform, shots or samples, the expected
  seconds against the 300 s limit, and the expected credits from the
  per-shot price plus any per-job or per-second price the account's offer
  page shows.
- Local Perceval simulation (`qd_simulate_local`, or Perceval in a script)
  spends nothing and needs no approval; a photonic question that a noiseless
  or noise-model simulation answers stays local, and a QPU case states why
  the hardware itself is the question (source distinguishability, loss,
  detector behavior, a chip's calibration).
- Before a case, read `qd_availability` (one running and one queued job) and
  the platform's `status`, and re-snapshot; quote limits and prices from the
  snapshot, never from memory.
- A run directory under `results/quandela/runs/` holds the case
  (`cases.json`, `circuit.json`), the body Perceval built (`job-body.json`),
  `submission.json` (approval, plan, platform record and availability at
  submission, Perceval and exqalibur versions, usage report before),
  `results.json` (scrubbed status and job data, counts, usage report after)
  and `raw/result.json` byte for byte. `gororoba_quantum/qd_records.py`
  is the offline reader of one run directory (`read_run`: receipt binding,
  circuit and body digests, platform admission, terminal status, the raw
  result against the collection and the manifest's budgets); it needs the
  standard library alone. `qd_platform.run_facts` adds the credit charge to
  its facts, and scripts/research_state.py reads every run through it as the
  `quandela` provider.
  The Ascella signed-coherence analyses (`ascella_coherence_repeat.run_record`
  and its callers) read their runs through `read_run` too, so a run enters a
  score only after the shared record rules.
  `load_run` reads a directory's files without judging them and
  `validate_run` applies the rules to the loaded records, so the Belenos
  (bdsc) readouts load every run the same way and validate the retained
  ones, while their self-tests' synthetic runs carry no circuit or raw result.

The token's provider limits and the repository runner's admission rule are
separate. The recorded provider limits allow one running job and one queued
job on the same token. A `running` platform status describes the platform,
while `num_concurrent_jobs` and `num_jobs_in_queue` describe this token. The
limits do not establish whether a particular submission starts immediately,
enters the queue, or is accepted when the queue is already full. Check the
live counters and the provider's response for that submission.

The historical Ascella predecessor cases and other runner cases require both
token counters to be zero. The `current-schema` Ascella predecessor case admits
one running job when a token queue slot remains available; the runner refuses a
full queue or invalid capacity counters. The provider still decides whether the
new job starts or queues. The token lock, reviewed submission binding, cost
ceiling and one-attempt guard also apply. A busy token does not authorize
cancellation of another job.

## Runner

```sh
export QUANDELA_TOKEN_FILE="${QUANDELA_TOKEN_FILE:?set to the token file}"
RUN=results/quandela/runs/$(date -u +%Y-%m-%dT%H%M%SZ)-sim_belenos-box_kite_photonic_single-job-00
mkdir -p "$RUN" && cp results/quandela/cases/box_kite_photonic_single/job-00/*.json "$RUN"/
CASE="--platform sim:belenos --max-credits C --expected-seconds S --per-job-credits P"
"$PYTHON" scripts/qd_platform.py plan "$RUN" $CASE
"$PYTHON" scripts/qd_platform.py submit "$RUN" $CASE --approval "TEXT"
"$PYTHON" scripts/qd_platform.py collect "$RUN"
```

`plan` reads only: it checks the digests, the platform's status and
duration limit, the case's expected seconds against max_duration, the
complete credit ceiling (max_shots times the live price per shot plus the
per-job price the written case states from the portal) against
`--max-credits`, records the processor's performance figures (the g2 the
pair fit fixes), the token's availability and Perceval's
`estimate_required_shots`, and builds the job body through Perceval's
`RemoteComputer.prepare_payload` and communication-layer `send` with the
RPC handler's `create_job` replaced by a recorder. Ordinary files keep `submit.lock` and
`reviewed-acquisition-attempts/` beside the token. A token passed via
`/dev/fd/N` or `/proc/self/fd/N` shares both with the conventional
file in the user-owned, private `~/.config/quandela/` directory.
Provision that directory with mode 0700 before using a descriptor.
Keep the same home and token environment throughout each run. A different host or custom token directory
has independent state. `submit` repeats those
checks under an exclusive lock and writes
`submission-state.json` before the POST to `/api/jobs` (Perceval 1.3.1
still posts to the deprecated `/api/job`), and refuses any directory that
holds a receipt or a checkpoint. `submit` syncs the returned job id into the checkpoint before it writes the
receipt, and `recover` writes a lost receipt from that checkpoint. `collect`
waits for `completed`, `error` or `canceled`, retains a partial result of an
error or canceled job (or records its absence), requires the result's job id
and shots to match the receipt and status, and parses the BSCount string itself: a result is service data,
and `perceval.serialization.deserialize` evaluates parameter expressions.

A case that names `seeded_from` on qpu:belenos plans against the retained catalogue's chip architecture. A live
record with `specs.architecture` keeps the coupler and phase-symbol comparison (a differing blob refuses, and the plan
records `architecture_source` "live"). The service omits the field intermittently, and a record without it admits the
case on the retained architecture: the plan and `submission.json` record `architecture_source` "carried", the
retained catalogue's sha256 (`architecture_catalogue_sha256`), the sha256 of its architecture blob
(`architecture_sha256`) and its observation stamp (`architecture_observed_utc`), and every mesh case (`live_mesh`) still
refuses. A `specs.architecture` that is present and not a non-empty string refuses at plan and collect. Of the other
missing fields, `specs.commands` is restored from a frozen processor record of the same worker versions
(`payload_version_basis`, `retained_commands`), and an absent `perfs` reads as empty at plan. `couplers_differ` compares the whole element sequence (kind,
mode and parameter of every coupler and phase shifter, in order). `collect` re-reads the platform and writes
`couplers_checked` to `results.json`: "live-match" when the live `specs.architecture` equals the retained one,
"live-differ" when it differs (`collect` fails after it retains the raw bytes, and `qd_records.validate_run` refuses
the run), and "unread" when the record omits the field or the retained blob no longer has the planned digest. A
recollection keeps the more severe of the retained and the fresh state and rewrites `results.json` only to escalate
one. The returned result carries a second coupler source: the `computed_circuit` of every entry holds the couplers of
the compilation that ran, and `collect` writes `compiled_couplers_checked` ("match" or "differ" against the planned
architecture whose digest the plan recorded, "unread" without a comparable result); "differ" fails `collect` after the
raw bytes are kept and `qd_records.validate_run` refuses it. `validate_run` also requires the collection's
`architecture_source` to equal the plan's. The job record exposes no coupler field (its `payload` is the sent
computation, which `validate_run` already compares with `job-body.json`). `qd_platform.py runs` prints
`architecture_source`, `couplers_checked` and `compiled_couplers_checked`.

Spaced jobs of an approved case run unattended from a committed schedule
through GitHub Actions, which calls the same plan, submit and collect
([quandela-scheduled-runs.md](../../runbooks/quandela-scheduled-runs.md)).

## Strategy guide

[strategy.md](strategy.md) is the design guide for every Quandela case: its
section 1b is the end-to-end procedure for building, reviewing, submitting
and gating a case, and its other sections cover cost, platform behavior,
native circuits, analysis, compiled-mesh variance and open conjectures on
Belenos, with the run log. Job sizing (iterations, samples and the
per-iteration time of each job shape) lives in
[quandela-credit-optimization.md](../../runbooks/quandela-credit-optimization.md).
Every run updates them in the change that retains the run.

[belenos-capabilities.md](belenos-capabilities.md) lists what a Belenos job can be programmed to do, with each
capability's limit, cost, mitigation behavior (Perceval 1.3.1 source), runner checks and retained run.

## Dark-subspace certificate

[bdsc.md](bdsc.md) specifies the certificate of a four-dimensional
low-response eigenspace aligned with the kernel of L_x, x = (e1 + e10)/sqrt2:
the exact target, the 24-mode measurement, the 160-setting preparation bank,
the confidence construction, the synthetic controls and the qpu:belenos
qualification record, which stops at native compilation (M2).
[bdsc_sources.md](bdsc_sources.md) maps each literature source onto the part
of the certificate it supports.

## Photonic box-kite family

`scripts/qd_box_kite_cases.py` builds every circuit from
`docs/evidence/box_kite_census/census.json` and certifies the one-hot pair
and every witness with `cd_core`. A photon carries the Design B product
x y, x = (e_L + s e_U)/sqrt2 and y = (e_L' + t e_U')/sqrt2. The
contraction V = L_x on span{e_L', e_U'} divided by sqrt2 gives
||V y||^2 = ||x y||^2 / 2, the census `p_selector_zero`. On a two-label row
V = M / 2 with the sign block M = [[g(L,L'), s g(U,U')], [s g(U,L'), g(L,U')]],
and the circuit is its Halmos dilation, exact over Q(sqrt2).

| Term | Meaning |
|---|---|
| dark | one-photon block with p_algebra 0: x y = 0, the photon leaves only through the dilation ports |
| bright | one-photon block with p_algebra 1: ||x y||^2 = 2, the photon never reaches a dilation port |
| half | strut, non-kite or four-label block with p_algebra 1/2 for every sign |
| constructive pair | two photons on an edge block: perm M = +-2, label coincidence 1/4 (indistinguishable) against 1/8 |
| suppressed pair | two photons on a strut or (l, l^8) block: perm M = 0, label coincidence 0 against 1/8 |

The two-photon series turns the box-kite edge/strut split into two-photon
interference: perm M = g(L,L') g(L,U') (1 + p0 p1) and
det M = g(L,L') g(L,U') (1 - p0 p1) for the kite phase products p0 and p1,
so edges (p0 = p1) bunch and struts (p0 != p1) suppress, independent of
s and t. Threshold detectors with `min_detected_photons` 2 keep only
two-click samples, so each pair block preregisters the exact conditional
label fraction f(V) = (V L_ind + (1 - V) L_dist) / (V T_ind + (1 - V) T_dist)
from its `two_click` terms: 1/2 on an edge and 0 on a strut at V = 1, 1/6
and 1/7 at V = 0. Those terms are the g2 = 0 limit of the fit model, Perceval
SLOS under the g2 read at submission with threshold detection, in which V is
the only free parameter, so multiphoton emission (a strut floor of 0.0008 at
g2 = 0.01) stays out of the fitted V. The suppressed blocks fit V, and the
edges are tested against the model's f_edge at that V; a two-mode hom job would read only (0, 1)
coincidences under that filter and carries no V. The census Design B rows reach 14 of the 16 sign matrices; the
other two come from cd_core witness pairs outside those rows, so the family
covers every two-label two-blade product. `scripts/cd_two_blade_blocks.py`
checks that at D = 16, 32 and 64 against the case files, retains the
hypercomplex-engine 0.5.0 table digests (equal to cd_core's), and records
336, 5040 and 52080 signed zero products, equal to the annihilator nullity
sums of `results/hw_estimate/annihilator_strata.json`. A one-hot embedding
of D = 32 needs 34 modes; the family reaches D = 32 through the block it
reduces to.

| Series | Jobs | Photons per job | Samples per job | qpu:belenos shots (Perceval estimate) | qpu:belenos credits for shots |
|---|---|---|---|---|---|
| `box_kite_photonic_single` | 35 | 1 | 10000 | 10000 | 0.01 per job, 0.35 in all |
| `box_kite_photonic_packed` | 6 | 6, 6, 6, 6, 6, 2 | 10000 per block | equal to samples | 0.32 in all |
| `box_kite_photonic_packed_swapped` | 6 | 6, 6, 6, 6, 6, 2 | 10000 per block | equal to samples | 0.32 in all |
| `box_kite_photonic_pairs` | 16 | 2 | 5000 | 347113 | 0.35 per job, 5.6 in all |

The estimates come from `plan` against the live platform on 2026-10-17 and
exclude the offer's per-job price.

The packed series ran on 2026-10-30 as six jobs on `sim:belenos` and the same
six on `qpu:belenos` (60000 samples per job, the last 20000), each written to
its run directory and read by `scripts/qd_box_kite_analysis.py`. The simulator
returns every dark block at a = 0 and every bright block at a = 1; on the chip
the 8 dark blocks read a = 0.005 to 0.050 and the 8 bright blocks 0.863 to
0.994, so the t sign flip that turns a zero product into a bright one moves a
by 0.93 on average, and the 16 half blocks read 0.405 to 0.619 against 1/2.
The jobs ran without a preregistered decision rule; the registry claims
`qd-sim-belenos-packed-blocks-exact` and
`qd-qpu-belenos-packed-dark-bright-contrast` carry the figures and their
boundary. In a packed job each block holds about a sixth of the one-click
samples, so `in_block` there is a share across blocks, not the single-block
routing fidelity the Q1 runs report. Belenos practice the cases follow:

- Every photon enters a connected input mode, so input adaptation adds no
  routing permutation (guide `04-compilation`).
- `min_detected_photons` is the physical post-selection: 1 for one-photon
  blocks, 2 for pairs.
- Single blocks sit on modes 18 to 23 (6 to 23 for the one-hot pair) and
  pairs on modes 8 and 9, whose detectors read dark counts of at most
  2 per second against 19.6 and 38.2 on modes 0 and 5.
- A simulator result carries `computed_circuit` and `computed_input`;
  reusing them makes a QPU job run the compilation the simulator ran. The
  runner retains them in `raw/result.json`; sending them back needs a parser
  for the serialized circuit, written against the first retained result.
- The transpiler fits the whole 24-mode unitary; identity on the idle
  modes is part of what it fits, so the one-hot pair's leakage into the 14
  unreachable labels measures it.

`box_kite_photonic_packed_swapped` separates a packed block's residual a - p
from the modes it sat on. Each job holds the block set of the same-numbered
packed job with every block moved three slots along (modes 12-23, then 0-11),
so block, job neighbors and gate form stay fixed while the modes change. The
half-turn also breaks a confound of the packed layout, where every t = +1 block
sat on an even slot and every t = -1 block on an odd one: after the move each
block keeps its t and takes the other slot parity. The preregistered
`mode_swap` record in each cases.json fixes the statistics, and
`scripts/qd_packed_mode_swap_analysis.py PACKED SWAPPED` evaluates
them: the correlation of the 16 half blocks' residuals with the block
predictor (the packed residual) and with the slot predictor (the other half
blocks' packed residual on the slot a block now occupies), and per block the
two-sample z of a_swapped - a_packed against 4.5. A series is a directory of
`job-NN/` collections or `PLATFORM/FAMILY`, which selects the retained runs
under `results/quandela/runs/` in job order; the registered comparison replays
as `qpu_belenos/box_kite_photonic_packed qpu_belenos/box_kite_photonic_packed_swapped`,
the packed qpu:belenos runs serving as the baseline. A constant residual
vector leaves its correlation undefined and the verdict `undetermined`.

Local Perceval SLOS with the catalogue's source figures (indistinguishability
0.942, g2 0.01) predicts a dark block's algebra fraction 0 and a bright
block's 1 exactly, so a dark detection on the QPU measures the chip's
unitary error, crosstalk or dark counts, never the source. Among two-click
samples the label pair carries 0.4975 of an edge block and 0.0008 of a
strut block at indistinguishability 1, 0.4696 and 0.0104 at 0.942, and
0.1667 and 0.1431 at 0.

## Mesh control

qpu:belenos is one fixed mesh: the processor record's
`specs.architecture` holds 552 calibrated Rx couplers and 574 symbolic
phases (276 MZIs and 22 edge phases), and every compiled circuit carries that
topology with numbers in place of the symbols. The service re-transpiles
every circuit, parameterized or numeric, with exqalibur's CircuitOptimizer
from random starting phases, constraining only the input columns that carry
photons; `compilation_seed` selects the start. `scripts/qd_belenos_mesh.py`
decodes architectures and compiled meshes with a standard-library protobuf
reader and writes `results/quandela/cases/belenos_mesh/`: iterated jobs of
the architecture circuit whose iterations bind all 574 phases and the input
mode, so one job holds every unitary that fits the 300 s per-job limit,
32 iterations of 1500 samples in 221 s on qpu:belenos (job-00 the
error-class diagnostic, job-02 the 84/84 box-kite edges, job-03 to job-06
the 64 seeded random settings of the characterization campaign, job-07
the 84/84 edges at compilation seeds 1 and 2 in 32 iterations, job-08 Q1's
case as one circuit at seed 1, job-09 Q1's case iterated at seeds 0 to 21,
0 and 1, job-10 to job-12 the form-versus-dwell series D1 to D4 with
per-iteration sample budgets, job-13 Q1's case as one circuit at seed 20, job-14 to job-16 the payload-class series: a one-entry
iterator, a single computation and a two-entry iterator at seed 20 and 10000 samples per entry,
`"iterator": true` naming the one-entry form, job-16 extended by 11 blocks of seeds 46667
and 20 that load another mesh before each 29dc6ef8 entry). A new exploratory compilation_seed comes
from the ANU QRNG draws that `scripts/anu_qrng.py` retains under
`docs/evidence/anu_qrng/`. A case names its compilation_seed per
iteration or, for one circuit, in its manifest; the seed selects the
served mesh.
`qd_box_kite_analysis.py` scans every error class (exact heater and coupler
dephasing, heater gain, thermal crosstalk, a demultiplexer misroute with
noise) over its magnitude on the mesh each iteration returned and names a
class only when its pooled deviance and shot-noise TVD pass an absolute fit
test, otherwise "no class fits"; `--static OUT RUN...` fits one shared
heater-offset vector across the runs of one calibration session and declares
static offsets only when they beat the fitted dephasing ensemble on held-out
runs, which takes about 64 random-target settings. The receipt's `t_out` and dark
rates contradict the detected light (modes 12 to 23 read 194 to 400 %), so
`--efficiency OUT RUN...` refits a session with relative per-mode efficiencies
fitted jointly with every class and with the offsets, each run held out.
Off-cone one-click samples come and go on modes 0, 1 and 5 with an origin
the receipt's dark rates do not describe, so `scripts/qd_belenos_cone.py`
reads in_block over the samples inside the source's light cone of each
served mesh and times each
acquisition as samples / (physical_perf x clock);
`docs/evidence/quandela/belenos_light_cone.json` holds that reading of every
Q1-circuit run.
`plan` decodes the live architecture and
refuses a mesh case whose couplers or symbols changed, so a recalibration
means a regenerated case. `docs/evidence/quandela/belenos_leakage_rca.json` holds the
root-cause record of the qpu:belenos bright-block leakage, and
docs/notes/quandela/strategy.md sections 6 to 8 its verdicts, the
transpiler model and the 84/84 mapping.

## Gates

The snapshot and retained-result validators read JSON and Markdown with the
standard library. Circuit-conformance behavioral tests use the Perceval and
exqalibur versions pinned in ci/requirements-ci.txt. Every retained run enters docs/state/research_state.json
under the `quandela` provider in the change that retains it.

Gates `core-record-check-05` (`tests/test_cli_record_checks.py`) (`capture_qd_docs.py --check`), core-502 (`qd_platform.py check docs/evidence/quandela
--agents docs/notes/quandela/README.md`), core-504
(`qd_box_kite_cases.py --check results/quandela/cases`), `core-record-check-05` (`cd_two_blade_blocks.py --check
docs/evidence/box_kite_census/two_blade_blocks.json`), core-508 (`qd_box_kite_analysis.py --check --runs-under
results/quandela/runs` over every retained run whose case schema is a
box-kite or Belenos mesh case, but the qpu:belenos mesh runs, which core-537
replays on the full tier; the BDSC runs belong to the bdsc gates), core-510
(`qd_belenos_mesh.py --check results/quandela/cases`), core-511 (its
`--check-rca` replay of the leakage record), core-515 (full tier, `--self-test-rule`: the decision
rule on synthetic in-family and out-of-family truths), core-513 (full tier, `--self-test-static`: static offsets
are declared on a static truth and on no dephasing, out-of-family or
simulator data) and core-514 (full tier, `--check-static` of the retained
static records within a BLAS-path tolerance), core-534 (full tier,
`--self-test-efficiency`: an efficiency-only truth reads ideal without
offsets, efficiencies plus offsets are declared and recovered), core-535
(full tier, `--check-efficiency` of the session record) and core-536
(`--check-followup`, the preregistered job-02 and repeat readout) and
core-538 (`--check-pair`, the one-circuit form test job-08 and the
32-iteration seed ensemble job-07), core-544 (`--self-test-bridge`, every
preregistered bridge branch on synthetic iterations) and core-540
(`--check-bridge`, the form-mesh bridge job-09), core-541 (`anu_qrng.py`
self-test and the offline check of every retained draw), core-542
(`--self-test-dwell`), core-543 (`--check-dwell`, the D1 to D4 readout),
core-545 (`qd_belenos_cone.py --self-test`, the series readout rules
included), core-546 (its `--check` of
the light-cone reading), core-547 (its `--check-readout` of job-13, the
seeded single job) and core-563 (its `--check-readout-series` of the
payload-class series, job-14 and the extended job-16). The `--self-test` of
`capture_qd_docs.py`, `qd_platform.py` (the runner's stubbed-service contract
included), `qd_box_kite_cases.py`, `cd_two_blade_blocks.py`,
`qd_box_kite_analysis.py` and `qd_belenos_mesh.py` runs in gates `core-self-test-02`, `core-self-test-07`, `core-self-test-08` and `core-self-test-09` (`tests/test_cli_self_tests.py`).
