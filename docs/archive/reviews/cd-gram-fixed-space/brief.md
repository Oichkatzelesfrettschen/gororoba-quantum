# Adversarial review brief: Gram-sampler fixed space, the fourth-power law and the DQC1 conjecture

Read first: the workspace guide (`AGENTS.md` in the directory above the primary checkout), then this repository's
`AGENTS.md`. Reviewed branch: `cd/gram-fixed-space`, diff `git diff origin/main...HEAD`. You may run the repository's
Python (`GLIBC_TUNABLES=glibc.rtld.optional_static_tls=4096 python3 -B -W error scripts/cd_gram_fixed_space.py --self-test`,
`python3 -m pytest -q tests/scripts/test_cd_gram_fixed_space.py`) and small scripts of your own; the full `--check`
takes about 30 minutes on six workers and is optional.

Try to falsify each claim; for every finding give the file, line, the claim, and the evidence that breaks it.

## Claims and falsifiers

1. **The theorem** (`docs/evidence/cd-gram-fixed-space/README.md`, "Theorem and proof"): the fixed space of
   T = (1 / M_1) sum l (x) l is the commutant of the letter group G; block d holds 2^(-rho') #{u : chi(u) = chi(u xor d)};
   N is the H'-translation span of the squares, commutators and linear-relation products. Falsifiers: a step that fails
   (an orbit that is not free, a stabilizer larger than N, a relator set whose normal closure misses part of N); a
   support where `group_route` and the block route differ; a letter set not closed under transposition.
2. **The corollary**: chi(u xor 2^(n-1)) = chi(u) for every u, so mu >= 2^(1 + n - rho') >= 2^(1 + n - rho) with
   equality exactly when rho' = rho and every class is a pair. Falsifiers: a support where L_(2^(n-1)) fails to commute
   with a letter (for instance one containing 0 or 2^(n-1) with a defect pair across the two sides); an excess placed
   differently from the README's split.
3. **Independence of F1**: the block route and the group route share only `letter_map` and `letters`, and the
   self-test ties `letter_map` to products of left-multiplication matrices from `cd_core.cd_sign`. Falsifier: a shared
   component that could make both routes wrong together and that no check ties to an independent source.
4. **The mutants** F5a to F5c can fail and do: find a wrong producer that passes all seven verdicts.
5. **The numbers** in the README equal `result.json` (`families.*.summary`, `draws`). Falsifier: any count that differs.
6. **The fourth-power paragraph** in `docs/evidence/cd-gram-moment-levels/README.md`, statement 2: A = c_0^2 I - L_w^2,
   -L_w^2 = w_t^2 I - L_(w')^2, and the quaternionic argument. Falsifiers: a sign error; an anticommutation that fails
   for some p outside {0, 2^(n-1)}; a numeric counterexample (any real operand at n = 4 to 6 whose L_x^T L_x has an
   eigenvalue of multiplicity not divisible by 4).
7. **The one-clean-qubit section** of that README: labeled hypothesis, the owner's decision dated, each citation
   accurate (authors, venue, year, the statement attributed), the "against" evidence fairly stated. Falsifiers: an
   attributed statement the source's abstract does not make; a claim of hardness stated as proved.
8. **Predictions first**: `predictions.md` entered git (3b770d8d5) before the draws (752457637) and before the
   producer; the record changes no prediction. Falsifier: a verdict evaluated by a rule the predictions do not state.
9. **Seeds**: `docs/evidence/qrng_seeds/allocations.json` accounts both draws, with the cursor's 650 values and 129
   repeats. Falsifier: a mismatch with `result.json` `draws`.

## Output

A Markdown report: findings by severity with evidence, then the claims you could not falsify.
