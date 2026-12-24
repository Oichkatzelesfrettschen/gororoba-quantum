# Review record: the factoring subdirectory

Branch cd/factoring-subdirectory of gororoba-quantum. Base: the merge base with origin/main. The branch carries a
merge of origin/main, so its own diff is read as `git diff $(git merge-base origin/main HEAD) HEAD`.

## Tier

T3, printed by the workspace tier script. Its reasons on this diff:

- `ci/gates.json` and `ci/reproduction_seeds.json`: a path of proofs, gates, credentials, hosts, providers or agent
  config.
- `gororoba_quantum/factoring/__init__.py`, `factoring/hybrid_shor.py` and the pre-move `hybrid_shor.py`: the diff
  changes lines carrying the word "secret", which the seed-source and credential-free wording uses.
- `docs/design/factoring/hybrid-shor.md`, `notes.md`, `factoring/core.py`, `affine_residual_challenger.py` and
  `correction_circuits.py`: their bytes before the change are pinned by sha256 somewhere in the tree.

The pin condition is resolved, not waived. Each pre-change digest was computed from the merge base and searched across
the repository. Every hit sits in a commit-bound or time-bound record: the closure-window receipts under
`docs/evidence/a5-exceptional-fibers/scratch-runs/` carry `source_commit` with `before_sha256` and `after_sha256` of a
past stage, and the plan-reconciliation inventories carry `observed_at` and `canonical_revision`. No gate names either
directory, so no live pin reads those bytes, and both records stay accurate as history with their bytes untouched.
`docs/VALIDATION.json` is the same case: it records digests at base commit c4e2074f, where the three modules stood at
their pre-move paths, so its keys keep the old spelling.

## Readers

| Reader | Model | Head read | Outcome |
|---|---|---|---|
| agy, the adversarial reader of the pair | gemini-4-neon-low | 5f9afcf5d | 7 findings, every one confirmed at the source |
| opencode, free row | opencode/nemotron-3.5-lightning-free | 9710b94f6 | no finding on all six claims; weak |
| Advisor | the advisor tool | 5f9afcf5d, then the final head | 10 items, 5 of them blocking |
| nvidia-api/auto, the T3 further reader the owner chose | nvidia/nemotron-3-ultra-550b-a55b by the route's own pick | d7ccb71c4, as an embedded diff | no defect in what it read; it declined to clear the claims whose files the brief did not show |

The further reader's first run returned one line, "I'll start by reading the AGENTS.md files as instructed", because the
NVIDIA route carries no file tools. The second run embedded the diff in the brief. The reader opened its report by
naming the truncation of that embedded diff and reviewed only the visible text, which is the correct reading: the
brief carried README.md, ci/gates.json, ci/reproduction_seeds.json and the head of hybrid-shor.md, and it cleared each
of those consistently. It raised one substantive question, whether a sibling bare-name import resolves when the
package is reached through sys.path rather than through the working directory. It does: tests/conftest.py puts
gororoba_quantum on sys.path, under which the 137 selected tests and the 1,694-file type check pass, and every gate
command runs with cwd gororoba_quantum. The failure it describes belongs to running a module as a file path, which
finding A3 removed.

The nemotron report is recorded as weak: it shows no executed check, and it miscounts the re-export list as 21 or 22
names where the file carries 20. It corroborates the six claims and carries none of them alone.

The free Go and Zen rows refused before nemotron answered. `opencode-go/subq-savant-1.4-free#high` and
`opencode/subq-savant-1.4-free#high` report provider.no-route "Model unavailable", and
`nemotron-3.5-lightning-free#high` reports "Variant unavailable", so the launcher ran that row without the variant.

## Findings and dispositions

Session findings, before any reader read the branch:

| Id | Finding | Disposition |
|---|---|---|
| S1 | `git diff --stat origin/main` read 76 files and 38,197 deletions: the branch stood 17 commits behind main, so the command showed main's own commits inverted | Fixed: origin/main merged into the branch; the branch diff is read from the merge base |
| S2 | The seed record of `hybrid_shor`, three `SOURCE_PATHS` tuples, the README module bullet and four command blocks still named the pre-move files | Fixed |

agy findings on 5f9afcf5d:

