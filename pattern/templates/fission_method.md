# Fission-product templates: method and assumptions

Script: `scripts/build_fission.py` (run with `.venv/bin/python -I`). Outputs:

- `fission.csv`: atoms per 100 fissions for Rb, Sr, Y, Zr, Mo, Tc, Ru, Ba, La, Ce, Nd, Pm, Sm, Eu. Columns are U-235 thermal and Pu-239 thermal, each at 10 yr and 1000 yr, with approximate 1-sigma errors.
- `fission_all_elements.csv`: the same for every element above 1e-6 atoms per 100 fissions.
- `fission_nuclides.csv`: per-nuclide feed at t=0 and abundance at 10 and 1000 yr.
- `fission_diagnostics.txt`: conservation and consistency checks.

## Data

- **Yields.** Cumulative fission yields (CFY), thermal-neutron column, from the IAEA LiveChart API, downloaded 2026-12-14:
  `https://nds.iaea.org/relnsd/v1/data?fields=cumulative_fy&parents=235u` (and `239pu`). The files are `raw/cfy_*.csv`. The API guide names the source library as **JEFF-3.1.1**. Independent yields (`raw/ify_*.csv`) were also saved but are not used.
- **Decay data.** Half-lives and decay modes and branchings come from `https://nds.iaea.org/relnsd/v1/data?fields=ground_states&nuclides=all` (ENSDF), saved as `raw/ground_states_all.csv` (not bundled in the release; `fetch_data.sh` downloads it).

## Bookkeeping

1. **Instantaneous pulse.** All fissions happen at t=0. Cooling times are measured from that pulse. There is no irradiation history.
2. **Explicitly tracked nuclides.** A ground state is tracked explicitly if its half-life is over 1 day, together with everything it decays into. Anything shorter is taken to decay instantly: decays are followed through short-lived members to the next long-lived one, using ENSDF branchings for B-, EC/B+, B-n and alpha.
3. **Feed into each long-lived nuclide.** The feed at t=0 is the nuclide's own CFY minus the CFYs of its long-lived precursors, but only for precursors whose decay the JEFF CFY already includes.
   - JEFF-3.1.1 CFYs include decay of precursors up to about 100 yr. Examples: CFY(Zr-90) includes Sr-90 (28.8 yr), CFY(Ba-137) includes Cs-137, and CFY(Eu-151) includes Sm-151 (90 yr).
   - They do not include decay of precursors with half-lives near 1e5 yr or longer. CFY(Ru-99) does not include Tc-99, and CFY(Nb-93) does not include Zr-93.
   - The script detects which case applies: a precursor counts as included only if t1/2 < 1e4 yr and the daughter CFY is at least 0.95 times the precursor's contribution. Exceptions are logged.
   - For a simple chain, this reduces to "use the CFY of the last long-lived member" that was requested, and it also handles branched chains and isomers that bypass a long-lived ground state. Example: Kr-85m beta decays straight to Rb-85 without passing through Kr-85 (10.7 yr), so Rb-85 gets 1.02 of its 1.31 per 100 fissions at t=0.
4. **Decay over time.** The coupled long-lived network is evolved with a matrix exponential (Bateman). Atom number is conserved exactly: 2.0034 atoms per fission for U-235 and 2.0022 for Pu-239 at both times.
5. **Elements.** Each element is the sum over its isotopes at t = 10 yr and t = 1000 yr.

Chains that matter for the target elements:

- Kr-85 (10.7 y) → Rb-85
- Sr-90 (28.8 y) → Y-90 → Zr-90
- Zr-93 (1.6 My): stays Zr
- Tc-99 (0.21 My): stays Tc
- Ru-106 (1.0 y) → Pd
- Cs-135 (2.3 My): stays Cs, so it does not feed Ba-135
- Cs-137 (30.1 y) → Ba-137
- Ba-140 → La-140 → Ce-140
- Ce-144 (285 d) → Nd-144
- Pm-147 (2.62 y) → Sm-147
- Sm-151 (90 y) → Eu-151
- Eu-154 and Eu-155 → Gd
- Rb-87 (4.97e10 y) and Sm-147 (1.07e11 y) are treated as stable at these times.

