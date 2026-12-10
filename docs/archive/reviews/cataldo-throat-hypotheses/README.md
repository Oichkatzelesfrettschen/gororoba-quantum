# Review of the throat hypotheses and the dark-sector MMP record (pull request 1210)

Pull request 1210 adds `scripts/cataldo_throat_hypotheses.py`, its record and prediction under
[docs/evidence/cataldo-throat-hypotheses/](../../../evidence/cataldo-throat-hypotheses/README.md), and the section
"Throat hypotheses, a dark-sector MMP wormhole and antimatter" of
[the reconciliation note](../../../notes/topics/casimir-wormhole-zpe-reconciliation.md). The change is tier T3 (hard
numerics, 772 lines at the first head). The pair ran at high on one brief of ten claims with falsifiers, at head
082d5b3e1: `codex` (gpt-6.2-sol, read-only sandbox) as reviewer and `agy` (`gemini-4-neon-high`) as adversarial
reviewer, both limited to reading and hand arithmetic. The raw reports carry local paths and stay outside the
repository; this record lists each finding.

## Findings and dispositions

1. The Standard-Model window paired the conventional hypercharge coupling with MMP's N_f = 54, which belongs to the
   normalization where the lowest charge is one, so g = g'/6 (codex, agy; MMP Sec. 8, footnote 12). **Fixed in the
   commit that adds this record**: r_e at most 2.3e-26 to 2.6e-26 m and mouths at most 31 to 35 kg, 2.0 times below
   the first values. A self-test regression check reads the Standard-Model window from the production record; it fails
   with the conventional coupling restored (measured) and passes with g'/6. The prediction shared the error; the README
   states it.
2. The note scaled MMP's upper separation q^(5/2) l_P as g_D^(5/2), where Eq. 5.49 drops the couplings (agy).
   **Fixed**: the number and its scaling are gone; the note names the limit as parametric.
3. d_min sits at Omega l = 1, where MMP require Omega l << 1, and the binding energy and crossing time hold for
   d << pi l (codex, agy). **Fixed**: the note and record name d_min as the Omega l = 1 scale and state the regime;
   d_min/(pi l) = 4.2e-8 is recorded.
4. The dark-fermion mass condition: codex asked whether a bare mass inside the throat changes it; agy showed that a
   bare mass enters the transfer phase through the proper path length, whose throat part is of order r_e. **Fixed**:
   the note gives agy's argument as an inference [I].
5. "(d) refuted" needs its channel (codex, agy). **Fixed**: refuted for graviton-mediated pair emission of
   minimally coupled species, with the order-G Kaluza-Klein channel and the enhancement that would reopen it named.
6. Antimatter wording (codex, agy): ALPHA-g's 1e-15 concerns consistency with the simulated -1 g case; the
   8.49-sigma figure is this record's Gaussian quadrature; STAR's count is a production count; Khamehchi's phrase
   sits in the introduction; the quantum-inequality sentence overreached; MMP's negative null energy is not
   confined to wrapping null lines. **Fixed** in the note and the record's field names.
7. Citation versions: Cline, Jeon and Moore read as v4 and Graham and Olum as v2 (codex, agy). **Fixed**.
8. `SOURCES` named `cataldo_wormhole_bounds.shape_b` and `exp_2phi` without calling them (agy). **Fixed**: the
   potential check now differentiates their product at omega = 2, 3 and 5.
9. Derived numbers in the note were absent from the record (agy). **Fixed**: the linear slopes, D - (8/3) ln(1/s),
   the ratio of a femtometer to the Standard-Model throat and the fits are recorded.
10. The free-wave mutant divided by an amplitude that is zero in exact arithmetic, and the self-test asserted no
    outcome window (codex, agy). **Fixed**: the mutant reads the incident amplitude, and the self-test asserts the
    general-l, logarithmic-increment and supernova windows.
11. The undefined tag [M], the rounding "6e-4" for 6.28e-4, and the `exotic-source-hypotheses` step left in todo
    (agy, codex). **Fixed**; the plan receipts close both steps on the final head.
12. Conjectures. Both readers derived the slope rule pi (a_+ + a_-) = 2 pi (omega - 1)/omega for hypothesis (e) and
    the intercept d = 50/9 - (8/3) gamma - (16/3) ln 2 for (f); codex derived J(omega) = 4 2F1(1, 1 - omega/2; 3/2;
    -1/omega). **Tested** after a prediction addendum: the slope held at omega = 2 and 5 (fresh geometries), J held
    at omega = 1 to 5, and c held. The pre-registered free fit missed d by 2.7e-3 (outside 2e-3) because c traded
    against d. A second addendum fixed c on interleaved values of s and d agrees within 1.5e-4; that agreement is a
    re-analysis, since the interleaved points sample the same function and a first-grid value of 0.31973 was in view.
13. A cosmological bound on the dark sector, Delta N_eff from Planck 2018 (codex, agy, arXiv:1807.06209). **Boundary**:
    neither reader reopened the source in the round and MMP fix no thermal history; it stays a lead for a dark-sector
    model, outside this record.
14. A radius and tolerance refinement to qualify the last digits of the omega = 3 rows (codex). **Fixed**: rows at
    half the matching radius at s = 1e-3 and 1e-6 change T by at most 9.1e-12, recorded in `results.json`.
15. The derivation index's class statement omitted the numerical and model evidence (codex). **Fixed** in
    `docs/notes/topics/flagship-derivations.md`.
16. The historical prediction calls r* a state and rounds 4/J^2 = 0.2048944 to 0.204895 (agy). **Boundary**:
    `prediction.md` keeps its committed bytes; the record's rows carry the exact values.

## Advisor

The Advisor read the reconciliation last and found four blocking items, each resolved before the hosted round:

1. The femtometer multipole rows had dropped out of the record in the rebuild. **Fixed**: restored, and a self-test
   check requires them.
2. The first normalization mutant compared two inline expressions and guarded nothing. **Fixed**: the regression
   check of item 1 reads the production record.
3. The pull-request body predated the review. **Fixed**: rewritten to the post-review claims.
4. Findings 14 to 16 lacked dispositions. **Fixed** above.

It also asked that the intercept agreement of finding 12 be labeled a re-analysis, that the gate timings come from a
measurement (6 s of wall time and 42 s of CPU time on a laptop-class workstation; the gates carry 12 s for a
four-core runner), and that run chronology move from the note to the evidence README. Each is applied.

## Hosted round

Codex reviewed head 867a60231 and raised two findings, both fixed:

1. The J(omega) quadratures ran in a serial loop over independent items, where the repository guide requires
   `parallel.py`. **Fixed**: `j_item` maps through `ordered_map`; the record replays byte for byte.
2. The new contracts ran only in the on-demand self-test. **Fixed**: `tests/scripts/test_cataldo_throat_hypotheses.py`
   holds six fast tests; the Standard-Model test fails with the conventional coupling restored (measured).
