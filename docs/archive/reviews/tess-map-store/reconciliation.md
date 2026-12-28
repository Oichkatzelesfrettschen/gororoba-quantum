# Review of the map store, the compiled orbit score and the Kepler solver

Readers: agy `gemini-4-neon-medium` and `opencode-go/iceman-contributor-free`, both on head 757f40883, each without the
other's report.

| Finding | Raised by | Disposition |
|---|---|---|
| A change in a helper module leaves the key of a stored map unchanged | both | fixed: the key covers every module of this repository that the function's module reaches, with a test |
| A new SciPy or Astropy leaves the key unchanged | both | fixed: the key holds the versions of NumPy, SciPy and Astropy |
| A file swapped at equal size and time leaves the key unchanged | both | fixed: the inode and the time of its last change are in the key, with a test |
| Two folders with equal file names share a file state | iceman | fixed: the key holds the path |
| Code edited while a process runs is not seen | iceman | fixed after the T3 read below: the store stays unused then |
| Each stored map holds a file open | agy | fixed: the maps are read without an open file, with a test |
| Stored maps are read-only | agy | boundary: stated in the docstring and tested |
| A failed write leaves a partial file | agy | fixed, with a test |
| A place that is no number stops the plain Python form | agy | fixed: both forms refuse it, with a test |
| The two edges of a stamp are treated differently | agy | fixed: a place on either edge is refused |
| Stamps that are not square read past the array | agy | fixed: wrong shapes stop with an error, with a test |
| Rounding decides a place within one unit in the last digit of the edge | agy | boundary: any hard edge has it, and the retained fits lie inside |
| The solver stops too early on orbits below 1e-14 au | agy | fixed: the tolerance follows the size of the orbit, with a test |
| Digits are lost over ten million periods | agy | fixed: whole periods are taken off first, tested at ten million periods |
| No times at all stop the solver | agy | fixed, with a test |
| The place is wrong by 1.3e-5 after 10.3 periods at eccentricity 0.99999 | iceman | refuted: the analytic place of REBOUND agrees to 2.5e-11, so the reader's numerical integration carried the error |
| A single number as time stops the solver | iceman | boundary: every caller passes an array |
| "Nothing changes without the store" is false for the orbit score and the solver | agy | accepted: the claim holds for the maps alone, and the pull request says so |

After the fixes the five-case fit and the place-error scan print the retained text.

## Read of the fixes (agy `gemini-4-neon-medium`, head f89e9804d)

| Finding | Disposition |
|---|---|
| The key misses imported constants, imports inside a function, and package files | fixed: the key follows the import statements instead of module attributes, with a test |
| A script run directly and the same script imported have different keys | fixed: files are named by their place in the repository, with a test |
| The module walk raises on odd modules | fixed: no module object is walked any more |
| The Python version is not in the key | fixed |
| Earth-orientation data and ERFA are not in the key | boundary: the maps use a tangent-plane header and no Earth orientation |
| The tests of small orbits and many periods pass on the old solver | fixed: they read a quarter period, off the axis, where the old solver misses |
| The failed-write test no longer reaches the cleanup | fixed: a failing `np.save` is tested |
| Trials of a wrong number of axes, and the NumPy form on wrong shapes | fixed, with tests |
| Another version of the NumPy file format | fixed: it is refused and the map is made again |
| Whole periods, the refuted finding and the boundary rows | no defect found |

## Advisor on head 6f7ee7a91, and what was replayed for it

| Finding | Disposition |
|---|---|
| The store had no real run since its key and loader were rewritten | run on an empty store: 129 s, then 20 s, both with the retained text of the motion test; by-image.txt, by-image.tsv and long-nights.tsv come back byte for byte |
| One key from every real entry was not shown | shown: seven scripts that import the stack and the stack run directly print one digest |
| No replay called the solver | the new and the former solver agree to 7.6e-11 arcsec on 4,400 retained orbits at 1,374 image times, which is rounding |
| Orbit tables differ in some digits | 14 of 2,400 numbers of joint-orbits.tsv and 3 of 2,400 of revised-orbits.tsv, by at most 2.2e-12; the retained files stay, and no record pins their digests |
| Rebuilt image stamps | the places move by at most 2e-6 arcsec, since the reference fit takes numerical derivatives of rounded places. The fit of the rebuilt stamps gives the same axes and errors; only the difference between chain halves changes, 0.11 to 0.02 sigma |
| The suite host may lack Numba | it does, so the compiled form is tested on the build host alone |

## T3 readers on head 7261a2406

agy `gemini-4-neon-high` and `opencode-go/deepseek-v4.1-flash` at high effort, each without the other's report.

| Finding | Raised by | Disposition |
|---|---|---|
| survey-response/archive-support.json binds three changed scripts by digest, and three records bind that file | agy | fixed: the four records are refreshed; every other field is unchanged |
| The key misses the initializer of the function's own package | both | fixed, with a test |
| Code edited during a run can store an old map under the new key | deepseek | fixed: a run whose code changed after its start uses no store, with a test |
| A file written by column, or of another shape, is read wrongly | both | fixed: refused and made again, with a test |
| Versions, paths and package files had no test | deepseek | fixed: each is tested |
| The keys 1 and "1", and record types that differ in field names alone, look the same | agy | fixed, with a test |
| Every stored map is loaded twice | agy | fixed |
| A step of zero, infinity or less is accepted | both | fixed, with a test |
| The solver leaves 1e-6 beyond a billion periods and within 1e-10 of a parabola | both | boundary: stated in the docstring for the periods; near a parabola the rounding of the state itself decides the place |
| A state that is no number runs 60 steps before it fails | agy | fixed: refused at once |
| Threads that call score with different thread counts, and an image replaced while it is read | both, as suspicion | boundary: no caller does the first, and the archive images are written once |
| The record names 1,000 periods where the test uses ten million | both | fixed |

## Hosted Codex round on head 880f463bb, and the Advisor on bf29b659d

| Finding | Raised by | Disposition |
|---|---|---|
| The solver's fallback works through the times one by one | Codex | accepted: it took 106 to 152 ms for the 1,374 image times, over the 100 ms rule. One bisection of all times at once takes 5 ms, with a test, and the retained orbits agree as before |
| A changed file can carry an old modification time | Advisor | fixed: the time of the inode's last change is read |
| Other digests may bind the changed files | Advisor | checked: no record of this repository or gororoba-open binds the former bytes of any of them |
| One key from every entry, on the final code | Advisor | shown again for the imported and the directly run stack |

## Read of the last fixes (agy `gemini-helium-medium`, head d38c72fc5)

| Finding | Disposition |
|---|---|
| A source file deleted during a run stops the store's check with an error | fixed: the store stays unused, with a test |
| A new file that enters a starred import, or hides a module, during a run is not seen | boundary: the running process has already loaded its modules, and the next one reads the imports anew |
| The bisection keeps an absolute error of 7e-19 of the orbit's size, so times near zero have few right digits | boundary: the place is wrong by that share of the size |
| The Stumpff functions lose digits just above their series, 9e-13 | boundary: far below the 1e-6 of the claim |
| Stored files of other number types or of no size are accepted | boundary: this module alone writes the store |
| Some assertions passed before the fixes | agree: they cover rows that had no test |
