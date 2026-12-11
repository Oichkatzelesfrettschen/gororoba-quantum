The brief below is the text both reviewers read, with local paths and host references replaced by repository-relative names.

# Brief: engineering and materials note for the omega = 3 Casimir-like wormhole (gororoba-quantum pull request 1228)

Read first: the workspace agent guide, then the sections "Comments, commits and pull-request detail" and "Reviews and merges detail" of the workspace reference, then the repository `AGENTS.md`. Work read-only: change no file except your report (named at the end); never commit, push, stash, submit to a provider or start a cloud resource; spawn no subagents. Run no interpreter, compiler, test or build. Read with ls, cat, rg, git log, git diff and git show only, verify arithmetic by hand from the closed forms, and mark a check you could not complete as "not run".

Material: branch cataldo-engineering-materials, head 017def312, one commit on origin/main 54449c447. Read the change with `git diff origin/main...HEAD` (five files, 419 insertions, 1 deletion):

- docs/notes/topics/casimir-wormhole-engineering-materials.md (the note under review)
- docs/evidence/cataldo-engineering-budget/engineering_budget.py and budget.json (its arithmetic record)
- docs/README.md (one map row)
- docs/state/plans/casimir-like-wormholes.json (one source, one todo step `engineering-materials-budget`)

Sources of truth the note cites: docs/notes/topics/casimir-wormhole-zpe-reconciliation.md (sections "Five discrepancies resolved", "Number ledger for general omega", "Negative energy by mechanism, and the gap ledger", "Radial stability under a declared fluid response"), docs/evidence/cataldo-wormhole/bounds.json, docs/evidence/cataldo-exotic-sources/bounds.json, scripts/cataldo_wormhole_stability.py (docstring lines 1 to 30 and the mode ansatz near line 168), scripts/cataldo_wormhole_ledger.py.

## Claims under review (each is a claim, not a fact; justify or falsify it)

1. Every value tagged [E] in section 1 of the note ("Requirement sheet at r0 = 1e8 m") appears in a retained record or in the reconciliation note with the same digits. Status: computed. Support: docs/evidence/cataldo-wormhole/bounds.json; reconciliation note sections 1, 3, 4, 5 and the stability table. Falsifier: an [E] value absent from the retained records, or one that differs from them.
2. At omega = 3 the throat carries tangential pressure +(5/2)|rho| (4.013e26 Pa at r0 = 1e8 m) and ADM mass c^2 r0/(3 G) (22,574 solar masses). Status: computed from p_t/rho = -5/2 and the identity 1/3 of bounds.json. Falsifier: a sign or factor error against the reconciliation note or the Einstein equations of the family.
3. The throat tension tau(r0) = c^4/(8 pi G r0^2) holds at every omega of the family, the two-sided coordinate null-energy integral is I = -((1 + omega)/omega) (c^4/G) r0 (twice row N3 of the number ledger), and therefore tau I^2 = ((1 + omega)/omega)^2 (c^4/G)^3 / (8 pi): 1/(2 pi) at omega = 1, 2/(9 pi) at omega = 3, 1/(72 pi) at omega = -3/2, above 1/(8 pi) at every omega > 0, and tending to zero as omega tends to -1 from below. Status: hypothesis (an inference from row N3, checked by hand at three omegas). Falsifier: a ledger coefficient that disagrees; an omega > 0 below the floor; a regime of the family (for example 0 < omega < 1, where b(r) vanishes at a finite radius) in which the two-sided coordinate integral to infinity is the wrong budget, so that the statement overreaches.
4. The note's statement "no radius lowers both" and its reading of the 0.58 light-year row (tension at 1.6e11 J/m^3, two-sided budget 4.95e12 solar masses) follow from the closed forms. Status: computed (budget.json, key throat_at_bulk_tension_limit_1.6e11_Pa). Falsifier: an arithmetic error, or a misreading of Visser's atomic limit as quoted in the reconciliation note.
5. The ideal-plate table of section 3.1 and the claim that a plate pair nets negative energy per area only when its areal rest mass stays below pi^2 hbar/(720 c a^3) are correct as stated, including the areal mass convention (pair total against one plate). Status: computed and deduction. Support: budget.json key casimir_gaps and key net_negative_gap_for_pair_areal_mass_1.526e-6_kg_m2_m. Falsifier: a wrong exponent or factor, or a mismatch between the note's wording and what engineering_budget.py computes.
6. A positive-energy member that obeys the dominant energy condition carries tension tau only at energy density tau or more. Status: deduction. Falsifier: a statement of the dominant energy condition under which the bound fails or needs a qualifier the note omits.
7. The growth times 0.6712 and 1.0731 r0/c are in Killing time with lapse 3/4 at the omega = 3 throat; the optical half-circumference of the sphere of radius r is pi (r + r0/3) and is least at the throat; light therefore needs at least (4/3) pi r0/c between antipodal throat points, during which the modes grow by exp(4.189/0.6712) = 513 and exp(4.189/1.0731) = 50. Status: deduction from scripts/cataldo_wormhole_stability.py (e^{2 nu} = (omega r/(omega r + r0))^(omega - 1), modes exp(s t)). Falsifier: a shorter optical path between antipodal throat points, a different time variable in the script, or an arithmetic error.
8. The note's inference from claim 7, "only local, distributed control stays causally possible", is scoped correctly to the two declared closures and to the spherically symmetric mode. Status: hypothesis. Falsifier: an argument the note misses under which the inference fails or is vacuous.
9. Every tag of the note ([E], [X], [I], [U]) matches the class of its value as the note defines the tags, and no sentence claims that a source of the stress tensor exists. Status: claim about the text. Falsifier: a mistagged value, or a sentence that reads as a realizability claim.
10. engineering_budget.py computes what the note says it computes, and its output equals budget.json. Status: measured (byte comparison exit 0 on the compute workstation; ruff 0.17.4, mypy 2.4.1, the Markdown link check and the plan tracker check pass there). Falsifier: a formula in the script that differs from the closed form the note states, or a key of budget.json the note misreads.
11. The change follows the repository's document rules: one home per fact (the note links the reconciliation note where a fact already lives there), a map row in docs/README.md, work status in the plan record alone, and a plan step whose shape matches its neighbors. Status: claim about the text. Falsifier: a duplicated fact that should be a link, a status line outside the plan record, or a malformed step.

## Questions to answer

- Defects in the note, the script, the record and the plan step, each with file:line.
- For each investigation item E1 to E7 of section 4: is the falsifier decisive and is the cheapest test the cheapest? Name a cheaper or sharper one where it exists.
- Novelty against triviality: which of the note's deductions reduce to a known theorem or an elementary identity, and does the note say so?
- Conjecture where nothing is posited: structure the tables suggest and no sentence states, each with its falsifier and cheapest test.
- Connections to the retained records the note does not draw.

Report ranked by consequence, every finding tied to a file:line, a quoted source line or hand arithmetic shown in full, each marked proved, computed, measured or hypothesis. Under 200 lines.

Write the report as your final answer.
