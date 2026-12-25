# Review record: the factoring subdirectory

Branch cd/factoring-subdirectory of gororoba-quantum. Base: the merge base with origin/main. The branch carries a
merge of origin/main, so its own diff is read as `git diff $(git merge-base origin/main HEAD) HEAD`.

## Tier

T3, printed by the workspace tier script on 16ec98473 with the gororoba-infrastructure, gororoba-math and
gororoba-open checkouts given to `--pins`. Its T3 reasons: 1,537 changed lines, where T3 starts at 301; the gate and
provider paths `ci/gates.json`, `ci/pr_checks.sh`, `ci/reproduction_seeds.json`, `ci/seed_provenance.py` and
`gororoba_quantum/live_run.py`; and lines the script reads as touching a secret (the credential-free and seed-source
wording of `hybrid_shor`), a process launch (the git calls of the seed ratchet and the subprocess oracles of the tests)
or deletion (the temporary-file cleanup of the source-closure auditor).

The earlier run without `--pins` also raised a pinned-bytes condition on five files. That condition is resolved by
evidence, over all 32 pre-change paths that the diff held at f5cb24cb1 rather than the five: each path's pre-change sha256 was computed
from the merge base and searched across the repository, uncut. Every hit falls in one of three classes, and no gate's
`replays` list names any of them:

- commit-bound and time-bound evidence records: the closure-window receipts under
  `docs/evidence/a5-exceptional-fibers/scratch-runs/` carry `source_commit` with `before_sha256` and `after_sha256` of
  a past stage, and the plan-reconciliation inventories carry `observed_at` and `canonical_revision`;
- run records: the Kaggle submission records under `results/kaggle/` and the retention captures;
- retained source snapshots named by their own digest: `docs/state/plans/hybrid-shor-architecture.json` cites
  `docs/evidence/plan-reconciliation/sources/f29deeb....txt`, a copy of the design note as it stood when the plan was
  filed, beside the live note whose path this change updates.

`docs/VALIDATION.json` is the same case: it records digests at base commit c4e2074f, where the three modules stood at
their pre-move paths, so its keys keep the old spelling and its bytes are untouched.

## Readers

| Reader | Model | Head read | Outcome |
|---|---|---|---|
| agy, first reader | gemini-helium-medium, the default of `workspace/agy-review.sh` without a tier; the guide names Neon high at T3 | 5f9afcf5d | 7 findings, every one confirmed at the source |
| agy, delta read after the hosted round | gemini-4-neon-high | 7806d9f4d, range 6f5a27bb7..7806d9f4d | 7 findings; see the delta table |
| agy, second delta read | gemini-4-neon-high | 2fff30ea7, commits 127b23fe4, 90a54c4bf, bf036b8c6 and 2fff30ea7 | 11 findings; see the second delta table |
| agy, third delta read | gemini-4-neon-high | c0dab81b4, commits c5dafaab5, 8e699c4de and c0dab81b4 | 9 findings; see the third delta table |
| opencode, free row | opencode/nemotron-3.5-lightning-free | 9710b94f6 | no finding on all six claims; weak |
| Advisor | the advisor tool | 5f9afcf5d, a3c18565b, f5cb24cb1, 034ddf111 and fc07a1246 | 10, 7, 5 and 5 blocking items, every one dispositioned below; the fifth read upholds E1 to E11 and F1 to F9 and leaves the merge to the owner |
| nvidia-api/auto, the T3 further reader the owner chose | the route's own pick, named in its attempts record | d7ccb71c4, as an embedded diff that carried no code | no defect in what it read; it declined to clear the claims whose files the brief did not show |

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

Advisor items, first call on 5f9afcf5d:

