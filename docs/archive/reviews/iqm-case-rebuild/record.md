# Review record: retained IQM cases against another compile

Subject: `scripts/iqm_case_rebuild.py`, the checks of three IQM cases, two gates that move into the runner image, and
the setup of that image in `ci/runner_image.sh`.

| Reader | Finding | Disposition |
|---|---|---|
| agy (Gemini Neon), opencode | The outcome distribution alone admits a circuit without its padding pulses, or with other pulses, once the digests are written again | Fixed: every arm but the generic one agrees gate by gate up to full turns of a phase; the fused and padded arms derive from the retained generic circuit; its prx count moves by at most one on a qubit |
| agy, opencode | `cases.json` of `grover-line-ccz` binds no prediction digest, so an edit below the tolerance passes | Fixed: the tolerance holds only where `cases.json` binds the prediction, with a test |
| agy | The tolerance reads a decision threshold as any other number | Answered by the digest: an edited `prediction.json` misses it |
| agy, opencode | The contents of the copied calibration files are not compared | Kept: they are the input of the build, and every number read from them reaches the prediction |
| agy | Four tests pass for a reason beside the claimed one | Fixed: one message per refusal, a measured half of an entangled pair, the full turn read directly, a case without a digest |
| agy, opencode | `docs/PYTHON.md` names neither the tolerance nor the star case | Fixed |
| gate run | Two image gates side by side installed into one package directory | Fixed in `ci/runner_image.sh`, with a test that fails before |
