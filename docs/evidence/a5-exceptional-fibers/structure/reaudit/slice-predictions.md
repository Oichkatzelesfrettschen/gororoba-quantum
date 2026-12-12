# Slice and lift predictions

Sat Dec 12 16:45:48 UTC 2026
On p=32009 r=10754 X- to N-, substitute t1 -> t1-t9, keep other variables. Predict invertible shear and projection at t4=t5=t6=t7=0 leaves only t1^2*t9*(t9-2)-t2^2; any nonzero other projection or loss of those terms refutes the positive-grading obstruction.
E8-bar to VB same prime and r. N=15 redSB paired order direct, bounded plus fresh unbounded slimgb on re-parsed output, bounded plus fresh certificate, direct. Expect all sorted bases equal and no consistent net saving including verification. Any byte difference or two strictly faster certified pairs refutes the respective expectation. N=6 noredSB bound one is the negative control.
At d=16 minimize squared normalized tangent gradient by L-BFGS-B from seeds 0..15 standard normal; expect no saddle with gradient norm <1e-7 and 16+1e-6<R<24-1e-6. Search miss is not a theorem. For exact d=32 try equal four-term signed supports and d=64 two-term sources including e1+e10, predict 4R-8 and stationarity for saddles with newest unit acting on the left. An exact stationary below-bound source with two curvature signs and a failed lift refutes. Use the known d=32 pair for control. Additional searches exploratory.

## Deterministic search and frame controls

Before solving, replace the proposed Gaussian starts with 16 deterministic
vectors sin((s+1)(j+1)) for s,j = 0..15. The repository reserves fresh
random seeds for separately allocated QRNG values. Keep the thresholds
and control. The Gaussian experiment remains unrun.

Use transition_atlas.py's three N+ and three N- charts at w = e1 + i e2.
Realify F via kernel_frames._real_kernel_frame. Project by P = F(FᵀF)⁻¹Fᵀ.
For B = P L P use S = tr(BᵀB) + tr(B²), V = tr((BᵀB)²)/16 - (tr(BᵀB)/16)²
and J = sum(S + V²) over e1 and e2. Predict that scaling the pure output
e16 by 2 leaves the compressed operators of the identity twist unchanged,
since the kernel is perpendicular to e16. Test Q = I, 2I, I + E16,16 and
I + (E2,10 + E10,2)/5. A changed projection or a zero full J at the
rank-one perturbation refutes the proposed counterexample. The last
cross-block control is exploratory.
