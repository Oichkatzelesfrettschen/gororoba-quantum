# Prediction: the CCD 4 body in SDSS images of 6 December 2005

Written before the body's place is read in any SDSS pixel. The frames were downloaded, and null places and planted bodies were read with the body withheld ([withheld.txt](blind-s19-ccd4/sdss/withheld.txt)). Code: [blind_s19_ccd4_sdss.py](blind_s19_ccd4_sdss.py).

**Images.** SDSS run 5934, camera column 1, field 177, r and g, 54 s each, MJD 53710.34. No fit has used them. They lie five years before the first Pan-STARRS1 image and thirteen before the first ZTF season.

**Place.** One orbit is fitted with REBOUND to eight ZTF season places and three groups of Pan-STARRS1 nights: chi-square 7.9 on 16 degrees of freedom. It puts the body at RA 45.329367, Dec 34.711958 in r, with an error of 0.33 by 0.14 arcsec ([place.txt](blind-s19-ccd4/sdss/place.txt)). S is the largest over 400 drawn orbits and the best one, r and g summed at one draw. The place lies 3 pixels inside the frame's edge in r and 5 in g; the weight map carries the loss. The Pan-STARRS1 stacks mask fixed sources.

**Null.** The same 401 places moved along the frame's edge: 51 of them, median 0.90, largest 3.81.

**Power.** Bodies of r = 22.08 and g - r = 0.67 planted along the edge have a median S of 10.88; 96 percent exceed the largest null.

| Item | Prediction | Against it |
|---|---|---|
| D-1 | S of 5 or more, above all 51 null places | S below 3.81: the body or its orbit is wrong, at the power above |
| D-2 | S between 6 and 15 | outside: the brightness or the edge is misjudged |
| D-3 | r alone and g alone each above 2.5 at that place | either below: one band carries the reading |

Orbits that miss by more than the drawn places are not searched. A rank among 51 bounds chance at 1 in 52 only.
