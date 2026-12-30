# The newest-unit lift and compression on the nullity-sixteen cones

## Stationary lift over the reals

Use the doubling convention of `gororoba_quantum/cd_core.py`. Write
u = |x|², G(x) = L_xᵀ L_x, F(x) = tr(G(x)²), R(x) = F(x)/u² in real
dimension d. Let i = (0,1) in that algebra, J = L_i, C = span(1,i)
and V = C perpendicular. For every nonzero x in V,

    R((x,Jx)) = 4R(x) - 8.

A stationary point of R above d lies in V and lifts to a stationary
point. A saddle with both tangent curvature signs retains both signs.
The statement uses the newest unit acting on the left. The common factor
1/√2 cancels. It requires no assumed maximum formula.

### Input identities

Conjugation is the orthogonal involution fixing the real axis and
negating pure elements. Left and right adjoints multiply by the
conjugate. This follows by induction from the doubling formula, since
conjugation exchanges left and right multiplication by conjugated operands.
In particular pure multiplication operators are skew, and for pure z,

    R_z = -L_z + 2(z 1ᵀ - 1 zᵀ),

where the subscript denotes right multiplication. Each column of L_x
is a signed permutation of x, so tr G(x) = d u. Thus
R(x) = d + ||G(x) - u I||²_F/u².

For x = (a,b) in V, a and b are pure. Then Jx = (b,-a),
J² = -I and L_x J = -J L_x by direct substitution.
For c in C, expansion gives G(c+x) = |c|² I + G(x).
If R(c+x) > d, shrinking a nonzero c strictly increases R with
nonzero first derivative. Hence every such stationary point has c = 0.
At c = 0 the second derivative in C is strictly negative and the
mixed C,V derivatives vanish. A positive tangent direction therefore
has a positive projection in V. Points at R = d are global minima.

Put H = span(1,i,x,Jx). The four basis vectors are orthogonal with
squared lengths 1,1,u,u. They form a scaled quaternion table by
doubling (in particular x(Jx) = u i). Pure left and right actions by
these vectors preserve H and its orthogonal complement W. On W,

    L_{Jx} = -J L_x,     R_{Jx} = -L_{Jx}.

Indeed for y = (c,e), the two components of (L_{Jx} + J L_x)y are
bc+cb + e*a + a e* and eb+be - a c* - c* a, with * denoting
conjugation. Taking real and pure parts gives the full operator

    L_{Jx} + J L_x = 2 ((Jx) 1ᵀ + x iᵀ − 1 (Jx)ᵀ − i xᵀ).

The first two terms vanish on V. The other two vanish on W as well.
The exploratory check first omitted the input components along 1 and i.
The real column then differed by 2Jx. The replay checks the full
operator on dense integer fixtures at dimensions 8, 16, 32 and 64.
Consequently G(Jx) = G(x) on W and both equal u I on H.

### Value and transverse derivatives

Conjugate the second coordinate of the doubled input and output.
Left multiplication by (p,q) then has blocks
[L_p, -R_q; R_{q*}, L_{p*}]. Squaring its Gram norm gives

    F((p,q)) = 2 ||G(p)+G(q)||²_F + 2 ||[L_p,R_q]||²_F.

Here right and left Gram matrices coincide for a fixed argument.
For its pure part z, the rank-two correction in the formula for R_z
acts on span(1,z), where both actions agree. On its orthogonal
complement the actions are opposite. Real parts add a scalar square.
The off-diagonal Gram block is [L_p,R_q] by L_{p*}=2 Re(p) I - L_p.

At (x,Jx), A = [L_x,R_{Jx}] vanishes on H by associativity.
On W it equals [L_x,J L_x] = 2 J G(x). Therefore
||A||²_F = 4(F(x) - 4u²). The diagonal contribution is 8F(x).
Dividing their combined contribution 16F(x) - 32u² by (2u)² gives the claim.

The lift identity alone checks derivatives along (h,Jh) for h in V.
For (h,-Jh), the diagonal derivative vanishes by differentiating
G(Jx) = G(x) on V. The denominator has zero derivative too.
Only the W-to-W block of the commutator derivative pairs with A.
Write X and Y for the compressions of L_x and L_h to W. Both
anticommute with J there since the projector commutes with J.
The input identities give the compression of R_{Jh} as JY even
when h is outside H, because the correction terms have range in C
or pair against C. Explicitly R_{Jh} − J L_h = 2 (i hᵀ − h iᵀ). The compressed derivative is

    [Y,JX] - [X,JY] = -J(YX+XY) + J(XY+YX) = 0.

Products here compress exactly because the other factor preserves
H and W. For variations in C in either argument, the diagonal and
denominator derivatives vanish as above. Real variations commute.
Variations by i give [J,JX] = -2X or [X,-J] = 2JX on W.
Both pair to zero with JG(x) since G(x) commutes with J and X,
and X and JX are skew. This exhausts the ambient directions.

At a stationary source the restricted identity now transfers a
positive direction in V. It also transfers a negative one if present
in V. Independently the lifted value exceeds 2d for d ≥ 4 and
R(x) > d, so the real direction gives negative curvature. More
generally, if a saddle means nearby values on both sides, projection
to V only raises R. Higher nearby values lift and the real direction
still lowers the lifted value.

### Lean statement and prior source

