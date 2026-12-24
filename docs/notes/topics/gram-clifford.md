# Sharp bounds for the real signed XOR Gram map

## Scope

Use the standard real tower and the signs of gororoba-math Tower.negSign. Write + on indices for XOR. Put D = 2^n ≥ 4. H is symmetric on the D−1 imaginary coordinates, extended by zero at index zero. The output also keeps only imaginary rows and columns.

Φ(H)[c,d] = Σ_w s(c,w)s(d,w)H[d+w,c+w] − H[c,d].

Then ‖H‖_F ≤ ‖Φ(H)‖_F ≤ (D−2)‖H‖_F. Both endpoints are attained. This also holds in unweighted independent-entry coordinates since diagonal and off-diagonal spaces are invariant and Frobenius weighting is constant on each. This is a mathematical proof with an executable finite case check. The spectral induction on recursive blocks is machine-checked in gororoba-math (Lean and Rocq). The reindexing of the native signed XOR sum into those blocks is the argument below, not a formal proof.

## Clifford relations and the two channels

Write L_i for full real left multiplication by e_i. For imaginary basis units, the quaternion line signs make L_i a skew signed permutation with L_i² = −I. In an associative operator algebra, polarization of Γ(v)² = −‖v‖²I gives Γ_i Γ_d + Γ_d Γ_i = −2δ_id I. Conversely these generator relations give the square law by expansion, hence a representation of Cl(0,m). They concern composition. Even for octonions L_a L_b need not equal L_(ab).

For octonions, alternativity gives a(ax)=(aa)x, so every imaginary a has the square law. The seven basis matrices represent Cl(0,7). In the next double, old imaginary units act by diag(L_i,R_i), with R_i right multiplication. The new unit acts by (x,y) ↦ (−conj y,conj x). Right alternativity supplies the other diagonal square law and conjugation interchanges the old left and negative right actions. Thus the first eight generators at D=16 represent Cl(0,8). The full set of fifteen fails, as the (1,10) example below shows. No injectivity of the Clifford representation is assumed.

For four distinct imaginary indices i,d,j,b with d=i XOR t and b=j XOR t, put P=L_i L_d. Then Pᵀ=L_d L_i. Skewness gives

    P[j,b] = −s(i,j)s(d,b)
    P[b,j] = −s(i,b)s(d,j).

The quaternion line signs turn these into the negatives of the two unswitched contributions below. With v_i=s(i,t) and v_j=s(j,t),

    −{L_i,L_d}[j,b] = 2 v_i v_j A_ij = Φ_t[i,j]
     [L_i,L_d][j,b] = 2 v_i v_j B_ij.

Braces denote the anticommutator and brackets the commutator. These identities use the indicated order and full matrices. On the same representative the pure Gram block has diagonal −1 due to scalar exclusion. Outside matching XOR support both operator entries vanish. A zero anticommutator entry alone cannot distinguish cancellation from absence of a contributing path.

## Reduction

The diagonal block is J−I with J all ones. Its spectrum is D−2 and −1. For nonzero t, choose i < i+t, i nonzero, as representatives of pairs. In this block the diagonal is −1 by the quaternion line sign rule. Off diagonal the only multipliers are w=i+j and w=i+j+t. The block is symmetric since reversing rows and columns reverses both signs for each product, using s(i+w,w)=−s(i,w). Each mixed row has absolute sum at most D−3 because w=0 cancels and w=i,i+t give scalar coordinates. This proves the upper bound.

Switch by the diagonal signs v_i=s(i,t). For distinct representatives define

p(w)=v_i v_j s(i,w)s(i+t,w), x=p(i+j), y=p(i+j+t).

Define A_ij=(x+y)/2 and B_ij=(y−x)/2 with both diagonals zero. Both are symmetric. The switched mixed block is −I+2A. B records the difference discarded by A. Keeping it closes the doubling recursion.

## Local doubling lemma

At dimension 2h write t=u+zh with 0<u<h and z in {0,1}. Use old representatives i for u, followed by their partners (i+h for z=0, i+u for z=1), then the single center (h for z=0, u for z=1). The plus signs on indices denote XOR. Put k=h/2−1. Use (X,Y)=(A,B) for z=0 and (B,A) for z=1, with old matrices at (h,u). Put ε=2z−1. In this ordering the matrices are

    A' = [ X   εX  0 ]      B' = [ Y    I−Y  1 ]
         [ εX  X   0 ]           [ I−Y  Y    1 ]
         [ 0   0   0 ]           [ 1ᵀ   1ᵀ   0 ]

Here 1 is a column of ones. For t=h the answer is A'=0 and B'=J−I.

The following finite verification of the lemma is independent of dimension. A line of three distinct nonzero binary labels a,b,a+b has equal cyclic multiplication signs and opposite reversed signs. The unit signs are positive and imaginary squares negative. These rules hold at dimension one vacuously. Doubling preserves them by the four sign cases in double() of `gram_clifford.py`, checked by lines(). For clarity, the four signs on low labels a,b in low-low, low-high, high-low and high-high order are s(a,b), s(b,a), s(a,b) times (−1 if b≠0 else 1), and (s(b,a) if b≠0 else −1).

