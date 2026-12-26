# Review record: the Chebyshev-rescaled path sampler

Tier T3 (`workspace/review_tier.py`). Brief: [brief.md](brief.md). Each finding carries its disposition.

## agy, gemini-4-neon-high, on 183fdb7dd

1. **Fatal: the Pauli-grouped Chebyshev expansion beats the rescaled one inside the measured cells.** Confirmed by its own
   alpha_P computation on the 16 supports. Fixed: [predictions-addendum.md](../../../evidence/cd-gram-rescaled-sampler/predictions-addendum.md)
   (ed8b5755e) stated R5 and R6 before any second moment of that sampler; the producer computes its exact second moment by a
   group-algebra block route (enumeration controls at n = 4 and 5); the README names the best of the two per cell. R6 fails on
   the tie support, recorded as statement 4. The exploratory numbers are labeled as means over n = 7 to 9 at k = 3584.
2. **Serious: wrong producers pass the self-test, tests and validate.** Fixed for the named mutants: a support with m - h < 0
   (n = 5) joins the self-test, with an abs check on the identity weight; N is checked against sum |gamma_l| |T_l(i alpha)|
   by an independent recurrence; E[X^2] / N^2 from enumerated q is checked inside the proved bound; the Pauli strings must
   rebuild A; validate checks h / m, both rates and the best field; tests tamper six fields. A wrong h or a disabled truncation
   still passes validate alone; --check recomputes them, and the record states that computed fields rest on --check.
3. **Serious: serial summary loop.** Fixed: summary rows run through parallel.ordered_map and monomial_cells is cached.
4. **Sloppy: S(eps) undefined; L grows as eps falls.** Fixed in the README (proved-bound paragraph and Consequence).
5. **Sloppy: undocumented differences from the exploratory script.** Fixed: the README states the h choice, the top eigenvalue
   of B up to 1 + 2 / exact_floor, the same L as h = lambda / 2 on all cells (the reader's measurement), and the omission of L_sup.
6. **Sloppy: R2 and R3 certify 57 cells.** Fixed: statement 2 names the 57 cells and the five k = 8 cells below x = 1.

## opencode auto-t3 (opencode-go deepseek-v4.1-flash, high), on 444d5c6e4

1. **High: a producer with one order per defect pair passes the controls.** Confirmed by the reader's temporary copy. Fixed:
   the self-test requires that m I plus the defect letters rebuild A, and validate requires an even letter count and the exact
   alpha from it; the mutant now fails with "m I plus the defect letters rebuild A".
2. **High: "both beat the monomial sampler on every cell".** Confirmed (n = 8, m = 14, k = 8: Pauli-grouped 0.076 bits higher).
   Fixed: the Consequence names the rescaled sampler on every cell and the Pauli-grouped one on 61 of 62.
3. **Medium: loose validate tolerances.** Fixed for the named cases: the log2 S tolerance is 40 micro-bits (the bracket and
   rounding error is under 15), best must match the sign of any gap above 80 micro-bits, and alpha is checked exactly. A cell with
   truncation_within_tolerance false and R4 false stays accepted: it is a consistent record of a failed prediction, and
   --check catches tampering.
4. **Medium: a wrong h passes the self-test.** Confirmed. Fixed: every truncation must use h = exact_floor / 2048 computed
   independently from the characteristic polynomial, with tr B / 2^n = (m - h) / h; the h + 1/2048 mutant now fails.
5. **Low: best decided by rounded logarithms.** Confirmed at the tie support, k = 224 (3e-8 bits). Fixed: best compares the exact
   products E[X^2] N^2; the counts read 24 and 38.
6. **Low: the Pauli mechanism wording omits the tie support; "every estimator".** Fixed in the Consequence.
7. **Low: sources omit the moment-levels record.** Fixed: the digest list includes it.
8. **Low: the README understates and bounds the self-test.** Fixed: the proved-bound paragraph lists each check and states that
   degrees 112 and 224 and powers above 2 rest on route exactness and --check.

## The Advisor, on 8ebcedba5

1. **Only two mutants ran by execution.** Confirmed: three of agy's seven still passed (an unsigned identity weight, a constant
   second moment, L = k). Fixed: the self-test requires the signed identity weight, the least L and least J, and E[X] and
   E[X^2] / N^2 by enumerating every weighted word at n = 4. All twelve named mutants, run from temporary copies, now fail; the
   alpha-free series N failed last and is caught by the frontier-record control. The earlier record sentence that --check
   covers L = k was wrong, since --check reruns the same producer; the self-test now covers it.
