# What does a coherent transit search actually cost?

## Predictions before execution

This is an offline noise-model check. Use a synthetic two-cycle flux
series in integer units with an intercept and unit independent errors.
The eight phases use the first and second rows below, one entry per cycle.

~~~text
4 5 3 4 1 2 5 5
4 3 6 7 4 4 3 4
~~~

The mean is four. Mark a deficit when the two-sample sum is at most
three. Use three address bits, three data bits and four accumulator bits.
Build the mark from raw words, add them reversibly and uncompute.
Check the internal sum, phase and clean workspace at every address.

- Phase four alone should pass. Two Grover rounds should give it
  probability 121/128 within 1e-10. A cyclic shift by one must move
  the peak to five. Reversing the residual sign should select three.
- A constant series should remain uniform. Reject a constant template
  before division. Leaving out uncomputation should leave dirty workspace.
- At global depolarization 0.001 per logical primitive, two-round success
  should be below ideal and above uniform. Count loading, inverse and
  diffusion separately. Compare the classical work with one verified
  returned phase and with the complete bank. No speedup is predicted.

## Original failure and follow-up prediction

The first fixture in 155f005c3482 fails the positive prediction. Phase
four sums to five. No phase passes. A JavaScript signed-zero assertion
was corrected to accept either zero representation, then the independent
score returned an empty set as did the reversible mark. Keep those words
as a negative control. Their reversal and rotation should also mark none.

Before running the following separate positive control, change four
words to give the intended contrast while preserving the mean.

~~~text
4 5 1 6 1 2 5 5
4 3 6 7 2 6 3 4
~~~

Predict the original phase, rotation, reversal, workspace and noise tests
above will hold on these words. No threshold or circuit rule changes.
