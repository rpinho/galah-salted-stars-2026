# Referee report: phase C (GALAH DR4 heavy-element / fission-pattern search)

VERDICT: FAIL

The null result itself holds: I reproduced it exactly, and the code implements the freeze. The FAIL is for two things, both fixable by editing the text and adding the missing code. First, the "What the test can see" claims (sensitivity, mass, "only rules out stellar-scale dumps") are materially overstated. Second, the committed pipeline cannot regenerate the committed candidate table.

## Summary of what I found

- **Reproduction.** Rebuild, survey scoring, classification and controls all reproduce RESULT.md.
  - Tests: 4/4 pass.
  - `p10_build.py`: 43 s, Tier A 210,477 and Tier B 17,687. The twin table matches the stored `work/twins.parquet` to 1e-9 in every column.
  - `p30_run.py survey`: S-candidates and fission candidates are identical to the stored scores (182 + 1 fission; 171 Tier A, 11 Tier B; Tier A max Λ = 14.43; Tier B max Λ = 27.17, one fission candidate, 170203002501239).
  - `p40_classify.py survey`: 178 s and 5 r, the same as stored.
  - `p30_run.py controls` + `p40_classify.py controls`: `controls_report.json` is bit-identical.
  - Eligible counts match: 126,500 / 8,126 with ≥ 3 elements, and 27,097 / 2,259 fission-eligible.
  - The frozen files hash-match `freeze_hashes.txt`, so scripts, templates and `galah_matches.csv` are unchanged since the freeze.
  - Not re-run: the C5 null (100 and 20 realisations) and the full C4 inject stage. I checked the threshold arithmetic from `null.json` tails instead (S\* = 7.7 and Λ\* = 17.0 follow from the stated rule). I also re-ran part of C4 with my own variant, described below.
- **Code vs freeze.** I found no bug in the following:
  - twin self-exclusion
  - the pool excluding controls and Tier B
  - σ definition
  - sign conventions (d = x − pred, b = [Fe/H] + pred, Δ = log10(1 + a·F·10^−b))
  - the S clip, n3/n3h, and the NaN handling
  - the χ² cap
  - fission grid and natural fit
  - template column mapping (f_ratios.csv columns map correctly to ELEMS and FIS_TEMPLATES; the s/r columns equal f_s/f_s,Zr and f_r/f_r,Zr from Prantzos)
  - the shuffle (strata and independent column permutation)
  - the injection amplitude (median Δ over measured elements, bisection)
- **Templates.** Spot-checked against `fission_method.md`: Zr, Ba, Sm and Eu yields, the 10-yr vs 1000-yr behaviour (Sr-90, Cs-137, Sm-151), and the s/r ratios. All sensible.
- **Mass and energy arithmetic.** I reproduced the figures from `sens_raw.json`, assuming Pu-239-like Zr yields (~0.31 Zr per fission) for the quoted 1.9×10⁴⁷ fissions; with U-235's 0.368 the 1 dex figure is 1.6×10⁴⁷.
  - 0.5 dex: ~4.5×10⁴⁶ fissions, ~1.8×10²² kg, ~120 yr of solar luminosity.
  - 1 dex: 1.9×10⁴⁷ fissions, 7×10²² kg, ~500 yr.
  - The arithmetic is internally consistent.

## Issues

### BLOCKING

