# Review of the exact engineering budget record of the Casimir-like wormhole

The change moves the arithmetic record of the
[engineering note](../../../notes/topics/casimir-wormhole-engineering-materials.md) to
`scripts/cataldo_engineering_budget.py` under the record pattern: exact closed forms, decimal strings rounded from
ball enclosures, a self-test with three mutants, two gate rows and the symbolic two-sided integral for general omega
([record README](../../../evidence/cataldo-engineering-budget/README.md)). Its tier is T3: the tier script reads
1451 changed lines and an edit of `ci/gates.json`. The script also reports the first record's bytes as pinned by
sha256; the digest appears in the change's own prediction record and in no other file of this repository or its
sibling repositories. The standing pair read [one brief](brief.md) on head 5f4b0b1e7: `codex` (gpt-6.2-sol, high,
read-only sandbox, connected apps and plugins off) and `agy` (`gemini-4-neon-high`), both limited to reading and to
hand algebra. The `agy` run script ended with its tree-changed status: the branch-tracking entries of two other
branches and the worktree configuration files of those branches were removed from the shared repository
configuration during the run. The work tree status and the head were unchanged and the report was complete; the
rerun that the run script prescribes for that status was not run. Offered further readers, the owner chose the pair
alone. Commit 09ac7beef holds the fixes. The Advisor read both reports, the reconciliation and that commit last. One hosted Codex round then read head c72c6b82b.

## Findings and dispositions

Thirteen ranked findings, eight from codex and five from agy, with the statements both reports make under the
brief's questions, map onto 22 items: 13 fixed, 6 boundaries, 1 refuted, 1 erratum and 1 not adopted. Both reviewers
confirmed by hand the two-sided integral, the cut, `F(3)`, `A(3)`, the gate placement and the equality of all 164
values of the first record; no item moved a value. The hosted round adds one fixed item, so the record holds 23 items,
14 of them fixed.

| # | Finding | Reader | Verdict |
|---|---|---|---|
| 1 | `validate` accepted an allowance halved together with its inverse gap, and a signed cut integral of reversed sign, since it checked inverses and squares alone | codex 1 | Fixed: the allowance, the cavity density and the cavity stress are tied to the energy per area, the cut integral to `-(1 + omega)`, the budget to minus the two-sided integral, and each closed form in `POSITIVE_FORMS` to a positive sign; six forms changed after construction are rejected in the tests. Advisor: holds |
| 2 | The one-plate mutant changed the plate count and never reached the ratio the record writes | agy 1 | Fixed: the ratio of pair mass to allowance and the net-negative gap are forms that `validate` ties to the pair mass, and the self-test requires the halved ratio and the doubled gap cube. A change inside the writer's unit conversions stays outside `validate`; the literal strings and the byte replay guard it. Advisor: holds |
| 3 | The monomial test accepted expressions outside its contract: equal sums after cancellation, symbolic exponents, zero, symbols without the positive assumption | codex 2, agy 3 | Fixed: `same` compares the maps of both operands, and `exponents` refuses each of those expressions. No comparison of the reviewed head returned a wrong verdict. Advisor: holds |
| 4 | The quadrature test established overlap of two enclosures and dropped the imaginary part | codex 3 | Fixed: the hull of the quadrature enclosure and the closed-form ball bounds their difference below 1e-60, the imaginary part must hold zero, and both factors follow from antiderivatives, the one of `A(3)` through the polynomial identity `p'(4 - t^2) - t p + 4 = t^2 (4 - t^2)^2` with `p = -t^5/6 + 7 t^3/6 - t`. Advisor: holds; rederived the identity, `p(0) = p(1) = 0` and the value `4 pi/(9 sqrt(3))` |
| 5 | The shifted-value test passed the shifted affine factor to the proper-volume integrand | agy 4 | Fixed: each integrand is tested against its own factor shifted by 1e-50. Advisor: holds |
| 6 | Repeated quadratures in the unmarked tests may pass the 3 s rule of the `audit` marker (hypothesis) | agy 4 | Refuted by measurement: the 21 tests take 2.9 s together, the slowest call 0.18 s. Advisor: holds |
| 7 | The record gave the general-omega formulas without their domain; the README's cut row lacked 0 < omega < 1; the note's infimum named no normalization | codex 4, agy 5 | Fixed: the record carries a scope block, and `validate` derives `b'(r0) = -1/omega` and solves both domains for omega; the README rows and item E4 of the note state them. Advisor: holds; rederived both domains |
| 8 | The record's bytes and the checks that admit them have different dependencies | codex 5 | Fixed: the README states that the admitting checks read IEEE doubles and two adaptive quadratures, so a library release can fail a check and cannot change an admitted byte. The record stays float-free under `ci/runner_image_records.py`. Advisor: holds |
| 9 | The growth-table pattern admitted a newline inside a cell and a duplicated row | codex 6, agy 5 | Fixed: a line reader requires exactly one row of four cells per closure. Advisor: holds |
| 10 | `shooting.json` names no omega, so the isotropic tie rests on the stability script | codex 6, agy 5 | Boundary: the retained record keeps its bytes; the README lists the dependency as a limit. Advisor: holds |
| 11 | The prediction calls the two-sided coefficients one-side integrals and gives one rounding format for all leaves | codex 7, agy 2 | Erratum: the prediction keeps its bytes, and the README states both corrections under its outcome table; neither touches a prediction. Advisor: holds |
| 12 | The note repeated the README's outcome and replay commands | codex 7 | Fixed: item E1 and the Replay section of the note link the README. Advisor: holds |
| 13 | The plan step read `todo` and its action names the script's former path | codex 7, agy 5 | Boundary: the step's receipt lands with this record; the action text enters the obligation digest (`obligation` in `scripts/plan_records.py`) and stays. Advisor: holds |
| 14 | A comment restated the assertions beneath it | codex 7 | Fixed: removed. Advisor: holds |
| 15 | Two loops over independent rows bypassed `parallel.py` | codex 8 | Fixed: the throat and cavity rows map through `ordered_map`, which runs them serially below its 64-item threshold. Advisor: holds |
| 16 | The pair areal mass, a derived value, sits among the unverified inputs | agy 5 | Boundary: the key path of the first record stays so that the comparison of its 164 values runs path by path; `validate` ties the value to two sheets. Advisor: holds |
| 17 | The rounding rule sized its first guess through integer-to-string conversion, which Python caps at 4300 digits | agy 5 | Fixed: the guess comes from bit lengths. Advisor: holds |
| 18 | The README's P5 row carried a phrase from before the hosted checks | agy 5 | Fixed: the row names the hosted checks that ran the literal strings. Advisor: holds |
| 19 | Smaller mechanisms: a bounded identity check in place of prime factoring; a typed monomial class in place of SymPy for the numeric rows | codex, agy | Not adopted: the in-place repair agy names as the cheapest alternative is item 3. Advisor: holds |
| 20 | `compared_records` reads a gate's command, so a record replayed by a row of the in-process table escapes the declaration check if its `replays` entry is removed | codex 8 | Boundary: this change declares its record; the blind spot belongs to the gate machinery of `ci/runner_image_records.py` and stands as an open observation for its owner |
| 21 | Requirements of `validate` that hold by construction for forms the producer builds: the shape at the throat and at `r_max`, the recombined product, the inverse substitutions, the cubed gap window; others follow from earlier requirements | codex, agy | Boundary: each states a row of the README and binds a form changed after construction, which the six changed-form tests exercise; the ties to the retained ledger, the retained floats, the quadratures, the antiderivatives and the growth sources carry the independent evidence |
| 22 | A tangential pressure whose sign changes away from the throat passes, since `validate` reads it at the throat | codex | Boundary: the record writes the tangential pressure at the throat alone; the radial profile belongs to the exact Einstein-equation checks of `scripts/cataldo_wormhole_bounds.py` |

