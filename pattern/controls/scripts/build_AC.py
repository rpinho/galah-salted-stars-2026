"""Lists A (s-process / Ba / CH / CEMP-s) and C (r-process enhanced) from literature tables.

Identities only are carried forward (name, position, Gaia DR3 id, class, reference).
Literature abundances are used only where a paper gives no class column (JINAbase),
never anything from GALAH.
"""
import os, sys, re
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from asu import read_tables
from simbad_ids import resolve
from gaia_fill import fill, dr2_to_dr3

RAW = os.path.join(HERE, "..", "raw")
OUTD = os.path.join(HERE, "..")
T = {}
import glob
for f in sorted(glob.glob(os.path.join(RAW, "vizier", "*.tsv"))):
    for n, t, df in read_tables(f):
        T[n] = df


def num(s):
    return pd.to_numeric(s, errors="coerce")


def pos(df):
    for a, b in (("_RAJ2000", "_DEJ2000"), ("_RA", "_DE")):
        if a in df:
            return num(df[a]), num(df[b])
    return pd.Series(np.nan, index=df.index), pd.Series(np.nan, index=df.index)


def mk(name, ra, dec, cls, ref, gaia=None, galah=None):
    n = len(name)
    return pd.DataFrame({"name": list(name), "ra": list(ra), "dec": list(dec),
                         "gaia_dr3_source_id": list(gaia) if gaia is not None else [""] * n,
                         "class": list(cls) if not isinstance(cls, str) else [cls] * n,
                         "reference": ref,
                         "galah_sobject_id_lit": list(galah) if galah is not None else [""] * n})


def simbad_name(n):
    n = " ".join(str(n).split())
    if re.match(r"^J\d{6,8}[.\d]*[+-]\d{6,7}", n):
        return "2MASS " + n
    return n


# ------------------------------------------------------------------ A
A = []
d = T["J_A_A_712_A111_catalog"]
ra, de = num(d["RAJ2000"]), num(d["DEJ2000"])
A.append(mk("GALAH " + d["GALAH"], ra, de, "s_rich_GALAHDR4",
            "Escorza+2026 A&A 712 A111 (GALAH-DR4-derived; circular as a control)",
            gaia=d["GaiaDR3"], galah=d["GALAH"]))

d = T["J_MNRAS_490_2219_table1"]
ra, de = pos(d)
c = np.where(d["BaSr"] == "true", "s_rich_LAMOST_BaSr",
             np.where(d["Baonly"] == "true", "s_rich_LAMOST_Ba", "s_rich_LAMOST_Sr"))
g3 = dr2_to_dr3(d["GaiaDR2"].tolist())
A.append(mk("LAMOST " + d["IDsp"], ra, de, c, "Norfolk+2019 MNRAS 490 2219 (LAMOST)",
            gaia=[g3.get(x, "") for x in d["GaiaDR2"]]))

d = T["J_A_A_626_A128_stars"]; ra, de = pos(d)
A.append(mk(d["Name"], ra, de, "Ba_dwarf", "Escorza+2019 A&A 626 A128"))

d = T["J_A_A_626_A127_stars"]; ra, de = pos(d)
A.append(mk(d["Name"], ra, de, np.where(d["Type"] == "S", "S_star_extrinsic_or_intrinsic", "Ba_giant"),
            "Jorissen+2019 A&A 626 A127"))

d = T["J_MNRAS_474_2129_table6"]; ra, de = pos(d)
A.append(mk(d["Star"], ra, de, np.where(d["Remark"] == "sgCH", "CH_subgiant", "Ba_dwarf"),
            "Kong+2018 MNRAS 474 2129 (incl. literature compilation)"))

d = T["J_A_A_608_A100_tablea1"]; ra, de = pos(d)
m = {"Bad": "Ba_dwarf", "sgCH": "CH_subgiant", "CH": "CH_star", "C": "C_star_extrinsic",
     "Ba0": "Ba_giant_weak", "Ba1-2": "Ba_giant", "Ba3-5": "Ba_giant_strong", "R": "R_star"}
A.append(mk(d["Name"], ra, de, d["Type"].map(m).fillna("Ba_other"), "Escorza+2017 A&A 608 A100"))

d = T["J_A_A_454_895_stars"]; ra, de = pos(d)
A.append(mk(d["Name"], ra, de, "Ba_star", "Allen & Barbuy 2006 A&A 454 895"))

d = T["J_A_A_533_A51_table1"]; ra, de = pos(d)
A.append(mk(d["Name"], ra, de, "Ba_star_metal_rich", "Pereira+2011 A&A 533 A51"))

