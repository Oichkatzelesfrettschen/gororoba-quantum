# Iso before elimination

Use the 68 RELATION lines in the [N− log](../a5-exceptional-fibers/working/runs/iso-induced-slice-map/relations-im-qi.log)
subject to the [A5-446 record](../a5-kernel-attachments/weight-slice-fiber-relations-result.json)
digest. Prior chart and point-count work is retrospective. The following
prediction comes from reading the equations before symbolic replay.

On the reduced projective model take the first nonzero coordinate in
the order 4,1,13,17,7,12,14,15 and normalize it to one. Predict free
coordinates respectively (1,5,6,7), (2,3,7), (10,14,17), (15,16),
(12,14,15), (14,15), (15), (). Predict no other branch and no
nonconstant denominator. Thus expect 1+q+2q²+3q³+q⁴ over odd fields
containing i. Any residual polynomial, unforced remaining coordinate
or mismatched count rejects the corresponding part.

Check substitution over Gaussian dyadics. Compare independent finite
constraint search at 5 and 9 to the eight cells and directly substitute
the parametrizations also at 13 and 25. Expect changing the sign of
the square in the first equation to reject at least one point.
Use deterministic Node 24 locally with two workers, default settings,
no solver or custom limits. Bound search by two million nodes per field,
report truncation as inconclusive. No checkpoints or prior timing.
