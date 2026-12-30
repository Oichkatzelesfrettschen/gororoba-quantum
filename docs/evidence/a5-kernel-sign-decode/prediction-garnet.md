# Prediction: the vote per label on the IQM Garnet jobs

Written before any Garnet shot is voted. The vote was found on ibm_fez, ibm_kingston and ibm_marrakesh; the Garnet jobs took no part.

**Data.** The five real jobs of the A_5 kernel circuits on Garnet: 2026-11-28T034418Z, 2026-11-30T212019Z, 2026-12-24T050250Z, 2026-12-25T041802Z and 2026-12-25T041816Z. The circuits measure the selector
and two or three data bits, so each arm holds 4 or 8 labels and more shots per label than on Heron.

**Rule.** The ideal value f(x) of each circuit comes from the sent instructions. An operand and kind counts as read when the majority vote of the selector for each label, pooled over the copies of a job and
over its frames, equals f in both arms.

**Predictions.**

1. In every circuit the selector is a function of the data bits, as on Heron.
2. Every pooled operand and kind of every job is read exactly.
3. At least 90 of 100 single circuits are read exactly.

**Against.** A circuit whose selector is not a function of the data bits refutes 1. One wrong pooled label refutes 2.

**Control.** Shots with the selector shuffled against the labels must fail for most operands.