d = T["J_MNRAS_459_4299_sample"]; ra, de = pos(d)
true_ba = set(T["J_MNRAS_459_4299_table16"]["Star"])
d = d.assign(_ra=ra, _de=de)[d["Star"].isin(true_ba)]
A.append(mk(d["Star"], d["_ra"], d["_de"], "Ba_giant", "de Castro+2016 MNRAS 459 4299 (true Ba stars)"))

d = T["J_AJ_165_154_stars"]; ra, de = pos(d)
A.append(mk(d["Name"], ra, de, "Ba_or_CEMP_s", "Goswami+2023 AJ 165 154 (program stars)"))
d = T["J_AJ_165_154_table13"]; ra, de = pos(d)
A.append(mk(d["Name"], ra, de, "Ba_star", "Goswami+2023 AJ 165 154 table13 (Ba-star compilation)"))
d = T["J_AJ_165_154_table14"]; ra, de = pos(d)
A.append(mk(d["Name"], ra, de, "CEMP_s", "Goswami+2023 AJ 165 154 table14 (CEMP-s compilation)"))

d = T["J_MNRAS_440_1095_table1"]; ra, de = pos(d)
A.append(mk(d["Name"], ra, de, "CH_star", "Karinkuzhi & Goswami 2014 MNRAS 440 1095"))
d = T["J_MNRAS_446_2348_table1"]; ra, de = pos(d)
A.append(mk(d["Name"], ra, de, "CH_star", "Karinkuzhi & Goswami 2015 MNRAS 446 2348"))

d = T["J_A_A_586_A158_table1"]; ra, de = pos(d)
A.append(mk(d["Name"], ra, de, d["SpType"].str.replace("(-like)", "_like", regex=False).str.replace("-", "_"),
            "Jorissen+2016 A&A 586 A158"))

d = T["J_A_A_581_A22_table1"]; ra, de = pos(d)
A.append(mk(d["SimbadName"].where(d["SimbadName"] != "", d["Name"]), ra, de, "CEMP_s",
            "Abate+2015 A&A 581 A22 (CEMP-s compilation)"))

# ------------------------------------------------------------------ C
C = []
RCLS = re.compile(r"r-I|r-II|r-III|rII|limited-r|CEMP-r|r/s", re.I)


def cnorm(c):
    c = c.strip().replace(" ", "")
    return c


def addC(names, ra, de, cls, ref, gaia=None):
    cls = pd.Series(list(cls)).map(cnorm)
    keep = cls.str.contains(RCLS).values
    if not isinstance(ref, str):
        ref = pd.Series(list(ref))[keep].tolist()
    df = mk(pd.Series(list(names))[keep], pd.Series(list(ra))[keep], pd.Series(list(de))[keep],
            cls[keep], ref, gaia=None if gaia is None else pd.Series(list(gaia))[keep])
    # s-type classes from RPA go to A
    s_keep = cls.str.fullmatch(r"(CEMP-)?s").values
    if s_keep.any():
        A.append(mk(pd.Series(list(names))[s_keep], pd.Series(list(ra))[s_keep],
                    pd.Series(list(de))[s_keep], cls[s_keep].str.replace("-", "_"), ref))
    C.append(df)


d = T["J_ApJ_858_92_stars"]; ra, de = pos(d)
addC("2MASS J" + d["2MASS"].str.lstrip("J"), ra, de, d["sClass"], "Hansen+2018 ApJ 858 92 (RPA)")

t1 = T["J_ApJ_868_110_table1"]; ra, de = pos(t1); t1 = t1.assign(_ra=ra, _de=de)
r = T["J_ApJ_868_110_ratios"].merge(t1[["ID", "Name", "SimbadName", "_ra", "_de"]].drop_duplicates("ID"),
                                    on="ID", how="left", suffixes=("", "_t1"))
addC(r["SimbadName"].fillna(r["ID"]), r["_ra"], r["_de"], r["Class"], "Sakari+2018 ApJ 868 110 (RPA)")

t1 = T["J_ApJ_898_150_table1"]; ra, de = pos(t1); t1 = t1.assign(_ra=ra, _de=de)
r = T["J_ApJ_898_150_abund"].merge(t1[["2MASS", "_ra", "_de"]].drop_duplicates("2MASS"), on="2MASS", how="left")
addC("2MASS J" + r["2MASS"].str.lstrip("J"), r["_ra"], r["_de"], r["Sub-class"], "Ezzeddine+2020 ApJ 898 150 (RPA)")