| Id | Item | Disposition |
|---|---|---|
| V1 | The A2 fix is unverified: exit 0 and a discarded stdout test nothing | Confirmed, and the fix was wrong. A stdout diff against the merge base showed 42 edges and 24 functions missing. The second repair keys a module by the name an importer writes, and the stdout is now identical to the merge base |
| V2 | The failure class behind A2 may have other instances | Confirmed, and wider than this table first stated: see the hosted-round table. The class is "an import or a manifest entry mapped to one flat file". Besides the call graph it held the seed ratchet (X1), the experiment-source manifest contract, the source-closure audit, the planner's analyzer closure, the Kaggle bundler and the Python 3.13 grammar check; the hosted round found the first two of those last five and an uncut sweep the rest |
| V3 | Old names outside the earlier sweeps | `docs/state/hypercomplex-libraries/libraries.json` was stale and its own `--check` failed, which gate core-630 runs. Regenerated from `scripts/hypercomplex_libraries.py`; the diff is one added import root `"factoring": []`. The remaining strings sit under `historical_imported_by` |
| V4 | The banner is an HTML comment that renders nowhere, "N = 15" understates the package, and the hardware clause rests on nothing read | Confirmed on all three. Both notes carry visible `**Scope.**` prose, `hybrid-shor.md` names the one submitted QPU job with its record path, and the README bullet and the package docstring name N = 15 as the executable frontier beside the simulated N = 21 |
| V5 | Run the gates through `ci/run_gates.py`, core-071 included | Done, and then redone from the diff: see the validation table |
| V6 | Read the repository guide and the rest of the review guide | Done. The guide's "form no installable package" names installability, which holds: nothing installs, `gororoba_quantum/` is still not a package, and `gororoba_quantum/tess/` is the existing subpackage precedent. The guide's "run as scripts from gororoba_quantum/" no longer describes these three, which now run as `-m` modules from that directory; the owner decides whether the guide sentence follows |
| V7 | The record belongs under `docs/archive/reviews/<slug>/` without a pull-request number, and must not carry usage figures | This file |
| V8 | The second reader is weak | Recorded as weak above |
| V9 | The pull-request body is stale | Rewritten on the final head |
| V10 | The further-reader offer, the usage read, and the ended monitor | The owner chose the NVIDIA reader through the question tool; the monitor is re-armed; the hosted round waits on a live usage read |

Advisor items, second call on a3c18565b:

| Id | Item | Disposition |
|---|---|---|
| W1 | `"factoring": []` in the library inventory looks like a misclassification rather than a regained root | Refuted by the file itself: `tess` is an empty-valued import root in the inventory at the merge base, and `factoring` joins it under the same generator rule. `tests/scripts/test_hypercomplex_libraries.py` and `tests/gororoba_quantum/test_hypercomplex_library_maps.py` pass, 68 passed and 15 skipped for absent optional distributions |
| W2 | The V2 sweep showed nothing, cut at 20 lines of `iterdir` noise | Confirmed. The rerun this row first recorded was itself cut at 3,000 characters and missed `qpu_planning.scripts_closure`, `kaggle_run.module_path` and the grammar check. The sweep run after the hosted round wrote every hit to a file and read it whole; see the hosted-round table |
| W3 | The gates were hand-picked | Derived from the diff: every gate whose `cmd` or `replays` names a changed file, which expands to 69 registered cases |
| W4 | Core-071 is not run: a pin mismatch at 0.0 s is an unmet prerequisite | Confirmed. `ci/fetch_gororoba_math.sh` checked the pinned commit ac1345cd into a scratch destination, leaving the shared checkout untouched, and core-071 then passes |
| W5 | The pin claim covers 5 of about 20 files from a listing cut at 12 lines | Redone over all 32 pre-change paths, uncut: see the tier section |
| W6 | Tests: nothing ran after 5f9afcf5d, and the selection misses importers | `pytest --collect-only` ids are identical at the merge base and the head, 11,740 lines each, so no test left collection. `sh ci/pr_checks.sh tests` passes on the affected files |
| W7 | The scope text disagrees with itself on N | Confirmed and fixed: the README bullet and the package docstring now name the simulated N = 21 beside the executable N = 15 |

Advisor items, third call on f5cb24cb1:

| Id | Item | Disposition |
|---|---|---|
| X1 | The full test job and the arm legs never ran; the seed ledger edited with sed was never checked | Confirmed, and it found a real defect. `tests/ci/test_seed_provenance.py::test_reproduction_seeds_only_shrink` fails on this branch: the ledger keys a row by (path, flag, value), so a renamed file reads as five new seeds that must each draw a QRNG value. `base_file_literals` read BASE_REF by the head path alone. It now follows a rename, through a cached `base_renames()` whose diff carries no pathspec, since a pathspec hides the deleted source from the rename detector and loses every pair. `--shrink` passes, `--self-test` rejects its 42 mutations, and the 74 tests of that file pass |
| X3 | Main moved under the branch: 1394 touches ci/gates.json and docs/README.md | Merged; no conflict. Core-003, core-630, the link check and the types check rerun clean on the merged head |
| X4 | 1394 added a docs row for its evidence directory, so this record may need one | Added to `docs/archive/reviews/README.md`, the index that file names, beside the 1394 row |

