"""Fill missing Gaia DR3 source_ids by position via Gaia DR3 TAP (GAVO; upload cone match).

Gaia positions are propagated from epoch 2016.0 to 2000.0 with pm before the
distance is measured; nearest within `radius` arcsec (after propagation) wins,
with ties broken by brightness. Usage: fill(df, radius=3.0) -> df (in place on
rows with empty gaia_dr3_source_id and finite ra/dec); adds column gaia_fill_sep.
"""
import io, time
import numpy as np
import pandas as pd
import requests
from astropy.table import Table

# ESA archive was "temporarily unavailable" 2026-12-14; GAVO mirror of Gaia DR3 (gaia.dr3lite)
TAP = "https://dc.zah.uni-heidelberg.de/tap/sync"


def _cone_upload(ids, ra, dec, rad_search=12.0):
    t = Table({"uid": np.asarray(ids, dtype=np.int64), "ra": ra, "dec": dec})
    buf = io.BytesIO(); t.write(buf, format="votable"); buf.seek(0)
    q = f"""SELECT u.uid, g.source_id, g.ra, g.dec, g.pmra, g.pmdec, g.phot_g_mean_mag
      FROM tap_upload.up AS u JOIN gaia.dr3lite AS g
      ON 1=CONTAINS(POINT('ICRS',g.ra,g.dec), CIRCLE('ICRS',u.ra,u.dec,{rad_search/3600.}))"""
    for i in range(3):
        try:
            r = requests.post(TAP, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv",
                                         "QUERY": q, "UPLOAD": "up,param:up"},
                              files={"up": ("up.xml", buf.getvalue())}, timeout=900)
            r.raise_for_status()
            return pd.read_csv(io.StringIO(r.text), dtype={"source_id": "int64", "uid": "int64"})
        except Exception as e:
            err = e; time.sleep(10)
    raise err


def fill(df, radius=3.0, chunk=1000):
    df = df.copy()
    gid = df["gaia_dr3_source_id"].fillna("").astype(str).replace({"nan": "", "None": "", "<NA>": ""})
    df["gaia_dr3_source_id"] = gid
    ra = pd.to_numeric(df["ra"], errors="coerce"); de = pd.to_numeric(df["dec"], errors="coerce")
    need = np.where((gid == "") & ra.notna() & de.notna())[0]
    df["gaia_fill_sep"] = np.nan
    for k in range(0, len(need), chunk):
        idx = need[k:k + chunk]
        m = _cone_upload(idx, ra.values[idx], de.values[idx])
        if m.empty:
            continue
        dt = -16.0
        pmra = m.pmra.fillna(0).values; pmde = m.pmdec.fillna(0).values
        gra = m.ra.values + pmra / 3.6e6 * dt / np.cos(np.radians(m.dec.values))
        gde = m.dec.values + pmde / 3.6e6 * dt
        u = m.uid.values
        sep = 3600 * np.hypot((gra - ra.values[u]) * np.cos(np.radians(gde)), gde - de.values[u])
        m = m.assign(sep=sep, g=m.phot_g_mean_mag.fillna(99)).sort_values(["uid", "sep", "g"])
        m = m[m.sep <= radius].drop_duplicates("uid")
        # NB: no iterrows (it upcasts int64 source_id to float and corrupts it)
        for uid, sid, sp in zip(m.uid.to_numpy(np.int64), m.source_id.to_numpy(np.int64), m.sep.to_numpy()):
            df.iat[int(uid), df.columns.get_loc("gaia_dr3_source_id")] = str(sid)
            df.iat[int(uid), df.columns.get_loc("gaia_fill_sep")] = round(float(sp), 3)
        print(f"gaia_fill chunk {k}: {len(idx)} queried, {len(m)} filled", flush=True)
    return df


def dr2_to_dr3(dr2_ids):
    """Gaia DR2 -> DR3: keep a DR2 id if the same source_id exists in DR3 (GAVO has no
    dr2_neighbourhood table); unmapped rows fall back to the position cone in fill()."""
    ids = sorted({int(x) for x in dr2_ids if str(x).strip().isdigit()})
    out = {}
    for k in range(0, len(ids), 2000):
        t = Table({"sid": np.asarray(ids[k:k + 2000], dtype=np.int64)})
        buf = io.BytesIO(); t.write(buf, format="votable")
        q = "SELECT u.sid FROM tap_upload.up AS u JOIN gaia.dr3lite AS g ON g.source_id=u.sid"
        r = requests.post(TAP, data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv",
                                     "QUERY": q, "UPLOAD": "up,param:up"},
                          files={"up": ("up.xml", buf.getvalue())}, timeout=900)
        r.raise_for_status()
        for x in pd.read_csv(io.StringIO(r.text))["sid"]:
            out[str(x)] = str(x)
    print("dr2 ids present unchanged in DR3:", len(out), "/", len(ids), flush=True)
    return out
