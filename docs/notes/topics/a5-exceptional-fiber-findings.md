# A_5 exceptional fibers: measured results, tested hypotheses and what survives

The goal, the status of each layer by ledger count and what the latest results change:
[a5-exceptional-fiber-status.md](a5-exceptional-fiber-status.md).

The open claim `dimension32-global-topology` needs the attaching data of the A_5 zero-divisor strata: how the
kernel fibers on a nullity-8 orbit closure Y specialize as a point of Y approaches a smaller orbit Z in its closure
([kernel-bundles program](../../design/a5-kernel-bundles-nullity8-program.md)). The algebraic object is the
exceptional fiber of the blow-up of Y along the kernel-coordinate ideal I = (G) at a point of Z, with coordinate ring
the fiber cone F(I) = sum_d I^d / m I^d. Its Hilbert function h_d, dimension, degree and components describe the set
of limiting directions; the limiting kernel 8-planes along those directions are the attaching datum itself.

Every computation below runs over F_32009 with i = 10754 (a split prime, so the Q(i) inputs specialize without an
extension field), in global monomial orderings, each Singular job in a cgroup scope with `MemoryMax` and
`MemorySwapMax=0`. Results over F_p certify that reduction only; a characteristic-zero statement needs a specialization
argument (a common model over a localization of Z[i] whose standard bases, membership identities and ranks specialize
at the chosen prime), and agreement at a second prime is a consistency check rather than that argument. The retained run inputs, logs and records live under
[`evidence/a5-exceptional-fibers/working/`](../../evidence/a5-exceptional-fibers/README.md), and a result enters the
tracked record through that registry (claims.json, claims_resolved.json, certificates.jsonl) or the
[kernel-attachments evidence](../../evidence/a5-kernel-attachments/README.md) and its ledger.

## Pairs

| Pair (Y -> Z) | Ambient generators of G | Germ dimension bound on the fiber |
|---|---|---|
| X+ -> N+, X- -> N-, one isomorphism class | 15 | 3 |
| Iso (Iso -> N+ and Iso -> N- share J and the span of G) | 17 | 4 |
| E8-bar -> N+-, one isomorphism class | 21 | 4 |
| W8 -> N-, W8 -> N+, one isomorphism class | 24 | 5 |
| E8-bar -> VB | 10 | 3 (germ (4, 2, 7) in `evidence/a5-strata-regularity/README.md`) |
| X+ -> N-, X- -> N+, one isomorphism class | 3 | 3; the fiber is all of P^2 (`evidence/a5-exceptional-fibers/arcs-x/`) |

## Methods and their outcomes

**Degree-by-degree membership rank.** For each degree d, the products of d generators reduced modulo J, then exact
membership in J + m P_d in a global ordering (exact because the quotient is killed by m), Nakayama normal monomials
from the certified relations of degree d-1, and the F_p rank and left kernel with FLINT. It replaces the local `ds`
syzygy computation, which took 25,459 s against 17 s for the same X- degree-2 count. It succeeded on every pair it
ran on and certifies only the degrees it computes.

| Pair | h_1, h_2, h_3 (h_4) | New relations beyond the quadrics K2 | Cost of the largest degree |
|---|---|---|---|
| X+-, X- | 15, 51, 122, 240 | none in degrees 3 and 4 (degree 4 on X-; X+ by the sign symmetry) | 14,480 s at degree 4 (Kaggle CPU) |
| Iso | 17, 85, 265, 640, 1316 (degrees 4 and 5 at 32009 and 32029) | none in degrees 3 to 5: r_16 = 1,316 = the degree-5 K2 count at 32009 and at 32029 (1,040 s) by the linear-algebra truncated rank (1,062 s, 11,260,540 KiB on the workstation); degree 4 by the full std on an 84 GB cloud VM (std 37,629 s, basis size 1,879, reduce 5,916 s, FLINT rank 640 over 141,676 monomials) and again by the jet-truncated rank below | 37,629 s at degree 4 (full std), 3,113 s (jet, N = 13) |
| E8-bar -> N+- | 21, 83, 225 (148 quadrics at 32009 and 32029; degree 3 at both primes) | none in degree 3: r_11 = 225 = the degree-3 K2 count, computed on N- at 32009 in quotient mode (Singular export 3,506 s, 2,528,352 KiB) and in raw mode with no Singular stage (4,575 s, 34.4 GB on the workstation) with equal block ranks 49 + 42 + 67 + 67, on N- at 32029 in raw mode (4,526 s) and on N+ at 32029 in quotient mode (3,346 s); the r_N ladder reads 144, 191, 225 at N = 9, 10, 11; each N- value holds for N+ by the pair flip | 3,535 s at degree 3 (quotient mode) |
| W8 -> N- | 24, 156, 600, 1725 (degrees 3 and 4 at 32029 and 32009; degree 4 at 32009 in 1,321 s) | none in degrees 3 and 4: r_13 = 1,725 = the degree-4 K2 count at 32029 (1,440 s, 12,556,708 KiB on the workstation); r_10 = 600 = the K2 count at both primes by the linear-algebra truncated rank below (raw mode 473 s, 3,146,068 KiB at 32029; quotient mode 2,141 s at 32029 and 2,460 s at 32009); every Singular route stopped for memory first: 14 GB on the host, the 30 GB Kaggle limit after 18,999 s, the kernel's cgroup OOM on an 84 GB cloud VM (78 GB scope) after 61,304 s at 77.8 GiB resident, all inside std(J + m P_3) with 600 targets, and the jet std at N = 10 at a 24 GB cap after 5,449 s | 5,619 s, 6.7 GB at degree 2; 473 s at degree 3 (linear algebra) |
| E8-bar -> VB | 10, 34, 80, 155 | none in degrees 3 and 4; degree 5 stopped at the 12 h stage cap inside std(J + m P_5), after 9 s of products, peak 12 GB (host, 15 GiB) | 5,184 s at degree 4, 2.4 GB |

**Sign symmetries between the paired orbits.** Under t9 -> -t9, J- = eps J+ and G- = delta G+ coefficient by
coefficient for X, and likewise for W8 -> N+ against W8 -> N-; those fibers follow by y_j -> +-y_j. For E8-bar,
t9 -> -t9 alone leaves the combined G span at rank 41 of 42, and the pair flip t8 -> -t8, t9 -> -t9 carries every
generator of J+ and G+ to plus or minus the N- generator of the same index, with one sign pattern at
the three producer specializations (p, i) = (32009, 10754), (32009, 21255) and (32029, 9115) (16 J and 21 G generators). The map fixes the origin, so at each of
these specializations it induces F(I+) ≅ F(I-) through y_i -> c_i y_i, with c_i the generator signs; moving the 148
N- quadrics by these signs gives exactly the N+ quadric span at 32009 and 32029 (ranks 148, 148, union 148). Every
E8-bar -> N- certificate at these primes therefore holds for N+, and conversely. The producer derives J and G over
Q(i) and emits them only at a split prime, so the identity over Q(i) itself rests on these three specializations
until the producer's characteristic-zero generators are compared directly. Iso -> N+ and Iso -> N- have
equal J and equal G span under the identity coordinates (each G generator is plus or minus its partner). The X and W8
germs differ already at dim k[t]/(J + m^3) = 27 against 35. A profile-pruned signed-permutation sweep found these
maps and no others, but its pruning reads presentation-dependent coefficients and can reject a valid map (J_b = 2 J_a
is pruned), so it certifies only the maps it found.

**Germ fingerprints.** The quotient lengths q_N = dim k[t]/(J + m^N) separate the classes at small N and agree
within each class at all three specializations (Codex re-audit,
[`germ-checks.jsonl`](../../evidence/a5-exceptional-fibers/structure/reaudit/germ-checks.jsonl)):

