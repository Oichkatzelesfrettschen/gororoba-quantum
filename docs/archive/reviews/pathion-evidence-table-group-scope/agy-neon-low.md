## Review: gororoba-quantum PR 1101 (`3cf7eb530`)

### Ranked findings and defects

1. **Medium — Misleading exclusion heading and docstring (`scripts/pathion_evidence_table_build.py:80,842`, `docs/evidence/pathion-kernel-map/evidence_pivots.md:35`) [proved]**
   - `render_pivots` prints `Pathion directories under results/live without collected results:` (`pathion_evidence_table_build.py:842`), and `ibm_selection`'s docstring says `for each pathion directory without them` (`:80`). The new branch (`:90-93`) appends collected runs of non-table groups (`collected run of a group without a table family (...)`) into the same `excluded` table, so `evidence_pivots.md:35` lists collected runs under a heading that states they lack collected results.
   - Fix: update the heading to `Pathion directories under results/live excluded from the table:` and align `ibm_selection`'s docstring.

2. **Low — `is_table_run` accepts multi-group runs that `find_group` rejects (`gororoba_quantum/pathion_evidence_table.py:93-96,248-254`, `tests/gororoba_quantum/test_pathion_evidence_table.py:354`) [proved]**
   - `is_table_run` returns `True` for any non-empty iterable whose elements are in `IBM_GROUPS`, and `test_table_runs_name_only_groups_with_a_table_family` (`:354`) explicitly asserts `is_table_run(["pathion_kernel_map", "pathion_coset_map"])` is `True`.
   - In `build_rows()` (`pathion_evidence_table_build.py:121`), `pet.find_group(collect)` (`pathion_evidence_table.py:252`) raises `ValueError("expected one group entry, found ...")` if `len(groups) != 1`. Either `is_table_run` should require `len(names) == 1` or `build_rows` should iterate all groups in `collect`.

3. **Low — Empty-group edge case in exclusion message (`scripts/pathion_evidence_table_build.py:90-93`) [proved]**
   - If a submitted, collected run has `groups == []`, `is_table_run([])` is `False` and `:91` formats `outside = ""`, yielding `collected run of a group without a table family ()`.

4. **Low — Rounding boundary fragility in `make_row` (`gororoba_quantum/pathion_evidence_table.py:220-224`) [computed]**
   - `round(value, 12) + 0.0` stabilizes all current ideals: the closest original 13+-decimal ideal to a `5e-13` rounding midpoint in `origin/main:docs/evidence/pathion-kernel-map/evidence_table.csv` is `0.06909830056250524` (`5.24e-15` above `0.0690983005625`, ~70x larger than `1e-15` relative drift). A future ideal within `1e-15` of a `5e-13` midpoint can still flip across hosts.

### Claim verdicts

1. **Family selection removes the crash without dropping table runs (`scripts/pathion_evidence_table_build.py:87-93`, `gororoba_quantum/pathion_evidence_table.py:85-96`) — Confirmed (with Defect 2 caveat) [computed]**
   - On `main`, `all(g.startswith("pathion_") for g in groups)` admitted collected runs of `pathion_wide_coset*`, `pathion_kernel_map_orientation_merged`, `pathion_gram_moment*`, and `pathion_complex_kernel_map`, crashing in `ideal_inputs` (`:259-260`). All 5 retained table-family runs (`evidence_pivots.md:19-23`) remain included.
   - Compute-host verification command:
     ```sh
     GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 "$PYTHON" -B -W error scripts/pathion_evidence_table_build.py --check
     ```
     Confirms if exit code is `0` with no stderr; refutes if it raises `ValueError` or prints `differs from a rebuild`.

2. **Rounding ideals to 12 decimals and normalizing `-0.0` is byte-stable and reading-preserving (`gororoba_quantum/pathion_evidence_table.py:220-224`) — Confirmed for current table [computed]**
   - Downstream checks use `abs(ideal) > 1e-9` (`pathion_evidence_table_build.py:236`), `1e-12` tolerance on 6-decimal `0.999817` (`test_pathion_evidence_table.py:291`), and 0–4 decimal formatting in `evidence_pivots.md`. No current ideal is within `1e-15` of a 12-decimal midpoint.

3. **Regenerated files differ from `main` only in `ideal` and the exclusion list (`docs/evidence/pathion-kernel-map/evidence_table.csv`, `evidence_pivots.md`) — Confirmed [measured]**
   - `awk` comparison against `origin/main`: `rows_old=6238 rows_new=6238 ideal_diff=699 non_ideal=0`. `git diff origin/main...HEAD -- docs/evidence/pathion-kernel-map/evidence_pivots.md` adds only 43 rows to the exclusion table.

4. **New tests fail on `main` and pass with the fix (`tests/gororoba_quantum/test_pathion_evidence_table.py:342-356`) — Confirmed (scope note) [computed]**
   - `test_ideal_drops_the_float_residue_of_the_numeric_stack` fails on `main` (unrounded `ideal` differs at 16th digit); `test_table_runs_name_only_groups_with_a_table_family` fails on `main` (`AttributeError: is_table_run`). Note: neither test exercises `ibm_selection()` directly.
   - Compute-host verification command:
     ```sh
     GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 sh ci/pr_checks.sh tests tests/gororoba_quantum/test_pathion_evidence_table.py
     ```
     Confirms if all tests pass on `HEAD` and the two new tests fail on `origin/main`.

### Should the table instead gain parsers for the later families?

No — keep this PR scoped to `IBM_GROUPS` [hypothesis].
- **Cost:** Each new family (`wide_coset*`, `orientation`, `gram_moment*`, `complex_kernel_map`) requires a factory in `IBM_GROUPS`, key/circuit regexes in `parse_key`/`_block_labels`, fixture cuts, and audit tests, coupling the evidence table to every new experiment schema.
- **Pivot gain:** Only Pivot `a` (summary counts/medians) would gain rows. Pivots `b` (IBM vs Tuna-17 / Ascella), `c` (Ascella sim vs qpu), and `d` (ledger rows `A5-177`..`A5-191`) would gain nothing without new cross-platform runs or ledger checks.
