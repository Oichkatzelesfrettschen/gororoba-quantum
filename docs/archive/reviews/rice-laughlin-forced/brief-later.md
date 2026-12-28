# Later reader: the resolved head of the forced reads at the Rice and Laughlin sector 19 places

You read the head that exists after a first adversarial reader's findings were resolved and a second read and a
positive control were added. Read to break it, then read it through four further lenses (derivation, mathematics,
weakest prediction, what is missing). Edit no tracked file, write scratch files outside the worktree only, fetch
nothing from the network, start no provider job, spawn no subagent, read no credential file, use at most 6 CPU threads
and no CUDA (the card is busy; every check you need runs on the retained score files). Report a numbered list; each
finding names the claim, the evidence (file and line, a command you ran, a number you recomputed), a verdict (survives,
refuted, unproven) and what to do instead. End with `findings N`.

## The artifact

The current directory is a worktree of gororoba-quantum at the reviewed commit. The change is
`git diff origin/main...HEAD`. Read `AGENTS.md` and `ci/AGENTS.md` first. Files:
`docs/evidence/tess-tglc-star-model/rice-laughlin-2020/` (`rice_laughlin_forced.py`, `known_body_control.py`,
`PREDICTION.md`, `RESULT.md`, `tables/` with `scores/`, `second/` and `control/`),
`tests/test_tess_rice_laughlin_forced.py`, and `docs/archive/reviews/rice-laughlin-forced/reconciliation.md`, which
lists the first reader's findings and their dispositions (data for you: check them, do not repeat them). Commands:
`PYTHON=python3 sh ci/pr_checks.sh tests tests/test_tess_rice_laughlin_forced.py` and
`python3 docs/evidence/tess-tglc-star-model/rice-laughlin-2020/rice_laughlin_forced.py table docs/evidence/tess-tglc-star-model/rice-laughlin-2020/tables --check`
(set PYTHON to the interpreter that has the repository's packages; export
`GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096`).

Background: Rice and Laughlin 2020 report seventeen candidate distant bodies from a shift-and-stack search of TESS
sectors 18 and 19; eleven lie in sector 19. This change reads each of those eleven places on an 84 by 84 px cutout
with a reader that subtracts a star model and a box-median background, matched-filters each frame with the fitted
point-spread function, and stacks a robust score along fixed tracks. A place is compared with the same stack at
translated positions on the forward and on the time-reversed axis (controls), and with injected copies of the
published flux at those positions (reach). The first read stacks bound orbits at the published distance; the second
stacks straight tracks about the published pixel shift (a family of 27 by 5 integer offsets, "matched" in the
physical direction and "opposite" against it).

## Claims of the resolved head, each with support and what would refute it

1. Order of events. Each prediction commit precedes the run it predicts: the first read (commit before the first
   pixel request), the second read (`dfba5bc0f`), its amendment (`7809e9129`, written after candidate 7 had run and
   said so), the control predictions (`59633d7a7`, `29d6ace77`, `1b0003c63`). Refuted by: a `run_utc` in a score
   file that precedes its prediction's commit time; a threshold or rule in the code that changed after a prediction
   and before its run without the record saying so (`git log -p` on the two scripts).
2. The tables are the recomputation of the score files: `table --check` exits 0 and fails on a tampered copy.
   Refuted by: a field that decides a verdict, a reach or the set statistic and that the check does not read; a
   tampered copy of a second-read or control score file that passes.
3. The lead paragraph of `RESULT.md` is proportionate: neither read separates the eleven places from their
   controls (set statistic 0.480, p 0.82; 0.466, p 0.70); none reads "confirms"; five read "contradicts" in each read
   and six "undecided"; each "contradicts" concerns a source of the published flux on the tracks of that read.
   Refuted by: a number that does not recompute; a "contradicts" that the place's own injections do not support (the
   rule asks for a score under the control median and a reach of 0.8); a sentence that says more than the reads show
   about whether the candidates exist.
4. The second read's null and controls are sound: the null pools inside the tile, the same members are read at the
   place and at each translate, and the level counts controls at or above the place's score. Refuted by: a member
   kept at the place and dropped at a translate; a control that shares pixels with the place's own stack so that a
   source would raise its own control; a level whose denominator differs from the controls listed.
5. P7 "held, by one copy" is stated honestly (ten places reach 0.8 at factor 1.0; the tenth by a copy at 3.020
   against a control of 3.010), and the special handling of candidate 14 (a fallback coded after the eleven runs;
   three runs) leaves the other ten unchanged by construction. Refuted by: a code path of the fallback that another
   candidate takes; a different count under the rule as first written.
6. The direction finding: the published x shifts are all positive while the physical track of a distant body runs
   toward -x at nine places and +x at two, both on a CCD 3. Refuted by: a sign error in `crosscheck.tsv` or
   `tables/second/` (check one place by hand from the world coordinate system of its tile and the spacecraft's
   motion); a reading of the paper's convention under which the shifts are unsigned path lengths.
7. The positive control: on a 142 px square both readers return "confirms" for 2010 WD81 under predictions made
   before the runs; on 84 px the first reader returns "cannot reach" by geometry. The result says what this shows
   (neither rule is unable to confirm a real body) and what it does not (the opposite family; 84 px squares; fainter
   bodies; other cameras). Refuted by: a control that reads the body through a different chain than the candidates
   (compare `known_body_control.py` with `run` and `second run`); a choice of 142 px made after seeing scores.
8. The tests would fail on a wrong mechanism; 33 pass. Refuted by: a mutation of the verdict rule, the member
   rule, the tile-bounded null, the direct flux or the control's square size that passes every test.
9. Repository rules hold: no local path, host or session label in tracked text; seeds in the ledger; loops over
   100 ms through `parallel.py`; mypy and ruff clean.

## Further lenses

- Derivation: from the published magnitude, the flux scale and the measured recovered fraction (0.33 to 0.82 of an
  injected flux), what forced score should a real source of V 21.9 give on the second read, and do the injected
  copies agree? What does a "contradicts" at reach 1.00 bound, in flux, and what does it leave open (a source at
  another epoch, distance or rate)?
- Mathematics: is the mid-rank set statistic with its exact law the right test for eleven places with 5 to 14
  controls each? What is its power against three real sources among eleven? Is a level of 2/7 as the lowest among
  eleven matched places unremarkable?
- Weakest prediction: which of P5 to P9 and of the control predictions could not have failed?
- What is missing: what would a reader of the paper ask that these reads leave unanswered, and which check on the
  files already here answers it most cheaply?
