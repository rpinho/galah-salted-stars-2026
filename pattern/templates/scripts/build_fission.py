"""Elemental composition of fission products (atoms per 100 fissions) after cooling.

Inputs (downloaded 2026-12-14 from the IAEA LiveChart API, raw/):
  cfy_235u.csv, cfy_239pu.csv   fields=cumulative_fy (JEFF-3.1.1), thermal column used
  ground_states_all.csv         fields=ground_states&nuclides=all (ENSDF half-lives, decay modes)
Method: see ../fission_method.md.  Outputs: ../fission.csv, ../fission_nuclides.csv,
../fission_all_elements.csv, ../fission_diagnostics.txt

Run:  .venv/bin/python -I pattern/templates/scripts/build_fission.py
"""
import csv
import math
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.linalg import expm

HERE = Path(__file__).resolve().parent
TPL = HERE.parent
RAW = TPL / "raw"

YEAR = 365.2422 * 86400.0
LONG_LIVED_S = 86400.0          # members with t1/2 > 1 day are followed explicitly (Bateman)
INCLUDED_MAX_S = 1.0e4 * YEAR   # JEFF-3.1.1 CFYs include decay of precursors up to ~100 y (checked below)
TIMES_Y = [10.0, 1000.0]
PARENTS = {"U235": "cfy_235u.csv", "Pu239": "cfy_239pu.csv"}
TARGETS = ["Rb", "Sr", "Y", "Zr", "Mo", "Tc", "Ru", "Ba", "La", "Ce", "Nd", "Pm", "Sm", "Eu"]


def load_ground_states():
    gs = {}
    sym = {}
    with open(RAW / "ground_states_all.csv") as f:
        for r in csv.DictReader(f):
            try:
                z, n = int(r["z"]), int(r["n"])
            except ValueError:
                continue
            a = z + n
            sym[z] = r["symbol"]
            if r["half_life"].strip().upper() == "STABLE":
                hl = math.inf
            else:
                try:
                    hl = float(r["half_life_sec"])
                except ValueError:
                    hl = None  # unknown -> treated as short-lived
            modes = []
            for k in ("1", "2", "3"):
                m = r[f"decay_{k}"].strip()
                try:
                    pct = float(r[f"decay_{k}_%"])
                except ValueError:
                    pct = 100.0 if (k == "1" and m) else 0.0
                if m:
                    modes.append((m, pct / 100.0))
            gs[(z, a)] = dict(hl=hl, modes=modes)
    return gs, sym


def daughters(gs, z, a):
    """Return list of (z', a', branch) for the ground state (z,a). Only A-conserving beta/EC/IT modes and
    A-changing beta-delayed neutron / alpha modes are followed; SF and others are dropped (negligible here)."""
    d = gs.get((z, a))
    if d is None or d["hl"] == math.inf:
        return []
    out = []
    bm = 0.0
    for m, b in d["modes"]:
        if b <= 0:
            continue
        if m == "B-":
            bm += b
        elif m in ("EC", "EC+B+", "B+", "EC+%B+"):
            out.append((z - 1, a, b))
        elif m == "B-N":
            out.append((z + 1, a - 1, b)); bm -= b
        elif m == "B-2N":
            out.append((z + 1, a - 2, b)); bm -= b
        elif m == "A":
            out.append((z - 2, a - 4, b))
    if bm > 0:
        out.append((z + 1, a, bm))
    tot = sum(b for *_, b in out)
    if tot > 0:
        out = [(zz, aa, b / tot) for zz, aa, b in out]  # renormalise rounding in ENSDF branchings
    return out


def is_long(gs, z, a):
    d = gs.get((z, a))
    return d is not None and d["hl"] is not None and d["hl"] > LONG_LIVED_S


def lam(gs, z, a):
    hl = gs[(z, a)]["hl"]
    return 0.0 if hl == math.inf else math.log(2) / hl


