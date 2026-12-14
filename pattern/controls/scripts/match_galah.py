"""Cross-match control lists to GALAH DR4 identities.

Reads ONLY sobject_id, gaiadr3_source_id, ra, dec from the GALAH DR4 allstar FITS
(memmap; no other column is accessed). Match by Gaia DR3 source_id, else by
position within 2 arcsec. Writes ../galah_matches.csv.
"""
import os, glob
import numpy as np, pandas as pd
from astropy.io import fits
from astropy.coordinates import SkyCoord
import astropy.units as u

HERE = os.path.dirname(os.path.abspath(__file__))
CTRL = os.path.join(HERE, "..")
GALAH = os.path.join(HERE, "..", "..", "..", "galah", "data", "cat", "galah_dr4_allstar_240705.fits")
COLS = ["sobject_id", "gaiadr3_source_id", "ra", "dec"]

with fits.open(GALAH, memmap=True) as h:
    data = h[1].data
    g = pd.DataFrame({c: np.asarray(data.field(c)).astype(np.int64 if c != "ra" and c != "dec" else np.float64)
                      for c in COLS})
print("GALAH rows", len(g))
g["gid"] = g["gaiadr3_source_id"].astype(str)

lists = {"A": "A_s_process_Ba.csv", "B": "B_CP_Renson2009.csv", "C": "C_r_process.csv", "D": "D_extreme_roAp.csv"}
gcoord = SkyCoord(g["ra"].values * u.deg, g["dec"].values * u.deg)
out = []
for key, fn in lists.items():
    L = pd.read_csv(os.path.join(CTRL, fn), dtype={"gaia_dr3_source_id": str})
    L["gaia_dr3_source_id"] = L["gaia_dr3_source_id"].fillna("").str.replace(r"\.0$", "", regex=True)
    L["list"] = key
    # 1) Gaia id
    m1 = L[L.gaia_dr3_source_id != ""].merge(g[["sobject_id", "gid"]], left_on="gaia_dr3_source_id",
                                              right_on="gid", how="inner")
    m1["match"] = "gaia_id"
    # 2) position for rows without a Gaia-id match
    rest = L[~L.index.isin(L[L.gaia_dr3_source_id.isin(set(m1.gaia_dr3_source_id))].index)]
    rest = rest[np.isfinite(rest.ra) & np.isfinite(rest.dec)]
    m2 = pd.DataFrame()
    if len(rest):
        c = SkyCoord(rest.ra.values * u.deg, rest.dec.values * u.deg)
        idx, sep, _ = c.match_to_catalog_sky(gcoord)
        ok = sep.arcsec <= 2.0
        m2 = rest[ok].copy()
        m2["sobject_id"] = g["sobject_id"].values[idx[ok]]
        m2["match"] = "pos<2as"
        m2["sep_arcsec"] = sep.arcsec[ok].round(3)
        # also all repeat visits of the same Gaia star share gaiadr3_source_id: expand
        m2["gaia_from_galah"] = g["gid"].values[idx[ok]]
        extra = m2.merge(g[["sobject_id", "gid"]], left_on="gaia_from_galah", right_on="gid",
                         suffixes=("_pos", ""))
        extra = extra[extra.gid != "-1"] if len(extra) else extra
        if len(extra):
            extra = extra.drop(columns=["sobject_id_pos"])
            m2 = pd.concat([m2[m2.gaia_from_galah == "-1"], extra], ignore_index=True)
    mm = pd.concat([m1, m2], ignore_index=True)
    print(f"list {key}: {len(L)} rows, {L.gaia_dr3_source_id.ne('').sum()} with Gaia DR3; "
          f"GALAH spectra matched {len(mm)} ({mm.drop_duplicates(['name','reference']).shape[0]} list stars)")
    out.append(mm)

M = pd.concat(out, ignore_index=True)
M["gaiadr3_source_id"] = np.where(M.get("gaia_from_galah", pd.Series("", index=M.index)).fillna("") != "",
                                  M.get("gaia_from_galah"), M["gaia_dr3_source_id"])
M["gaiadr3_source_id"] = M["gaiadr3_source_id"].fillna(M["gaia_dr3_source_id"])
cols = ["sobject_id", "gaiadr3_source_id", "name", "class", "reference", "list", "match", "sep_arcsec"]
for c in cols:
    if c not in M: M[c] = ""
M = M[cols].drop_duplicates(["sobject_id", "name", "class", "reference"]).sort_values(["list", "class", "name"])
M.to_csv(os.path.join(CTRL, "galah_matches.csv"), index=False)
print("wrote galah_matches.csv", len(M))
print(M.groupby(["list", "class"]).agg(n_spectra=("sobject_id", "nunique"),
                                       n_gaia=("gaiadr3_source_id", "nunique")).to_string())
