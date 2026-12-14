"""Build literature templates: solar.csv, sr_fractions.csv, przybylski.csv, bastar.csv.

Every number is parsed from the authors' own arXiv LaTeX source in ../raw/arxiv_*/
except Cowley et al. (2000) Table 6, which exists only as a journal image
(raw/cowley2000/cowley2000_table6.jpeg); those values are transcribed by hand below
and cross-checked against the subset re-quoted in Gopka et al. (2004, astro-ph/0308339,
Table 2), which agrees for every overlapping ion.

Run:  .venv/bin/python -I pattern/templates/scripts/build_lit_tables.py
"""
import csv
import re
import statistics
from pathlib import Path

HERE = Path(__file__).resolve().parent
TPL = HERE.parent
RAW = TPL / "raw"

ELEMS = ["Rb", "Sr", "Y", "Zr", "Mo", "Ru", "Ba", "La", "Ce", "Nd", "Sm", "Eu"]
REF_ELEMS = ["Tc", "Pm"]
Z = {"Fe": 26, "Rb": 37, "Sr": 38, "Y": 39, "Zr": 40, "Mo": 42, "Tc": 43, "Ru": 44,
     "Ba": 56, "La": 57, "Ce": 58, "Nd": 60, "Pm": 61, "Sm": 62, "Eu": 63}

NUM = r"(-?\d+\.\d+)"


def write_csv(path, header, rows):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(f"wrote {path.relative_to(TPL)} ({len(rows)} rows)")


# ---------------------------------------------------------------- solar (Asplund+2021)
def asplund2021():
    tex = (RAW / "arxiv_2105.01661" / "sun_abund2.tex").read_text()
    out = {}
    # rows look like: "37 & Rb & $ 2.32 \pm 0.08 $ & $ 2.37 \pm 0.03 $ & comment & 81 & Tl & ..."
    pat = re.compile(r"(\d+)\s*&\s*([A-Z][a-z]?)\s*&\s*(?:\$\s*" + NUM + r"\s*\\pm\s*" + NUM +
                     r"\s*\$)?\s*&\s*(?:\$\s*" + NUM + r"\s*\\pm\s*" + NUM + r"\s*\$)?\s*&\s*([^&\\]*)")
    start = tex.index("Present-day solar photospheric abundances together with those in CI chondrites")
    block = tex[start:start + 20000]
    for m in pat.finditer(block):
        z, el, ph, ph_e, ci, ci_e, comm = m.groups()
        if el not in out:
            out[el] = dict(Z=int(z), phot=ph, phot_err=ph_e, ci=ci, ci_err=ci_e, comment=comm.strip())
    return out


def build_solar():
    a = asplund2021()
    rows = []
    for el in ["Fe"] + ELEMS + REF_ELEMS:
        if el in a:
            d = a[el]
            if d["phot"]:
                adopted, kind = d["phot"], "photosphere"
            else:
                adopted, kind = d["ci"], "CI meteorites (renormalised)"
            rows.append([el, Z[el], adopted, d["phot_err"] if d["phot"] else d["ci_err"], kind,
                         d["phot"] or "", d["phot_err"] or "", d["ci"] or "", d["ci_err"] or "",
                         "Asplund, Amarsi & Grevesse 2021, A&A 653, A141, Table 2 (arXiv:2105.01661)"])
        else:
            rows.append([el, Z[el], "", "", "no stable isotope; no solar value", "", "", "", "",
                         "Asplund+2021 has no entry (Tc, Pm have no long-lived isotopes)"])
    write_csv(TPL / "solar.csv",
              ["element", "Z", "logeps_adopted", "err", "adopted_from", "logeps_photosphere",
               "err_photosphere", "logeps_CI", "err_CI", "source"], rows)
    return {r[0]: float(r[2]) for r in rows if r[2] != ""}


