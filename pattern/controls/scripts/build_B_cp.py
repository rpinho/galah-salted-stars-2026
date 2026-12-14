"""List B: Ap/Bp/Am/HgMn chemically peculiar stars from Renson & Manfroid 2009 (VizieR III/260).

Positions: catalogue J2000. Gaia DR3 ids: ESA Gaia TAP cone (<=3" after propagating Gaia to J2000 with pm),
nearest wins (SIMBAD CfA mirror too slow for 8k ids; CDS down).
"""
import os, re, sys, io
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from gaia_fill import fill

RAW = os.path.join(HERE, "..", "raw", "vizier", "III_260_catalog.tsv")
OUT = os.path.join(HERE, "..", "B_CP_Renson2009.csv")
REF = "Renson & Manfroid 2009, A&A 498, 961 (VizieR III/260)"


def read_asu(fn):
    lines = [l for l in open(fn, encoding="latin-1").read().splitlines() if l and not l.startswith("#")]
    hdr = lines[0].split("\t")
    body = [l.split("\t") for l in lines[3:]]  # skip units + dashes
    return pd.DataFrame(body, columns=hdr).apply(lambda s: s.str.strip())


def cls(sp):
    s = sp.replace(" ", "")
    if "Hg" in s or ("Mn" in s and not re.search(r"Sr|Cr|Eu", s)):
        return "HgMn"
    if "He" in s:
        return "Bp_He"
    if re.search(r"Sr|Cr|Eu", s):
        return "Ap_SrCrEu"
    if "Si" in s:
        return "ApBp_Si"
    if "-" in s or "Am" in s or "dD" in s:
        return "Am"
    return "CP_other"


d = read_asu(RAW)
d["ra"] = pd.to_numeric(d["_RAJ2000"], errors="coerce")
d["dec"] = pd.to_numeric(d["_DEJ2000"], errors="coerce")
d["cls"] = d["SpType"].fillna("").map(cls)
d.loc[d["n_Seq"].isin(["?"]), "cls"] = d["cls"] + "_doubtful"
d.loc[d["n_Seq"].isin(["/"]), "cls"] = "nonCP_rejected"


def name(r):
    if r.HD: return f"HD {int(r.HD)}"
    if r.TYC: return f"TYC {r.TYC}"
    if r.DM: return r.DM
    return f"Renson {r.Seq}"


d["name"] = d.apply(name, axis=1)
d["gaia_dr3_source_id"] = ""
d = d.reset_index(drop=True)
d = fill(d, radius=3.0)
print("after gaia fill:", (d.gaia_dr3_source_id != "").sum(), "/", len(d))
d["class"] = d["cls"]; d["reference"] = REF; d["sptype"] = d["SpType"]; d["renson_seq"] = d["Seq"]
d[["name", "ra", "dec", "gaia_dr3_source_id", "class", "reference", "sptype", "renson_seq", "gaia_fill_sep"]].to_csv(OUT, index=False)
print(d["class"].value_counts().to_string())
