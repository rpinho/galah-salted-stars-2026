"""List D: Przybylski's star and other extreme lanthanide-rich / roAp stars (hand list, SIMBAD-resolved)."""
import csv, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from simbad_ids import resolve

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "D_extreme_roAp.csv")
# (id, class, reference)
STARS = [
    ("HD 101065", "Przybylski", "Przybylski 1961; Cowley+2000; Kurtz & Wegner 1979 (roAp)"),
    ("HD 25354", "Przybylski_like", "Cowley+ (Przybylski-like candidate)"),
    ("HD 965", "Przybylski_like_roAp", "Elkin+2005; Kochukhov+2013 (roAp, strong REE)"),
    ("HD 116114", "roAp_extreme", "Elkin+2005 (roAp, strong REE, long period)"),
    ("HD 213637", "roAp_extreme", "Kochukhov+2007; Kurtz+ (cool roAp, Przybylski-like REE)"),
    ("HD 24712", "roAp", "Kurtz 1982; Ryabchikova+1997 (HR 1217)"),
    ("HD 137949", "roAp", "Kurtz 1982 (33 Lib)"),
    ("HD 128898", "roAp", "Kurtz 1982 (alf Cir)"),
    ("HD 201601", "roAp", "Kurtz 1983 (gam Equ)"),
    ("HD 122970", "roAp", "Handler & Paunzen 1999"),
    ("HD 134214", "roAp", "Kreidl 1985"),
    ("HD 166473", "roAp", "Kurtz & Martinez 1987; Mathys+ (strong field)"),
    ("HD 203932", "roAp", "Kurtz 1984"),
    ("HD 217522", "roAp", "Kreidl 1991"),
    ("HD 42659", "roAp", "Martinez & Kurtz 1994"),
    ("HD 60435", "roAp", "Matthews+1987"),
    ("HD 80316", "roAp", "Kurtz & Martinez 1994"),
    ("HD 83368", "roAp", "Kurtz 1982 (HR 3831)"),
    ("HD 84041", "roAp", "Martinez+1993"),
    ("HD 86181", "roAp", "Kurtz & Martinez 1994"),
    ("HD 99563", "roAp", "Dorokhova & Dorokhov 1998"),
    ("HD 119027", "roAp", "Martinez & Kurtz 1990"),
    ("HD 150562", "roAp", "Martinez & Kurtz 1994"),
    ("HD 154708", "roAp", "Kurtz+2006 (strong field)"),
    ("HD 185256", "roAp", "Kurtz & Martinez 1995"),
    ("HD 190290", "roAp", "Martinez+1990"),
    ("HD 6532", "roAp", "Kurtz & Martinez 1987"),
    ("HD 9289", "roAp", "Kurtz & Martinez 1994"),
    ("HD 12932", "roAp", "Schneider+1992"),
    ("HD 19918", "roAp", "Martinez+1995"),
    ("HD 69013", "roAp", "Kurtz+ (roAp)"),
    ("HD 75445", "Ap_cool_REE", "Ryabchikova+2004 (cool Ap, REE anomaly)"),
    ("HD 144897", "Ap_REE", "Ryabchikova+2006 (REE-rich Ap)"),
    ("HD 178892", "Ap_REE", "Ryabchikova+2006 (REE-rich strong-field Ap)"),
    ("HD 51684", "Ap_REE", "Kochukhov+ (cool Ap)"),
    ("HD 177765", "roAp", "Alentiev+2012 (longest-period roAp)"),
    ("HD 132205", "roAp", "Kochukhov+2013"),
    ("HD 143487", "roAp", "Elkin+2010"),
    ("HD 148593", "roAp", "Elkin+2010"),
]

res = resolve([s[0] for s in STARS])
with open(OUT, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["name", "ra", "dec", "gaia_dr3_source_id", "class", "reference"])
    for n, c, r in STARS:
        m = res.get(" ".join(n.split()))
        if not m:
            print("unresolved", n); w.writerow([n, "", "", "", c, r]); continue
        w.writerow([n, f"{m[1]:.7f}", f"{m[2]:.7f}", m[3] or "", c, r])
print("wrote", OUT, len(STARS))