2. **Serial self-test.** Fixed: the two supports and the frontier control map through parallel.ordered_map.
3. **Stale seconds.** Fixed after the final run: the record gate 386 s, the self-test 2.3 s, the test file 26.2 s, the README.
4. **The 1,288 s gate against CI.** No change needed: full.yml runs the pytest suite; ci/gates.json lanes run on the build host,
   where gates of several thousand seconds already stand. The v3 route shortened the gate to 386 s.
5. **The excluded estimators rest on averaged evidence.** Confirmed, and the third Pauli-grouped expansion (centered) was
   unnamed. Fixed: [predictions-addendum-2.md](../../../evidence/cd-gram-rescaled-sampler/predictions-addendum-2.md) (a2debccf8)
   preceded exact second moments of the centered, Pauli-grouped monomial and Pauli-grouped centered samplers on all 62 cells.
   R7 (the monomial control) holds to the micro-bit; R8 fails on five small-x cells, recorded as statement 6.
6. **Non-blocking: stale titles and the opencode attempt.** Fixed: the README title, motivation and evidence lines and the PR
   title describe six samplers; attempts.tsv records one completed auto-t3 reader (deepseek-v4.1-flash, high, exit 0).

## The Advisor, on e2af37b87

1. **Winner counts from rounded logarithms.** Confirmed: the tie support's k = 224 cell went to the rescaled sampler by dict
   order. Fixed: the producer writes lowest, the exact minimum of E[X^2] N^2 over the six samplers, validated within 80
   micro-bits; the counts read 36, 21, 3 and 2.
2. **No failing control through the new samplers' wiring.** Confirmed: a centered alpha of letters + m, a Pauli-grouped
   centered alpha without the 1 / 2^n factor, and centered q built with the monomial weights each passed. Fixed: sampler_values
   carries every sampler's alpha, q and truncation, and the wiring control at n = 4 checks each against an explicit letter list
   (alpha the sum of absolute coefficients, the letters rebuilding the operator, q_i from traces of Kronecker powers). All
   fifteen named mutants, run from temporary copies of the producer, fail the self-test:

   | Mutant | Failing check |
   |---|---|
   | identity weight without abs | identity weight abs(2048 m - F) |
   | constant second moment | E[X^2] / N^2 by word enumeration |
   | alpha dropped from the Chebyshev N | N recurrence |
   | defect letters dropped | m I plus the defect letters rebuild A |
   | one order per defect pair | m I plus the defect letters rebuild A |
   | h doubled | the truncation uses h = exact_floor / 2048 |
   | h raised by 1/2048 | the truncation uses h = exact_floor / 2048 |
   | L = k | L is least |
   | series J lowered by one | J |
   | alpha dropped from the series N | N against the frontier record |
   | wrong index in the binomial shift | the shift identity against enumeration |
   | unsigned Pauli eigenvalues | the Pauli route against enumeration |
   | centered alpha of letters + m | centered: alpha |
   | Pauli-grouped centered alpha without 1 / 2^n | pauli_centered: alpha |
   | centered q with monomial weights | centered: N and E[X^2] / N^2 against explicit letters |

   The README states the self-test controls and leaves the mutant list to this record.

3. **Stale README claims.** Fixed: the self-test paragraph matches the code (every degree; powers 1 and 2 by enumeration; the
   wiring control to each truncation degree), the 0.267 bound names the three added series, the truncation degree names J up
   to 148, and the R7 sentence names how the two routes differ.
4. **Final-head verification.** Rerun after the regeneration: ruff, mypy on both files, 16 tests in 4.3 s (the row is cached),
   the self-test in 2.6 s, --out 388 s and --check 390 s; the seconds files carry these values.

## Hosted Codex round, on 7b43fea3b

1. **P1: the centered series moments are checked through the same series_values.** Confirmed: a series_values that drops odd
   degrees would pass, and the frontier control sees only even powers at even k. Fixed: the wiring control evaluates each
   series sampler's N by Horner over its absolute coefficients and its N E[X^2] / N^2 as the trace of the absolute series at
   the Kronecker matrix, by Horner on integer matrices, without series_values; the odd-degree mutant fails with
   "centered: N and E[X^2] / N^2 by Horner", and the fifteen earlier mutants still fail. full.yml ran green on the final
   head 8da3fb47e (Actions run 51784740938).
