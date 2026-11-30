**Verdict**
- PR head `ec5005b43` needs correction before merge. The measurements are real, but the mechanism attribution and two retention guarantees exceed their evidence.
- The tree remained clean. Builds, Python batches, and tests were **not run** under the owner’s host rule.

**Ranked Findings**
1. **High — The readout decides a mechanism after its deciding premise fails. `[proved, measured]`**
   - Rule 2 fails because baseline twin correlation reaches `0.59`, below `0.8`; rules 3–5 therefore remain undecided by `results/live/2026-11-30T012150.797374Z/CASE.md:50`.
   - The final reading nevertheless states that the error *is* coherent and decomposes into a larger idle-window phase plus a smaller gate error at `results/live/2026-11-30T012150.797374Z/CASE-approval.md:45`.
   - Rule 3 also fails to produce a verdict because its required bin-dependence index cannot be judged, as acknowledged at `results/live/2026-11-30T012150.797374Z/CASE-approval.md:36`.
   - Rule 5 cannot identify a gate error: `--twirl` enables both gate and measurement twirling at `gororoba_quantum/live_run.py:6321`. The experiment has neither a twirl-only arm nor separate gate-only and measurement-only arms.
   - “Correlation near 0 because V(y) is then flat” at `results/live/2026-11-30T012150.797374Z/CASE-approval.md:40` conflicts with the reported job-3 `B = 0.118 [0.038, 0.197]` at `results/live/2026-11-30T012150.797374Z/CASE-approval.md:29`.
   - **Defensible reading:** one placement shows a DD-sensitive restoration and a further response to combined gate-plus-measurement twirling. The data are consistent with a dominant idle-sensitive coherent component and a smaller twirl-sensitive residual; they do not identify that residual as a gate error.

2. **High — `samplex_arguments` comparison ignores the argument values. `[proved]`**
   - `scripts/retain_submitted_program.py:88` compares `repr(rebuilt.samplex_arguments)` with `repr(submitted.samplex_arguments)`.
   - Samplomatic 0.21.0 implements that representation using specifications alone at `~/.cache/gororoba-quantum/ci-py3.14.7/lib/python3.14/site-packages/samplomatic/tensor_interface.py:546`; bound arrays are absent.
   - Two programs with different parameter arrays but identical argument specifications therefore pass this check. Claim 5’s generic equality guarantee is false.
   - The present retained runs appear narrower: the DD templates have zero parameters, and the twirled input PUBs appear fully bound. The defect still leaves future parameterized programs unaudited.

3. **High — The offline checker does not bind the manifest or retained Samplex semantics. `[proved]`**
   - `scripts/compare_submitted_circuits.py:97` trusts each file digest stored inside the mutable manifest itself.
   - The offline row binds only `submitted-isa.qpy` and its QPY item digests at `scripts/compare_submitted_circuits.py:283`.
   - It ignores manifest `method`, `policy`, runtime versions, job shots, item parameter counts, `template_qpy_sha256`, and the exact rebuild-check key set. It never reconstructs or compares `submitted-samplex.json.gz`.
   - The retention audit also omits all three submitted-program files from `source_files`; see `results/live/qpu-job-retention-audit.json:2885`.
   - A coordinated change to `submitted-samplex.json.gz` plus its digest in `submitted-program.json` passes. Changes to ignored manifest fields pass directly. Claim 6’s “changed manifest fails” guarantee is false.
   - `tests/scripts/test_compare_submitted_circuits.py:293` mutates the template without updating its self-digest; it does not test coordinated rebinding.

4. **Medium — Twirled register validation is correct, but the audit undercounts submitted shots by 32. `[proved, measured]`**
   - `expected_register_shots` correctly requires `512 × 32 = 16,384` at `scripts/reconcile_qpu_inventory.py:545`, and every raw register reports `16,384`, for example `results/live/2026-11-30T014308.566921Z/raw/dc6da0ds2omc738hsga0/pub_00.json:16403`.
   - The audit row still computes `pub_count × shots_per_pub` at `scripts/reconcile_qpu_inventory.py:692`.
   - It records `5,632` at `results/live/qpu-job-retention-audit.json:2906`; the collection records the physical `180,224` at `results/live/2026-11-30T014308.566921Z/collect.json:15`.
   - Claim 4’s register denominator holds. The audit’s per-job and aggregate `submitted_pub_shots` fields do not.

5. **Medium — The preregistered index is signed and singular at the observed baseline. `[proved]`**
   - `B` divides nonnegative absolute differences by signed `V_out` at `results/live/2026-11-30T012150.797374Z/CASE.md:44`.
   - Baseline replicas have near-zero or sign-changing pair-B visibility, producing a nominal “index” interval of `[-1.45, 1.57]`.
   - A nonnegative index requires `|V_out|` and a preregistered pair-B visibility floor. The present definition made the deciding criterion unusable.

