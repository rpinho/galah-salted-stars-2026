"""Pollutant-to-solar number ratios f_X = P_X / N_X,sun, normalised to f_Zr = 1.

s, r          : f_X = f_s,X or f_r,X (Prantzos+2020, primary); s_B14, r_B14 from Bisterzo+2014 for comparison
fission       : P_X = atoms per 100 fissions (fission.csv), N_X,sun = 10**logeps (solar.csv, Asplund+2021)
Tc, Pm        : no solar abundance -> f undefined (left blank); absolute yields are in fission.csv

Run:  .venv/bin/python -I pattern/templates/scripts/build_f_ratios.py
"""
import csv
import math
from pathlib import Path

TPL = Path(__file__).resolve().parent.parent
ELEMS = ["Rb", "Sr", "Y", "Zr", "Mo", "Ru", "Ba", "La", "Ce", "Nd", "Sm", "Eu", "Tc", "Pm"]


def rd(name):
    with open(TPL / name) as f:
        return list(csv.DictReader(f))


def main():
    solar = {r["element"]: float(r["logeps_adopted"]) for r in rd("solar.csv") if r["logeps_adopted"]}
    sr = {}
    for r in rd("sr_fractions.csv"):
        if not r["f_s"]:
            continue
        tag = "P20" if r["source"].startswith("Prantzos") else "B14"
        sr[(tag, r["element"])] = (float(r["f_s"]), float(r["f_r"]))
    fis = {r["element"]: r for r in rd("fission.csv")}

    templates = {}
    templates["s"] = {el: sr[("P20", el)][0] for el in ELEMS if ("P20", el) in sr}
    templates["r"] = {el: sr[("P20", el)][1] for el in ELEMS if ("P20", el) in sr}
    for col, name in [("U235_1000y", "U235_1000y"), ("Pu239_1000y", "Pu239_1000y"),
                      ("U235_10y", "U235_10y"), ("Pu239_10y", "Pu239_10y")]:
        templates[name] = {el: float(fis[el][col]) / 10 ** solar[el] for el in ELEMS if el in solar}
    templates["s_B14"] = {el: sr[("B14", el)][0] for el in ELEMS if ("B14", el) in sr}
    templates["r_B14"] = {el: sr[("B14", el)][1] for el in ELEMS if ("B14", el) in sr}

    order = ["s", "r", "U235_1000y", "Pu239_1000y", "U235_10y", "Pu239_10y", "s_B14", "r_B14"]
    norm = {t: {el: v / templates[t]["Zr"] for el, v in templates[t].items()} for t in order}
    with open(TPL / "f_ratios.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["element"] + order)
        for el in ELEMS:
            w.writerow([el] + [f"{norm[t][el]:.4g}" if el in norm[t] else "" for t in order])
    # log10 version for convenience
    with open(TPL / "f_ratios_log10.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["element"] + order)
        for el in ELEMS:
            w.writerow([el] + [f"{math.log10(norm[t][el]):.3f}" if el in norm[t] and norm[t][el] > 0 else ""
                               for t in order])
    print(open(TPL / "f_ratios.csv").read())


if __name__ == "__main__":
    main()