1. **The sensitivity claim ignores the DR4 analysis-limit flag, and the claim is wrong where it matters.** RESULT.md:20-26 and 78-79 say a 1 dex dump is recovered in 73–82 % of cases. They also say the test "only rules out stellar-scale dumps".
   - Only `flag_X_fe == 0` counts as measured (FREEZE_PATTERN.md:55, `pscore.arrays`). docs/GALAH_DR4_FLAGS.md:76-90 and :148 state that [X/Fe] > 1.5 (Y, Ba, La, Ce, Nd) or > 1.0 (Rb, Sr, Zr, Mo, Ru, Sm, Eu) raises bit 8 ("above analysis limit"). In the data the largest flag-0 values are 1.0 for Zr, Sm, Rb, Sr and Ru, and ≤ 1.57 for La, Ce, Y, Ba and Nd.
   - A fission dump at median Δ = 1 dex puts Nd, La, Ce, Sm and Zr far past these limits. The injection (`p30_run.py:85` and `pscore.inject_delta`) adds Δ to the measured values and keeps every element measured. It never applies the limit.
   - I repeated the same 2000 stars (seed 1214), thresholds and scoring, but turned any element whose injected [X/Fe] exceeds its limit into "not measured" (`referee_work/run/scripts/ref_inject.py`, output `referee_work/ref_inject_gridlimit.csv`). Fission-candidate recovery, as quoted in RESULT.md vs mine:

     | median Δ | RESULT.md (U-235 10 yr / Pu-239 1000 yr) | Referee, with analysis limit |
     |---|---|---|
     | 0.3 | 0.37 / 0.27 | 0.34 / 0.25 |
     | 0.5 | 0.63 / 0.55 | 0.49 / 0.46 |
     | 1.0 | 0.79 / 0.75 | **0.13 / 0.14** |
     | 1.5 | 0.81 / 0.79 | **0.0005 / 0.001** |

     - 38 % of injected elements are dropped at 1 dex and 60 % at 1.5 dex.
     - S-candidate recovery also collapses: 35 % at 1 dex and 5 % at 1.5 dex, against 99 % in RESULT.md.
   - The test is therefore not "73–82 % at 1 dex". Its best sensitivity is about 50 % near 0.5 dex, and it is nearly blind above ~1 dex median Δ.
   - The data confirm that the strongest stars fall through. 171 stars in the sample (82 Tier A, 89 Tier B) carry an above-limit flag on an n-capture element (La 70, Ce 67, Nd 26, Ba 13, Y 5). Their S scores are high (Tier A mean 3.2 vs 0.1), and most are unscorable after the flagged element is removed. Examples: 150102002201385 (Tier A) has n = 3, and 161006005901087 has n = 2. Some Tier B stars show La or Ce at or above the limit with Ba and Y near solar, for example 140414004101005 (La +1.54, Ba −0.40, Nd +0.64) and 170602003701153.
   - The statement at RESULT.md:125 ("Unmeasured elements stay unmeasured… conservative: real enhancements would make lines detectable") gets only half of this. Enhancement can turn upper limits into detections, but it also pushes elements beyond the analysis limit.
   - The mass numbers are no longer an upper bound on what is excluded. The test is blind in a mass range it appears to cover (roughly > 1 dex, about 7×10²² kg).
   - The 0.02 M_⊙ envelope is also a single value. The convective envelope mass spans roughly an order of magnitude over 4600–6000 K, and is larger for the cooler K dwarfs.
   - **Fix:** apply the DR4 limits in the injection, as I did, and report that curve. Reword "What the test can see" to say the test is blind above ~1 dex. Either treat bit-8 flags as lower limits, or say explicitly that they are excluded. Give the mass range of the sensitive window rather than one value, and drop "only rules out stellar-scale dumps" or tie it to the 0.3–0.7 dex window.

2. **The committed code cannot reproduce the committed candidate table (survivor logic missing).**
   - `results/candidates.csv` and `work/survey_cands_classified.parquet` contain `p_nat` and `surv_S` (survivor rule: |Δχ²| < 4 and natural fit rejected at p < 0.001).
   - Nothing in `scripts/` computes them. `p40_classify.py` produces neither (lines 14-24, 55-58). `p60_tables.py:22,26` reads `surv_S`.
   - I ran the documented pipeline in a clean directory: `p40_classify.py survey` gives a parquet without those columns, and `p60_tables.py` then dies with `AttributeError: 'Series' object has no attribute 'surv_S'`.
   - The definition of `p_nat` (degrees of freedom, treatment of the χ² cap) is therefore undocumented. The single "pattern survivor" (230507000101138) and the survivor count of one in RESULT.md come from unarchived code.
   - **Fix:** commit the code that computes `p_nat` and `surv_S`, state the dof, and rerun so that the Reproduce block works end to end.

