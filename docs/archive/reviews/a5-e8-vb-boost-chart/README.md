# Review of the E8-bar -> VB boost chart probe

Pull request 1129 (ledger row A5-738): the plan for E8-bar -> VB along the boost and the exact pivot Pfaffian of the
retained chart as a function of the boost parameter. The owner (2026-12-01) asked for a plan and one probe before any
long job, the probe landed on its own, and no local reviewer; the Advisor reviewed the plan before the producer.

## Advisor verdict (before the producer)

The Advisor separated two questions (constancy of the fiber cone along the orbit, and ambient exclusion with the boost
live) and asked the probe to serve the first only; to reuse boost_family's construction rather than re-derive the
point; to carry the controls (P(1) against the point script, no sampled value a root, the reduction with i = 9115);
to commit predictions first and run on the compute workstation under caps; and to stop and report. The owner then
chose the live-boost question for the next step and asked for a second-prime or exact check before landing; the
exact check over Q(i) gives P(w) = -(3i/2)(9 w^4 + 1)/w^2 and replaces the second prime.