Every doubled entry uses only old labels in span(u,i,j), including when a partner or center occurs. This span embeds linearly in F₂³. For distinct old representatives their cosets modulo u are distinct and nonzero, so u,i,j are independent. Map them to 1,2,4 respectively. For equal representatives use 1,2. For t=h only i,j are required. Thus the representative ordering used by the finite check covers all cases. All line choices on the image extend freely to the seven lines in F₂³. The script enumerates both orientations independently on each, a superset of the actual tower restrictions. It checks both values of z, both partner choices, equal and distinct representatives, all center interactions and the t=h case by direct substitution. The center diagonal is zero by definition. This proves the local lemma by exhaustive finite reduction, without assuming that an arbitrary index transformation preserves the tower signs.

## Spectral induction

Prove simultaneously that A,B have no eigenvalue in (0,1). The empty dimension-two mixed block starts the induction. For t=h, J−I has eigenvalues −1 and h−2 when nonempty, with multiplicities interpreted in the usual way.

A' acts by 2X on vectors (v,εv,0) and by zero on the orthogonal complement. B' acts by 2Y−I on (v,−v,0). On the equal-copy subspace with the center, its matrix in orthonormal coordinates is

    [ I    √2 1 ]
    [ √2 1ᵀ  0 ]

For k>0 this gives eigenvalue 1 on the zero-sum subspace and the roots of λ²−λ−2k=0 on the remaining plane. For k=0 only the zero center remains. The maps λ ↦ 2λ and λ ↦ 2λ−1 preserve the complement of (0,1), as do the extra eigenvalues. Hence |2λ(A)−1|≥1. The diagonal block attains the lower and upper bounds.

## Extreme eigenvalues of the mixed blocks

No eigenvalue of a mixed block has modulus D−3, the row bound, once D ≥ 8. For every nonzero t at D ≥ 8,

    spec A ⊂ [−(D/4−2), D/2−4],    spec B ⊂ [−(D/4−1), D/2−2],

so every eigenvalue of a mixed block −I+2A lies in [−(D/2−3), D−9]. Over the labels t both ends of all three intervals are attained.

Induct on D. At D=8 every mixed block has A=0 and B=J−I of size 3, with eigenvalues 2 and −1. Assume the two intervals at h=D and pass to 2h by the local lemma, with k=h/2−1.

- A' has the eigenvalues 2λ for λ in spec X, X being A or B, and zero. The B interval contains the A interval, and 2[−(h/4−1), h/2−2] = [−(h/2−2), h−4].
- B' has the eigenvalues 2λ−1 for λ in spec Y, in [−(h/2−1), h−5], then 1, then the two roots of λ²−λ−2k. The polynomial is −2k < 0 at λ=0, k²−k at λ=−k and 4k²−4k at λ=2k. The two outer values are nonnegative for k ≥ 1, so one root lies in [−k, 0) and the other in (0, 2k], inside [−(h/2−1), h−2].
- At t=h, A'=0 and B'=J−I of size h−1, with eigenvalues −1 and h−2.

These are the intervals at 2h. The B maximum is attained at t=D/2 by the vector of ones, and its copy (1,1,0) attains the A maximum D/2−4 at t=D/2+D/4. The B minimum −1 at D=8 passes through (v,−v,0) at t=1 on every level, since 2λ−1 maps −(h/4−1) to −(h/2−1), and (v,v,0) then attains the A minimum at t=D/2+1. `extreme_vectors` of `gram_clifford.py` checks these eigenvectors in integers: both ends of B for D=8 to 256 and both ends of A for D=16 to 256. At D=8 it checks that A vanishes.

## Full spectrum

The same invariant subspaces give every eigenvalue with its multiplicity. For t=u+zh with u nonzero and k=h/2−1 ≥ 1, as multisets,

    spec A' = 2 spec X ∪ {0 : k+1 times}
    spec B' = (2 spec Y − 1) ∪ {1 : k−1 times} ∪ {(1±√(4h−7))/2}.

At k=0 both are {0}, and t=h gives {0} and spec(J−I). Three consequences:

- For D ≥ 8, B is nonsingular, since zero is neither −1, 1 nor D/2−2, nor a root of λ²−λ−2k, and 2λ−1=0 needs λ=1/2 inside the excluded gap. The nullity of A at (2h,t) is h/2 plus the nullity of X, hence exactly h/2 when z=1 and h ≥ 8.
- Every irrational eigenvalue is quadratic, an integer affine image of a root (1±√(4h−7))/2. For a power of two h these roots are integers exactly at h=2, 4, 8, 32 and 8192, the solutions of m²+7=4h (the Ramanujan-Nagell equation, solved by Nagell in 1948). Irrational eigenvalues therefore first appear at D=32.
- For i≠j exactly one of A_ij, B_ij is ±1, since |x|=|y|=1. So A and B at one label u of level h have k(k−1) nonzero entries together. A' repeats each entry of X four times, X runs over both channels as z runs over 0 and 1, and A' vanishes at t=h. The entries of magnitude two in the mixed blocks of all t at D=2h therefore number 4(h−1)k(k−1) = (D−2)(D−4)(D−8)/8.