| Class | Variables | J, G generators | q_2, ..., q_7 |
|---|---|---|---|
| X+-, one class | 7 | 12, 15 | 8, 27, 66, 135, 246, 413 |
| E8-bar -> VB | 8 | 17, 10 | 8, 27, 66, 135, 246, 413 |
| Iso | 6 | 1, 17 | 7, 27, 77, 182, 378, 714 |
| E8-bar -> N+-, one class | 9 | 16, 21 | 9, 39, 117, 283, 594, 1127 |
| W8 -> N+-, one class | 7 | 1, 24 | 8, 35, 112, 294, 672, 1386 |

X and E8-bar -> VB share tangent embedding dimension 7 (VB's J carries the linear form 2 t2 + t8) and every measured
length, through N = 16 in the quotient-size probes (4,746, 6,105, 7,736 at N = 14, 15, 16). Their minimal generator
counts h_1 = 15 and 10 rule out an isomorphism of the ideal pairs; an isomorphism of the germs alone is open, and it
would let the E8-bar -> VB quotient computations run in X's presentation, where std(J + m^17) took 201 s against more
than 3,600 s for VB's. Their tangent cones, computed in global orderings by the normal-cone deformation, agree in
every invariant measured: after VB's linear form, each is a double structure on a linear 4-space cut out by 9 quadrics
with Hilbert numerator 1 - 9t^2 + 18t^3 - 15t^4 + 6t^5 - t^6, so the tangent cone does not separate the germs.

**Jet-truncated membership rank.** Adding m^N to J + m P_d makes the quotient finite-dimensional, so its standard
monomials all have degree below N; cutting every product and generator below degree N (`jet`) before
std leaves the ideal unchanged modulo m^N. The rank r_N of the degree-d products modulo J + m P_d + m^N is a lower
bound on h_d and nondecreasing in N. It reaches h_d for N large by the Krull intersection theorem in the localization
(the target space I^d/mI^d is finite-dimensional and killed by m), but no N is computed in advance here, so the method
certifies h_d only when r_N equals the K2 count HF(k[y]/K2, d); a plateau below that count certifies nothing and
refutes nothing. For Iso, whose G generators have orders 2 and 3 and whose J is one homogeneous quadric, a degree-d
product has no term of degree below 2d before reduction and reduction keeps that bound, so N must exceed 2d; the
other fibers have generators of lower order (E8-bar -> VB: 8 of its 10 G generators have order 1; E8-bar -> N+-: 2 of
21), so their starting N comes from the measured filtration of their own inputs. At Iso degree 4, N = 8 gave r_8 = 0 (all 640 normal forms vanish, since N = 8 = 2d; at N = 13 every
normal-form monomial has degree 8 to 12) after 2,621 s of an
untruncated std, and N = 13 with jet-cut inputs gave r_13 = 640 over 3,105 monomials in 3,113 s with an 11 GB peak,
12 times faster than the full std stage and 14 times faster than its std plus reduction. The two membership
computations share the products and the FLINT rank script; an independent pure-Python elimination of the jet normal
forms gives rank 640, and a direct linear-algebra count of K2 in degree 4 (4,845 monomials minus rank 4,205) gives
the upper bound 640, so the lower and upper bounds meet.

**Diagonal sign group.** An exhaustive search over every subset of variables (all 2^n diagonal sign changes) finds,
for each pair at 32009, exactly a Klein four-group preserving span(J) and span(G): (t2, t4, t6), (t2, t5, t7) and
their product (t4, t5, t6, t7) for W8 -> N-, X- and Iso; (t2, t4, t6, t8), (t2, t5, t7, t8) and (t4, t5, t6, t7) for
E8-bar -> N+-; (t1, t3, t4, t7), (t1, t5, t6, t7) and (t3, t4, t5, t6) for E8-bar -> VB. No other
sign change survives; single flips enlarge the W8 span from rank 24 to 45 to 48. The W8 group holds at 32029 as well,
and at both primes every W8 generator has a pure character, (0,0) 6, (0,1) 7, (1,0) 7, (1,1) 4; the Iso generators also have pure characters, (0,0) 4, (0,1) 5, (1,0) 5, (1,1) 3 (an
earlier "mixed" reading included t3 -> -t3, which is not a symmetry, among the test flips). The Smith form of the
lattice of exponent differences within every displayed J and G polynomial has invariant factors 1, ..., 1, 2, 2 at all
27 headers of the three producer specializations, so the diagonal scalings that keep every displayed generator an
eigenvector form exactly this group of order 4 over an algebraic closure in odd characteristic; a diagonal action that
mixes generators lies outside that computation. The grading splits a
linear-algebra formulation of the truncated rank into four independent blocks whose ranks add; Singular's std does
not exploit it. The same group on every pair suggests a common origin in the Cayley-Dickson sign structure; that
origin is an inference, not a derivation.

**Truncated rank by linear algebra (`fiber_rank.py`).** The same r_N comes from finite-dimensional linear algebra
over F_p with no standard basis: V_N is the space of polynomials of degree below N, W_N the image of the ideal
(J, m P_d) in V_N, computed as the span of the truncated generators J and t_k P closed under multiplication by the
variables, and r_N the rank of all degree-d products of G modulo W_N. Products are built as jets (truncated after
every multiplication) straight from the header's J and G, every degree-d monomial in G is a product, and no previous
relation or target basis enters, so the method shares no code and no intermediate file with the Singular driver. The
closure is semi-naive (each round multiplies only the basis vectors whose pivots are new) and runs in each character
block of the Klein four-group separately, with multiplication by t_k carrying block chi to chi + chi(t_k); reductions
against the echelon basis run as float64 matrix products whose partial sums stay below 2^53, so they are exact, and
the residual rows go to FLINT's `rref`. It reproduces every Singular value it was checked against:

| Pair, prime | d | N | r_N | Singular value it reproduces | Seconds |
|---|---|---|---|---|---|
| Iso, 32009 | 3 | 9, 10, 11 | 216, 265, 265 | jet ladder 216, 265, 265; h_3 = 265 | 8, 15, 27 |
| Iso, 32009 | 4 | 13 | 640 | full std and jet ladder, h_4 = 640 | 314 |
| Iso, 32029 | 4 | 13 | 640 | jet ladder, h_4 = 640 | 281 |
| E8-bar -> N-, 32009 | 2 | 6, 7, 8 | 65, 65, 83 | h_2 = 83 (13,827 s on Kaggle) | 7, 18, 53 |

Engine v6 (sha256 prefix 130f35904d21f5b4) replays every row of this table with identical r_N, and passes an
integer-only oracle on 972 small-ring cases in raw, unsplit, direct and quotient modes plus 21 fixtures built from
reviewer counterexamples (signed products inside a monomial, characteristic 2, absent character blocks, one-letter
variable names in Singular output). It then certified, at the K2 count and with no Singular value to reproduce:

| Pair, prime | d | N | r_N | K2 count | Seconds, peak |
|---|---|---|---|---|---|
| W8 -> N-, 32029 | 3 | 9, 10 | 551, 600 | 600 | 200 (raw, N = 10) |
| W8 -> N-, 32009 | 3 | 10 | 600 | 600 | 243 (quotient) |
| W8 -> N-, 32029 | 4 | 13 | 1,725 | 1,725 | 1,440, 12.6 GB |
| Iso, 32009 | 5 | 15, 16 | 1,195, 1,316 | 1,316 | 1,062, 11.3 GB (N = 16) |
| E8-bar -> N-, 32009 | 3 | 9, 10, 11 | 144, 191, 225 | 225 | 3,535 quotient, 4,575 raw (N = 11) |
| W8 -> N-, 32009 | 4 | 13 | 1,725 | 1,725 | 1,321, 12.5 GB |
| Iso, 32029 | 5 | 16 | 1,316 | 1,316 | 1,040, 11.5 GB |
| E8-bar -> N-, 32029 | 3 | 11 | 225 | 225 | 4,526 raw, 34.4 GB |
| E8-bar -> N+, 32029 | 3 | 10, 11 | 191, 225 | 225 | 3,346 quotient |
| X-, 32009 | 5 | 15, 16, 17, 19, 20 | 201, 201, 296, 417, 417 | 417 | 10,313 quotient (N = 17, v6); 3,784, 5.2 GB (N = 19, v7, Kaggle 4-core Xeon); 6,727, 6.9 GB (N = 20) |
| E8-bar -> VB, 32009 | 5 | 16 | 266 | 266 | 698 quotient (v7, workstation) |

A value below the count bounds h_d from both sides (W8 degree 3, N = 9: 551 <= h_3 <= 600; X- degree 5, N = 17:
296 <= h_5 <= 417), and the X- ladder repeats 201 at N = 15 and 16 before rising to 417 at N = 19, a second measured
plateau. The X- degree-5 and E8-bar -> VB degree-5 rows come from engine v7 (products built from the quotient
multiplication tables, sha256 prefix a197799d97287b78), whose records bind engine and header hashes, d, N and rank.


The four block ranks add to the unsplit rank (Iso degree 3, N = 9: 54 + 50 + 56 + 56 = 216, and the W_N ranks
409 + 388 + 387 + 387 = 1,571 in both forms), and enumerating every monomial multiple of every generator instead of
the closure gives the same r_N (Iso degree 3, N = 9: 216). The E8-bar -> N- degree-2 ladder sits at 65 for N = 6 and
7 and jumps to 83 at N = 8: a measured plateau below h_d, which is why a plateau certifies nothing.

**Pivot saturation of the Rees ideal (H : g^inf, then t = 0).** The pivot is a nonzerodivisor modulo J on every pair
tried, and J is prime on the six pairs of ledger row A5-027 at both primes, so the route is valid. It never
finished:

| Pair | Pivot | Limit reached | Peak |
|---|---|---|---|
| X- | G_11, 64 terms | 3 h, 12 h, 12 h | 9.4 GB |
| Iso | G_16, 41 terms | 6 h | about 10 GB |
| E8-bar -> VB | G_3, 9 terms | 2 h | |
| E8-bar -> N+ | G_19 | 10 h (cloud VM, 78 GB cap) | 72 GB |
| E8-bar -> N- | G_19 | stopped | |
| W8 -> N- | | cloud VM lost contact after 25 min at 13 GB; incomplete, not a stall | |

**Candidate-ideal verification (std of a candidate L with L : g = L).** On E8-bar -> VB, std(L) in 18 variables
passed 3 GB in 14 minutes without finishing.

**Full Rees-graph elimination with msolve.** E8-bar -> N+ died in the degree-7 F4 step (407,116 pairs) under every
cap tried. E8-bar -> VB on a Kaggle TPU VM reached a degree-16 matrix of 86,010,243 x 87,648,606 at about 209 GB
resident after about 2 h before the session ended; extrapolated growth puts degree 19 near 9.2 h, past one session.

**Global minimal-prime decomposition first (`minAssGTZ`).** The generic coordinate change densifies the input: Iso
ran 40,000 s without a result. Taking the radical first and `minAssChar` decomposes X- in 1 s.

**Structure of the quadric ideal K2** (radical, minimal primes as projective dimension and degree, 3 GB, 600 s):

| Pair | K2 radical | Radical Hilbert function | Minimal primes |
|---|---|---|---|
| X- | no | 12, 45, 112, 225 | one: (3, 12) |
| E8-bar -> N+- | no | 16, 69, 195, 440 | two: (4, 11), (3, 4), computed on N+ and again on N- (9 and 14 linear generators, 12 s, Kaggle CPU), as the pair flip requires |
| E8-bar -> VB | yes | 10, 34, 80, 155 | two: (3, 3), (3, 4) |
| Iso | radical on 12 of 17 affine charts (8,000 s per chart); 5 charts unfinished | | one facstd piece, projective dimension 4, degree 23; prime split not reached (whole-ideal `minAssChar` and `minAssGTZ` each past 41,000 s) |
| W8 -> N- | yes | 24, 156, 600 | K2 = P cap (K2 : P), checked by recomputing the intersection: P is of projective dimension 5 and degree 20 with 9 linear generators (the unique minimal prime of facstd piece 1, `minAssChar` 1,114 s; the global radical test took 24,548 s; the kernels report seconds in fields named `_ms`) and contains K2; K2 : P has projective dimension 5, degree 30 and 131 generators (quotient 26 ms); all at p = 32009, where K2 has the same Hilbert series as at 32029, so the degrees add to 50; P and K2, hence K2 : P, are fixed by the diagonal Klein four-group; K2 : P is geometrically prime at p = 32009 and p = 32029, and K2 radical at 32029 (QRNG point sections, [structure/w8-kp](../../evidence/a5-exceptional-fibers/structure/w8-kp/README.md); `minAssChar` on facstd piece 2 had run past 41,000 s) |

The quadric schemes V(K2) have projective dimension 3 and degree 12 (X-), 4 and 11 (E8-bar -> N+-), 5 and 50 (W8,
h = 24, 156, 600, 1725), 3 and 7 (E8-bar -> VB, h = 10, 34, 80, 155). Each dimension where a germ bound exists
equals that bound.

**Formal arcs on E8-bar -> VB.** The tangent cone of the strict transform has dimension 4 and degree 2 and is not
reduced; its support is the linear space V(t2, t8, t5 - t6, t3 + t4). The strict transform has Jacobian rank 3, not 4,
over that space, so a Hensel lift at order 1 has a singular Jacobian (det M = 0). On the normalization of the strict
transform each point of that space carries two smooth branches, the 16 x 16 Jacobian is invertible, and Hensel lifting
gives a unique formal arc per branch with valuation 2. The leading G-vector F(u) is rational in (u1, u2, k) after
u3 = -2k/(k^2 + 3); it was reconstructed by interpolation from 48 points per branch and agrees on 8 further points per
branch. All 9 generators of the degree-4 prime vanish on F(u), and the projective map has generic rank 3 over
F_p(u1, u2, k), so the arcs sweep the degree-4 component. All 7 generators of the degree-3 prime are nonzero on both
branches and on every numerical arc in the charts t1 = 1 and t3 = 1. Both primes are geometrically irreducible by
explicit rational parametrization; Singular's absolute decomposition refuses positive characteristic.

**Second prime.** Inputs at p = 32029, i = 9115 are regenerated from the Q(i) producer for all ten slugs, and the
regeneration at 32009 reproduces six computed inputs byte for byte and the others up to term order, sign or an
equivalent generator presentation. Degree-by-degree membership ranks at 32029 equal those at 32009 for E8-bar -> VB
(34, 80), X- and X+ (51, 122, with 69 quadrics), Iso (85, 265, with 68 quadrics), W8 -> N- (156) and E8-bar -> N+-
(83, with 148 quadrics each); each is a fiber-cone rank from its own degree driver run, not a value of
HF(k[y]/K2, d). Iso degree 4 at 32029 reaches r_13 = 640 by the jet-truncated rank (3,877 s, 10.9 GB resident),
equal to the 32029 K2 count 4,845 - 4,205 = 640 from the 68 quadrics of the 32029 degree-3 relations, so
h_4 = 640 holds at both primes; a pure-Python elimination of the 640 normal forms over 3,105 monomials returns the
same rank.

**Nullity-16 boundary fibers.** Eight fibers complete: a projective plane (B9), a conic (V) and points (VB, Va).
Ten rows stop at the modular Rees-fiber stage.

## Operational failures and their mechanisms

| Failure | Mechanism | Rule it fixed |
|---|---|---|
| X+ degree 3 killed with 6.7 GB resident and 22 GB free | `prlimit --as` caps reserved address space, not memory | cgroup `MemoryMax` only |
| Nullity-16 producer: Singular "no more memory" at 2.5 GB | a Python helper set `RLIMIT_AS` to 4 GiB in the parent; every Singular child inherited it | a solver driver sets no address-space limit |
| Orphaned Singular processes after a timeout | the outer timeout killed Python before its process-group kill ran | SIGTERM raises SystemExit; a finally block kills and reaps the group |
| A 24 h E8-bar -> VB run that no deadline stopped | a deadline-extension script stopped the `timeout` supervisor with SIGSTOP | extend a deadline with a new timer or a cgroup, never by stopping the supervisor |
| Session killed with every job, 2026-10-29 09:45 UTC | systemd-oomd acts on the whole user-session slice at high memory pressure | each heavy job in its own capped scope; reachable caps below physical memory |
| W8 degree 2 exit 137 at 6 GB | the job's own cgroup limit | passed at 12 GB |
| Kaggle TPU v5e-8 never assigned in 6 h | one batch TPU slot per account, held by a queued version the API cannot cancel | delete the queued kernel in the web UI, then push |
| Iso degree 4 and W8 degree 3, first cloud attempts, killed at 20:40 UTC | the trial VMs carried a DevTestLab daily auto-shutdown | disable the schedule at VM creation |
| E8-bar -> VB chart-5 run killed 10.2 h in | a job-keyed watcher deallocated the VM it shared with the finished Iso job | copy and hash-verify the whole work tree and confirm zero live solver processes before deallocating; never co-locate under a job-keyed deallocator |
| W8 degree 3 killed at 77.8 GiB after 61,304 s | the untruncated std(J + m P_3) reached the 78 GiB scope limit; the partial basis lives only in RAM | bound the problem (jet truncation) before buying memory |
| Copied-back cloud archives lost on a session restart | they sat in the session's temporary scratch directory | run state and results live in the repository's ignored `docs/local/`; recovered from the VM disks |
| Truncated rank 0 at Iso degree 4, N = 8, after 2,621 s | N at or below the products' m-adic order 2d, and untruncated inputs carried into std | start N above 2d and cut inputs below degree N first |

## Hypotheses tested against the data

**The fiber cone is generated by its quadric relations, F(I) = k[y]/K2.** Survives through degree 4 on E8-bar -> VB
(h_4 = 155 equals the quadric value, no new relation), on X (h_4 = 240), on W8 (h_4 = 1,725 at both primes) and on Iso (h_4 = 640, by the full std and
by the jet-truncated rank), through degree 5 on Iso at both primes (h_5 = 1,316), and through degree 5 on E8-bar -> N+- at both primes (h_5 = 952: N- by the N = 18 rank, N+ by the t8/t9 sign isomorphism).
It holds in every degree at both primes on E8-bar -> VB (A5-005), W8 (A5-066), Iso (A5-067) and the header slices of
E8-bar -> N+- (A5-559), and over Q(i) on E8-bar -> VB (A5-597). On E8-bar -> VB the fiber is thus all of V(K2), degree-3
component included; the degree-4 component alone would have a Hilbert function growing like 4d^3/6 against 7d^3/6.

**The quadric ring k[y]/K2 is Cohen-Macaulay.** Survives for E8-bar -> VB, Iso and W8 -> N-; falsified for X- and
E8-bar -> N-. A graded quotient of Krull dimension a is Cohen-Macaulay exactly when a general linear system of
parameters is regular, that is when the quotient by a general linear forms has length equal to the degree e; a
non-general choice can only raise the length, and one choice with length above e proves the ring not Cohen-Macaulay,
since every system of parameters of a Cohen-Macaulay ring is regular. At 32009 the lengths are 7 = e (E8-bar -> VB, a = 4, minimal free
resolution linear with Betti numbers 21, 70, 105, 84, 35, 6), 23 = e (Iso, a = 5), 50 = e (W8, a = 6), against 15 > 12
(X-, a = 4, whose resolution has projective dimension 14, so depth 1) and 20 > 11 (E8-bar -> N-, a = 5, as its
non-equidimensional V(K2) requires). The h-vectors are 1, 6 (VB), 1, 12, 10 (Iso) and 1, 18, 27, 4 (W8). The linear
resolution makes V(K2) of E8-bar -> VB 2-regular, so by Eisenbud, Green, Hulek and Popescu (arXiv math/0404517,
Theorem 0.4) it is a linearly joined union of varieties of minimal degree; computed directly, its components are a
threefold of degree 3 spanning a P^5 and a threefold of degree 4 spanning a P^6, each of minimal degree in its span,
meeting in the P^2 where the two spans meet, and K2 is their intersection.
Consequence: a Cohen-Macaulay k[y]/K2 has only minimal associated primes, all of dimension a, so a nonzero L/K2
has dimension a and lowers the multiplicity. For E8-bar -> VB, Iso and W8, F(I) = k[y]/K2 in every degree exactly
when the analytic spread of I is a and the multiplicity of F(I) is e, that is (4, 7), (5, 23) and (6, 50); this route
does not need K2 radical. The degree-by-degree data cannot decide it, since equal Hilbert functions through degree 5
leave the multiplicity of F(I) open; the multiplicity is an asymptotic invariant, and computing it is the arc program.
For E8-bar -> VB the criterion sharpens: the analytic spread is already 4, because the degree-4 component lies
in the fiber (A5-015: an interpolated family over F_32009, not a symbolic lift), and a Cohen-Macaulay F(I) has multiplicity sum h_i >= 1 + h_1 = 1 + (10 - 4) = 7 while every
4-dimensional quotient of k[y]/K2 has multiplicity at most 7, so F(I) is Cohen-Macaulay exactly when
F(I) = k[y]/K2.
For W8 -> N- the criterion becomes geometric. Each certified degree d <= 4 is a sandwich: the truncated rank r_N
bounds h_d from below, and the 144 degree-2 relations of the membership receipt, all in L, bound it from above by the
K2 count, so every relation of F(I) through degree 4 lies in the ideal of the 144 quadrics, and a relation outside K2,
if one exists, starts in degree 5 or later, where no finite ladder closes the question. V(K2) has projective dimension
5, the germ bound, and K2 = P cap (K2 : P) is radical with rad P prime of degree 20 and K2 : P of degree 30 (K2 : P lies
outside P, or the degrees could not add to 50). Because a Cohen-Macaulay k[y]/K2 has only top-dimensional
associated primes, F(I) = k[y]/K2 exactly when Proj F(I) contains V(P) and every component of V(K2 : P): a fiber
inside V(P) has multiplicity at most 20, one inside V(K2 : P) at most 30, and set-theoretic equality forces
multiplicity 50 since each component then counts at least once. Arc families reaching a general point of each
top-dimensional component decide it. At p = 32009 and p = 32029 K2 : P is geometrically prime of degree 30
([structure/w8-kp](../../evidence/a5-exceptional-fibers/structure/w8-kp/README.md)), so the targets are exactly V(P) and
V(K2 : P).

**The fiber cone F(I) is Cohen-Macaulay.** Falsified for E8-bar -> N+-, open for the same-sign X pair. By
D'Cruz, Raghavan and Verma (arXiv math/0212119, Theorem 2.1) a Cohen-Macaulay F(I) of dimension a has (1 - t)^a
times its Hilbert series a polynomial with nonnegative coefficients; the certified degrees alone give 1, 16, -12, 10
for E8-bar -> N+- at a = 5, where the formal-arc certificates (`arcs/`) put L inside sqrt(K2) and K2 inside L, so the
analytic spread is 5 at both primes (A5-014). For X- the same test gives 1, 11, -3, 4, -1 at a = 4, but the spread is
4 only if the fiber support is V(K2), which no arc certificate shows (A5-022); the claim stays open (A5-245). The
opposite-sign X fibers are polynomial rings, hence Cohen-Macaulay (A5-001). For E8-bar -> VB, Iso and W8, where
the same numerators are nonnegative and terminate, k[y]/K2 is Cohen-Macaulay at both primes (A5-010) and
equals F(I) there (A5-005, A5-067, A5-066).

**The fiber cone is reduced.** Falsified for X- and E8-bar -> N+-. Their radicals contain 3 and 5 linear forms
outside K2, and since F(I) agrees with k[y]/K2 in degree 1, those forms are nilpotent in F(I). This makes the graded
ring F(I) nonreduced; the exceptional fiber Proj F(I) is nonreduced only if a nilpotent survives on some chart, since
nilpotents supported at the irrelevant ideal vanish on Proj (k[x,y]/(x^2, xy) is nonreduced with reduced Proj), and
deciding that needs the saturation of L. The reduced support lies
in a P^11 (X-) and a P^15 (E8-bar -> N+-). Survives for E8-bar -> VB at the level of K2. Untested for Iso and W8.

**The exceptional fiber is irreducible.** Falsified for V(K2) of E8-bar -> VB (degrees 3 and 4) and of E8-bar -> N+-
(dimensions 4 and 3, so not even equidimensional), which also refutes the irreducible 2 x 7 scroll proposed for
E8-bar -> VB. Survives for X-. Falsified for the fiber of E8-bar -> VB itself, which contains both components of
V(K2) at both primes (A5-015, A5-016) and over Q(i) (A5-597).

**The limiting kernel is the same along every path into Z.** Falsified for the instances of the nullity-8 record,
which found path-dependent boundary limits. For the five fibers here the data bound V(K2), not the actual fiber
support, from below only through the certified degree-4 component of E8-bar -> VB, so path dependence on each of them
needs its own arc families with two distinct limiting planes, or a positive-dimensional image of the fiber in the
Grassmannian.

**Sign-paired orbits have isomorphic fibers.** Survives for X+ with X-, W8 -> N+ with W8 -> N- and E8-bar -> N+ with
E8-bar -> N- by explicit diagonal sign symmetries (t9 alone for the first two, t8 and t9 together for E8-bar). The
doubling automorphism (a, b) -> (a, -b) of A_5 proves it for every pair in every characteristic: it exchanges X+ and X-,
V^a_+ and V^a_-, N+ and N-, preserves the other closures and every nullity, and commutes with the kernel map
(`evidence/a5-exceptional-fibers/structure/`). The X+ quadric ideal at 32029 (`working/runs/k2struct/xp_p2.sing`, radical plus `minAssChar`)
reproduces the X- structure at 32009 line for line: K2 and its radical are projective threefolds of degree 12, K2 is
not radical, h = 15, 51, 122, 240 for K2 and 12, 45, 112, 225 for the radical, and the single minimal prime has
projective dimension 3, degree 12 and three linear generators. For E8-bar the pair flip explains the equal Hilbert
functions (21, 83, 225) and the shared minimal-prime types (4, 11) and (3, 4) that were first read as evidence only.
Each symmetry induces a graded ring isomorphism F(I+) ≅ F(I-), y_i -> c_i y_i, in every degree, so a degree certified
on one side holds on the other with the same strength; `build_registry.py` records it as `transported_from`, citing
the sign-isomorphism witness. W8 -> N+ and X+ at 32009 and E8-bar -> N+ in degrees 2 and 3 at 32009 rest on it.

**Results at 32009 hold in characteristic zero.** Two primes agree on every degree computed at both (listed under
Second prime); agreement at two primes is a stability check, and a characteristic-zero statement needs a modular
argument with controlled bad primes. Neither bound transfers by itself: rank over F_p is at most the rank over Q(i)
only for one fixed matrix, while the truncated rank is the difference
rank [W_N; P_d] - rank W_N. A common integral ambient model and compatible matrix reduction are required, and the
lower bound additionally needs rank_Q(i) W_N = rank_F_p W_N; good reduction of J + m^N alone does not control the
subtracted rank. The upper bound separately rests on exact characteristic-zero membership identities.
Falsifier: any h_d at 32029
that differs from 32009; a mismatch alone shows instability, and naming the exceptional prime needs a third.

**A completion by Groebner elimination fits this hardware.** Falsified for every formulation tried: pivot
saturation (six stalls, up to 72 GB), candidate-ideal std, full-graph msolve, local orderings and minAss-first.
Raising caps changes the wait, not the algorithm.

**Order-1 arcs suffice to certify each component.** Falsified on E8-bar -> VB by the singular Jacobian over the
non-reduced tangent cone; arcs on the normalization replace them.

## What survives

- E8-bar -> VB: Hilbert function equal to the quadric values through degree 5 at 32009 (h_5 = 266); the fiber
  contains the geometrically irreducible degree-4 three-fold, certified over F_32009 by a dominant arc family, and the
  degree-3 component, certified at both primes by arcs through a special point of the parametrization (A5-016), and both over Q(i) (A5-597); the
  arcs of charts 3, 5 and 7 all land in the degree-4 component.
- X-: Hilbert function equal to the quadric values through degree 5 at 32009 (h_5 = 417); V(K2) has one irreducible reduced support of projective dimension 3 and degree 12 inside a P^11, and the fiber
  has 3 nilpotent linear directions; the fiber's support lies in that threefold and equals it only with an arc
  certificate, and the nilpotent part needs a scheme-theoretic construction rather than arcs.
- Iso: Hilbert function equal to the quadric values through degree 6 at both primes (h_4 = 640 by two methods,
  h_5 = 1,316, h_6 = 2,422 at N = 19 with r_18 = 2,253 below it, [iso-d6-n19-laptop](../../evidence/a5-exceptional-fibers/iso-d6-n19-laptop/README.md)); K2 radical, Cohen-Macaulay and geometrically prime of degree 23 at both primes
  ([structure/iso-k2](../../evidence/a5-exceptional-fibers/structure/iso-k2/sections/README.md)), so Iso arcs need the one target V(K2).
- W8 -> N-: Hilbert function equal to the quadric values through degree 4 at both primes (h_4 = 1,725); K2 radical, equal to P cap (K2 : P) with V(P) the geometrically irreducible degree-20 component and K2 : P of projective
  dimension 5 and degree 30, geometrically prime, at both primes (structure/w8-kp, no primality of P used); h_5 = 4,116 at 32009 (r_16, two product sets); W8 -> N+ follows through the t9 isomorphism; F(I) = k[y]/K2 holds exactly when
  arcs reach every top-dimensional component of V(K2); arcs reach V(P) at both primes (analytic spread 6), and
  V(K2 : P) lies in the fiber too (linear 3-spaces over the base locus of the point blowup sweep a 5-dimensional set
  of V(K2 : P) outside V(P) at both primes; [structure/c30-bounded](../../evidence/a5-exceptional-fibers/structure/c30-bounded/README.md),
  ledger row A5-066), so F(I) = k[y]/K2 for W8 at both primes in every degree, proved after the Codex and Grok
  adversarial reviews repaired the Cartier twist and the exact v2-divisibility of the slice step; h_6 = 8,624 and
  h_7 = 16,416 follow without a rank run.
- Last-jump law (ledger row A5-244): on Iso, W8 -> N- and X- the rank ladder's last jump into the K2 count is
  (2d+1)^2 and splits by character block by the closed form of the trends record (block 0 (2 floor(d/2) + 1)^2, block 1 d(d + 1), blocks 2 and 3 the rest in halves); the parity classes of the box k[x, y]/(x^{2d+1}, y^{2d+1}) sum to the same total but split as (d + 1)^2, d(d + 1), d(d + 1), d^2 and do not match the blocks, and no ring is identified. Fitted on
  ten Iso and W8 cells and two X- cells, it met four cells out of sample: Iso d = 6 (r_18 = 2,253, blocks
  583/568/551/551, predicted before the run) and X- d = 2, 3 and 4
  ([xm-lown](../../evidence/a5-exceptional-fibers/xm-lown/README.md): jumps 25, 49 and 81 split 9/6/5/5, 9/12/14/14
  and 25/20/18/18). The closing N is 3d + 1 on Iso and W8 and 4, 8, 11, 15, 18 at d = 1 to 5 on X-, which fits
  floor(7d/2) + 1 (hypothesis, predicts N = 22 at d = 6). E8-bar -> N- follows its own law (last jump 81 at d = 5 with
  blocks 18/21/21/21).
- Coverage (`claims_resolved.json`, rank certificates only): every pair is certified through degree 5 at both primes, and X,
  Iso and E8-bar -> VB through degree 6 at both primes (88 of 96 cells). W8 holds in degree 6 and every higher degree
  by the C30 proof, which the rank registry does not carry, and E8-bar -> N- and E8-bar -> N+ degree 6 are h_6 = 1666 by arc-jet ranks on each header (A5-335).
  All certificates hold over F_p only.
- E8-bar -> N+- (one class by the pair flip): Hilbert function equal to the quadric values through degree 3 at both
  primes (h_3 = 225, by two eliminations at 32009); non-reduced, and V(K2) not equidimensional, with minimal primes
  (4, 11) and (3, 4).
- Exact degree-by-degree rank, its jet-truncated form (certifying only at the K2 count) and arc families with exact
  containment checks are the working methods; the global elimination formulations tried (pivot saturation,
  candidate std, full-graph msolve, untruncated std beyond 78 GB) are retired, while bounded homogenized or
  Macaulay-matrix formulations remain untested.

## Prior work and neighboring theory

Four independent searches (zbMATH Open and web queries, a Codex search with 15 resolved identifiers, a Grok search
with 18, and a whole reading of the papers below) find no work that computes these fiber cones, their Hilbert
functions or these exceptional fibers; a fingerprint search of every PDF and text file in the owner's workspace
repositories (4,019 distinct PDFs with a text layer) and of OEIS finds none of the five Hilbert-function sequences,
the two OEIS matches being closed forms forced by an h-vector (E8-bar -> VB is A007584, the Hilbert function of every
4-dimensional quotient with h-vector (1, 6), the 2-regular threefolds of degree 7 among them). The closest prior work studies the same algebra on the open stratum: Skiouris,
"Aphanics at the pathion level" (Zenodo record 22082732, 2026; [note](../papers/skiouris-2026-aphanics-pathion.md))
stratifies the zero-divisor locus of the 32-dimensional algebra (kernel dimension 12 or 4 at dyadic basepoints,
Proposition 2.2) and computes the curvature and holonomy of the kernel bundle there, and "Algebraic hiddenness in the
sedenion algebra" (Zenodo record 22016333; [note](../papers/skiouris-2026-algebraic-hiddenness.md)) does the same at
dimension 16; neither takes limits at a stratum boundary, blows up or computes a fiber cone. The zero-divisor
zero-divisor and annihilator loci on which the stratification rests go back to Moreno (arXiv q-alg/9710013,
math/0512517), while the nullity-8, 12 and 16 orbit closures and their relations are this repository's; Zhilina (arXiv 2608.26893,
2608.28176) adds annihilator dimensions and orthogonality graphs, and Chan and Dokovic classify the sedenion
subalgebras. The neighboring arXiv papers named here, each read whole, supply no theorem whose hypotheses the A_5 ideals
are known to meet: Kustin, Polini and Ulrich (arXiv 1505.05210, Theorem 9.1, Corollary 9.3) need a homogeneous,
linearly presented height-3 Gorenstein ideal in a polynomial ring; Corso, Ghezzi, Polini and Ulrich (arXiv
math/0302241, Theorem 2.2) require, in their hypothesis (b), at most two homogeneous minimal generating relations in
degrees at most t when n >= ell + 2 (at most one when n = ell + 1), against 21 to 148 quadrics here; Cooper and
Price (arXiv 2104.13811) and Ansaldi et al. (arXiv 2512.16165, characteristic 0) treat homogeneous determinantal,
Pfaffian and Hankel ideals in polynomial rings; Kumar and Venugopal (arXiv 2302.07486, Theorem 3.12) prove Koszul
and Cohen-Macaulay diagonal subalgebras of the Rees algebra of a submaximal-Pfaffian ideal, a setting these ideals do
not enter, and I is not of linear type here, since a linear-type ideal has a polynomial fiber cone and
h_2 < C(h_1 + 1, 2); Ghorpade and Krattenthaler (arXiv math/0105151) transfer only to dimensionally proper
sections; Jeffries, Montano and Varbaro (arXiv 1308.0582, Theorem 3.1) need a standard graded domain, one generating
degree, maximal analytic spread and their saturation condition. D'Cruz, Raghavan and Verma (arXiv math/0212119, Theorem 2.1) give the one criterion that applies, used above.
Since L_a is skew for pure a (Zhilina, arXiv 2608.28176, Lemma 2.10 and Proposition 2.12), each nullity locus is a
linear section of a Pfaffian locus of the generic 32 x 32 skew matrix, not dimensionally proper at nullity 12 and 16;
Bertram (alg-geom/9707001, Theorem 3.3, p. 14) and Massarenti (arXiv 1803.09011, Construction 2.3) give the space of
complete skew forms as the ambient blow-up, without a fiber cone. Eisenbud, Green, Hulek and Popescu (arXiv math/0404517, Theorem 0.4) classify the 2-regular reduced schemes as
linearly joined unions of varieties of minimal degree, which describes V(K2) of E8-bar -> VB. Conca, Herzog and Valla
(J. Reine Angew. Math. 474 (1996) 113-138) compute special fibers of rational normal scroll ideals by Sagbi bases, and
Conca, Herzog, Trung and Valla (Amer. J. Math. 119 (1997) 859-901)
treat diagonal subalgebras of blow-ups of projective spaces; both are identified neighbors not yet read against
that ring, so no theorem of theirs is claimed to transfer. The reading
copies live in the owner's documents repositories.