# ---------------------------------------------------------------- s/r fractions
def prantzos2020():
    tex = (RAW / "arxiv_1911.02545" / "Prantzos.tex").read_text()
    blk = tex[tex.index(r"\label{tab:Elements}"):]
    blk = blk[:blk.index(r"\end{tabular}")]
    out = {}
    for m in re.finditer(r"^\s*([A-Z][a-z]?)\s*&\s*(\d+)\s*&\s*" + NUM + r"\s*&\s*([\d.E+-]+)\s*&\s*" +
                         NUM + r"\s*&\s*" + NUM + r"\s*&\s*" + NUM, blk, re.M):
        el, z, le, mf, s, r, p = m.groups()
        out[el] = dict(f_s=float(s), f_r=float(r), f_p=float(p))
    return out


def bisterzo2014():
    tex = (RAW / "arxiv_1403.1764" / "bisterzotable1_revised.tex").read_text()
    out = {}
    for m in re.finditer(r"^\s*([A-Z][a-z]?)(?:\\tablenotemark\{\(2\)\})?\s*&.*?&.*?&.*?&.*?&\s*" + NUM +
                         r"\s*&\s*" + NUM + r"\s*&\s*" + NUM + r"\s*\$\\pm\$\s*" + NUM, tex, re.M):
        el, lms, ims, tot, err = m.groups()
        out[el] = dict(f_s=float(tot) / 100, err=float(err) / 100)
    return out


def build_sr():
    p = prantzos2020()
    b = bisterzo2014()
    rows = []
    for el in ELEMS:
        d = p[el]
        rows.append([el, Z[el], d["f_s"], d["f_r"], d["f_p"], "",
                     "Prantzos+2020 MNRAS 491,1832 Table 4 (arXiv:1911.02545); GCE with rotating massive stars "
                     "+ LIMS; r = residual; p-process listed separately"])
    for el in ELEMS:
        d = b[el]
        fs = round(d["f_s"], 4)
        note = ("Bisterzo+2014 ApJ 787,10 Table 1 'This work' total AGB s (LMS+IMS), GCE; f_r = 1 - f_s "
                "(residual)")
        if el in ("Rb", "Sr", "Y", "Zr", "Mo", "Ru"):
            note += ("; CAUTION: weak-s (massive stars), LEPP"
                     + (" and p-process (~23% of Mo)" if el == "Mo" else "")
                     + (" and p-process (~7% of Ru)" if el == "Ru" else "")
                     + " are NOT subtracted, so this f_r is an upper limit for light elements")
        rows.append([el, Z[el], fs, round(1 - fs, 4), "", round(d["err"], 4), note])
    for el in REF_ELEMS:
        rows.append([el, Z[el], "", "", "", "", "no stable isotopes; no solar s/r split"])
    write_csv(TPL / "sr_fractions.csv",
              ["element", "Z", "f_s", "f_r", "f_p", "f_s_err", "source"], rows)
    return p, b


# ---------------------------------------------------------------- Przybylski's star
# Cowley et al. 2000, MNRAS 317, 299, Table 6, log(N/Ntot) for xi_t = 1 and 2 km/s, n lines, Sun column
# (Sun = Grevesse & Sauval 1998 on the log N/Ntot scale). Transcribed from raw/cowley2000/cowley2000_table6.jpeg.
COWLEY = [  # ion, xi1, err1, xi2, err2, n, sun
    ("Fe I", -5.41, 0.26, -5.51, 0.30, 35, -4.54),
    ("Fe II", -5.10, 0.22, -5.17, 0.23, 9, -4.54),
    ("Sr I", -7.31, None, -7.36, None, 1, -9.12),
    ("Sr II", -7.74, 0.04, -8.34, 0.06, 2, -9.12),
    ("Y I", -7.67, None, -7.72, None, 1, -9.81),
    ("Y II", -8.99, 0.24, -9.22, 0.31, 7, -9.81),
    ("Zr I", -7.50, 0.46, -7.62, 0.44, 3, -9.43),
    ("Zr II", -7.39, 0.20, -7.61, 0.14, 11, -9.43),
    ("Mo I", -7.21, 0.26, -7.36, 0.30, 5, -10.07),
    ("Ru I", -7.21, 0.33, -7.25, 0.32, 3, -10.21),
    ("Ba I", -7.32, 0.24, -7.37, 0.22, 6, -9.82),
    ("Ba II", -7.69, 0.01, -8.15, 0.30, 2, -9.82),
    ("La II", -7.75, 0.35, -8.17, 0.29, 28, -10.82),
    ("Ce II", -7.19, 0.33, -7.60, 0.26, 46, -10.41),
    ("Nd I", -6.34, 0.39, -6.39, 0.35, 6, -10.55),
    ("Nd II", -6.91, 0.34, -7.65, 0.28, 71, -10.55),
    ("Nd III", -6.52, 0.40, -7.31, 0.30, 7, -10.55),
    ("Sm II", -7.12, 0.39, -7.75, 0.29, 41, -11.06),
    ("Eu II", -8.03, 0.41, -8.58, 0.19, 5, -11.49),
]
# Gopka et al. 2004 (astro-ph/0308339) Table 2 re-quotes Cowley+2000 (xi=2): check overlap
GOPKA_CHECK = {"La II": -8.17, "Ce II": -7.60, "Nd I": -6.39, "Nd II": -7.65, "Nd III": -7.31,
               "Sm II": -7.75, "Eu II": -8.58}

