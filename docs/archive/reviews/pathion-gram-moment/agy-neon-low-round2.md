# Review: gororoba-quantum PR 1059, round 2 (head `3fd06eeec`)

## Findings ranked by consequence

1. **Incomplete preregistered readout fields and imprecise void-replica summary (`results/live/2026-11-29T063605.864320Z/CASE-approval.md:22,27,29-31`) — measured.**
   - `CASE.md:55-60` preregisters four quantities that `CASE-approval.md` omits:
     - Rule 2 (`CASE-approval.md:29`): omits `ibm_marrakesh` complex vs. real misaligned means.
     - Rule 3 (`CASE-approval.md:30`): omits `implied r = 2 sqrt(null) - 1` for `ibm_marrakesh` (`-0.0053`) and `ibm_kingston` (`-0.0017`), and omits the bound `sqrt(3/2) - 1` (`0.2247`) on all three devices.
     - Rule 4 (`CASE-approval.md:31`): omits `visibility = (aligned - misaligned) / 0.25` for `ibm_marrakesh` (`0.85`).
   - `CASE-approval.md:22` states "(15 of 16 replicas classify every pattern; the void replica none)" and `:27` states "every circuit near 0.22". In `results/live/2026-11-29T164915.521637Z/collect.json` (`[1].measured_statistics.summary_per_replica[11]`), replica 11 has `pattern_misclassified = 8.0` (all 8 aligned patterns fell below `3/8`; all 8 misaligned patterns stayed below `3/8`), `pattern_aligned_mean = 0.2156`, and `pattern_misaligned_mean = 0.1434` (not near `0.22`).

2. **Retention register gap against `AGENTS.md` ("Records") (`docs/state/research_state.json`, PR body Residual risk) — proved.**
   - `AGENTS.md` ("Records") requires a retained run to enter `docs/state/research_state.json` in the change that retains it. The four acquisition rows (`ibm-kingston-pathion-gram-moment` and the three `*-pathion-gram-moment-basis`) are deferred pending issue 1074 on `main`, as the PR body documents. Merge waits on those rows landing or explicit owner waiver.

3. **Minor duplication of `pathion_gram_moment` helpers (`gororoba_quantum/pathion_gram_moment_tower.py:51-53,170-177`) — proved.**
   - `DATA`, `REFERENCE`, `SELECTOR_B`, `SELECTOR_BT`, `WIDTH`, `THRESHOLD`, `law`, and `selectors_zero` are identical in `gororoba_quantum/pathion_gram_moment.py:43-45,137-145` and can be imported directly without altering a byte of the digest-bound `pathion_gram_moment.py`.
   - All other functions (`Block`, `blocks`, `block_matrix`, `left_block`, `aligned`, `select_unitary`, `moment_circuit`, `ideal_moment`, `operand_tag`, `_group`) genuinely generalize `DIM = 32`, `t in {+-1}`, `dtype=float`, and `w.T` to `D in {32, 64, 128}`, `t in {+-1, +-i}`, `dtype=complex`, and `w.conj().T`, so keeping them in `pathion_gram_moment_tower.py` is justified.

## Claim verdicts

1. **16 circuits up to global phase across 416 blocks (`gororoba_quantum/pathion_gram_moment_tower.py:139-167,239-255`) — proved (algebraic), compute check below.**
   - `moment_circuit` depends on `block` only through `W = select_unitary(block)`. `pattern_key` divides `W` by `w[0] = s_i(x) in {+1, -1}`, so two blocks with one key differ by a global phase `+-1` on `W` and `W^*`, leaving `law(circuit)` identical.
   - `W / s_i(x)` is determined by 3 relative signs and `t in {+-1, +-i}`; flipping `t -> -t` flips both `u_1` entries, giving at most `2^3 = 8` real keys and `2^3 = 8` imaginary keys (16 total). `BASIS_SOURCES` has `8*16 + 3*32 + 2*64 + 4*16 = 416` blocks.
   - Compute check: `GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 pytest tests/gororoba_quantum/test_pathion_gram_moment_tower.py -k test_basis_holds_every_distinct_circuit_once` (confirms all 16 patterns are realized, 8 aligned).