| Id | Finding | Check | Disposition |
|---|---|---|---|
| A1 | Gate core-070 runs `"$PYTHON" order_finding.py` in `gororoba_quantum`; that file no longer exists | `git grep -n order_finding.py ci/gates.json` | Fixed: `-m factoring.order_finding`; gate core-070 passes in 23.7 s |
| A2 | `scripts/python_call_graph.py` names `order_finding.order_finding_plan` and `hybrid_shor.main` as roots, and the script raises ValueError | `python3 scripts/python_call_graph.py` | Fixed; see below |
| A3 | `docs/design/factoring/hybrid-shor.md` runs the order-finding module as a script path, where `sys.path[0]` is the package directory | `python3 gororoba_quantum/factoring/order_finding.py` raises ModuleNotFoundError | Fixed: the block runs `(cd gororoba_quantum && "$PYTHON" -m factoring.order_finding)` |
| A4 | `README.md` still runs `"$PYTHON" factoring.py` | `git grep -n factoring.py README.md` | Fixed: `-m factoring` |
| A5 | `docs/design/factoring/notes.md` still runs `"$PYTHON" order_finding.py` | `git grep -n order_finding.py docs/design/factoring/notes.md` | Fixed: `-m factoring.order_finding` |
| A6 | The package docstring called arXiv:2505.15917 a "published RSA-2048 resource floor", which `notes.md` denies: "It is the cost of one construction, not a proven lower bound" | Compare the two files | Fixed: the docstring names it the resource estimate, the cost of one construction rather than a proven lower bound |
| A7 | The scope comment of `hybrid-shor.md` was copied from `notes.md` and claims that note's derivation | Compare the first lines of both | Fixed: `hybrid-shor.md` states its own scope and points at `notes.md` |

A2's cause runs deeper than the two root names. `_module_inventory` globbed `gororoba_quantum/*.py` alone, so the three
moved modules left the graph. The first repair keyed the package modules by file stem and the script exited 0, which
proved nothing: a stdout diff against the merge base then showed 42 edges and 24 functions missing, because
`visit_ImportFrom` records an edge target as the dotted module an importer writes. The inventory now keys a module by
that import name: a flat module by its stem, a package module by `factoring.<stem>`, and the package itself by
`factoring`, so an edge through the re-exports resolves to the defining module. It raises on a repeated name. Under
canonical module naming the head's 7,010 edge and root lines are identical to the merge base's, root_union included
(279 functions, 512 edges).

Advisor items, on 5f9afcf5d:

| Id | Item | Disposition |
|---|---|---|
| V1 | The A2 fix is unverified: exit 0 and a discarded stdout test nothing | Confirmed, and it was wrong. The stdout diff is the check now |
| V2 | The failure class behind A2 may have other instances | Swept `ci/`, `scripts/`, `gororoba_quantum/`, `tests/` and `.github/` for non-recursive enumerations of `gororoba_quantum/*.py`; the call graph is the only one |
| V3 | Old names outside the earlier sweeps | Whole-tree `git grep` found two live hits. `docs/state/hypercomplex-libraries/libraries.json` was stale and its `--check` failed, which gate core-630 runs; regenerated from `scripts/hypercomplex_libraries.py`, the diff is one added import root `"factoring": []`, and the check validates 362 distributions. The remaining strings sit under `historical_imported_by`, a record of past importers |
| V4 | The banner is an HTML comment that renders nowhere, "N = 15" understates the package, and the hardware clause rests on nothing read | Confirmed on all three. Both notes now carry visible `**Scope.**` prose below the heading; `hybrid-shor.md` names N = 15 as the executable frontier, the N = 21 cases as planned, synthesized and simulated, and the one submitted QPU job with its record path; the README bullet carries its own scope clause |
| V5 | Run the gates through `ci/run_gates.py`, core-071 included | Done: 6 passed, 1 failed of 7 |
| V6 | Read the repository guide and the rest of the review guide | Done. The guide's "form no installable package" names installability, which holds: nothing installs, `gororoba_quantum/` is still not a package, and `gororoba_quantum/tess/` is the existing subpackage precedent in the same tree. The three modules still run from `gororoba_quantum/`, now as `-m` modules |
| V7 | The record belongs under `docs/archive/reviews/<slug>/` without a pull-request number, and must not carry usage figures | This file |
| V8 | The second reader is weak | Recorded as weak above |
| V9 | The pull-request body is stale | Rewritten on the final head |
| V10 | The further-reader offer, the usage read, and the ended monitor | The offer goes to the owner through the question tool; the hosted round waits on a live usage read |

## Validation on the final head

Build host, interpreter `ci-py3.14.7`.

| Check | Result |
|---|---|
| `sh ci/pr_checks.sh types` | no issues in 1,694 source files |
| `ci/pinned_tool.py ruff check`, gororoba_quantum scripts ci tests | all checks passed |
| `ci/pinned_tool.py ruff format --check`, the changed files | already formatted |
| `scripts/check_markdown_links.py` | every relative link and anchor resolves in 2,382 files |
| `ci/run_gates.py --gates core-003,core-065,core-070,core-071,core-072,core-119,core-630` | 6 passed, 1 failed |
| call-graph stdout against the merge base | identical under canonical module naming, 7,010 lines |
| `pytest -k 'factoring or shor or order_finding or runtime_contract or census or conjugation or affine'` | 137 passed, 2 skipped, 1 failed |

Two failures, both pre-existing, each shown so by running the same command at the merge base:

- Gate core-071 fails because the workspace gororoba-math checkout stands at 617d681d while `ci/gororoba_math.pin`
  names ac1345cd. The merge base fails identically with the same message.
- `tests/gororoba_quantum/test_contract_suites.py::test_contract_unit[runtime_contracts:schema_discrimination]` fails a
  duration budget at 25.45 s against 10 s. The same selection at the merge base fails at 15.92 s on this loaded host.