## Ledger of hypotheses

The claim ledger is the pair [ledger.tsv](../../evidence/a5-exceptional-fibers/ledger.tsv) and
[ledger_resolved.tsv](../../evidence/a5-exceptional-fibers/ledger_resolved.tsv): one row per claim of the program
(equations, structural statements, methods and operational findings), with its status after justification and
falsification (proved, certified, survives, open, refuted, rejected, superseded, stalled, boundary), the deciding
basis in words, the evidence paths, the falsifier and the date of the last change. The first file holds the rows whose
deciding test is owed (survives, open, stalled, boundary) and the second the rest, refuted and superseded rows
included, so the ledger records what was tried and what it cost as well as what survives. No row is deleted.
`"$PYTHON" docs/evidence/a5-exceptional-fibers/ledger.py --check` validates it (status vocabulary, unique ids,
existing evidence paths), `--summary` counts it, `--open` lists what remains to decide, and `--sort` files each row after an edit or a merge. A new result enters the
ledger in the change that retains its evidence; the sections above explain the results the ledger rows cite.
The per-degree rows h_d (every fiber, prime and degree d = 1..6) come from `claims_resolved.json` and `claims.json` with corrections the
registry cannot yet carry (#753), because it records rank certificates only: W8 -> N- h_5 = 4116 at 32009 (two product
sets); W8 in every degree at both primes and both signs by the C30 proof (A5-066, so h_6 = 8624 and h_7 = 16416 with no
rank record). E8-bar -> N+ degree 5 is certified by transport from N- once `n18-laptop/` is among the scan roots.