def next_long(gs, z, a, depth=0):
    """Follow decays from (z,a) through short-lived members to the long-lived ones it ends in."""
    if depth > 30:
        raise RuntimeError((z, a))
    if is_long(gs, z, a):
        return {(z, a): 1.0}
    res = defaultdict(float)
    ds = daughters(gs, z, a)
    if not ds:  # unknown nuclide: assume beta- (all fission products are n-rich)
        ds = [(z + 1, a, 1.0)]
    for zz, aa, b in ds:
        for k, v in next_long(gs, zz, aa, depth + 1).items():
            res[k] += b * v
    return res


def load_cfy(fname):
    cfy, unc = {}, {}
    with open(RAW / fname) as f:
        for r in csv.DictReader(f):
            if r["daughter_level_idx"] != "0":
                continue  # isomers: their decay is already folded into ground-state CFYs
            v = r["cumulative_thermal_fy"].strip()
            if not v:
                continue
            key = (int(r["z_daughter"]), int(r["a_daughter"]))
            cfy[key] = float(v)
            unc[key] = float(r["unc_ct"] or 0.0)
    return cfy, unc


def build(parent, fname, gs, sym, diag):
    cfy, unc = load_cfy(fname)
    # 1. long-lived set: long-lived ground states with CFY, plus everything they decay into
    ll = set(k for k in cfy if is_long(gs, *k))
    stack = list(ll)
    edges = {}
    while stack:
        k = stack.pop()
        if lam(gs, *k) == 0.0:
            edges[k] = {}
            continue
        e = defaultdict(float)
        for zz, aa, b in daughters(gs, *k):
            for kk, v in next_long(gs, zz, aa).items():
                e[kk] += b * v
        edges[k] = dict(e)
        for kk in e:
            if kk not in ll:
                ll.add(kk)
                stack.append(kk)
    # 2. direct feed into each long-lived member at t=0 (instantaneous pulse; short-lived decays done)
    feed, feed_unc = {}, {}
    for k in ll:
        c = cfy.get(k, 0.0)
        sub = 0.0
        for p, e in edges.items():
            if k in e and p in cfy:
                hlp = gs[p]["hl"]
                contrib = e[k] * cfy[p]
                if hlp < INCLUDED_MAX_S and c >= 0.95 * contrib:
                    sub += contrib          # this CFY already counts the parent's decay -> remove
                elif hlp < INCLUDED_MAX_S and contrib > 1e-6:
                    diag.append(f"{parent}: CFY({sym[k[0]]}-{k[1]})={c:.3e} < parent {sym[p[0]]}-{p[1]} "
                                f"contrib {contrib:.3e} -> parent decay treated as NOT included")
        f = c - sub
        if f < -1e-6:
            diag.append(f"{parent}: negative feed {sym[k[0]]}-{k[1]} {f:.3e}; clipped to 0")
        feed[k] = max(f, 0.0)
        feed_unc[k] = unc.get(k, 0.0)
    # 3. Bateman via matrix exponential, per connected system (all members together; small)
    keys = sorted(ll)
    idx = {k: i for i, k in enumerate(keys)}
    n = len(keys)
    M = np.zeros((n, n))
    for k in keys:
        i = idx[k]
        l = lam(gs, *k)
        M[i, i] -= l
        for kk, b in edges.get(k, {}).items():
            M[idx[kk], i] += b * l
    N0 = np.array([feed[k] for k in keys])
    res = {0.0: N0}
    for t in TIMES_Y:
        # split into a few steps to keep expm well conditioned for very stiff members
        Nt = N0.copy()
        steps = 50
        E = expm(M * (t * YEAR / steps))
        for _ in range(steps):
            Nt = E @ Nt
        res[t] = np.clip(Nt, 0.0, None)
    tot0 = N0.sum()
    for t in TIMES_Y:
        diag.append(f"{parent}: t={t:g} y total atoms/fission {res[t].sum():.6f} vs t=0 {tot0:.6f} "
                    "(should match, alpha decays excepted)")
    # cross-check: sum over A of max CFY in chain ("chain yield") vs total of feeds
    chain = defaultdict(float)
    for (z, a), v in cfy.items():
        chain[a] = max(chain[a], v)
    diag.append(f"{parent}: sum_A max_Z CFY = {sum(chain.values()):.4f} ; sum of feeds = {tot0:.4f} "
                "(both ~2 products per fission)")
    return keys, feed, feed_unc, res