The source is
`gororoba-math:lean/GororobaMath/CayleyDickson/NewestLiftStationary.lean`
(commit ce5e6a3178ddac2b64861639a858e32cf5298789, sha256
762979e3b3bebf3af6f6819e842c1c4d13152b27d0a543bb35363f81df103eed).
At that commit the `lean` run 51014993728, the `rocq` run 51008915289 and the
`quick` run 51008915208 are green. The axiom audit of the `lean` run finds no
declaration outside `propext`, `Classical.choice` and `Quot.sound`.

In `CayleyDickson.Tower.NewestLift`, for x in the real tower at every level
from 1 on (dimension d ≥ 2, where a newest unit exists), `Perp.ratio_lift`
states the value identity for nonzero x in V. `lift_stationary` states that a
stationary point with R(x) > d lies in V and lifts to a stationary point with
the value 4R(x) - 8, and that the lift curves downward along 1 and keeps a
positive direction when x has one. `lift_saddle` states that a nonzero
stationary x with curvature of both signs lifts to a stationary point with
curvature of both signs. The nearby-values form of the saddle statement above,
the ten exact pairs and the compression results below lie outside the module. The Lean product is the doubling
of `Tower.mk_mul_mk` with sign table `Tower.sign`, which gororoba-math
`ci/compare_signs.sh` compares with `cd_core.cd_sign` at levels 3 to 6;
equivalence with `cd_core` at every level is no Lean statement.

Corollary 6.5 of Biss, Christensen, Dugger and Isaksen (arXiv 0905.2987v1,
[reading note](../../notes/0905.2987.md)) implies R((x,ix)) = 4R(x) - 8. Take
a = x/|x|, so that (x,ix) is a real multiple of (αa,βa) with α and β orthogonal
in C of norm 1/√2 each, the case |α|² + |β|² = 1 and |α × β| = 1/2 of the
corollary. With m(μ) the multiplicity of the eigenvalue μ of G(a),
the corollary gives the pair the eigenvalue 1 with multiplicity 8 + m(1/2),
the eigenvalue 2 with multiplicity m(1) - 4, the eigenvalue 2μ with
multiplicity m(μ) for every other nonzero μ, and the eigenvalue 0 for the rest. The sum of
squares is 4 Σ μ² m(μ) - 8, which is 4R(x) - 8. The corollary states a
spectrum; the stationarity and curvature statements do not follow from it.

## Compression on actual atlas frames

Use the three principal pivots per sign in
`docs/evidence/a5-kernel-bundles/transition_atlas.py` at w = e₁ + i e₂.
Here i denotes the complex scalar. Each frame F realifies the complex
kernel through the inverse psi map in `kernel_frames.py`. The projector
P = F(FᵀF)⁻¹Fᵀ removes dependence on the chart basis. For j = 1,2 put
B = P L^Q_(e_j) P, D = BᵀB, S = tr D + tr(B²),
V = tr(D²)/16 - (tr D/16)² and J = Σ(S + V²). The remaining 16 ambient
directions contribute zero to each trace. The kernel excludes the
real axis, so the statistic uses the unshifted rank-16 variance.

The diagonal positive twist Q = I + E₁₆,₁₆ changes only the e₁₆ output.
Every tested P kills e₁₆. Hence both compressed operators equal those
for I, although full J changes from 0 to 10841/5000. Compressed J is
9/2048 for both and 9/8 for 2I. Even scalar vanishing fails here.
Changing the normalization cannot distinguish identical operators.
The cross-block twist I + (E₂,₁₀ + E₁₀,₂)/5 gives compressed S(e₁) = 1/100
on both cone fixtures. This checks sensitivity to a visible change.
The six charts represent two fibers. They do not sample six independent
points. One fiber suffices to refute universal separation.

## Evidence and replay

The derivation above is a paper argument, and the Lean module proves the parts
named under "Lean statement and prior source". The integer and rational checks
in `record.json` cover ten pairs and two fibers. Run
`python3 scripts/cd_lift_frames.py --check docs/evidence/cd-lift-frames/record.json`
to reconstruct them. The [predictions](../a5-exceptional-fibers/structure/reaudit/slice-predictions.md)
precede the calculations.

For x and tangent v, put D = L_v and T = L_xᵀD + DᵀL_x.
The reported gradient is the maximum absolute component of
u ∇F/4 − F x. The curvature is u (tr(T²) + 2 tr(G DᵀD)) − 2 F |v|²,
the second derivative of R times u³/2. The positive test uses e_(d/2+2)
and its lift. The negative test uses the real unit in each dimension.
At d = 64 the new source e₁ + e₁₀ gives 96 and its image gives 376.
Both gradients vanish. Curvatures are 640 and −256 at the source,
20480 and −7936 at the image. At d = 32 the control e₁ + e₁₀ and
the eight choices e₁ ± e₂ ± e₁₁ ± e₁₂ give 48 and lift to 184.

Run `python3 scripts/cd_lift_frames.py --search` for the separate numerical
search. L-BFGS-B minimizes the squared gradient of R at normalized points. The optimizer receives
the raw sine starts. Twelve of sixteen runs finish within 10⁻⁶ of 16 and four
within 10⁻⁶ of 24. Each final gradient norm is below 2.5 × 10⁻¹⁴.
Starts 5 and 12 return a false optimizer success flag. These endpoints
supply zero interior witnesses under the predicted thresholds. They
leave existence open. The [observed endpoints](search.json) lie outside the exact replay.
The gate checks their summary and a directional derivative at the first start.