# ions adopted per element: the dominant ionisation stage in a ~6400 K atmosphere where measured
ADOPT_ION = {"Fe": "Fe II", "Sr": "Sr II", "Y": "Y II", "Zr": "Zr II", "Mo": "Mo I", "Ru": "Ru I",
             "Ba": "Ba II", "La": "La II", "Ce": "Ce II", "Nd": "Nd II", "Sm": "Sm II", "Eu": "Eu II"}
OFFSET = 12.04  # log eps = log(N/Ntot) + 12.04 : both papers' solar columns imply this (e.g. Fe -4.54 <-> 7.50)


def shulyak2010():
    tex = (RAW / "arxiv_1004.0246" / "tables" / "13750t4.tex").read_text()
    out = {}
    for m in re.finditer(r"\\ion\{([A-Z][a-z]?)\}\{([ivx]+)\}\s*&\s*\$(\d+)\s*\$\s*&\s*\$" + NUM +
                         r"\$\s*&\s*\$(?:\\pm\s*(\d+\.\d+))?[^$]*\$\s*&\s*\$" + NUM + r"\$", tex):
        el, stage, n, val, err, sun = m.groups()
        ion = f"{el} {stage.upper()}"
        out[ion] = dict(val=float(val), err=float(err) if err else None, n=int(n), sun=float(sun))
    return out


def build_przybylski(solar):
    for ion, v in GOPKA_CHECK.items():
        c = [r for r in COWLEY if r[0] == ion][0]
        assert abs(c[3] - v) < 1e-9, (ion, c[3], v)
    sh = shulyak2010()
    rows = []
    for el in ["Fe"] + ELEMS + REF_ELEMS:
        for ion, x1, e1, x2, e2, n, sun in COWLEY:
            if ion.split()[0] != el:
                continue
            leps = round(x2 + OFFSET, 2)
            rows.append([el, ion, "Cowley+2000 MNRAS 317,299 Table 6 (xi_t=2 km/s)", x2, e2 if e2 is not None else "",
                         n, leps, round(x2 - sun, 2), round(leps - solar[el], 2),
                         "", f"xi_t=1 km/s value {x1}; Sun col (GS98) {sun}"
                         + ("; Cowley+2000 Fig.4: Ba II line-core fit gives -8.8, Ba I -7.6 (strong stratification)"
                            if ion == "Ba II" else "")])
        for ion, d in sh.items():
            if ion.split()[0] != el:
                continue
            leps = round(d["val"] + OFFSET, 2)
            rows.append([el, ion, "Shulyak+2010 A&A 520,A88 Table 4 (arXiv:1004.0246)", d["val"],
                         d["err"] if d["err"] is not None else "", d["n"], leps, round(d["val"] - d["sun"], 2),
                         round(leps - solar[el], 2), "", f"Sun col (Grevesse+2007) {d['sun']}"])
    # adopted: Shulyak+2010 (newer self-consistent model, Teff 6400 K) when present, else Cowley+2000.
    for el, ion in ADOPT_ION.items():
        cand = [r for r in rows if r[0] == el and r[1] == ion]
        sh_r = [r for r in cand if r[2].startswith("Shulyak")]
        pick = sh_r[0] if sh_r else cand[0]
        pick[9] = "adopted"
    # notes for missing elements
    rows.append(["Rb", "", "Cowley+2000", "", "", "", "", "", "", "",
                 "no abundance: all Rb lines heavily blended (Cowley+2000 text); not in Shulyak+2010"])
    rows.append(["Fe", "", "Shulyak+2010", "", "", "", "", "", "", "",
                 "Fe and Ba are vertically stratified in Shulyak+2010 (Fig. 3); no single value tabulated"])
    rows.append(["Tc", "Tc I", "Andrievsky, Korotin & Werner 2023, AN 344, e20230077 (arXiv:2308.04479)", "", "",
                 "", 2.5, "", "", "upper limit", "log eps(Tc) <= 2.5 from the 4297.06 A blend; detection doubtful"])
    rows.append(["Pm", "", "", "", "", "", "", "", "", "",
                 "no abundance in Cowley+2000 / Shulyak+2010; Pm II line claims are Cowley+2004 A&A 419,1087 "
                 "(not used here)"])
    rows.sort(key=lambda r: (Z[r[0]], r[1]))
    write_csv(TPL / "przybylski.csv",
              ["element", "ion", "source", "log_N_over_Ntot", "err", "n_lines", "logeps",
               "X_H_vs_paper_sun", "X_H_vs_Asplund2021", "flag", "note"], rows)