### MINOR

3. **"Every one has an ordinary explanation" (RESULT.md:13, 18) is stronger than the evidence.**
   - The frozen V2 rule (FREEZE_PATTERN.md:108-112) vetoes a candidate whose claimed lines are not deeper than its twins'. It was applied only to the two survivors (Amendment 3). In `spec_check_all.csv`, several V3 "Ba/CH" stars have Ba and Y lines weaker than their twins: 170403001601156 (Tier B, Ba z −12.4, Y z −9.3), 150101002301361 (Ba −3.2), 170806003201202 (Ba −2.5).
   - The 4 of 136 V3 stars with Ba z ≤ 2 are counted as s-process patterns anyway. "132 of 136" is Ba_zmed > 2; the threshold behind "visibly deeper" is not stated. It is 128 at z > 3.
   - The 44 V1 stars are listed as explained, but V1 is not an explanation. The rule flags 18 % of all Tier A dwarfs (bprp0 < 0.65). It flags 43 % of those with Teff > 5900 K, and ebv has absurd outliers (max 164). 41 of the 44 are s-fit and 38 have deeper Ba lines, but 6 show Ba lines not deeper than the twins'. Example: 201003002301352 (Tier A, Teff 5969 K). It has Y +4.5σ, Ba +3.6σ, Ce +7.7σ and Nd +6.0σ, but line z for Ba −1.2 and Y −0.8. Its natural fit is rejected (p_nat 6×10⁻⁷, n = 4, χ²_nat at the cap of 25), and |Δχ²_sr| = 4.2 sits just above the survivor cut. Only V1 removes it from the survivor path.
   - Only ~51 of the 183 candidates (40 of 171 Tier A) have n ≥ 5 with ≥ 2 lanthanides, so only they get a Λ test. For the rest, "s-process" means that the s-fit beats the r-fit and the Ba lines are deeper. That is reasonable evidence, but it is not a fission test. The 93/183 RUWE > 1.4 figure compares with a base rate of 19 % in Tier A.
   - **Fix:** use "classified as", not "explained". Report V2 consistently for all 183, and move V3 stars with contradicting lines to "spectrum-inconsistent". Say that V1 is a colour cut, not a diagnosis, and that it flags 18 % of the sample. Say how many candidates were Λ-tested.

4. **Headline scope.** RESULT.md:1 and 7 ("No main-sequence dwarf in GALAH DR4…") say more than "none of the 27,097 Λ-testable Tier A dwarfs (13 % of Tier A)". 87 % of dwarfs have too few heavy elements. Sparse Mo, Ru and Eu are disclosed. The detection-limited missingness is not: La is flag-0 in only 17 % of stars, Ce in 8 % and Sm in 8 %, mostly because of bit-1 upper limits. The twin baselines for those elements are conditioned on detection, which pushes pred up. The injection partly captures this. State the scope in the first line.

5. **Misquoted spectrum numbers (RESULT.md:99).** The Tier B fission candidate "matches its 10 twins (line z −2 to +1.5)". `spec_check_all.csv` has Mo 6619 z −4.7, Ba 6497 z −3.2 and Sr 6550 z −2.7. The conclusion still holds, since no line is deeper. The Nd z values (≤ 1.5) are weak evidence against a +0.6 dex claim, and "10 twins" is fixed rather than checked for robustness.

6. **The Przybylski remark (RESULT.md:84)** "has long been discussed in exactly these terms" is unsourced. Whitmire & Wright 1980 concerns waste spectra in general, and the Przybylski literature (Gopka, Cowley, Dzuba, Shulyak) is about actinides, stratification and short-lived elements. Cite it or delete it. The injection also drops to 44 % flagged at full Przybylski strength (1.0); the text quotes only 0.3–0.5.

