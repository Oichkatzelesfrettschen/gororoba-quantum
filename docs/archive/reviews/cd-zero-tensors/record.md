# Review of the real zero-tensor span and the doubled Gram estimate

The T3 diff from 43cc14d09 includes a replay gate, exact arithmetic,
paper proofs and more than 300 lines. The first prediction commit is
1f616f515. The first review reads a82b336f1. The coefficient refinement
and control changes are in 72f4ad43d.

## Brief and scope

Check the [zero tensor calculation](../../../evidence/cd-zero-tensors/README.md)
against the signed basis convention. Test the upper bound, projection,
edge signs, connected core and both exceptional blocks. Identify a
missing edge, nonzero product or escaping column. Check the rational
commutant argument and the reflected Gram sum. Distinguish a written
all-level deduction from the modular rank and integer examples.
For the [sharper estimate](../../../evidence/cd-alternativity-moment-max/reflection.md),
recompute the reflected product, the coefficient 16, the multiplicities,
the scaling and the last inequality independently.

The acting reviewer checks the sources and runs the local tests.
Neon high reads the first diff twice. The guard detects shared branch
metadata changes on each pass. The subject files and head stay fixed.
Both reports supply leads. Sonnet 5.5 high reads the original argument
through the estimate 350. Muse Ember free reads the supplied diff and
then the new coefficient argument in a separate pass. Grok high reaches
two timeouts without a verdict. Vibe lacks provider authentication.
The allowance check excludes GLM. The Codex session uses the in-session
review exception. Hosted checks and owner disposition remain separate.

## Findings and decisions

| Finding | Decision and evidence |
|---|---|
| Neon and Sonnet find a stale open claim at dimension 32. Muse asks for the premises of the 64 interval. | The [search record](../../../evidence/cd-alternativity-moment-max/README.md) cites the exact quartic certificate. The lower endpoint comes from the lifted witness, the upper endpoint from the estimate. A5-759 states the field, normalization, dimension and dependencies. |
| Neon, Sonnet and Muse distinguish a rank of 12 from the two actual equations. | [The projection tests](../../../../tests/scripts/test_cd_zero_tensors.py) use character weights at 0, 1 and 8, check the separate sums, verify signed corpus and bridge products, reject a damaged sign table and compare the saved rank bytes. The product paths share cd_sign. The upper bound uses the quaternion projection argument. |
| Sonnet flags the first failed generator and an unreachable guard. | The record preserves both sets of totals. The guard narrows the optional pair type after the four-edge existence check. The rank routine computes its entries from witnesses before testing a formula. |
| Muse questions the associative envelope inference from the commutant. | [Statement 2](../../../evidence/a5-left-table-census/README.md) uses closure under transpose and semisimplicity before Wedderburn. The scalar commutant alone would leave a gap. The proof stays over Q. |
| Neon asks for explicit axes, cyclic signs and a cap control. | The derivations name both axes and supply the inner-product step. The [integer tests](../../../../tests/scripts/test_cd_alternativity_moment_max.py) check both axes, right and left Gram equality, commutation, the 16-dimensional base case and the nonzero unreflected action before reflection. |
| Muse checks the coefficient expansion and requests the right Gram premise and a generic control. | Single-factor conjugation and swapping are justified in the parent derivation. The sharper argument identifies the first row and column contribution. The integer tests include t = 0, 1/2 and 1. Replacing 16 by 15 fails at the mixed coefficient. The lifted witness has t = 1. The midpoint case uses a separate pair. |

## Validation

The pinned format, lint and type checks cover the producer and the two
modified test modules. The focused run passes 40 cases and the on-demand
pair passes with zero skips. The claim ledger and research state validate.
These checks do not formally verify the proofs.

```sh
sh ci/pr_checks.sh tests tests/scripts/test_cd_zero_tensors.py tests/scripts/test_cd_alternativity_moment_max.py tests/scripts/test_a5_left_table_census.py
"$PYTHON" -B -W error ci/run_gates.py --gates core-cd-zero-tensors,core-cd-zero-tensors-control
"$PYTHON" -B -W error docs/evidence/a5-exceptional-fibers/ledger.py --check
"$PYTHON" -B -W error scripts/research_state.py --check
"$PYTHON" -B -W error scripts/check_markdown_links.py
```

