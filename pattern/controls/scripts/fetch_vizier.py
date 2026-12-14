"""Fetch literature control catalogues from the VizieR CfA mirror (CDS main site 404s).

Saves raw ASU-TSV per catalogue into ../raw/vizier/. For the GALAH-derived
Escorza+2026 table only identity columns are requested (no abundances).
Usage: python -I fetch_vizier.py [CAT ...]
"""
import sys, os, time, urllib.parse, urllib.request

MIRROR = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "raw", "vizier")
os.makedirs(OUT, exist_ok=True)

# catalogue -> columns ('**' = all)
CATS = {
    "III/260/catalog": "**",            # Renson & Manfroid 2009 Ap/Am/HgMn
    "J/A+A/712/A111": "GALAH,GaiaDR3,RAJ2000,DEJ2000,2MASS",  # Escorza+2026 s-rich GALAH DR4 (ids only)
    "J/MNRAS/490/2219": "**",           # Norfolk+2019 s-process enhanced LAMOST
    "J/A+A/626/A128": "**",             # Escorza+2019 MS/subgiant Ba stars
    "J/A+A/626/A127": "**",             # Jorissen+2019 Ba & related stars
    "J/MNRAS/474/2129": "**",           # Kong+2018 Ba dwarfs w/ WD companions
    "J/A+A/608/A100": "**",             # Escorza+2017 Ba stars HRD
    "J/ApJ/858/92": "**",               # Hansen+2018 RPA
    "J/ApJ/868/110": "**",              # Sakari+2018 RPA
    "J/ApJ/898/150": "**",              # Ezzeddine+2020 RPA
    "J/ApJS/249/30": "**",              # Holmbeck+2020 RPA
    "J/ApJ/908/79": "**",               # Gudin+2021 RPA compilation
    "J/ApJ/943/23": "**",               # Shank+2023 RPA
    "J/ApJS/274/39": "**",              # Bandyopadhyay+2024 RPA DR5
    "J/ApJS/228/24": "**",              # Traven+2017 GALAH t-SNE classes
    "J/AJ/165/154": "**",               # Goswami+2023 Ba and CEMP-s
    "J/A+A/649/A49": "**",              # Goswami+2021 CEMP-s/rs
    "J/A+A/581/A22": "**",              # Abate+2015 CEMP-s
    "J/A+A/454/895": "**",              # Allen & Barbuy 2006 Ba stars I
    "J/MNRAS/440/1095": "**",           # Karinkuzhi & Goswami 2014 CH stars
    "J/MNRAS/446/2348": "**",           # Karinkuzhi & Goswami 2015 CH stars II
    "J/A+A/586/A158": "**",             # Jorissen+2016 CH and CEMP binaries
    "J/MNRAS/459/4299": "**",           # de Castro+2016 Ba stars
    "J/A+A/533/A51": "**",              # Pereira+2011 metal-rich Ba stars
}

cats = sys.argv[1:] or list(CATS)
for c in cats:
    fn = os.path.join(OUT, c.replace("/", "_").replace("+", "p") + ".tsv")
    if os.path.exists(fn) and os.path.getsize(fn) > 2000:
        print("skip", c); continue
    q = {"-source": c, "-out.max": "200000", "-out": CATS.get(c, "**"),
         "-out.add": "_RA,_DE", "-oc.form": "d"}
    url = MIRROR + "?" + urllib.parse.urlencode(q)
    t = time.time()
    try:
        with urllib.request.urlopen(url, timeout=600) as r:
            data = r.read()
        open(fn, "wb").write(data)
        nrow = sum(1 for l in data.decode("latin-1").splitlines() if l and not l.startswith("#"))
        print(f"ok {c} bytes={len(data)} lines={nrow} {time.time()-t:.0f}s", flush=True)
    except Exception as e:
        print(f"FAIL {c} {e}", flush=True)