The Bateman calculation uses their real half-lives, so the effect is negligible.

## Assumptions and limitations

- **No neutron capture.** These are pure fission-product compositions, not spent reactor fuel. In real fuel, captures change, for example, Nd-143→144, Sm-149 burn-out, Eu-153→154→155, Cs-133→134 and Xe-135. Actinides and activation products of the fuel or cladding are not included.
- **Isomers.** Isomers are taken to decay instantly into whatever the ground-state CFYs already include. For the target elements, no isomer with a half-life over 1 day changes the result. Pm-148m (41 d) ends at Sm-148 either way. Long-lived isomers outside the target list (Nb-93m, Sn-121m, Cd-113m) are approximate.
- **Thermal spectrum only.** Fast and 14 MeV yields are in the raw files but not used.
- **Uncertainties are approximate.** Each nuclide carries the relative uncertainty of its mass chain's largest CFY, and chains are added in quadrature. Correlations, decay-data uncertainties and library-to-library differences are ignored. Library differences (JEFF-3.1.1 vs ENDF/B-VIII.0 vs England & Rider) are typically a few % for peak chains and larger in the wings.
- **Small data inconsistencies.** Feeds that come out slightly negative are clipped to 0. Tc-99 (−2e-6, from rounding against Mo-99) and Nb-95 (−4e-5) are examples. Two C-14→N-14 notes are irrelevant. See `fission_diagnostics.txt`.
- **Spot checks for U-235 at 1000 yr, against summed CFYs:**
  - Zr 36.8 (Zr-90+91+92+93+94+96)
  - Mo 24.5
  - Tc 6.11
  - Ba 12.95 (Ba-137 6.22 + Ba-138 6.72)
  - Ce 12.18
  - Nd 20.69
  - Sm 3.61 (Sm-148 and Sm-150 are shielded by stable Nd-148 and Nd-150)
  - Eu 0.57
  - Pm at 10 yr 0.16, which is Pm-147 at 2.25 × 2^(−10/2.62)

## Use in f_ratios.csv

`scripts/build_f_ratios.py` computes, for each element,

f_X = P_X / N_X,sun, with N_X,sun = 10^logeps (from `solar.csv`, Asplund+2021 photosphere).

The values are then normalised so that f_Zr = 1. Tc and Pm have no solar abundance, so f is left blank. Their absolute yields are in `fission.csv`.

## Sources for the other templates in this directory

- `solar.csv`: Asplund, Amarsi & Grevesse 2021, A&A 653, A141, Table 2. Photospheric values are given for all 12 elements, with the CI meteoritic values alongside.
- `sr_fractions.csv`:
  - Prantzos et al. 2020, MNRAS 491, 1832, Table 4. Gives s, r and p fractions. This is the primary source.
  - Bisterzo et al. 2014, ApJ 787, 10, Table 1, total AGB s. Here r = 1 − s. For Rb to Ru this r includes weak-s, LEPP and p contributions.
- `przybylski.csv`:
  - Cowley et al. 2000, MNRAS 317, 299, Table 6. Transcribed from the journal's table image (`raw/cowley2000/`) and cross-checked against Gopka et al. 2004, astro-ph/0308339.
  - Shulyak et al. 2010, A&A 520, A88, Table 4. This is the adopted source where it has a value. Fe and Ba come from Cowley because they are stratified in Shulyak's analysis.
  - Tc upper limit from Andrievsky, Korotin & Werner 2023, AN 344, e20230077.
  - log eps = log(N/Ntot) + 12.04, the offset implied by both papers' solar columns.
- `bastar.csv`: Roriz et al. 2021, MNRAS 507, 1956, Table A3. Mean, median and standard deviation over 180 Ba giants for Sr, Mo, Ru, La, Sm and Eu. Y, Zr, Ce, Nd (de Castro et al. 2016) and Rb (Roriz et al. 2021a) are only in online tables, and CDS/VizieR was unreachable on 2026-12-14. Ba is not measured in these samples.