def fmt(v):
    return "0" if v < 1e-9 else f"{v:.5g}"


def main():
    gs, sym = load_ground_states()
    diag = []
    per_el = {}       # (parent, t) -> {Z: atoms per 100 fissions}
    per_el_unc = {}
    nuc_rows = []
    for parent, fname in PARENTS.items():
        keys, feed, feed_unc, res = build(parent, fname, gs, sym, diag)
        for t in TIMES_Y:
            d = defaultdict(float)
            for i, k in enumerate(keys):
                d[k[0]] += 100.0 * res[t][i]
            per_el[(parent, t)] = d
        # approximate element uncertainty: each nuclide carries the relative CFY uncertainty of the
        # largest-CFY member of its mass chain (the chain yield); chains added in quadrature, correlations
        # between chains and decay-data uncertainties ignored.
        cfy, unc = load_cfy(fname)
        rel = {}
        for (z, a), v in cfy.items():
            if v > 0 and (a not in rel or v > rel[a][0]):
                rel[a] = (v, unc[(z, a)] / v)
        for t in TIMES_Y:
            u = defaultdict(float)
            for i, k in enumerate(keys):
                u[k[0]] += (100.0 * res[t][i] * rel.get(k[1], (0, 0))[1]) ** 2
            per_el_unc[(parent, t)] = {z: math.sqrt(v) for z, v in u.items()}
        for i, k in enumerate(keys):
            z, a = k
            if res[0.0][i] == 0 and all(res[t][i] < 1e-12 for t in TIMES_Y):
                continue
            hl = gs[k]["hl"]
            nuc_rows.append([parent, sym[z], z, a, "stable" if hl == math.inf else f"{hl / YEAR:.6g}",
                             f"{100 * feed[k]:.6g}"] + [f"{100 * res[t][i]:.6g}" for t in TIMES_Y])
    zsym = {v: k for k, v in sym.items()}
    cols = [("U235", 10.0), ("U235", 1000.0), ("Pu239", 10.0), ("Pu239", 1000.0)]
    hdr = ["element", "Z", "U235_10y", "U235_1000y", "Pu239_10y", "Pu239_1000y",
           "U235_10y_unc", "U235_1000y_unc", "Pu239_10y_unc", "Pu239_1000y_unc"]
    rows = []
    for el in TARGETS:
        z = zsym[el]
        rows.append([el, z] + [fmt(per_el[c].get(z, 0.0)) for c in cols]
                    + [f"{per_el_unc[c].get(z, 0.0):.2g}" for c in cols])
    with open(TPL / "fission.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(hdr); w.writerows(rows)
    allz = sorted(set().union(*[set(per_el[c]) for c in cols]))
    with open(TPL / "fission_all_elements.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(hdr[:6])
        for z in allz:
            vals = [per_el[c].get(z, 0.0) for c in cols]
            if max(vals) < 1e-6:
                continue
            w.writerow([sym[z], z] + [fmt(v) for v in vals])
    with open(TPL / "fission_nuclides.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["parent", "element", "Z", "A", "half_life_y", "feed_t0_per100f", "N_10y_per100f",
                    "N_1000y_per100f"])
        w.writerows(sorted(nuc_rows, key=lambda r: (r[0], r[2], r[3])))
    (TPL / "fission_diagnostics.txt").write_text("\n".join(diag) + "\n")
    print("\n".join(d for d in diag if "total" in d or "sum_A" in d))
    print(f"{len([d for d in diag if 'NOT included' in d])} 'not included' notes; see fission_diagnostics.txt")
    for r in rows:
        print(r)


if __name__ == "__main__":
    main()
