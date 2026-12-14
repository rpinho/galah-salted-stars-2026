# Amendments and disclosures: phase C (FREEZE_PATTERN.md, commit 62fe5aa)

Everything that differs from the frozen text, in time order. None changes a threshold, a cut, the statistic or a
template.

1. **Control report, matching bug (engineering, after the first control printout).** The first version of
   scripts/p40_classify.py marked a control as "circular" if its reference contained "GALAH" (too broad) and dropped
   stars listed in two lists. Fixed to the frozen definition (reference contains "circular") and per-list counting.
   The control scores did not change; only the circular/independent bookkeeping did (A: 1058 circular, 18 independent).
2. **Spectrum check, grid bug (engineering, before any candidate was judged).** The allstar spectra are not all on the
   same pixel grid (15,092–15,106 pixels, start 4712.5–4713.6 Å). scripts/p50_spec.py now interpolates the twins onto
   the candidate's grid. The first run crashed with no output.
3. **V2 scope, an addition.** The freeze puts V2 (spectrum check) on candidates before classifying them. V2 was first run
   on the 2 survivors and the 4 r-dominated Tier A stars, then on all 183 S/fission candidates (results/spec_check_all.csv)
   as a check that the s-class enhancements show up in the lines. It is not used to change any verdict except for the
   two survivors, where the freeze requires it.
4. **V3 supporting evidence, partial.** RUWE and the GALAH-vs-Gaia RV comparison are recorded for every candidate.
   GALEX UV excess and Gaia DR3 non-single-star solutions were **not** queried. The freeze lists them as supporting
   evidence for the s class, not as part of a verdict. No survivor remained to need them.
5. **Shuffled null, sparse strata (disclosure).** In strata with few stars, a permutation can leave a star's real
   values in place, so part of the real signal leaks into the null. This makes the thresholds higher (conservative). It
   matters for Tier B: many repeated null S values of 9.26 come from one sparse stratum. Tier B S\* is 9.3 instead of
   about 7–8.
6. **V1 rule on Teff ≤ 6000 K stars (disclosure).** 44 of the 183 candidates have dereddened BP−RP < 0.65, which is bluer than
   their GALAH Teff implies, so V1 vetoes them as frozen. They are probably mostly reddening overestimates in warm
   turn-off stars, not Ap stars. They are vetoed anyway: the rule is conservative toward a claim.
7. **APOGEE (V5).** Changed before the freeze (in the frozen text): DR17 Ce is not validated for dwarfs, so it is
   information only. No survivor was left to check.
8. **Sensitivity conversion.** The freeze asks for the 90 % fission amplitude in mass units. Recovery never reaches
   90 % (C4 fails, see RESULT.md), so the conversion is given at the median Δ where recovery is 50–80 %.

## After referee round 1 (2026-12-14; REFEREE_REPORT_R1.md, verdict FAIL with two blocking issues)

Notes on the items above: item 7 was a pre-freeze change recorded here for completeness, not an amendment. Item 3 is
superseded by A11.

- **A10 GALAH analysis limits (referee blocking 1).** DR4 sets flag bit 8 when [X/Fe] is above its grid edge: 1.5 dex
  for Y, Ba, La, Ce and Nd; 1.0 dex for the others. It gives no value. The frozen pipeline treated such elements as
  not measured, and the frozen injection never applied the limit.
  - New: scripts/p70_censored.py.
    - (a) Rescores the 140 sample dwarfs with a flag-8 element, treating it as a lower limit at the grid edge.
      Its σ is the twin spread. A censored term adds χ² only while the model is below the limit. The S score counts
      the lower-limit z. Thresholds, rules and templates are frozen.
    - (b) Repeats the injection on 500 of the frozen 2000 stars (subsample seed 7, for fit cost), with the limit
      applied as "censor" (as in (a)) and as "drop" (as in the frozen survey).
  - The headline sensitivity is now the limited one. The frozen-run numbers are kept and labelled.
  - Flag 8 occurs only for Y, Ba, La, Ce and Nd. Rb, Sr, Zr, Mo, Ru, Sm and Eu instead saturate at +1.0 dex with
    flag 0, and are scored as measured (referee round 2). The injection's censor mode is therefore optimistic for
    them (RESULT.md gives the saturated curve).
  - The null was not recomputed with censoring: flag-8 elements are rare (140 stars, of which 13 pass the prefilter).
    The highest rescored Λ is 22.9 (Tier B, 200214004001306), above the floor of 16 but below Tier B's Λ\* of 25.5.
    It is s-like (Y z 16).
- **Survivor code (referee blocking 2).** The p_nat and surv_S computation (dof = max(n − 3, 1), capped χ²_nat) had
  been run interactively. It is now in scripts/p40_classify.py, and the Reproduce block runs end to end.
- **A11 V2 made consistent (referee minor 3).** V2 is now applied to every candidate by one rule.
  - Twins are matched in (Teff/100 K, logg/0.1, [Fe/H]/0.05, vsini/2 km/s). Round 1 ignored vsini, which made
    rotators look line-rich.
  - A candidate passes if the median, over the elements it claims (catalogue z ≥ 3), of the median line z against
    twins is > 2.
  - Effect: 6 candidates fail V2 (4 in Tier B, 2 in Tier A), including both round-1 survivors. All 132 remaining
    s-class stars have deeper Ba lines.
  - V2 is weak for stars rotating faster than any Tier A twin (> 25 km/s); RESULT.md says so.
- **Wording (referee minors 3–10).** RESULT.md now:
  - says "classified as", not "explained";
  - states the scope (27,097 testable Tier A dwarfs, 13 %) in the first lines;
  - calls V1 a colour cut that flags 18.5 % of Tier A;
  - drops the unsourced Przybylski remark and adds the full-strength 44 % figure;
  - gives C5 Poisson errors;
  - reports the r/s classification check;
  - says why 164 S-candidates are not in Escorza et al.;
  - fixes the misquoted line z values;
  - gives the mass as a window that scales with the envelope mass.
- **Prior art from the orchestrator (after the freeze, information only).** Whitmire & Wright's Pr and Nd in A5–F2
  stars, the natural lanthanides and Th of CP stars, Andrievsky et al. (2023), and the failed single-line Pm/Tc claims.
  These are added to RESULT.md's scope and prior-art sections. They change no rule.

## After referee round 2 (PASS with required edits; REFEREE_REPORT_R2.md)

- RESULT.md now states that the zero-survivor count depends on the numeric V2 rule A11 set after round 1, and gives
  its threshold sensitivity (6, 11 and 22 V2 failures at 1.5, 2 and 3). It also states that 11 candidates fail V2
  (5 of them also V1).
- RESULT.md gains: fission counts per template; the 46 Λ-tested candidates; the saturation curve; the 87 % eligibility
  ceiling; C1 recall at S\*.
- Added check: V2 on the 8 sub-threshold Tier B stars with Λ ≥ 16 (results/spec_check_tierB_lam16.csv). Information
  only; no rule changed.
- The ID files for spectrum checks are now written by p60_tables.py and p70_censored.py.