## Hosted round

The request through `workspace/codex_review_request.sh` ran on 6f5a27bb7 after a live usage read. Its first attempt ended
with "Something went wrong ... An unknown error occurred" and produced no review. The owner chose a retry through the
question tool, and the retry completed on the same head with two P2 findings.

| Id | Finding | Check | Disposition |
|---|---|---|---|
| H1 | `EXPERIMENT_SOURCE_MANIFEST` lists the three moved modules but not `factoring/__init__.py`, whose re-exports `experiments.py` imports, and `_verify_experiment_source_manifest` maps each import to `module.split(".")[0] + ".py"`, so it misses the omission | A test that drops each factoring file from the manifest expects the contract to raise; before the fix it raised for none of the three, so the contract would also have missed `core.py` and `order_finding.py` | Fixed. The manifest gains the initializer and `module_files.py`. The contract resolves imports through `module_files`, which names each file an import runs, initializers and relative imports included. The test passes for all three files |
| H2 | The rename lookup keys a moved file's base literals by its head path while `base_allocated` keys allocations by the old path, so `unaccounted` subtracts nothing and a moved QRNG literal enters the reproduction baseline while its allocation is dropped | A fixture repository moves a file holding one allocated literal into a package and lists the literal in the baseline; before the fix `check_shrink` accepted it | Fixed: `base_allocated` takes the head paths and keys each base allocation by its moved name. The fixture is refused, its unallocated twin is admitted, and the tests of that file pass. The second delta read replaced this mechanism (E1) |

The same mapping, an import or manifest entry reduced to one flat file, appeared in four more places. Each was checked
before the fix:

| Id | Site | Effect before the fix | Disposition |
|---|---|---|---|
| H3 | `results/live/verify_source_closure.py` (`_manifest`) | Refuses every manifest entry below the runner's directory, so it would refuse each run recorded with the package: `--check` with a package entry in its fixture raised "must name sibling Python source files" | Fixed in the successor `results/live/verify_source_closure_v2.py`, since 24 retained `source-closure.json` reports bind the predecessor's bytes by `audit_script_sha256` (4fc425ac); the predecessor keeps those bytes. The successor admits slash-separated module names, refuses absolute, parent and empty segments, lists unmanifested files of each package the manifest draws from, and writes contract `declared-experiment-source-closure-v2`, so it never overwrites a predecessor report. Gate core-112 runs both `--check` forms |
| H4 | `qpu_planning.scripts_closure`, which binds the segmented sweep's analysis into its approval | Six files left the bound closure: `factoring/core.py`, `factoring/hybrid_shor.py`, `factoring/order_finding.py`, `affine_residual.py`, `modular_arithmetic.py` and `target_flip.py` | Fixed: the closure follows imports through `module_files` and keys a package file by its path below the import directory |
| H5 | `scripts/kaggle_run.import_closure`, which builds every Kaggle kernel bundle | 229 of 869 entry closures lost files (three to seven each in a 14-entry sample), so a kernel would fail on an import Python makes | Fixed through `module_files`. The validation table gives the comparison with origin/main. A test compares the bundle with the files Python loads in a subprocess |
| H6 | `tests/ci/test_python313_grammar.py` roots | The Python 3.13 handler check read `gororoba_quantum/*.py` alone, so it skipped the 22 files below it | Fixed: `rglob`. A control in a scratch copy shows the pyproject target `gororoba_quantum/*.py` already covers a nested file, so the formatter keeps those files at 3.13 |

## Delta read

The Advisor's fourth read on 034ddf111 found the hosted-round fixes unread by any reader and the earlier sweep claims
overstated. The delta read on Neon high then read `6f5a27bb7..7806d9f4d` against seven claims and found seven defects.