7. **C5 reported without Poisson errors** (frozen in FREEZE_PATTERN.md:101). Λ\* = 17 rests on 2 of 20 realisations (values 18.5 and 22.6). The real Tier A maximum (14.4) is below the frozen floor of 16, so the conclusion does not depend on it. The Tier A prefilter in the null is 2.3 per realisation against 97 in the data, so the null is a noise baseline and not a model of the s-rich population.

8. **C3 wording (RESULT.md:66).** "The natural-r fit was tested by injection instead (C4)" does not hold as written: C4 as run only checks that r injections are not fission candidates. I ran the missing check. Injected solar-r is classified r-dominated in 95 % of S-candidates, and injected solar-s s-dominated in 99 %. The classifier works, but it is not in the files.

9. **Documentation details.**
   - Amendment 7 describes a change "before the freeze" as an amendment.
   - GITLOG.txt is a text file: the git history is not in the repo, so the ordering of freeze before results cannot be verified here.
   - `p40_classify.py` and `p50_spec.py` were not in `freeze_hashes.txt`.
   - Tier B is defined as "only warning bits", but the code excludes only fatal bits. No flag value outside the warning set occurs, so this is harmless.
   - One duplicate Gaia id remains in `sample.parquet`.

10. **"Escorza et al. 2026 list: 19 of 183; 164 are s-rich GALAH dwarfs from this score, not from that list" (RESULT.md:112).** This means the S-score finds about 8 times more strong s-rich dwarfs than the 83 Escorza dwarfs in the cuts. The text does not say why. The explanation is either a different selection or coherent catalogue systematics. Several V3 stars have contradicting spectra (issue 3), so some of the 164 may be fit artefacts. Say so.

## What passes

- **Pre-registration.** The freeze text, hashes and code are consistent. All frozen scripts match their hashes. The amendments I could check (control bookkeeping, grid interpolation in `p50_spec.py`, V2 extension, V3 partial, sparse-stratum null leakage, V1 disclosure) are honest. None changes a threshold, cut, statistic or template.
- **C1, C2, C3 and C4 reporting.** C4 sensitivity is reported as a FAIL, as it should be, and the C4 table matches `inject.csv` (two cells differ by 0.01 from rounding: 0.834 → 0.83, 0.744 → 0.74). C2 (no CP star in the cuts) and C3 (untestable, 1 scorable star) are described correctly. Specificity (≤ 0.1 % natural → fission) is correct, with 1 of 2000 in the hs-only injection.
- **No fission-pattern candidate in Tier A.** The max Λ in Tier A is 14.4 (150828004201117), below even the frozen floor of 16. It has Y +3.8σ and Ba only +1.4σ, so it is not fission-like in any case. The Tier B candidate is a fit artefact on the spectrum evidence, as stated.
- **Bug search (item 5).** I found no code bug that would hide a real fission-like star. The design gaps that could are issue 1 (above-limit elements dropped), the 87 % of dwarfs that are ineligible, and sparse Mo, Ru and Eu.

## Re-run log

- `pytest tests`: 4 passed, 0.4 s.
- `p10_build.py` (in `referee_work/run`): 43 s. Tier A 210,477, Tier B 17,687. `twins.parquet` identical.
- `p30_run.py survey` (13 s) and `p40_classify.py survey`: identical to stored output (above).
- `p30_run.py controls` + `p40_classify.py controls`: `controls_report.json` identical.
- `p60_tables.py`: crashes (issue 2).
- `ref_inject.py` (22 s): table in issue 1.
- `ref_rclass.py`: s/r classification of 300 injected S-candidates per case, as in issue 8.
- Direct checks on `sample.parquet`, `survey_scores.parquet` and `spec_check_all.csv` for the numbers in issues 1, 3 and 4.
- No spectra downloaded and no network use.