## Roadmap

Ordered by information per hour. Each item names its acceptance and the result that would falsify the hypothesis it
tests; the ledger row it enters is named where one exists.

1. **X- degree 6** (done at both primes, 2026-11-09; `../../evidence/a5-exceptional-fibers/xm-lown/`). The preregistered
   ladder met: r_20 = r_21 = 496, r_22 = 665 with blocks 181/178/153/153, the last jump 169 split 49/42/39/39 (A5-244),
   closing at N = 22 = floor(7d/2) + 1; h_6 = 665 for X- (A5-167) and X+ (A5-155). At p = 32029, r_21 = 496 and r_22 = 665
   with the same blocks (A5-173, A5-161); the plateau r_20 = r_21 = 496 holds at both primes (`xm-lown/xmnm_d6_n20_p32029.json`).
2. **C30 as a family of planes** (minutes per point). Two-plane test rank [M(p) | M(q)] for distinct p, q in U: 8 means
   general planes are disjoint, below 8 means they meet; then the determinant locus of the Newton and (v4, v5) blocks
   over F_p[b, c], one point per component, to test whether every fiber over P(L0) is a linear 3-space. Falsifier of
   "every": a point with fiber-cone dimension or rank M(p) other than 4.
3. **Iso by the same local route** (hours). V(K2) for Iso is prime of degree 23 and projective dimension 4; a fiber-cone
   plane family over the base locus of the point blowup of the Iso V(J), with Jacobian rank equal to the cone dimension
   at one point, would give F(I) = k[y]/K2 for Iso in every degree as C30 did for W8. Falsifier: a rank below the cone
   dimension at every point of a sample, or a base locus that misses V(K2).
