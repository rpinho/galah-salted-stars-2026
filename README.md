# Salted stars in GALAH DR4: do any dwarfs show a fission-product heavy-element pattern?

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25212322.svg)](https://doi.org/10.5281/zenodo.25212322)

The question: Whitmire & Wright (1980) suggested that a civilization could dump fission waste into its star, which
would then show heavy elements in a pattern no natural process makes. Do any main-sequence dwarfs in GALAH DR4 show
such a pattern, once ordinary explanations are taken out? The ordinary explanations are barium/CH dwarfs (s-process
mass transfer from a white-dwarf companion), r-process-enhanced stars and chemically peculiar Ap/Am stars.

We used the GALAH DR4 abundances of 12 heavy elements (Rb, Sr, Y, Zr, Mo, Ru, Ba, La, Ce, Nd, Sm, Eu). Each star is
compared with its 100 nearest twins in Teff, logg and [Fe/H]. Each excess pattern is fitted with fission-product
templates (U-235 and Pu-239, after 10 and 1000 years of decay; IAEA yields) and with any non-negative mix of solar s-
and r-process patterns. Fission products have Sr and Y far below Zr, and La and Nd far above Ba, which no s+r mix
gives. `pattern/FREEZE_PATTERN.md` fixed the sample, the score, the controls and the thresholds before any abundance
was read. Changes are listed in `pattern/AMENDMENTS_PATTERN.md`.

## What we found

**No tested dwarf has a fission-like pattern.**
- 210,477 dwarfs with clean GALAH fits (4600–6000 K, about F8 to K5) are in the sample. 27,097 of them (13%) have
  enough heavy elements for the fission test.
- None is a fission candidate. The largest likelihood ratio is 14.4, and the threshold from a shuffled-element null
  is 17.0.
- In 17,687 dwarfs whose GALAH fit carries a warning flag, one passes. Its spectrum doesn't show the claimed La and Nd
  lines next to its twins'.
- 140 dwarfs with an element above GALAH's analysis limit were rescored with that element as a lower limit. None
  passes, but only 13 of them have enough elements for the test.

**183 dwarfs have a strong multi-element heavy-element excess.**
- 132 are classed as s-process (barium/CH dwarf) stars. All 132 have Ba lines deeper than their twins'. 93 of the 183
  have a Gaia RUWE above 1.4, against 19% of the sample, which fits white-dwarf companions.
- 44 are removed by a colour cut meant for Ap/Am stars. 6 fail a spectrum check. 1 has an r-dominated fit.
- That nothing is left depends on a spectrum-check threshold we set after the first referee round. One star
  (230507000101138, probably an SB1 binary the pipeline mis-fit) would survive a looser threshold.

**13 stars are unresolved.** Their La, Ce or Zr lines are deeper than their twins' while Ba isn't. Most are fast
rotators with flagged fits, and the excess is mostly in the blue CCD. I think they are artefacts, but GALAH spectra
can't settle it. They are listed in `pattern/RESULT.md` as follow-up targets, not candidates.

**Sensitivity.**
- A planted fission-product pattern is recovered 51–70% of the time at a median enhancement of 0.5–0.75 dex, and
  about 50% at 1 dex.
- Above 1.5–2 dex recovery is near zero, because the elements go past the end of GALAH's abundance grid.
- For a Sun-like star that is roughly 10^22 to 10^23 kg of fission products mixed into its convective envelope.
- Planted s- and r-process patterns never came out as fission.

## What this is and isn't

- **It is not peer-reviewed.** An AI referee checked it in a clean room in two rounds: FAIL (two blocking issues,
  both fixed), then PASS with required edits, which are made. Its reports are in `pattern/referee/`.
- It doesn't cover the A5–F2 stars where Whitmire & Wright set the idea. GALAH DR4 doesn't measure heavy elements
  freely above 6000 K, and Pr isn't in GALAH at all.
- Przybylski's star's own published pattern looks fission-like to this test. So it can't tell an Ap-star pattern from
  fission products, and the Teff window is what keeps Ap stars out.
- It is a catalogue test. A line search for Tc, Pm, U and Th is a separate part of this project and is not released.
- We found no earlier search of a survey abundance catalogue for this pattern. That is the limit of our search, not
  proof that there is none.

## Files

- `pattern/RESULT.md`: the full write-up, with every number, the controls and the limits.
- `pattern/FREEZE_PATTERN.md`: the plan. `pattern/AMENDMENTS_PATTERN.md`: every change, with its reason and timing.
- `pattern/scripts/`: the pipeline. `pattern/tests/`: unit tests.
- `pattern/templates/`: solar, s/r, fission and Przybylski's star templates, with their sources and build scripts.
- `pattern/controls/`: the control star lists and their GALAH matches.
- `pattern/results/`: candidate tables and spectrum checks. `pattern/work/`: null, injection and control outputs.
- `pattern/docs/` and `pattern/apogee/`: notes on GALAH DR4 flags and APOGEE DR17.
- `fetch_data.sh`: downloads the GALAH DR4 catalogue (758 MB) and checks its SHA-256.

## Reproduce

```bash
./fetch_data.sh
python -m venv .venv && .venv/bin/pip install -r requirements.txt
cd pattern
```

Then run the commands in the Reproduce section of `pattern/RESULT.md`. The build takes under a minute; the null and
injections take tens of minutes on one core. The spectrum checks download about 2,000 GALAH spectra.

## Credits

The GALAH survey (Buder et al. 2025) for the DR4 catalogue and spectra. Escorza et al. (2026) for the s-rich GALAH
stars used as a control. Prantzos et al. (2020) for the s/r fractions, the IAEA for the fission yields, and Shulyak et
al. (2010) and Cowley et al. (2000) for Przybylski's star. Whitmire & Wright (1980) for the idea, and Andrievsky et al.
(2023) for the Tc test on Przybylski's star.

AI agents (Claude) did the analysis; I directed it.

License: CC-BY-4.0 (text and results); code under the same terms unless noted.