6. **Medium — The earlier mechanism record overstates twin agreement and remains stale. `[measured]`**
   - `results/live/2026-11-29T183039.871579Z/CASE-approval.md:62` claims correlations from `0.77` to `0.99`, with only two below `0.85`.
   - The retained analysis reports nonvoid Marrakesh correlations `0.501`, `0.354`, and `0.680` at `docs/archive/reviews/pathion-complex-kernel-map/deep-dive/tier1-retained.txt:26`.
   - `docs/archive/reviews/pathion-complex-kernel-map/deep-dive/README.md:7` repeats the incorrect range, while `docs/archive/reviews/pathion-complex-kernel-map/deep-dive/README.md:15` still lists the now-completed Tier-2 device test as open.

**Claim Disposition**
- **Claim 1 — proved conditionally.** The class sizes follow from the 16 XOR pairs and nullities 12/4 at `gororoba_quantum/pathion_kernel_map.py:3` and `gororoba_quantum/pathion_complex_kernel_map.py:14`. Direct summation gives both stated identities.
- **Claim 2 — measured.** The pooled contrasts reproduce `9.75/9.79`, `12.04/12.00`, `12.05/12.11`, and `0.075→0.023→0.007`. The stored `c(e_1+e_3)` intervals explicitly use Student t.
- **Claim 3 — falsified as written.** The rule-by-rule paragraph reports rather than decides, but the final reading issues the stronger verdict the failed premise withholds.
- **Claim 4 — proved for register lengths.** The adjacent aggregate shot record is defective.
- **Claim 5 — narrowed.** Current items matched their rebuild under the recorded checks, and all checks precede writes at `scripts/retain_submitted_program.py:130`. The argument-value and whole-options guarantees do not hold.
- **Claim 6 — falsified.** Missing manifests fail; coordinated or ignored-field manifest changes can pass.

**Mechanism Conjectures**
- **Class-selective phase `[hypothesis]`:** DD raises the pair-B complex contrast while slightly lowering its real twin, rather than scaling both uniformly. This suggests a phase coupled to `U/L_M/L_A` membership or routed SELECT-target participation. Falsifier: normalized per-bin DD deltas do not cluster by those classes or scheduled idle exposure.
- **Uniformized stochastic contraction `[hypothesis]`:** Twirling lowers total visibility from `0.355` to `0.258` while preserving `N̂_C≈12`. It may convert class-selective coherent bias into more uniform contraction. Falsifier: normalized job-3 class means retain the same baseline ordering and magnitude.
- **Correlation-floor artifact `[hypothesis]`:** Job-3 correlation near zero may reflect correlation becoming noise-dominated after shared structure shrinks, rather than literal flatness. Falsifier: a shot-noise bootstrap predicts correlations well above the observed distribution.

**Cheapest Follow-Up**
- **Zero QPU:** compute per-bin baseline→DD and DD→twirled deltas, normalized by pooled visibility, and regress them against `U/L_M/L_A`, scheduled idle duration, and routed gate participation from the retained submitted programs.
- **Decisive device follow-up:** run fresh, back-to-back `DD only`, `DD + gate twirl only`, and `DD + measurement twirl only` arms on the same placement. Add a fresh baseline if “mostly idle-window” must be quantified under one calibration.

**Compute-Host Checks**
```sh
GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 "$PYTHON" - <<'PY'
import json
runs = [
    ("baseline", "results/live/2026-11-30T013833.990255Z/collect.json"),
    ("dd", "results/live/2026-11-30T014017.250890Z/collect.json"),
    ("dd+twirl", "results/live/2026-11-30T014308.566921Z/collect.json"),
]
for label, path in runs:
    s = json.load(open(path))[1]["measured_statistics"]["summary"]
    print(label, *(round(x, 2) for x in (
        16*s["ckmap_e1pie26_contrast"]/s["visibility_from_ie26"],
        16*s["ckmap_e1mie26_contrast"]/s["visibility_from_mie26"],
        16*s["ckmap_e1pie3_contrast"]/s["visibility_from_ie3"],
    )), round(s["ckmap_e1pe3_contrast"], 6))
PY
```
Confirming output:
```text
baseline 9.75 9.79 13.83 0.075279
dd 12.04 12.00 15.38 0.02256
dd+twirl 12.05 12.11 15.75 0.007362
```

```sh
GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 "$PYTHON" - <<'PY'
import numpy as np
from samplomatic.tensor_interface import TensorInterface, TensorSpecification
spec = TensorSpecification("parameter_values", (1,), np.dtype("float64"), broadcastable=True)
a = TensorInterface([spec]).bind(parameter_values=np.array([1.0]))
b = TensorInterface([spec]).bind(parameter_values=np.array([2.0]))
print(repr(a) == repr(b), np.array_equal(a["parameter_values"], b["parameter_values"]))
PY
```
Confirming defect output: `True False`.

```sh
GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 "$PYTHON" -m pytest -q \
  tests/scripts/test_reconcile_twirl_shots.py \
  tests/scripts/test_retain_submitted_program.py \
  tests/scripts/test_compare_submitted_circuits.py \
  tests/scripts/test_retain_run.py
```
Confirming current suite output: `36 passed`; this suite still lacks the two mutation cases above.