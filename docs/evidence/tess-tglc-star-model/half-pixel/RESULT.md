# Result: the forced half-pixel test fails its predicted gain; the gain of a full search stays undecided (2026-12-22)

Scored against [PREDICTION.md](PREDICTION.md) (commit d8e08badf, before the run). Eight cores, 128 tracks, both variants; the run exited 0.
Tables: [tables/](tables/). Score: `half_pixel_forced.py score tables`.

| Prediction | Registered | Measured | Reading |
|---|---|---|---|
| Ratio of median significances, half over whole | 1.05 to 1.20; against: below 1.03 | 0.970 | falsifier met |
| Rise of the median injected minus clean score | 1.08 to 1.25 | 1.088 | holds, at the low end |
| Share of tracks that gain | at least 0.80; against: below 0.65 | 0.891 | holds |

## Why the first and second lines disagree (exploratory)

The significance divides by the robust scale of the clean scores, 1.190 for whole pixels and 1.320 for half pixels. Each scale comes from
128 tracks. [diagnose_scale.py](diagnose_scale.py) measures how far that carries:

- The leave-one-core-out standard error of the ratio is 0.118. The measured 0.970 lies 0.5 standard errors from the falsifier line at 1.03 and 1.3 from
  the expected 1.12.
- With the standard deviation in place of the median absolute deviation the ratio is 1.019 +- 0.063; with the quartile range 0.985 +- 0.087.
- A paired test of equal spread (Pitman and Morgan) gives t = 1.38 with 126 degrees of freedom, so the larger half-pixel scale is not established.

The design is at fault: a scale from 128 maxima has too little precision for a 12 percent effect. The verdict stands as registered, since a change of scale
after the scores were read tests nothing.

## What stands

- The signal term: half-pixel phases raise the injected score by 1.08 to 1.09, below the model's 1.146. The model leaves out the Huber clip, which caps
  bright bins and lowers the ratio.
- The noise term is open. Best scores over 25 half-pixel starts have a higher center than over 9 whole-pixel starts (1.81 against 1.58), as more trials
  must.

## Next test, on fresh cores

Score each injected track against the same track at every start of its core (about 65,000 starts), on cores this run did not use, with its own prediction record.
A gain in significance then leads to the full search with half-pixel phases and its reversed-pass maximum.