## Fixed snapshot at 72f4ad43d

A third Neon high pass reads the complete public diff and the sign recursion
in an isolated packet. The integrity guard passes. It checks the sharper
inequality including t above one. It requests a nonzero hypothesis in the
sedenion projection, a named t = 2 witness, a permanent coefficient mutant,
larger projection coverage and explicit mention of semisimplicity.
The typed proof claims remain over Q for the envelope and over R for the
Gram bounds. A local Hessian check alone would leave the rest of the sphere
unbounded. A symbolic minor only controls its nonvanishing locus.

Commit b2903f0c5 incorporates the projection, witness and coefficient
controls. It makes the nonzero operand explicit and names the rational
semisimplicity step. The producer checks separate half sums at dimension
16 and rejects a doubling-axis input in its optimized self-test.
The pytest suite separately exercises the altered rank, sign table,
ordinary blocks on both sides and a dense dimension-32 projection.
The integer expansion tests raw squared length N with the scale N²
for t and N⁴ for the quartic trace. The two replay gates and the
40-case focused run pass on this revision.

The 346 bound leaves a gap of two. A cap vector gives a kernel vector.
Whether cap attainment implies maximal nullity stays open. The scalar
commutant proof and the span argument make no claims about publication
priority or formal verification.

## Cap equality

The [cap argument](../../../evidence/cd-alternativity-moment-max/cap.md)
at 316b3d143 answers the remaining nullity question from b2903f0c5.
The prediction at 17:12 UTC on 2026-12-12 specifies a positive graph
for (e₁,e₂), both lift signs through dimension 64, nullities 4,16,44
and rejection on a failed residual or successful graph sign reversal.
The [integer tests](../../../../tests/scripts/test_cd_cap_graph.py)
pass on the full four-column graphs and reject the swapped signs.
Stacking the lower shifted Grams checks the distinct-space control.

Neon high, Sonnet 5.5 high and Muse Ember free independently read the
same proof draft. They recompute the signs with the second coordinate
conjugated in the first product. Their input omits the source papers.
They ask for the global cap before induction, scalar-axis reduction,
circle invariance independent of uniqueness, purity before reversing
products, and explicit hypotheses for the nullity recursion. The proof
gives the reduction first. The arbitrary quaternion frame and lifted
angle use BDI Theorem 7.1 and the recovered sign respectively.

The acting review matches the v1 PDF digests to the source catalog.
BDI Proposition 9.10, Theorem 10.2 and Corollary 11.2 supply the
maximum, the recursion for both signs and the base kernel. BCDI
Corollaries 4.8 and 7.3 bound the spectrum. Theorem 8.2 supplies the
maximal-nullity direction. Definition 5.1 uses Im(a b*), resolving
the apparent sign difference between Theorem 7.2 and Proposition 7.4.

The preceding validation commands with tests/scripts/test_cd_cap_graph.py
added to the focused run pass 45 cases and two replay gates. The pinned
type, format and lint checks include the additional test module. The
claim ledger, research state and 1984 Markdown files pass. The conclusion
is a written deduction for real units. Its scope excludes formal
verification and priority. The off-cap quartic question remains open.

## Claim identifiers

The public ledger assigns A5-759 to the mixed estimate, A5-760 to
cap equality, A5-761 to the tensor span and A5-762 to the rational
commutant. The last two identifiers keep the claims distinct from
the two slice claims in pull request 1253. The derivations and
rank records keep their original bytes.

## Dispatch and replay boundaries

The hosted round identifies two defects. The three independent
dimensions fall under the default threshold of 64, keeping both
command modes serial even with workers available. The retained-byte
comparison also runs in the regular test lane. Two dispatch controls
fail on that revision. The producer sets the minimum count to two
for these coarse tasks. The controls now reach the shared executor.
One and three workers produce identical bytes. The on-demand check
rejects a changed rank. The regular test exercises the small sedenion
calculation and mutates an in-memory rank fixture. Only the on-demand
gate compares the retained record.
