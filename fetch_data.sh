#!/bin/bash
# Download the GALAH DR4 allstar catalogue (758 MB, public, no login) to where the scripts expect it.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p galah/data/cat
curl -L -C - -o galah/data/cat/galah_dr4_allstar_240705.fits \
  https://cloud.datacentral.org.au/teamdata/GALAH/public/GALAH_DR4/catalogs/galah_dr4_allstar_240705.fits
shasum -a 256 galah/data/cat/galah_dr4_allstar_240705.fits
echo "expected 97911d4436a42c77eb6d8c2116eecfb28fa927be83302aa66bbeb58d95889693"

# IAEA LiveChart ground-state decay data (ENSDF), used only to rebuild the fission templates
# (pattern/templates/scripts/build_fission.py). The built templates are already in pattern/templates/.
# The live API may have changed since our download on 2026-12-14; our copy had the sha256 below.
curl -L -o pattern/templates/raw/ground_states_all.csv \
  'https://nds.iaea.org/relnsd/v1/data?fields=ground_states&nuclides=all'
shasum -a 256 pattern/templates/raw/ground_states_all.csv
echo "ours was 8aee5dc431af1e35fcb49746387b83e927b3c300e7787defbda621a08212c795"
