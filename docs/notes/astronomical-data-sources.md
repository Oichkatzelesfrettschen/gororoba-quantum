# Astronomical data: what is held, what is read, and what more would decide something

Read on 2027-01-01 UTC from the disk of gororoba-open `data/external` (87 GB), its registry `registry/datasets.toml` and the archives named below. "Opened" marks a page or file read for this note.

## Answer

The available measurements are not used to the full, and for most of them that is right: a data set is worth reading when it can change one named answer. The pulsar work is the exception. It read 20 of the 68 pulsars of one release, the ones with the smallest files and so mostly the shortest records. Whether a period can be named depends on the
length of the record and, on those 20, more on the gap of about 490 days near MJD 57975 to 58465 that 15 of them share, where the release leaves out Arecibo data for a faulty local oscillator. A second array that observed through that gap is worth more than a few years added elsewhere. The rest of that release, four parts of it that no code opens, and five public releases hold what it lacked.

## Pulsar timing

Held: the NANOGrav 15-year release v2.1.0 (Zenodo [16051178](https://zenodo.org/records/16051178), CC-BY-4.0): 68 pulsars in 76 files for each of two reductions.

| Part of the release | Read | What it would decide |
|---|---|---|
| Narrowband arrival times | 20 pulsars at first; 46 more, read once for the test in [period sets](../evidence/spectra-arrival-times/PREDICTIONS-period-sets.md) | whether a period is named rightly on records not used to build the method |
| Wideband arrival times, 76 files | no | the same observations reduced another way: a change of the answer would point to the reduction. No second confirmation |
| Noise chains, 152 files | one component of two pulsars | whether residual power at 196 days in J1022+1001 and at 30 days in J0509+0856 is noise that the parameter files leave out |
| Alternate models, 543 files | no | how far an answer rests on one timing model |
| Clock files | by PINT, not compared | nothing until two arrays are combined |

The four pulsars whose period came out wrong, and where a further record exists:

| Pulsar | NANOGrav span | Elsewhere |
|---|---|---|
| J1022+1001 | 5.6 years | EPTA DR2, 24.5 years, 2,445 arrivals (Zenodo [8300645](https://zenodo.org/records/8300645), 39 MB, CC-BY-4.0, opened); PPTA DR3, 18.1 years ([collection 1](https://doi.org/10.25919/w0nw-jt05), [2](https://doi.org/10.25919/23wj-1d69)); MeerKAT 4.5 years ([10.57891/j0vh-5g31](https://doi.org/10.57891/j0vh-5g31)); InPTA DR2 |
| J1630+3734 | 3.5 years | Fermi-LAT gamma-ray arrival times at three cadences (Zenodo [6374291](https://zenodo.org/records/6374291), the file of arrival times 75 kB, CC-BY-4.0, opened). Gamma rays feel no dispersion, so that whole part of the noise is absent. CPTA DR1 |
| J1745+1017, J0509+0856 | 4.6, 3.6 years | CPTA DR1 lists both (arXiv [2306.16216](https://arxiv.org/abs/2306.16216)), 2019 to 2022. The public record found holds polarization data; arrival times for download were not found |

- **The strongest next test** is J1022+1001 in EPTA DR2: the same sky position and solar wind, five times the span, other telescopes. J1730-2304, J1751-2857, J1843-1113, J2124-3358 and J2322+2057 are short in NANOGrav too and stand in EPTA with 15 to 17 years.
- **Done for EPTA DR2:** [epta.py](../../gororoba_quantum/spectra/epta.py) reads the release and its noise files, and [the fit returns the published timing](../evidence/spectra-epta-arrivals/README.md). Neither open period of J1022+1001 is there as a steady signal. The other four pulsars of this list are not scanned.
- **Solar wind.** J1022+1001 lies 0.06 degrees from the ecliptic. The MeerKAT release reports a strong stochastic solar wind in it (arXiv [2412.01148](https://arxiv.org/abs/2412.01148), opened). `hypothesis:` the power at 196 days is solar wind near half a year. Check: a solar-wind term in the model, or the gamma-ray band in a pulsar that has one.
- **Double counting.** IPTA releases contain EPTA, PPTA and NANOGrav arrivals, and EPTA DR2 "full+" contains InPTA DR1. Of one observation only one reduction counts.

## The other measurements

MB on disk, and how the registry marks them.

| Measurement | Held | State | One question that would justify reading more |
|---|---|---|---|
| Optical spectra | SDSS files fetched by script; quasar list | read by the [layered analyzer](../evidence/spectra-layers/README.md) | does the class and redshift rule hold in a survey with another resolution (LAMOST, DESI)? |
| X-ray counts, radio lines, reflectance | test files | read by adapters | does each return a published value of a source not used to build it? |
| Galaxy cubes and maps | MaNGA 38,130, THINGS 14,876 | maps read by [signed-field-control](../evidence/signed-field-control/README.md); cubes unread | the noise of a cube counted over beams |
| Visibilities | EHT, 6 archives, 17 | unread | closure quantities against a planted gain error |
| Plasma waves | Voyager PWS 595 | unread here | a planted line in a held spectrum |
| Solar irradiance | SORCE, TSIS-1 | read by the [uneven series](../evidence/spectra-uneven-series/README.md) | do two instruments agree where the Sun is active? |
| Images and moving bodies | TESS cutouts, fetched by script | read by the [TESS record](../evidence/tess-tglc-star-model/README.md) | ZTF or Pan-STARRS at the place of a candidate |
| Ephemerides | DE440, DE440s, DE441 | DE440s read | does a pulsar answer move between DE440 and DE441? |
| Fields and particles in space | ACE, PSP, MMS, THEMIS, Voyager and others, about 20,000 | read in gororoba-open | the solar wind density at 1 au as a regressor for J1022+1001: the one link from these sets to the pulsar question |
| Gravitational waves | event tables only | read as tables | none open that needs strain |
| Distances | Pantheon+, DESI, Planck, Union3 | read in gororoba-open | none open here |
| Neutrinos, cosmic rays | Voyager particle counts | read in part | none open here |

## Bookkeeping

Of 118 entries in `data/external` (87.5 GB), 52 (2.5 GB) are missing from the registry, whose last rows date from 2026-04-17, and 19 (11.9 GB) are marked deferred. Code names all but 15 entries (1.6 GB); the largest groups among the 15 are Voyager PWS and spacecraft files. A search by file name decided this, so a
script that builds its path from parts would be missed.

## Not worth fetching

- **Another copy of the NANOGrav release.** It is held twice, as an archive and extracted.
- **IPTA DR2 on top of its parts.** It repeats their arrivals.
- **All light curves or all filterbank files of a survey.** Without a question fixed before, a search through them yields chance peaks in proportion to its size.

## How this was checked

Three readers that are not Claude attacked the question and the facts: Iceman and Nemotron Lightning through OpenCode, and Andorra Code on Qwen 4 35B.

| Finding | Disposition |
|---|---|
| A set of open periods can look good by never naming one; abstentions must count against it (Andorra, Iceman) | taken: every trial without a name counts as a failure |
| The test pulsars could pass by their long spans alone (Andorra) | taken: short and long records are judged apart, and long ones are also cut |
| Span acts through the one cycle in 4.6 years between 300 days and a year (Andorra) | in part: the cuts show the long gap as the larger cause, and a test that separates the two is under way |
| The noise chains and wideband files of the release are unread (both) | taken, as open work |
| "J1022+1001 has no rival period" is wrong (Andorra, Iceman) | refuted as worded: it has none without noise (32 against 66); the 196 days come with its real residuals. The text now says so |
| "Without noise" still contains the residuals (Iceman) | refuted: that check scanned the sinusoid alone |
| Spans of 2.4 to 3.4 years for the four pulsars; do not fetch the wideband files (Nemotron) | refuted: the spans are 3.5 to 5.6 years, and the files are held |
| EPTA DR2 cited as 2016, or under another DOI (both) | corrected: Zenodo 8300645, 2023 |
| PPTA DR2 as the current Parkes release (Andorra) | corrected: DR3 |
| The ephemeris may move the answer (both) | open; DE440 and DE441 are held |