| Id | Finding | Disposition |
|---|---|---|
| D1, replaced by E1 | `base_allocated` built a dict over head paths, so a raised row left under a moved file's old path, sorting after its new path, overwrote the new key and freed the moved file's allocated draw | Fixed: `moved_baseline` keys each base row and each base allocation by its file's head path, and a path the change moves away holds no literals. `test_a_stale_row_under_the_old_path_frees_no_draw_of_the_moved_file` fails on the earlier code and passes |
| D2, replaced by E1 | `base_renames` cached one map per process while reading the mutable globals `ROOT` and `BASE_REF` | Fixed: the cache is keyed by repository and reference. `test_the_rename_map_follows_the_repository` fails on the earlier code and passes |
| D3, replaced by E1 | The constant-row check keyed base constant rows by the old path, so a move could turn a constant row into value rows | Fixed by the same remap, which `check_shrink` applies to the whole base baseline. `test_a_rename_turns_no_constant_row_into_value_rows` fails on the earlier code and passes |
| D4, replaced by E4 | `module_files` took the first directory with any file, emitted both a package and a module of one name, read a submodule where the initializer binds the name, followed `if TYPE_CHECKING:` imports, resolved nothing for a relative path, and wrapped a relative import above the top package | Fixed: the resolver follows the path finder, a package shadowing a module and the first regular package or module along the directories winning over a namespace directory; a submodule of "from M import NAME" loads only when M's initializer does not bind NAME; the body of `if TYPE_CHECKING:` is skipped; paths resolve; an import above the top package names nothing. Nine layouts are checked against a fresh interpreter's `sys.modules`, and five of them fail on the earlier code |
| D5 | `kaggle_run.import_closure` omitted the package initializers that an import of a package entry runs | Fixed through `module_files.entry_files`; the bundles of `factoring.core` and `tess.paired` now hold every file the interpreter loads. Dynamic `importlib.import_module` calls stay outside the static scan, as on origin/main |
| D6 | `_verify_experiment_source_manifest` reads imports below `gororoba_quantum/` only, so six `scripts/` modules that manifest sources load stay outside the experiment digest | Boundary: the same scope holds on origin/main, and the manifest names files below the runner's directory, so covering `scripts/` changes its format; a follow-up for the owner |
| D7 | The segmented closure gains eight files over 6f5a27bb7, not six, and `analyzer_closure` had no guard against two files sharing a key | Both confirmed. The eight are the six it had lost plus `factoring/__init__.py` and `module_files.py`, two more than origin/main. `analyzer_closure` now raises when two paths share a key |

## Second delta read

The read on 2fff30ea7 took six claims. Claim 5, that each new test fails on the code before its fix, survived. The code
findings E1 to E9 need inputs that no file of the repository holds today; E10 and E11 are errors of this record. The
launcher reported a change of the tree during the run, which was branch-tracking lines of the shared Git configuration
that another worktree wrote; the reviewed files stayed as they were.

| Id | Finding | Disposition |
|---|---|---|
| E1 | A file moved in from an unscanned directory brought its literals as if the baseline had held them | Fixed by a smaller rule: a moved file keeps the baseline rows it had and gains none, and the exemption for literals of the base tree covers files that did not move |
| E2, replaced by F1 | The rename detector can pair a moved consumer of an allocated draw with a deleted file's reproduction row, which freed the draw | Fixed: a moved file's row that lists a value whose allocation the change drops is refused |
| E3 | A swap, a chain, a file left at the old path, a rename below half similarity, a staged move and a second commit in one process are refused although they add no seed | Staged moves and later commits fixed: the diff reads the working tree and nothing is cached. Boundary for the others: the check fails closed, and such a move lands in two changes |
| E4 | A submodule that the package initializer itself imports was dropped as a bound name | Fixed: the resolver no longer predicts which binding shadows a submodule and names the file whenever it exists |
| E5 | A deleted binding, a bare annotation, a subscript name and a binding made after a circular import dropped a submodule | Fixed by the same rule |
| E6 | A star import dropped the submodules that `__all__` loads, and an import one level above the top package named a file | Fixed: a star import names every module directly in the package, and such an import names nothing. Boundary: a module `__getattr__` hook and `importlib.import_module` stay outside a static read |
| E7 | A kernel exclusion matched imported attribute names and could drop the module that holds them | Fixed: it reads module names alone, as on origin/main |
| E8 | The Kaggle bundle inherits E4 to E6 | Fixed with them |
| E9 | The analyzer closure left out the initializers of an entry inside a package, and a relative entry path raised a false key collision | Fixed; the collision guard of D7 also gains a test |
| E10 | The validation table held counts from before the first delta fixes and contradicted the text on two Kaggle closures | Fixed: the table is remeasured. With E4 the two closures keep `cd_core.py` and `hypercomplex_operators.py` |
| E11 | The count of 32 pre-change paths named no commit | Fixed in the tier section |

