# Predictions: what a sign average keeps and what its spread holds

Written before `sign_average.py` runs on any input. The TESS arrays were scored in other ways before, so the TESS part is
exploratory; the algebra part is exact and finite.

## The identity

For a real symmetric M and a sign vector h, h^T M h = trace(M) + sum over i != j of M_ij h_i h_j. Over uniformly random
h the mean is trace(M) and the variance is 2 * sum over i != j of M_ij^2 (textbook; the Hutchinson trace estimator). The
mean holds the diagonal alone, and the variance holds the off-diagonal energy alone.

## Part A, exact: two-term operands

For a = e_i + s e_j in A_n write L_a^T L_a = 2 I + S and N for the nullity of L_a.

- A1. S^2 = 4 P with P a coordinate projection, S has equal counts at -2 and 2, and trace(S^2) = 8 N, for every pair and
  both signs at dimensions 8, 16, 32 and 64. So the variance over random signs is 16 N. Refuted by one operand.
- A2. At dimension 16 the full enumeration of 2^16 sign vectors gives variance 16 N for every pair. Refuted by one pair.
- A3. The 2^n Walsh vectors, which are what Z frames make from the uniform state, do not carry this law: their variance
  differs from 16 N for at least one operand of nonzero N at dimension 32. Refuted when all agree.
- A4. For four-term operands the variance does not fix the nullity: two of dimension 32 with one variance and two
  nullities exist among e1 + s e10 + t e18 + u e25 and e1 + s e8 + t e18 + u e27, with signs. Refuted when none exists.

## Part B, exploratory: the scatter of the TESS offset tracks

Input: the `gls` files of 2010 WD81 (sectors 19, 59, 73) and ED138 (sectors 39, 66). ED138 sectors 12 and 104 stay
unread, since pool row MATH-685 reserves them. For offset track j and bin t let u_jt = a_jt / v_jt / sqrt(sum_t 1/v_jt), so the
published S/N is the sum of u_jt over t. Take off the mean over the 84 offset tracks in each bin, which removes any error
common to all tracks. With T the mean over j of (sum_t u_jt)^2 and D the mean over j of sum_t u_jt^2, the coherent
share is C = 1 - D / T. C is 0 when bins are uncorrelated along a track, whatever their true variances. Errors come from
a jackknife over 6 blocks of 14 neighboring tracks, wider than the 11 pixel patch.

- B1. C is at least 0.8 in sector 59 of 2010 WD81.
- B2. C is below 0.5 in the other four fields, so most of their excess scatter is understated variance bin by bin.
- Falsifier of the link to the IBM frames (share 0.975 there): B1 fails.
- What it decides: a null that permutes blocks of bins can differ from a sign-flip null only where C is not 0.

## Part C, exploratory: does a mean over compiled meshes remove the Belenos error?

Written after parts A and B were read and before `seed_average.py` computes a product. The runs were read before for their
spread (`docs/evidence/quandela/noise-model/README.md`), never for the part of the error that meshes share.

Input: the retained mode-swap runs on qpu:belenos. For a block with ideal share p the error of a mesh is the pooled share less
p, turned toward 1/2 for p of 0 or 1. The mean product of the errors of two different meshes of one block estimates the part F
that every mesh shares, without shot noise. The mean square less the shot variance estimates F + V, and k meshes leave F + V / k.

- C1. Half blocks (p = 1/2) answer an angle error in first order, so its sign is random: F / (F + V) is at most 0.2.
- C2. Blocks of p = 0 or 1 have zero first derivative, so their error is quadratic and has one sign: F / (F + V) is at least 0.5.
- Falsifier of the rule "a new realization acts as a Pauli frame does": C1 fails. Falsifier of its stated limit: C2 fails.
- What it decides: averaging over compilation seeds pays for first-order readings and leaves a floor in dark outputs.

## Part D: does the calibration's output transmission explain the error tied to a slot?

Written after part C and its split by slot were read, and before any count is divided by `t_out`. The mode-swap jobs were
sent with an empty mitigation list, so the server divided nothing. Each `submission.json` holds the `t_out` of 24 modes read at
submission.

Method: divide the count of each mode by its `t_out`, form the share of each half block again and repeat the split of part C
by slot. No parameter is fitted.

- D1. The mean error product between meshes of one slot falls from 0.0028 to below 0.0014.
- D2. As a control, the `t_out` values taken in reverse order of the modes leave it above 0.0014.
- Falsifier of "output efficiency makes the slot error": D1 fails. If D2 fails too, the division acts for another reason.

## Part E: does the division by `t_out` hold on other days?

Part D rests on nine jobs of one day. The bdsc jobs of 2026-10-22 to 2026-10-24 also sent an empty mitigation list,
and their superposition settings have an ideal share of 1/2 between output modes 0 and 12. Each job has its own
`t_out`.

Known before this part: a reader reported a mean error of +0.092 for one of these jobs (2026-10-22, 16:00 UTC), and
its `t_out` predicts a shift of +0.025 only. The `t_out` values of all jobs were read. No other share was.

Method: per job, the mean error over its meshes of the share of mode 0, the shift t0 / (t0 + t12) - 1/2 that `t_out`
predicts, and the mean error after each count is divided by its `t_out`. No parameter is fitted before the comparison.

- E1. Over the jobs the least-squares slope of the raw mean error on the predicted shift lies between 0.5 and 1.5.
- E2. The division lowers the rms over jobs of the mean error by at least 30 percent.
- Falsifier of "divide a `[]` job by `t_out` first" as a rule: E2 fails. It then stays a finding of one day.