t1 = T["J_ApJS_249_30_stars"]; ra, de = pos(t1); t1 = t1.assign(_ra=ra, _de=de)
r = T["J_ApJS_249_30_table5"].merge(t1[["2MASS", "_ra", "_de"]].drop_duplicates("2MASS"), on="2MASS", how="left")
addC("2MASS J" + r["2MASS"].str.lstrip("J"), r["_ra"], r["_de"], r["subClass"], "Holmbeck+2020 ApJS 249 30 (RPA)")

t2 = T["J_ApJ_908_79_table2"]; ra, de = pos(t2); t2 = t2.assign(_ra=ra, _de=de)
r = T["J_ApJ_908_79_table3"].merge(t2[["Name", "SimbadName", "_ra", "_de"]].drop_duplicates("Name"), on="Name", how="left")
addC(r["SimbadName"].where(r["SimbadName"].fillna("") != "", r["Name"]), r["_ra"], r["_de"], r["Class"],
     "Gudin+2021 ApJ 908 79 (RPA compilation)")

d = T["J_ApJ_943_23_table13"]; ra, de = pos(d)
shref = ("Shank+2023 ApJ 943 23 (RPE compilation, final; source: " + d["Ref"] + ")").where(
    ~d["Ref"].str.contains("GALAH"),
    "Shank+2023 ApJ 943 23 (source: " + d["Ref"] + "; GALAH-derived, circular as a control)")
addC(d["Name"], ra, de, d["Class"].str.replace(",", "/"), shref, gaia=d["GaiaEDR3"])

# JINAbase: log-eps abundances -> [Eu/Fe], [Ba/Eu]; Holmbeck+2020 class cuts
jb = pd.read_csv(os.path.join(RAW, "jinabase", "JINAbase_2021.csv"), low_memory=False)
jb = jb.sort_values("Priority").drop_duplicates("Name")


def coord(v, ra=True):
    s = str(v).strip()
    try:
        return float(s)
    except ValueError:
        p = [float(x) for x in s.split()]
        if len(p) != 3: return np.nan
        sg = -1 if s.startswith("-") else 1
        val = abs(p[0]) + p[1] / 60 + p[2] / 3600
        return val * 15 if ra else sg * val


jra = jb["RA"].map(lambda v: coord(v, True)); jde = jb["DEC"].map(lambda v: coord(v, False))
eufe = num(jb["Eu"]) - 0.52 - num(jb["Fe/H"])
baeu = (num(jb["Ba"]) - 2.18) - (num(jb["Eu"]) - 0.52)
bafe = num(jb["Ba"]) - 2.18 - num(jb["Fe/H"])
cls = np.where((eufe > 0.7) & (baeu < 0), "r-II",
      np.where((eufe > 0.3) & (baeu < 0), "r-I", ""))
key = jb["Sci_key"].map({"R1": "r-I", "R2": "r-II"}).fillna("")
cls = np.where(key != "", key, cls)
jname = jb["Simbad_Identifier"].fillna(jb["Name"]).astype(str).str.replace("_", " ")
addC(jname, jra, jde, cls, "JINAbase (Abohalima & Frebel 2018; Mardini 2021 update), class from log-eps Eu/Ba")
sk = ((bafe > 1.0) & (baeu > 0.5)) | (jb["Sci_key"] == "S")
A.append(mk(jname[sk], jra[sk], jde[sk], "s_rich_metal_poor", "JINAbase (Ba/Fe>1, Ba/Eu>0.5 or Sci_key=S)"))


# ------------------------------------------------------------------ finalize
def finalize(parts, fn):
    df = pd.concat(parts, ignore_index=True)
    df["gaia_dr3_source_id"] = df["gaia_dr3_source_id"].fillna("").astype(str).str.strip()
    need = (df["gaia_dr3_source_id"] == "") & ~np.isfinite(df["ra"].astype(float))
    res = resolve([simbad_name(n) for n in df.loc[need, "name"]])
    for i in df.index[need]:
        m = res.get(simbad_name(df.at[i, "name"]))
        if m:
            if m[3]: df.at[i, "gaia_dr3_source_id"] = m[3]
            if not np.isfinite(df.at[i, "ra"]) and m[1] is not None:
                df.at[i, "ra"], df.at[i, "dec"] = m[1], m[2]
    print(fn, "after simbad:", (df.gaia_dr3_source_id != "").sum(), "/", len(df), flush=True)
    df = fill(df.reset_index(drop=True), radius=3.0)
    print(fn, "after gaia cone:", (df.gaia_dr3_source_id != "").sum(), "/", len(df), flush=True)
    df["ra"] = df["ra"].round(7); df["dec"] = df["dec"].round(7)
    df.to_csv(os.path.join(OUTD, fn), index=False)
    print(df["class"].value_counts().to_string())


finalize(A, "A_s_process_Ba.csv")
finalize(C, "C_r_process.csv")
