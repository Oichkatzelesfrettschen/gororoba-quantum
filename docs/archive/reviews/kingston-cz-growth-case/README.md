# Review of the case of the turn of qubit 151 by the number of cz

Record of the readers of the [case](../../../../results/live/2026-12-29T222839.362336Z/CASE.md), its code, and the result it follows, before any shot. The
[brief](brief.md) names the claims.

## agy, Gemini Helium medium, on a plan of 102 circuits that this one replaces

It confirmed two statements of the [result](../../../../results/live/2026-12-29T205902.175833Z/RESULT.md) with its own code: no count of whole turns brings
the part that comes once to zero, and no repeated rotation fits 151-138. It widened that fit: with loss and start length freer,
with a loss of its own along each axis, and with a free start angle the chi squared stays at 80 or more. It asked for changes in the case.

| Finding | Disposition |
|---|---|
| A full recovery of 0.65 rad read "lasts", since a whole turn was lost | fixed: a share counts only if it is the one fair one; a row and a test hold it |
| A shift that fades with time read "equal", or close to "recovers" | fixed: 8 circuits "after" and the verdict "fades"; two rows and a test |
| A start that lies off the plane by 0.06 rad read "one gate" | fixed: z at the start is a number of the fit, read by the circuit without a cz |
| The fit missed one gate of 2.0 rad | fixed: starts over the whole turn and larger tilts |
| The admission check passed a delay in ns, removed barriers, and gates of the neighbors after each other | fixed: unit, partners and barriers are compared |
| A plan without replicas passed the check | fixed |
| The partner has no wait | fixed: 4 circuits |
| z behind the gaps, the two other couplers with their neighbor in 1, a planted angle with a cz | stated as limits |
| The step "7 T(1)" carries seven times the error of one reading | stands: 0.16 rad against ways of 0.3 or more; the simulation holds it |
