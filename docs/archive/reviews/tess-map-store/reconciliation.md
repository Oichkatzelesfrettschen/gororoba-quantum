# Review of the map store, the compiled orbit score and the Kepler solver

Readers: agy `gemini-4-neon-medium` and `opencode-go/iceman-contributor-free`, both on head 757f40883, each without the
other's report.

| Finding | Raised by | Disposition |
|---|---|---|
| A change in a helper module leaves the key of a stored map unchanged | both | fixed: the key covers every module of this repository that the function's module reaches, with a test |
| A new SciPy or Astropy leaves the key unchanged | both | fixed: the key holds the versions of NumPy, SciPy and Astropy |
| A file swapped at equal size and time leaves the key unchanged | both | fixed: the inode and the time of its last change are in the key, with a test |
| Two folders with equal file names share a file state | iceman | fixed: the key holds the path |
| Code edited while a process runs is not seen | iceman | boundary: a running process also runs the code it loaded; the docstring says so |
| Each stored map holds a file open | agy | fixed: the maps are read without an open file, with a test |
| Stored maps are read-only | agy | boundary: stated in the docstring and tested |
| A failed write leaves a partial file | agy | fixed, with a test |
| A place that is no number stops the plain Python form | agy | fixed: both forms refuse it, with a test |
| The two edges of a stamp are treated differently | agy | fixed: a place on either edge is refused |
| Stamps that are not square read past the array | agy | fixed: wrong shapes stop with an error, with a test |
| Rounding decides a place within one unit in the last digit of the edge | agy | boundary: any hard edge has it, and the retained fits lie inside |
| The solver stops too early on orbits below 1e-14 au | agy | fixed: the tolerance follows the size of the orbit, with a test |
| Digits are lost over ten million periods | agy | fixed: whole periods are taken off first, tested at 1,000 periods |
| No times at all stop the solver | agy | fixed, with a test |
| The place is wrong by 1.3e-5 after 10.3 periods at eccentricity 0.99999 | iceman | refuted: the analytic place of REBOUND agrees to 2.5e-11, so the reader's numerical integration carried the error |
| A single number as time stops the solver | iceman | boundary: every caller passes an array |
| "Nothing changes without the store" is false for the orbit score and the solver | agy | accepted: the claim holds for the maps alone, and the pull request says so |

After the fixes the five-case fit and the place-error scan print the retained text.
