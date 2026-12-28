# Review brief: design of a ZTF stack as the second stage for TESS peaks

The change adds one design record. It fetches nothing and scores nothing: it derives the joint false-alarm rate
of a TESS peak followed by a ZTF stack on its track, calibrates a depth predictor from image metadata on two
retained places, states the cost of a place, and names the checks on retained data that precede a fetch.

## Claims put to the readers

- Every number recomputes from the tracked tables or the two results records.
- The derivation is sound and names its assumptions.
- The depth predictor is derived correctly and compared fairly.
- The cost section follows from the manifests and the stack code's constants.
- Each check can fail by a stated count.
- The record claims nothing beyond a design.

## Readers

- First reader: agy on its default model, on `fda5777b3`.
- Second reader: `opencode/iceman-free`, the seat of the free pair that answered, on `a6bdf2c2b`, with the first
  reader's dispositions in its brief.
- Last reviewer and the hosted round: named in the reconciliation.