# ---------------------------------------------------------------- Ba stars (Roriz+2021b)
def build_bastar():
    tex = (RAW / "arxiv_2108.08132" / "mnras_template.tex").read_text()
    blk = tex[tex.index(r"\label{tab:app3}"):]
    blk = blk[:blk.index(r"\end{longtable}")]
    cols = ["Fe/H", "Sr", "Nb", "Mo", "Ru", "La", "Sm", "Eu"]
    vals = {c: [] for c in cols}
    nstar = 0
    for line in blk.splitlines():
        if "&" not in line or "multicolumn" in line or "Star" in line:
            continue
        cells = [c.strip().rstrip("\\").strip() for c in line.split("&")]
        if len(cells) != 9:
            continue
        nstar += 1
        for c, cell in zip(cols, cells[1:]):
            m = re.match(r"\$?(\$-\$|\$\+\$|-|\+)?\s*(\d+\.\d+)", cell.replace("$-$", "-").replace("$+$", "+"))
            cell2 = cell.replace("$-$", "-").replace("$+$", "+")
            m = re.match(r"\s*([-+]?\d+\.\d+)", cell2)
            if m:
                vals[c].append(float(m.group(1)))
    rows = []
    src = ("Roriz+2021 MNRAS 507,1956 'Heavy elements in barium stars', Table A3 (arXiv:2108.08132); "
           f"mean over {nstar} Ba giants; solar ref Grevesse & Sauval 1998")
    for el in ELEMS:
        if el in vals and vals[el]:
            v = vals[el]
            rows.append([el, Z[el], round(statistics.mean(v), 3), round(statistics.median(v), 3),
                         round(statistics.stdev(v), 3), len(v), src])
        else:
            rows.append([el, Z[el], "", "", "", 0,
                         "not in Roriz+2021b; de Castro+2016 (Y,Zr,Ce,Nd) Tables 7-8 and Roriz+2021a (Rb) "
                         "are online-only (CDS unreachable 2026-12-14); Ba not measured by de Castro+2016"])
    fe = vals["Fe/H"]
    rows.append(["Fe/H", 26, round(statistics.mean(fe), 3), round(statistics.median(fe), 3),
                 round(statistics.stdev(fe), 3), len(fe), src + " ([Fe/H], not [X/Fe])"])
    write_csv(TPL / "bastar.csv", ["element", "Z", "X_Fe_mean", "X_Fe_median", "X_Fe_std", "n_stars", "source"],
              rows)


if __name__ == "__main__":
    solar = build_solar()
    build_sr()
    build_przybylski(solar)
    build_bastar()
