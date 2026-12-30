# Prediction for the motion errors of faint bodies

Recorded 2026-12-30T18:53Z, before any planted body of this run is read. Two cores of an earlier layout were run for
their times alone, and their tables were trashed unread.

## Question

2003 UP292 is found in both sectors, at scores 6.15 and 5.42, and its two peaks do not link. The miss sits in one
number: the north motion of its sector 19 peak is 2.80 arcsec a day off the JPL orbit, read after a prediction that
named sector 45 instead ([O-3](PREDICTIONS-one-sector-set.md)). That says where and not why. The linker holds every
pair to one scatter, 1.05 arcsec a day a component. Its check on this search rests on 255 planted bodies with a median
score near 12, and two of them lie under 6.5: one is off by 3.13 arcsec a day.

## Causes that could give it, and what tells them apart

- **A. Faint bodies have larger errors than the linker assumes.** Then planted bodies of the same score, at any
  distance, show errors like it.
- **B. The trials begin at 30 au and the body lies at 27.9.** Then bodies planted at 28 au show larger errors than
  those at 45 to 80 au at equal score.
- **C. Something of its own place, such as the residual of a star.** Then neither shows, and the planted errors stay
  near the bright ones.
- **D. The spacing of the trials.** Ruled out before the run: neighboring trials at 33 au lie 0.8 arcsec a day apart.

## Method

[faint_motion.py](faint_motion.py) plants 16 bodies in each of 32 cores of CCD 4 of sector 19 and of CCD 3 of sector
45, at 0.55 to 0.9 of the unit of the earlier plants and at 28, 45, 60 and 80 au, in the star-subtracted images before
the background step. The forward search of V4 runs on them unchanged. A body is found when a peak of score 5 or more
lies within 2 pixels. Its error is the mean motion of that trial less that of the body, by the formula of the linker.

## Predictions

- **F-1.** Of the bodies found at 5.5 to 6.5 the root mean square of the error is 1.05 arcsec a day a component or
  more.
- **F-2.** At least 5 percent of them are off by 2.8 or more in one component, so that the error of 2003 UP292 is an
  ordinary one.
- **F-3.** At equal score, 5.5 to 7.5, the bodies at 28 au have a root mean square within 1.5 times that of the
  others.
- **F-4.** The error falls with the score: at 7.5 and more it is under 0.75 of its value at 5.5 to 6.5.

F-1 and F-2 with F-3 name cause A. F-3 failing names B. F-1 and F-2 failing leave C, and the next step is the sky
about the body. If A holds, the linker needs a scatter that depends on the score, and every statement that rests on a
missing link of a faint peak has to be read again with it: the lead (323, 169), the pair (827, 446) and (714, 978),
and the chance links that stand beside them.
