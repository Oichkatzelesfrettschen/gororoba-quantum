# Review: plan of the Pauli-frame experiments

Order set by the owner on 2026-12-24: `vibe` with GLM 5.3, then Mistral 5 Flash, each at the `max` level with the findings resolved in between, then the Advisor. `agy` was named first and had no allowance left.
An earlier design, Grover alone, was read by `opencode-go/beam-contributor#high`; verdict: drop it for the kernel circuits, which the present plan puts first.

## First read: GLM 5.3 through vibe, head 50b03c77b

Verdict: change first. The reader confirmed the frame construction, the error formula and the wire order, and changed no file.

| Finding | Disposition |
|---|---|
| Leakage without any coherent error gives the verdict "coherent" | Accepted. The spread verdict is renamed "frame-dependent"; a fit with and without leakage and a held-out prediction decide the cause |
| On IBM two quarter turns of one phase merge into a half turn | Accepted: barrier inside the slot, no optimization, and a refusal unless the submitted instruction sequences agree |
| "Not coherent" is wrong in 5.2 percent of coherent Kingston devices | Accepted: the spread is a second reading; the held-out prediction decides |
| The rule sees a displacement above 4 only | Fixed: both sides |
| The quiet spread is not relaxation; drift lands in sigma | Fixed: the text names the source, and the copies of the compiled circuits estimate the drift |
| 96 circuits buy one star, not three | Refuted: a Kingston circuit runs on all three stars at once, as the earlier case did; the table now says so |
| The identity frame separates the pulse pattern from the frame | Accepted: four circuits, held out |
| The plan code has no test | Fixed for the star circuits, the placements, the verdict and the fit |
| The price is an extrapolation | Stated as a limit, with the ceiling |
| Probe the errors of the first star directly | Taken further: the frames themselves determine the errors, to about 0.005 rad in simulation |