Each code fix has a test that fails on 2fff30ea7. The closure tests run fourteen layouts in a fresh interpreter and state for
each the files the closure names beyond those Python loads.

The owner approved, through the question tool, a correction of the guide sentence "The modules run as scripts from
gororoba_quantum/"; `README.md` and `ci/layout-and-gates.md` stated the same and change with it.

## Third delta read

The read on c0dab81b4 took five claims. The kernel-exclusion claim survived. F1 to F4 need inputs that no file of the
repository holds today. The hosted `lint` check on the same head failed on the guide sentence, which put two guide chains
over their 32,768-byte limit; every other hosted check passed.

| Id | Finding | Disposition |
|---|---|---|
| F1 | The refusal of E2 compared values, so a draw that another allocation row also lists, or that the change hands to another file, still let the moved consumer into the baseline | Fixed by a simpler rule: a moved file's row that lists any value allocated on the base is refused. The test runs the dropped and the handed-over draw |
| F2 | A symbolic link inside an import directory gives a module the package of its target | Boundary, stated in `module_files.py`: the import directories hold no symbolic link |
| F3 | Nested import directories give a module the package of the outer one | Boundary, stated there: `gororoba_quantum/` and `scripts/` are disjoint |
| F4 | An `__all__` entry with a dot loads a nested module, which a star import does not name | Boundary, stated there: no `__all__` of the repository holds one |
| F5 | The new guide sentence said every packaged module runs as `-m factoring.NAME`; `core` runs through `-m factoring`, and `tess/` holds library modules without an entry point | Fixed: the three texts say that the factoring/ package runs with `-m` |
| F6 | No test covered a second commit in one process, the second half of E3 | Fixed: `test_the_rename_map_follows_a_later_commit` |
| F7 | The record counted 14 move tests, which was the size of a wider test selection | Fixed in the validation table |
| F8 | The record gave 884 files without its rule: the files that exist on both sides, including `kaggle_kernel/` | Fixed in the validation table |
| F9 | D1 to D3 named helpers that a later fix removed | Fixed: each row names its replacement |

## Reads after the merge

The owner asked for two further readers after the merge. Both read merge commit 594cdb518 in a worktree of their own, and
neither found a defect to fix.

| Reader | Model | Outcome |
|---|---|---|
| vibe | zai-glm-5-3 | seven claims, all survive; remarks V1 to V4 |
| grok, first run | grok-4.7, high effort | stopped at its 30-minute limit without a finding |
| grok, second run | grok-4.7, high effort, on the seed ratchet, the source lists and the audit | two claims survive, one in part; remarks G1 to G4 |

| Id | Remark | Disposition |
|---|---|---|
| V1 | No manifest member imports `factoring/hybrid_shor.py`, so the manifest contract cannot notice its omission | Refuted: `runtime_contracts.py` is a member and imports it. With the entry removed, the contract raises "omits runtime_contracts.py's dependency factoring/hybrid_shor.py". The omission test left this file out of its cases and now holds it |
| V2 | `factoring/__main__.py` is optional, since `-m factoring.core` runs the same check | Refuted: under `-W error` that command stops on the runpy warning that the package has already loaded `factoring.core` (F5) |
| V3 | The earlier `scripts_closure` keyed files by base name, so the two package initializers would have shared a key | Upheld, no action: the present closure keys by path, and no closure reached both packages |
| V4 | `from factoring import NAME` no longer reaches the five standard-library names that the flat module imported | Upheld, no action: a search finds no consumer, and the 20 public names resolve |
| G1 | The source-closure audit lists an undeclared file and still reports a match | Boundary, as in the predecessor: both scripts keep unmanifested files as separate observations, and `results/live/README.md` says so. The brief had claimed a refusal |
| G2 | A path with a carriage return enters the rename map as a newline | Boundary: no tracked path holds one, and the case admits a kept row alone, no new value and no freed draw |
| G3 | The Kaggle bundle leaves out six files behind the function-local import of `scripts/quandela_qrng.py` | As designed: `KERNEL_EXCLUDED_IMPORTS` leaves out the lazy import of `qd_platform` in that one file, the other five follow from it, and no bundled file imports a dropped one |
| G4 | In one of 40 seed cases the present rule admits what the rule before the change refused | As intended: the earlier refusal named the renamed sibling file, and both rules leave the unmoved file out |