4. **Engine v11 defects** (`../../evidence/a5-exceptional-fibers/working/azure-cases/w8-d6-n19.md`, reassessment):
   the preflight's walk and echelon terms, the marshaling transient of `Echelon.insert`, the four-basis block update,
   the copy of every basis in the first closure round, the per-generator rebuild of L and the exit before the per-block ranks print. Acceptance: the d = 4 W8 cell reruns
   with byte-equal ranks and a preflight within 1.3x of the measured peak. Precondition for any W8 degree-6 run, which
   would be an engine test against the known r_19 = 8,624 with blocks 2,198 / 2,170 / 2,128 / 2,128.
5. **Registry carries proved equalities** (#753): a `proof` lower-bound kind in `build_registry.py` that names the ledger
   row and evidence, so `claims_resolved.json` shows W8 for d >= 6 and the transports.
6. **E8-bar -> VB degree-3 component**: settled by the arcs through k = -9 of the parametrization
   ([arcs-vb](../../evidence/a5-exceptional-fibers/arcs-vb/README.md), A5-016, A5-597). The chart search that preceded it: chart 5 (t5 = 1):
   `normal()` returns in 359 s with one ring of 21 variables and 382 relations, and its 14 arcs with finite lead all land
   in the degree-4 component. Chart t7 = 1 (`working/build/arc/chart_t7.sing` and `.log`, OCI A1): the strict
   transform there is radical of dimension 4 (the script's "prime?" line tests reduce(radical(S7), S7) = 0, which
   is radicality; `chart_t7_primes.sing` on OCI A1 then returns one minimal prime equal to S7, so S7 is prime), and the default `normal()`
   returns in 2,298 s with one ring of 12 variables and 284 relations (2 h 3 min, 5.2 GiB in all); `normal(S7,
   "isPrim")`, valid only if S7 is prime, returns the same ring in 7 min 31 s and writes it (`chart_t7_norid_1.txt`: four new elements T(1) to T(4)); its arcs are not yet run. The exceptional divisor lies
   over P(L), L = V(t2, t8, t5 - t6, t3 + t4) with coordinates (t1 : t3 : t5 : t7) (`working/build/arc/arc-report.md`,
   step 2), so chart t7 = 1 adds only the point t1 = t3 = t5 = 0 to the charts t1, t3 and t5 (inference). Generic
   order-1 arcs there repeat chart t1 and land in V(P2); a family dominant onto the 3-dimensional V(P1) needs a
   2-dimensional stratum such as the plane t1 = 0 plus one jet parameter (order-2 arcs), where chart t3 tested only
   four points. Falsifier of the inference: an order-1 arc of chart t7 with t1 nonzero whose leading vector leaves
   V(P2). It survives (`working/build/arc/t7arcs.sage`, logs `t7arcs_o4.log`, `t7arcs_plane_o4.log`,
   `t7arcs_apex_o12.log`; build host, Sage, minutes): 20 order-1 arcs over ten points with t1 nonzero and 14 over
   seven points of the plane t1 = 0, each with all 284 normalization relations vanishing through s^4, have
   s-valuation 2 and leading vectors in V(P2) and none in V(P1). At the apex t1 = t3 = t5 = 0 both order-1 arcs
   keep G at zero through s^13, so that point needs arcs with jet parameters; the plane t1 = 0 and the apex are
   where a family onto V(P1) can still come from. Because K2 is globally radical there, containment of the generic point of every component
   of V(K2) in the fiber gives F(I) = k[y]/K2 in every degree.
7. **E8-bar -> N- closing order** (no new run). The degree-4 ladder is complete: r_12 = 357, r_13 = r_14 = 440,
   r_15 = 495 (`../../evidence/a5-exceptional-fibers/forecasts/trends-2026-11-06.md`, d = 4 row; `n15-laptop/`), and
   degree 5 closes at N = 18 after r_15 = r_16 = 742. E8-bar thus closes at floor(7d/2) + 1 with a one-step plateau at
   even d, the X- pattern, while its last jumps (55 at d = 4, 81 at d = 5) follow neither (2d + 1)^2 nor one law yet.
   Hypothesis: X- and E8-bar share a generator of order 7/2 per degree. Its falsifier, X- degree 6 closing at an N other
   than 22, did not fire: X- degree 6 closed at N = 22 at both primes (roadmap item 1).
8. **X- arc certificate inside its P^11**; the three nilpotent linear directions need the scheme-theoretic Rees or
   Grassmannian construction, since arcs over a field cannot see them.
9. **Kernel-plane limits along the formal arcs**: the limiting 8-planes of ker L_y from `cd_core` along each arc,
   normalized by valuation.
10. **Characteristic 0**: rational reconstruction of K2 over Q(i) from two primes with exact membership, the Q(i)
    replay of the X opposite-sign arc certificate; every ladder number
    stays an F_p statement until then.
11. **Rocq (gororoba-open)**: after the unconditional left-nullity doubling (PR 266), the right-nullity corollary
    (block-diagonal R_(a,0) and `tower_matrix_transpose`, a short proof), the zero-lower-half companion
    nullity(S n, (0, a)) = 2 nullity(n, a), and the divisible-by-4 hypothesis for pure pairs with both halves nonzero,
    tested by exact rank at orders 4 and 5.
12. **A fresh degree-2 replay for Iso and E8-bar**, so the upper bound K2 contained in L rests on a replay rather than
    on retained receipts alone (W8 has one at 32009).

### Cayley-Dickson tower links (2026-11-09)

An agent analysis ([cd-tower](../../archive/reviews/cd-tower/report.md), no outside review yet) tested 13 conjectures; the
[cd-tower reviews](../../archive/reviews/cd-tower/README.md) also hold a verification of two pasted tower analyses.
Survives, computed: the Klein sign group of every fiber is the stabilizer of its base point in (Z/2)^4 x {+-1} through
e_a e_b = sigma(a, b) e_(a xor b), reproducing the measured flip sets on 11 headers; nonzero nullities through level 6
are multiples of 4 and the doubling rule holds in 420 of 420 cases. Hypothesis pending a replay with registered QRNG seeds and
retained scripts (the analysis used fixed seeds and discarded its floating-point scripts): the base-point
stabilizer has a rank-3 torus with 9 distinct normal weights and an SL(2) that fixes a quaternion subalgebra of each
octonion block under G_2 = Aut(O). Refuted or unsupported: the icosahedral, McKay and E8 readings (here A_5 is the
32-dimensional algebra and E8 a stratum label), a tensor-square model of the last jump, and the small-number matches
(the chart dimension 4 holds by construction). Next: an exact torus over Q inside the Klein centralizer, then a
weighted standard basis of J in that slice, which tests whether the Singular export, which holds 96 to 99 percent of
the wall time of E8-bar degree 5 and VB degree 6 and 80 percent of X- degree 6 (A5-246), shrinks.

### Run plan by host (2026-11-09)

Reviewed by Codex and Grok ([findings-deep](../../archive/reviews/findings-deep/README.md)). The build host runs no
heavy job (WSL guest of an active desktop). Each machine's concurrent jobs fit 84 percent of its GPU memory plus
52.5/64 of its RAM, the two added because a GPU job spills into RAM (owner budget, 2026-11-09): the laptop about
13.4 GiB GPU + 52.5 GB RAM, OCI A1 about 9.5 GiB RAM, the build host about 10.1 GiB GPU + 38.6 GiB RAM, a Kaggle session the same shares
of its own GPU and RAM within its time limit. A GPU-only and a CPU-only job may share a machine, and every host stays
commissioned after a run until its data is pulled and checked. Each sign pair needs one sign per prime: the sign isomorphisms transport
every certificate. A ladder needs only its closing N and the N below it once the closing order is known (3d + 1 on
Iso and W8, floor(7d/2) + 1 on X- and, through d = 5, E8-bar).

| Item | Rows | Cost (evidence) | Host |
|---|---|---|---|
| E8-bar -> VB degree 4, p = 32029 | A5-111 | done: r_13 = 155, 60 s, 179 MiB | laptop |
| E8-bar -> VB degree 6, both primes | A5-107, A5-113 | done: r_20 = 420 at both primes, about 3 h and 1.7 GiB each, export 98.6 percent (`vb-d6-laptop/`); r_19 = 420 and r_18 = 407 at both primes, so the closing order is exactly 19 = 3d + 1 with a last jump of 13 (7/6/0/0); degree 5 closes at 16 with a jump of 11 (5/6/0/0), as A5-269 preregistered | done |
| Degree-3 component of E8-bar -> VB: the t7 = 1 chart is done (prime, 115 s; normalized, 451 s with `isPrim`; 34 order-1 arcs all in the degree-4 component); settled at both primes by arcs through the point k = -9 of the parametrization (`arcs-vb/`) | A5-016 | chart 5: 359 s | done |
| Iso by the C30 local route: plane family on the point blowup | A5-067 | one C30 plane: 45 to 52 s, 26 MiB | OCI A1 or laptop |
| E8-bar degree 6 by target restriction and membership: h_6 is decided in the 140-dimensional (sqrt(K2)/K2)_6; exact N14 target ranks now give 1554 <= h_6 <= 1666 at both primes. The jet functionals of formal arcs then reach rank 1666 on N- at both primes, so h_6 = 1666 there (A5-335); the same ranks on the N+ header at both primes give h_6 = 1666 for N+ (K2 inside L for N+ by its own receipt at 32029 and by the sign isomorphism at 32009) | A5-083/089/095/101, A5-251 | implemented and measured: [e8_target_rank.py](../../evidence/a5-exceptional-fibers/monomial-ladder/README.md#restrict-the-target-retain-the-complete-denominator) prepares the 91/140-dimensional bases, verifies them from the retained ideals, and computes target ranks modulo the complete m_R I^d closure without std(J + m P_d). The degree-five positive control gives rank 21 at N12 despite known exact rank 91; degree six gives rank 28 at N14. The truncated kernels do not certify exact membership; retained costs and resource stops accompany the receipts | bounded local exact CPU runs |
| Characteristic 0: degree-2 K2 by rational reconstruction, then exact membership | roadmap 10 | hours | laptop |
| Kernel-plane limits along the arcs | A5-272 to A5-276 (formerly A5-029) | one-arc pilot first | laptop |
| Engine v12: the GPU echelon step is accepted (int32 residues on the device; `engine-v12/`); not done: the preflight terms, in-place update, streamed L, free-column storage and 2-byte storage, then the rest of the GPU path (laptop RTX 4090 16 GiB, Kaggle T4 by case, build-host GPU last); it shortens the echelon work inside the closure, which dominates W8 and Iso (the host table products and the export stay on the host; device-resident tables are separate work), not the export, which dominates E8-bar and X- (X- degree 6: 1,356 of 1,700 s) | roadmap 4 | acceptance of the echelon step: W8 degree 4 and Iso degree 6 byte-equal (met); preflight within 1.3x (open: `fiber_rank_v12.py` keeps the v11 walk and echelon terms) | laptop |
| E8-bar degree 6 direct rank | A5-083/089/095/101 | degree 5 took 35.4 GiB and 118,427 s, of which the Singular standard basis of k[t]/(J + m^18) was 114,755 s (97 percent); degree 6 needs N of about 21 to 22 | forecast: N = 22, quotient dimension 184,206, preflight 226 GiB, peak about 230 GiB and a standard basis of about 1.5e6 s (two weeks) (`forecasts/trends-2026-11-06.md`, item 14); a paid VM of at least 256 GiB by approved case, only if the membership route fails; engine v12 and the GPU path do not shorten this export |
| W8 degree 6 rank | engine test of A5-066 | 129 to 223 GiB, 18 to 27 h on engine v11 | none needed |

No retained quantum-hardware job certifies these ranks, and the audited block-encoded proposal supplies none (A5-320); the hardware rows A5-202 and A5-242 wait on written cases.

Retired from this list on 2026-11-08: the W8 -> N- support decomposition (the C30 proof decides W8 without it), the
W8 degree-6 rank run as a decision run.

## Exact presentations and scheme structure of the fibers (2026-11-10)

Ledger rows A5-298 to A5-314; evidence in
[monomial-ladder](../../evidence/a5-exceptional-fibers/monomial-ladder/README.md),
[quadric-census](../../evidence/a5-exceptional-fibers/quadric-census/README.md),
[arcs-x-same](../../evidence/a5-exceptional-fibers/arcs-x-same/README.md) and
[a5-char0-transfer](../../evidence/a5-char0-transfer/README.md).

- Same-sign X (X- -> N-, X+ -> N+): the slice ideal equals a monomial ideal M of the parameter ring (membership
  of every generator plus a rank over M / q M, then Nakayama), the fiber cone is the positive part of
  P[M T] / q P[M T], and its defining ideal, computed by elimination, is the 69 quadrics K2 with no generator of
  higher degree. I = M holds on both incidences at both primes; the comparison L = K2 is retained for three modular
  cells (X- -> N- at 32009 and 32029, X+ -> N+ at 32029), and X+ -> N+ at 32009 has I = M without a retained K2
  comparison. Over Q(i) the same certificate gives 69 quadrics that reduce to K2 at those three cells, so
  F(I) = k[y]/K2 in every degree on them and every h_d of the same-sign X pairs holds in characteristic 0. K2 is saturated and nonreduced: the projective fiber is generically reduced of degree 12 with
  nilpotents y1, y5, y6 on one embedded plane.
- The fiber cone is now k[y]/K2 on every pair except E8-bar -> N+-: opposite-sign X (a plane), same-sign X (on the
  three modular cells above and over Q(i)), E8-bar -> VB, Iso and W8.
- E8-bar -> N+-: the slice ideal is an ideal of the quadratic algebra S = P + P b at both primes and headers, so the
  fiber cone is the positive part of S[I T] / (m_R S) S[I T]; the elimination that would give its defining ideal has
  not finished. The Hilbert function is h_6 = 1,666 = HF(k[y]/K2, 6) on the N- header and on the N+ header at both
  primes (jet ranks of `arc-jets/`, A5-335), so L_d = (K2)_d through degree 6 on both; N+ at p = 32009 takes K2
  inside L from the N- receipt through the sign isomorphism, since no N+ receipt exists there. The quadric scheme
  V_+(K2) is saturated, generically reduced
  of degree 11 plus a second component of degree 4 meeting it in a plane, with nilpotents y4, y6, y7, y12, y14 on an
  embedded quadric threefold.
- Every retained K2 is saturated at the irrelevant ideal. The Lie algebra of linear vector fields preserving K2 has
  dimension 23, 15, 17, 34, 26 (same-sign X, VB, Iso, E8-bar -> N+-, W8); its torus rank excludes a toric K2 on
  Iso and W8 in any linear coordinates.
- A truncated rank r_N(d) never exceeds h_d, and the batched float64 echelon agrees with the python-flint ranks on the
  one cell both engines ran (degree 6, order 26: dim A = 4,879, dim B = 4,214, r = 665; A5-302).