2. **`W^*` for `t = +-i` and `N(e_i +- i e_j) = D/2 - N(e_i + e_j)` (`gororoba_quantum/pathion_gram_moment_tower.py:112-117,151-167`) — proved.**
   - `det M = s_i(x) s_i(y) - t^2 s_j(x) s_j(y)`. For `t = +-i`, `t^2 = -1`, so `det M = 0` iff `s_i(x) s_i(y) = -s_j(x) s_j(y)`, the exact complement of `t = +-1` (`s_i(x) s_i(y) = s_j(x) s_j(y)`). Thus `N(e_i +- i e_j) = D/2 - N(e_i + e_j)`.
   - The second selector applies `UnitaryGate(w.conj().T)` (`:164`), yielding `B^* B` on the `|00>` selector branch and `p_2 = tr((B^* B)^2) / 2` (`1/2` aligned, `1/4` misaligned). Replacing `w.conj().T` with `w.T` at `t = +-i` gives `M^T M` with zero diagonal and `p_2 = 0` on aligned blocks, so `test_ideal_laws_match_the_closed_form` (`tests/gororoba_quantum/test_pathion_gram_moment_tower.py:63-67`) would fail immediately.

3. **Derived nullities scoped as weighted pattern census (`gororoba_quantum/pathion_gram_moment_tower.py:29-31`, `CASE.md:20-23`, PR body) — proved.**
   - Module docstring, `CASE.md`, and the PR 1059 body all state explicitly that the basis summary's derived nullities are the measured pattern classification weighted by `cd_core`'s block census, not independent device readings per block.

4. **Readout against preregistered rules (`CASE-approval.md`, `collect.json`) — partially refuted (finding 1).**
   - Every reported mean in `CASE-approval.md` matches `collect.json` (`ibm_fez`: `0.474 / 0.254 / 0.500`; `ibm_marrakesh` excluding replica 11: `0.4597 -> 0.460`, `0.2473 -> 0.247`, `0.4808 -> 0.481`; `ibm_kingston`: `0.471 / 0.249 / 0.491`), and replica 11 (`fm = 0.2213`) is the sole replica leaving `0.5 +- 0.10`.
   - However, `CASE-approval.md` omits required fields of rules 2, 3, and 4 and misstates replica 11's misclassification count and misaligned mean (finding 1).
   - Compute check to verify per-pattern 75% replica rule and complex/real splits on `collect.json`:
     `python3 -c "import json; d=json.load(open('results/live/2026-11-29T164915.521637Z/collect.json'))[1]['measured_statistics']['summary_per_replica']; print(len([r for i,r in enumerate(d) if i!=11 and r['pattern_misclassified']==0]))"` (expected: `15`).

5. **Seed rows and retention registers (`docs/evidence/qrng_seeds/allocations.json`, `results/live/qpu-job-inventory.json`) — proved for seeds/inventory; open for `research_state.json` (finding 2).**
   - `allocations.json` rows for `draw-2026-11-28T081947Z.json` indices `252..257` map each case dry run (`063605`, `063700`, `063741`) to its binding dry run (`164740`, `164838`, `164938`) under `resubmissions` with `envelope: "results/live/2026-11-29T063605.864320Z/CASE.md"`.
   - `qpu-job-inventory.json` records all three basis jobs (`dc65eodhdvas73brvcng`, `dc65f72nj2vs73dmanjg`, `dc65flmq4uuc73ab3qtg`) with settled charges `10 s`, `13 s`, `11 s` matching `CASE-approval.md:12-14`.
   - Compute check: `GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 python3 ci/seed_provenance.py --check && python3 ci/seed_provenance.py --runtime` (expected: exit 0).