Advisor findings on the reconciliation and the fix commit, with no defect found in the commit:

- The reconciliation omitted items 20 to 22. **Fixed** in the table above.
- The closed forms of the open remainder of item E4 were attributed to a hand check of the session. **Fixed**: codex
  derived `A(2) = 4/5`, `A(-2) = 4 - pi` and both branches of `F`; agy derived
  `A(omega) = (2/3) 2F1(-omega/2, 1; 5/2; -1/omega)`; the Advisor rederived that form through Euler's integral and
  `A(2) = 4/5`. The note records them as the test of the open remainder; no ball quadrature away from omega = 3 was
  run.
- The README's positivity row read wider than `POSITIVE_FORMS`. **Fixed**: the row names the closed forms.
- The pull-request body described the first head. **Fixed**: rewritten for the final head.
- The sum 15.6 s of gate `core-self-test-09` adds this change's 2.1 s to a base that two rows merged from main
  left at 13.5 s. **Measured** on the merged head, on an x86-64 machine with the repository requirements under
  Python 3.14.10: the 23 rows of group 09 take 5.9 s and the 3 rows of group 08 take 10.0 s, inside their declared
  seconds and their caps of 25 s and 27 s. Under the pinned runtime (Python 3.14.7 holding every pin of
  `requirements.txt` and `ci/requirements-ci.txt`) `ci/run_gates.py` passes both gates on head 53dcbcc58 in 6.5 s and
  10.8 s.
- An unmarked byte-comparison test, suggested by the Advisor before the review, was withdrawn by the Advisor: the
  repository keeps replays of retained records in `ci/gates.json`, and the literal strings with gate
  `core-record-check-08` cover it.

Hosted round, one request, on head c72c6b82b:

| # | Finding | Reader | Verdict |
|---|---|---|---|
| 23 | The regression rows of the general-omega block ran in a serial comprehension, against the rule that every loop over independent items runs through `parallel.py`; the per-omega checks of `validate` likewise | hosted Codex | Fixed in 3175d5199 and 53dcbcc58: the regression rows, the sign of each closed form, the growth time of each retained root, the two tension-limited radii and the two growth-multiplier table reads map through `ordered_map`, serial below its 64-item threshold; the record bytes are unchanged. The loops that remain fold the factors or terms of one expression into one result |

The Advisor, reading commit 3175d5199, found the two tension-limited radii left in the serial shape the finding
names; commit 53dcbcc58 maps them and the table reads.

Conjectures from the reports:

- The cavity that matches a throat's tension matches its density at omega = 3 alone; at general positive omega the
  two gaps differ by the factor `(omega/3)^(1/4)` (both reviewers). It reduces to the equation of state: an ideal
  cavity carries a stress of three times its density, which is the relation that sets omega = 3. The README names
  that reason; no value was added.
- The closed forms of `F(omega)` and `A(omega)` above (both reviewers), with `A` rational at every even omega and
  rising on omega > 0 from 2/3 (agy): recorded in item E4 of the note as the test of its open remainder.
- The proper-volume product falls monotonically toward `1/(2 pi)` on omega > 0 (agy): left out, since `F(omega)`
  away from omega = 3 lies outside the record.
- A reflectivity that rises with the gap lowers the cavity's stress-to-density ratio below 3 and breaks the match at
  omega = 3 (codex, hypothesis): it belongs to item E2 of the note.
- The fourth digit of the slope-closure multiplier needs a finer grid pair or a retained shooting record (both
  reviewers): the README keeps it as a limit.
