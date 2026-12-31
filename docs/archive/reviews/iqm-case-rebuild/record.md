# Review record: retained IQM cases against another compile

Subject: `scripts/iqm_case_rebuild.py`, the checks of three IQM cases, and two gates that move into the runner image.

| Reader | Finding | Disposition |
|---|---|---|
| agy (Gemini Neon), opencode | The outcome distribution alone admits a circuit without its padding pulses, or with other pulses, once the digests are written again | Fixed: every arm but the generic one agrees gate by gate up to full turns of a phase; the fused and padded arms derive from the retained generic circuit; its prx count moves by at most one on a qubit |
| agy, opencode | `cases.json` of `grover-line-ccz` binds no prediction digest, so an edit below the tolerance passes | Fixed: the tolerance holds only where `cases.json` binds the prediction, with a test |
| agy | The tolerance reads a decision threshold as any other number | Answered by the digest: an edited `prediction.json` misses it |
| agy, opencode | The contents of the copied calibration files are not compared | Kept: they are the input of the build, and every number read from them reaches the prediction |
| agy | Four tests pass for a reason beside the claimed one | Fixed: one message per refusal, a measured half of an entangled pair, the full turn read directly, a case without a digest |
| agy, opencode | `docs/PYTHON.md` names neither the tolerance nor the star case | Fixed |
| gate run | Two image gates side by side install into one package directory, since `ci/runner_image.sh` installs the pins on every run | The three image gates carry `workers: all`, so none runs beside another. A repair of the script itself changes the digest that binds 748 retained records (`ci/runner_image_records.py`), so it waits for the next change of the image |
| opencode (free row) | A pulse on a qubit that the built generic circuit leaves alone passes the count rule | Fixed: both circuits pulse the same qubits |
| vibe (Mistral 5 Flash) | No test notices a wrong CZ rule in `outcomes` | Fixed: a Bell pair, whose distribution needs the CZ |
| vibe, opencode | A generic circuit with another phase before the measurement, or one identity pulse more, is taken | Kept: the seeded transpile itself differs in this way; the digest in `cases.json` binds the retained bytes, and the prediction is computed from them |
| vibe, opencode | `docs/PYTHON.md` names no bound on the pulses | Fixed |
| Advisor | The tolerance of 2e-9 is wide beside the measured drift of 7e-15 in an unrounded prediction | Kept: the other cases round to nine digits, where one step is 1e-9 |
| Codex | None | |
| Advisor | The image records were not checked | They failed under an edit of `ci/runner_image.sh`, which is withdrawn; the check passes |
