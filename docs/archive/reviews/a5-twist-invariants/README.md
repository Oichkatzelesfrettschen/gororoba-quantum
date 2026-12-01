# Review record: Phi at every level and the invariant J (MATH-306)

The record [a5-twist-invariants](../../../evidence/a5-twist-invariants/README.md) answers pool row MATH-306: both
red-team leads of the [twist-moment review](../a5-twist-moments/README.md) hold, each with a proof at every level
k >= 2 and exact checks at k = 1 or 2 to 6. The successor design of the
[identifiability record](../../../evidence/a5-scalar-mutation-identifiability/README.md) gains the Gram-pair readout
(pool row MATH-308) in the same pull request, after the local round started.

## Reviewers

The owner chose grok and opencode (opencode-go/glm-5.3) as reviewers and agy gemini-4-neon-high as the red team, on
one brief at d8ff5d807; the Advisor reviews last. All three confirmed the parity argument of lead 1 and the mathematics
of lead 2; grok checked the basis identity e_i(e_i e_j) = -e_j on every pair at levels 1 to 10 and S = ||[Q, A_u]||^2 / 2
on a generic symmetric Q at n = 8; agy found the symmetric commutant of A_(e_1), A_(e_2) of dimension 1, 2 and 16 at
k = 2, 3 and 4.

## Findings and dispositions

1. The proof cited J2 and J6, checked on test twists, at the generality of every symmetric Q (all three). Upheld: the
   README derives basis alternativity by the doubling induction, the block form of L_u, S as half the commutator norm
   and the block form of L_u^T L_u for every symmetric Q, and says which steps the record checks.
2. J6 accepted a wrong value on the column of u, since the two-value twist has Q_uu = 1 (grok). Upheld: J6 also runs
   at 2 I, which puts 4 on the complement.
3. validate() accepted emptied or duplicated sections and left the mutant ranks and J of Q4 free (agy, grok;
   opencode called them pinned by the byte replay). Upheld: the level and key sets of every section, the ranks
   0, 9, 64, 303, 1294 and J(Q4) are required as recorded outcomes; the test rejects a tampered mutant rank and J6 row.
4. The degree argument of J3 had no mark (grok, opencode). Upheld: marked as prose with its reason.
5. A5-736 stated the k >= 3 indefinite control and the k = 2 commutant argument, which only predictions.md held (agy,
   opencode). Upheld: the README states both.
6. "Definite" excludes B_0 (agy). Upheld: the statements read B_t with t != 0, and the proof notes B_0.
7. The Phi jobs ran in a serial loop (agy, opencode). Upheld: they map through parallel.ordered_map.
8. The parity wording overstated unreached columns and omitted the pairing of c and d (agy). Upheld: reworded.
9. "Tridiagonal matrix of ones" misnamed T (agy, opencode). Upheld: the path adjacency matrix.

## Advisor

The Advisor reviewed last. It re-derived the parity argument and the five proof steps for J, and found that they hold.

1. The MATH-308 section of the identifiability record said "exactly at B_t" without t != 0. Upheld.
2. Its sentence on the pair moments cited unretained float probes as a finding. Upheld: it is marked `hypothesis:`.
3. The paragraph on the controls at every level was unmarked prose. Upheld: marked.