`spectrum` evaluates the recursion, and `check_spectra` compares it with float64 eigenvalues of the native channel matrices at every nonzero t for D=8 to 256.

## Where irrationality first appears in the reported block

For (D,t)=(64,33), A is the doubled copy of B at (32,1). The latter has k=7, so its extra roots are (1±√57)/2. Transport through 4λ−1 gives 1±2√57. The factor is x²−2x−227. The phi_row block test in `gram_clifford.py` reconstructs each mixed block independently of the recurrence. It tests the gap of A for t=1..D−1 and checks the B channel entrywise against the native signs. That block test reads no spectrum of B and leaves out t=0. `check_spectra` compares the spectrum of B with native signs, and the spectrum of the diagonal block t=0 is that of J−I. Nonnegative coefficients of det(xI+MᵀM−I) exclude a positive real root and thus exclude singular values below one. Modular invertibility alone gives no such inequality.

## Quantum controls and scope

The [Tuna-17 cases](../../../results/quantum_inspire/runs/2026-10-16T221133Z-zero_divisor_tuna_17/cases.json) use (1,10), XOR 11. For normalized x=(e₁+e₁₀)/√2 and y=(e_j+ηe_b)/√2 with η=±1, the ideal selector probability is ‖xy‖²/2. Expansion gives 1/2 + η Φ_t[i,j]/4 for matching support with four distinct labels. For differing XOR labels all four outputs are distinct and the probability is 1/2.

| Pair | XOR | P[j,b], P[b,j] | Ideal probabilities for η=+1,−1 | Source |
|---|---:|---|---|---|
| (4,15) | 11 | −1,−1 | 1,0 | archived bright and dark |
| (2,13) | 15 | 0,0 | 1/2,1/2 | archived fixture uses only −1 |
| (2,9) | 11 | −1,+1 | 1/2,1/2 | algebraic control only |

The [secondary analysis](../../../results/quantum_inspire/secondary/zero_divisor_tuna_17.md) measures a pooled raw bright minus dark contrast of 0.041504. The fixture is off support. It supplies no measurement of B, and after readout correction it lies 6.7 standard errors below 1/2, so only its raw value agrees with the ideal. Even swapping in (2,9) leaves the selector insensitive to the orientation. A signed overlap between e_j and L_i L_d e_b, repeated with reversed operator order, distinguishes the cases. Squaring each overlap loses its sign.

The [IBM decoder replay](../../evidence/gram-pattern-contrast/README.md) concerns decision errors, and the [Singular W8 calculation](../../evidence/a5-w8-twisted-product/README.md) concerns ideals over a finite field. Neither implies this real spectral bound. In particular ideal factorization does not ensure additive nullity. The bound controls absolute error on the full unnormalized coefficient map. It cannot undo hardware attenuation or recover the sign of a square root.

## Reproduce

Run `python scripts/gram_clifford.py` from the repository root with the twist-moment dependencies. The [script](../../../scripts/gram_clifford.py) checks the 128 local line assignments, calls [phi_row](../../../scripts/a5_twist_moments.py) through D=64 and checks the full channel spectra through D=256. The [bounded tests](../../../tests/gororoba_quantum/test_gram_clifford.py) also delete the difference channel as a negative control.

For an exploratory cross-check add `--libraries` with hypercomplex 0.3.4 and Kingdon 3.3.1. No gate requires these extras. The identity map checks every hypercomplex basis product at D=4,8,16,32,64 against cd_core. The inputs are signed basis units with exactly representable coefficients. Kingdon uses Cl(0,2) blades (1,e1,e2,e12) for the quaternion table. For m=2,7,8 each increasing blade maps to the ordered product of L_i. All generator times blade products are checked against composition, which extends by iteration and linearity. The [package guide](../hypercomplex-libraries.md) separates these roles.

## Formal scope and negative controls

The paired development proves the spectral induction on recursive blocks and checks the normalized local orientations in both provers: gororoba-math `lean/GororobaMath/CayleyDickson/GramGap.lean` (sha256 `411da880208d753147deb6bb756128af52440df16c07a3d3bcd652d7630677a4`, theorems `universal`, `spectralBounds` and `energyBounds`) and `rocq/quantum/GramGap.v` (sha256 `23dafe5d17e038e5d9a165d6042df1c3b0ee69c9200cf3c7f01ef65276766d2a`), both at merge commit `67a9c471a`. The proof that the actual XOR representatives give these blocks uses the reindexing argument above. Neither formal development yet derives the full native signed Gram matrix from its own tower definitions. The energy statements apply in orthogonal eigen-coordinates.

The checker now rejects a nonzero outside the selected XOR block before projection. It checks the proposed representative permutation, same-copy, cross-copy and center entries against the native signs at every tested dimension. Those finite checks supplement the local argument. An orientation mutation demonstrates information loss at a coefficient. It does not establish minimality of the pair of complete matrices as a state description under all possible encodings.
