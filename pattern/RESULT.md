# RESULT — phase C: no fission-product ("salted star") pattern among the GALAH DR4 F8–K dwarfs that can be tested

Lane `alien_salted_stars_1213`, phase C (LEADS #7).
- **Pre-registration:** FREEZE_PATTERN.md (commit 62fe5aa, 2026-12-14), frozen before any abundance value was read.
- **Deviations:** AMENDMENTS_PATTERN.md. A10 and A11 were added after referee round 1.
- **Code and tests:** scripts/ and tests/. **Referee:** REFEREE_REPORT*.md.

## Answer

**Scope.**
- **Searched:** dwarfs with 4600 ≤ Teff ≤ 6000 K, about F8 to K5, in GALAH DR4.
- **Testable:** the fission-pattern test needs ≥ 5 heavy elements, including ≥ 2 of La, Ce, Nd and Sm. That holds for
  **27,097 of 210,477 Tier A dwarfs (13 %)** and 2,259 of 17,687 Tier B dwarfs.
- **Not covered:** the A5–F2 stars that Whitmire & Wright (1980) proposed as salting targets. GALAH DR4 does not
  measure heavy elements freely above 6000 K.

**Result.**
- **No tested dwarf has a fission-like heavy-element pattern.**
  - **Tier A (headline):** 0 fission candidates. The largest Λ is 14.4, below the null threshold Λ\* = 17.0 and the
    frozen floor of 16.
  - **Tier B** (GALAH fit carries a warning flag): 1 fission candidate, vetoed because its spectrum shows no extra
    La, Nd or Ce absorption relative to its twins (V2).
  - **140 dwarfs with an element above GALAH's analysis limit,** rescored with that element as a lower limit (A10):
    0 fission candidates.
- **183 dwarfs have a strong multi-element heavy-element excess** (S-candidates). These are classifications, not proofs:
  - **132 are classed as s-process (Ba/CH-dwarf) stars.** All 132 also show Ba lines deeper than their spectral twins'
    (median line z > 2).
  - **1 has an r-dominated fit,** but its spectrum looks s-like.
  - **44 are vetoed by the CP colour rule (V1).** This is a colour cut, not a diagnosis: it also flags 18.5 % of all
    Tier A dwarfs, likely through reddening overestimates.
  - **6 fail the spectrum check (V2):** the median line z of their claimed elements, against twins, is ≤ 2. In
    all, 11 candidates fail this rule; 5 of them are already flagged by V1.
  - **No survivor remains, but only because of a rule set after round 1.** The frozen V2 text is qualitative ("lines
    not deeper"). Amendment A11 set the numeric rule (median claimed-element line z > 2) after round 1, and applied it
    to both round-1 survivors. One of them, 230507000101138, fails at 1.77: under a threshold of 1.7 or lower it would
    stay a survivor. Over the 183 candidates, 6, 11 and 22 fail V2 at thresholds 1.5, 2 and 3.
- **13 dwarfs with above-limit elements are unresolved.** Their La, Ce or Zr lines are deeper than their twins' while
  Ba is not. 12 are Tier B, and 9 rotate at ≥ 24 km/s, where GALAH's vsini is unreliable and no rotation-matched
  twins exist. The excess sits mostly in the blue CCD. These are fit or rotation artefacts as far as this data can
  tell, but GALAH spectra cannot settle them. They are listed below as follow-up targets, not candidates.

**What the test can see.** This comes from the injections with GALAH's analysis limits applied (A10, the referee's
check):
- **Recovery peaks at moderate dumps.** A fission-product dump is recovered as a fission candidate in 25–43 % of
  injections at a median enhancement of 0.3 dex, and in 51–70 % at 0.5–0.75 dex.
- **It falls at larger dumps,** to 51–58 % at 1 dex and ≤ 30 % at 1.5 dex. It is ~0 at 2 dex, where the elements leave
  the GALAH grid. The headline mode is "censor": an element above GALAH's limit counts as a lower limit, as in A10.
  "Drop" (the element counts as unmeasured) gives 12–15 % at 1 dex.
- **The narrow-grid elements make this optimistic.** In the catalogue, Rb, Sr, Zr, Mo, Ru, Sm and Eu saturate at
  exactly +1.0 dex with flag 0; 313 stars have such a value. Simulating that saturation (referee round 2) gives
  47–54 % at 1 dex and 6–15 % at 1.5 dex.
- **These curves are upper bounds.** DR4 itself under-reports strongly enhanced stars.
- **Recovery is capped near 87 %.** 13 % of the injected stars lack two measured lanthanides and can never pass;
  among eligible stars, the frozen-run recovery at 1 dex is up to 94 %.
- **Without the limit,** the frozen injection gave 73–82 % at 1 dex. That number is not a valid sensitivity.
- **Specificity holds:** injected natural s or r patterns never become fission candidates (0 of 500 at every amplitude
  with limits; ≤ 0.1 % in the frozen run).

**In mass.** These numbers are for a Sun-like star whose fission products mix into a 0.02 M_⊙ convective envelope:
- 0.3 dex is about 8×10²¹ kg of fission products, 0.5 dex about 2×10²² kg, and 1 dex about 7×10²² kg.
- In fissions, at 1 dex: 1.9×10⁴⁷ (U-235 after 10 yr), 1.6×10⁴⁷ (U-235, 1000 yr), 3.2×10⁴⁷ (Pu-239, 10 yr) or
  2.3×10⁴⁷ (Pu-239, 1000 yr). At 0.5 dex: 4.5×10⁴⁶ (U-235, 10 yr) or 3.9×10⁴⁶ (1000 yr). The Pu-239 mass at 1 dex
  is about 9×10²² to 1.3×10²³ kg.
- The mass scales with the mixed mass; K dwarfs have deeper envelopes, so for them it is larger.
- So the test is sensitive to a window of roughly 10²² to 10²³ kg of mixed-in fission products per solar-type star.
  It is blind below that, and blind for dumps so large that GALAH can no longer measure the elements.

## Sample

| | Tier A (flag_sp = 0) | Tier B (no fatal flag bits) |
|---|---|---|
| Dwarfs in cuts (logg ≥ 3.8, 4600–6000 K, S/N in CCD2 and CCD3 ≥ 30, [Fe/H] ≥ −2) | 210,477 | 17,687 |
| ≥ 3 heavy elements measured (S scorable) | 126,500 | 8,126 |
| Fission-test eligible (n ≥ 5, ≥ 2 of La/Ce/Nd/Sm) | 27,097 | 2,259 |

**Elements.** Rb, Sr, Y, Zr, Mo, Ru, Ba, La, Ce, Nd, Sm, Eu, used only where flag_X_fe = 0 (A10 adds flag 8 as lower
limits). Tier A fraction measured:

| Ba | Y | Nd | La | Zr | Rb | Ce | Sm | Sr | Eu | Ru | Mo |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 99.8 % | 89 % | 56 % | 17 % | 14 % | 11 % | 8 % | 8 % | 2.2 % | 1.0 % | 0.6 % | 0.1 % |

**What limits the test:**
- **Sparse elements.** La, Ce and Sm are measured in few stars, mostly because their lines are only upper limits
  (bit 1). Mo, Ru and Eu are measured in ≤ 1 % of stars, and they are the elements that best separate fission from s/r.
- **Twin bias.** Twin baselines for sparsely detected elements are conditioned on detection, which biases them high.

**Twin z.** Per-element z against 100 parameter twins is well behaved: median 0.00 ± 0.09, robust width 0.83–0.96.

## Thresholds (C5, shuffled-element null)

Each element column is permuted within strata of Teff, [Fe/H] and logg: 100 realisations for S, 20 for Λ.

| | S\* | null passes at S\* (per survey) | Λ\* | null passes at Λ\* (per survey) |
|---|---|---|---|---|
| Tier A | 7.7 | 0.09 ± 0.03 (9 in 100) | 17.0 | 0.10 ± 0.07 (2 in 20) |
| Tier B | 9.3 | 0.03 ± 0.02 (3 in 100) | 25.5 | < 0.05 (0 in 20) |

**At the frozen floors (S = 5, Λ = 16):** Tier A gives 0.45 and 0.15 null passes per survey, Tier B 18 and 3.7.

**What the null is:** a noise baseline. It is not a model of the s-rich population: the null prefilter passes 2.3 stars
per realisation, against 97 in the data. **Disclosure:** sparse strata leak real values into the null, which raises
the thresholds (A5 in AMENDMENTS).

## Controls

- **C1, s-process stars: PASS (circular).** The circular part:
  - 83 Escorza et al. (2026) s-rich GALAH DR4 stars are in the cuts. These stars were selected from the same
    catalogue, so this part is circular.
  - 82/83 (99 %) have S ≥ 3.
  - 81/82 are s-dominated by the fit.
  - At the survey threshold S\* = 7.7, only 19 of the 83 (23 %) are S-candidates: the S route is not a complete
    census of s-rich dwarfs.

  The non-circular part tests the discriminant: **none is a fission candidate**, although 40 pass the pollution
  prefilter. The 18 independent literature Ba/CH stars include no dwarf in the cuts.
- **C2, Ap/Bp/Am:** 239 Renson & Manfroid (2009) CP stars and 1 roAp star are in GALAH. None enters the Teff ≤ 6000 K
  cut, so the cut acts as the veto.
- **C3, r-process-enhanced: not testable.** 3 of 1,212 matched stars enter the cuts, and only 1 is scorable (S < 3).
  - **Substitute check (A10 injections):** among injected solar-r stars that become S-candidates, 90–97 % are classed
    r-dominated; among injected solar-s stars, 99–100 % are classed s-dominated up to 1 dex.
  - **Referee's independent check:** 95 % and 99 %.
- **C4, planted patterns.**
  - **Frozen run** (results: work/inject.csv; 2000 stars, no analysis limit): specificity PASS (≤ 0.1 % natural →
    fission). Sensitivity FAIL against its own bar: 73–82 % at 1 dex, against the ≥ 90 % required.
  - **With the limit (A10;** results/inject_limits.csv; 500 of the same stars): fission-candidate recovery is below.
    "Censor" treats an above-limit element as a lower limit, as A10 does for real stars; "drop" treats it as not
    measured, as in the frozen survey.

    | median Δ (dex) | 0.3 | 0.5 | 0.75 | 1.0 | 1.5 | 2.0 |
    |---|---|---|---|---|---|---|
    | U-235 10 yr, censor / drop | 0.37 / 0.35 | 0.62 / 0.51 | 0.64 / 0.37 | 0.54 / 0.13 | 0.25 / 0.00 | 0.01 / 0.00 |
    | U-235 1000 yr | 0.25 / 0.24 | 0.51 / 0.46 | 0.59 / 0.39 | 0.51 / 0.14 | 0.18 / 0.00 | 0.00 / 0.00 |
    | Pu-239 10 yr | 0.43 / 0.40 | 0.68 / 0.54 | 0.70 / 0.33 | 0.58 / 0.12 | 0.30 / 0.00 | 0.03 / 0.00 |
    | Pu-239 1000 yr | 0.25 / 0.25 | 0.53 / 0.47 | 0.59 / 0.37 | 0.53 / 0.15 | 0.22 / 0.00 | 0.00 / 0.00 |
    | Fraction of measured elements above the limit (U-235 10 yr) | 0.02 | 0.07 | 0.21 | 0.37 | 0.61 | 0.85 |
    | solar s, solar r → fission candidate | 0 | 0 | 0 | 0 | 0 | 0 |

  - **Przybylski's star (frozen run):** its published Ap-star pattern is flagged as fission-like in 44 % of
    injections at 0.3 of full strength, 81 % at 0.5, and 44 % at full strength. Its high Nd and Sm, with Sr and Y low
    relative to Zr, resemble fission products in this discriminant. So the test cannot tell a diffusion-driven Ap
    pattern from fission products, and the Teff and CP vetoes are what exclude such stars.

## Candidates and vetting

Files: results/candidates.csv; spectrum checks with twins matched in Teff, logg, [Fe/H] and vsini in
results/spec_check_vsini.csv.

| Verdict | Tier A | Tier B |
|---|---|---|
| V3 s-process class (Ba lines deeper than twins in all 132) | 129 | 3 |
| V4 r-dominated fit | 1 | 0 |
| V1 CP colour veto (dereddened BP−RP < 0.65) | 39 | 5 |
| V2: median claimed-element line z ≤ 2 (A11 rule; spectrum artefact) | 2 | 4 |
| Fission or unexplained survivor | 0 | 0 |

- **Coverage of the Λ test:** only 51 of the 183 S-candidates (40 in Tier A) had enough elements for it (n ≥ 5 and two
  lanthanides), and 46 (35 in Tier A) passed the prefilter and so got a Λ. For the rest, the s class means only that
  the s fit beats the r fit and the Ba lines are deeper.
- **A V2 caveat:** the median rule can demote a star with a very deep Ba line. 170603007701280 (Tier A, Ba line z 6.4)
  is labelled V2.
- **The V2 check has no calibrated power.** For a low-S/N star, a +0.5 dex change in weak La and Nd lines gives a line
  z of about 3 at best. A failed V2 is consistent with an artefact; it does not rule out an enhancement.
- **Blue-CCD S/N is not cut.** Most claimed lines are in CCD1, but the sample cuts use CCD2 and CCD3 S/N only.
- **Binarity:** 93 of 183 have RUWE > 1.4, against 18.7 % of Tier A overall. That fits the white-dwarf companions
  expected for Ba/CH dwarfs.
- **Overlap with Escorza et al. (2026):** 19 of the 183 are in their s-rich list. The other 164 come from this score.
  The S score is relative to twins and has no absolute [Ba/Fe] cut, which probably explains much of the difference,
  but not all 164 are confirmed s-rich: catalogue systematics may contribute.
- **Tier B fission candidate** (sobject_id 170203002501239; Gaia DR3 3884019400575311744; Teff 5489 K, logg 4.39,
  [Fe/H] +0.23; flag_sp 16):
  - In the catalogue, Nd is +0.59 dex (z 9.8) and La +0.48 dex (z 4.6), while Ba, Y and Zr are normal and Ce is −0.49.
  - In the spectrum, no line of the claimed elements is deeper than in its 10 vsini-matched twins: median line z is
    0.5 for Nd, 0.4 for La and −1.9 for Ce.
  - CCD2 S/N is 33, against 371 in CCD3.
  - Verdict: V2 artefact.
- **Tier B pattern survivor in round 1** (230507000101138; flag_sp 20, which is χ² plus SB1; vsini 18 km/s; Gaia RV
  error 8.6 km/s):
  - It has several deeper lines (Zr 4739 z 5.9, Sm 4720 4.4, Mo 6619 3.7, La 4748 3.6, Ce 4774 3.0) and several
    shallow ones (Ba 6497, La 5806, Nd 5811).
  - It fails the post-round-1 A11 rule at 1.77.
  - It is probably an SB1 binary spectrum mis-fit by the pipeline, but the files do not prove that. It is the one
    star whose status depends on the A11 threshold.
- **Sub-threshold Tier B stars:**
  - 8 more Tier B stars have Λ at or above the frozen floor of 16 (22.1 to 16.1), against 3.7 expected from the null;
    4 come from one observing night (170203).
  - The Tier B Λ\* = 25.5 sits just above the largest of only 20 null realisations, so Tier B's result is a threshold
    statement.
  - The V2 check on all 8 (results/spec_check_tierB_lam16.csv) finds the claimed La and Nd lines not deeper than the
    twins' (median line z ≤ 1.4). The exception is 200214004001234, where every line, Y, Ba and Eu included, is
    deeper by 2–4 σ: a global offset, not a pattern.
  - None looks like fission products in the spectrum.

### The 140 above-limit dwarfs (A10)

Results are in results/abovelimit_vetted.csv.
- **Who they are:** dwarfs where GALAH gives no value for Ce (59), La (46), Nd (17), Ba (8) or Y (5) because it lies
  above the analysis grid. These counts sum to 135 because 5 stars have several such elements. 32 more have flag 9 and
  are not used.
- **Rescoring:** with that element as a lower limit at the grid edge: 0 fission candidates. Only 13 of the 140 have
  enough elements to pass the prefilter, so this is a statement about 13 stars (mean n is 3.7). The max Λ is −5.4 in
  Tier A and 22.9 in Tier B; the latter is below Tier B's Λ\* but above the floor of 16.
  - That star is 200214004001306: flag_sp 50, vsini 36.7 km/s, [Fe/H] +0.79, Nd above the limit.
  - It is not fission-like: Y is at z 16, and χ²_fis = 66.5 for 9 elements. It is an s-like S-candidate that passes V2.
  - 17 of the 140 are S-candidates.
- **Spectra:** for 49 of the 140, the above-limit element's lines are deeper than the twins'. Of those, 36 also have
  deeper Ba lines (s-like).
- **The other 13 are unresolved:** deeper La, Ce or Zr lines without deeper Ba. They are follow-up targets, not
  candidates:
  - 12 are Tier B, and 9 have vsini ≥ 24 km/s;
  - Tier A has no star above 25 km/s, so these stars have no rotation-matched twins;
  - in most, the excess sits in blue-CCD lines and is weak or absent in the CCD2 lines La 5806 and Nd 5812;
  - 140414004101005 (vsini 18, matched twins) shows a depressed blue-CCD continuum, while its CCD2/3 La, Nd and Eu
    lines are normal;
  - the one Tier A star (160531002101289) has line z ≤ 2.6 (marginal).

  Fast rotation, flagged fits and the blue-CCD concentration point to artefacts. A high-resolution spectrum of the
  four fast rotators with CCD2 excess too would settle them: 170122003101292, 171101000701199, 220422002101181 and
  161217005601168.

## Limits and caveats

- **A catalogue test only.** A line-level search is phases A (the ESO archive Tc/Pm/U/Th search) and B (GALAH Tc I
  4853) of this lane, both still parked.
- **Teff window.** 4600–6000 K only. DR4 resets abundances during the fit above 6000 K, and cooler dwarfs carry trends
  of up to 0.5 dex. The A/F stars where the idea was set, and where Przybylski's star lives, are not covered.
- **Elements.** Pr, the main element Whitmire & Wright predicted besides Nd, is not in GALAH. Mo, Ru and Eu are rare.
- **APOGEE DR17.** It cannot check dwarfs: its Ce is not validated for them (pattern/apogee/APOGEE_NOTES.md).
- **V2 check.** It compares ±0.15 Å line cores with 10 spectral twins. It is weak for fast rotators and for elements
  with only blue-CCD lines.
- **Duplicates.** One duplicated Gaia source remains in the sample. It is harmless: it is not a candidate.

## Prior art

- **Whitmire & Wright (1980), Icarus 42, 149:** the idea; Pr and Nd as the signature, in A5–F2 stars.
- **Andrievsky et al. (2023), arXiv:2308.04479:** a Tc-line test on Przybylski's star, giving only an upper limit.
- **Chemically peculiar A stars** show lanthanides, and even Th, naturally (e.g. arXiv:2304.12938). Hence the CP veto
  and the Teff window.
- **Past Pm and Tc claims** in such stars rested on single-wavelength coincidences. Here a claim needs the lines of
  several elements, compared with twins.
- **Escorza et al. (2026), A&A 712, A111:** s-rich stars in GALAH DR4, used as a control.
- **Griffith et al. (2022), ApJ 931, 23:** residual-abundance outliers in GALAH DR3.
- **Norton, seti-tools short_lived_elements:** a line search, not an abundance-pattern search.
- **Novelty:** I found no prior search of a survey abundance catalogue (thousands of stars) for a fission-product
  pattern. That is a search limit, not proof that none exists.

## Reproduce

```
cd pattern
../.venv/bin/python -I scripts/p10_build.py          # sample + twins (43 s)
../.venv/bin/python -I scripts/p30_run.py null       # C5 thresholds
../.venv/bin/python -I scripts/p30_run.py controls && ../.venv/bin/python -I scripts/p40_classify.py controls
../.venv/bin/python -I scripts/p30_run.py inject     # C4 (frozen)
../.venv/bin/python -I scripts/p30_run.py survey && ../.venv/bin/python -I scripts/p40_classify.py survey
../.venv/bin/python -I scripts/p70_censored.py survey && ../.venv/bin/python -I scripts/p70_censored.py inject   # A10
cat work/vet_all_ids.txt work/abovelimit_ids.txt | sort -u > work/vet2_ids.txt
../.venv/bin/python -I scripts/p49_prefetch.py work/vet2_ids.txt && ../.venv/bin/python -I scripts/p50_spec.py work/vet2_ids.txt work/vet2
cp work/vet2/spec_check.csv results/spec_check_vsini.csv
../.venv/bin/python -I scripts/p60_tables.py && ../.venv/bin/python -I scripts/p75_abovelimit_vet.py
```

Inputs:
- GALAH DR4 `galah_dr4_allstar_240705.fits` (sha256 in freeze_hashes.txt).
- Templates: Asplund et al. (2021); Prantzos et al. (2020); IAEA JEFF-3.1.1 fission yields; Shulyak et al. (2010) and
  Cowley et al. (2000) for Przybylski's star.