Beyond the earlier reads, vibe compared the resolver with a fresh interpreter on 347 random layouts that import cleanly and
found no file it omits. Grok ran 40 seed-ratchet cases in small repositories, quoted paths and split files included, and
none admitted a new seed or freed a draw.

## Hosted checks on 034ddf111

The full checks on the head that answered the hosted round failed `tests (scripts)` and both `arm` legs on six tests of
`tests/scripts/test_hypercomplex_libraries.py`: "execution pin coverage differs: qiskit". `docs/state/hypercomplex-libraries/libraries.json`
records every execution pin by file and line together with that file's sha256, and the import block added to
`scripts/kaggle_run.py` moved each of its pins four lines down. Fixed by regenerating the inventory from
`scripts/hypercomplex_libraries.py`: the diff is the four-line shift of 42 pin locations and the file's digest, with
every pin value unchanged, and `--check` validates 362 distributions and every execution pin. The local runs before that
push had covered selected test files, not the whole shard.

## Validation

Build host, interpreter `ci-py3.14.7`, merged with origin/main 2e5af0110. The closure and gate rows were measured on
the code of c0dab81b4; the third delta changes the seed ratchet, its tests and one docstring after it.

| Check | Result |
|---|---|
| Kaggle bundle closures of the 884 files under `gororoba_quantum/`, `scripts/` and `kaggle_kernel/` that both sides hold, and both analyzer closures against origin/main | none loses a file; the Ramsey closure keeps sha256 aacc814e; the segmented closure holds 115 files against 113, the two more being `factoring/__init__.py` and `module_files.py` |
| `ci/seed_provenance.py --shrink`, `--self-test` and `--check` | shrink only against origin/main; 42 mutations rejected; 1,329 literals accounted |
| `tests/gororoba_quantum/test_module_files.py` | 31 passed |
| `tests/ci/test_seed_provenance.py` less its self-test and the eight literal shards | 75 passed; the shards exceed the 10 s budget on this loaded host, so the hosted `tests` check decides them |
| `sh ci/pr_checks.sh types` | no issues in 1,708 source files |
| `scripts/check_markdown_links.py` | every relative link and anchor resolves in 2,415 files |
| Gates core-592 and core-602, the approval-closure contracts | 2 passed |
| Gates core-003, core-065, core-070, core-112, core-119, core-280, core-290 and core-630 | 8 passed |

Measured before the delta fixes, on 034ddf111 or earlier: the 75 registered gate cases that name a changed file (74
passed; core-074--fused_collection failed because the session edited a manifest file between its plan and its collect,
and all 46 cases of core-074 passed on the unchanged tree); the call-graph output against the merge base, identical under
canonical module naming; and `compile_evidence.py --seeds 20261010 --candidate one_clean_cycle`, whose compiled result
matches the merge base at cz=19738 and depth=54427. The full gate suite is not run.

The compile-evidence record's `inputs` map changes more than its keys: `factoring/core.py` keeps digest 59d8bb78, since
the move left its bytes alone, while `factoring/hybrid_shor.py`, `factoring/order_finding.py`, `compile_evidence.py` and
`scripts/python_call_graph.py` carry new digests, because their import lines and the seed-record string changed.

The scope prose names N = 21 as compile-only, the status `hybrid-shor.md` gives it ("keeps `N = 21` at compile-only
status"): synthesized, compiled and checked in ideal simulation, with noise admission pending.
