"""Resolve identifiers -> (ra, dec ICRS deg, Gaia DR3 source_id) via SIMBAD TAP (CfA mirror).

Usage as module: resolve(list_of_ids) -> dict id -> (main_id, ra, dec, gaia_dr3 or None)
"""
import csv, io, time, urllib.parse, urllib.request

TAP = "https://simbad.cfa.harvard.edu/simbad/sim-tap/sync"


def _q(adql):
    data = urllib.parse.urlencode({"request": "doQuery", "lang": "adql",
                                   "format": "csv", "query": adql}).encode()
    for i in range(3):
        try:
            with urllib.request.urlopen(TAP, data=data, timeout=300) as r:
                return list(csv.DictReader(io.StringIO(r.read().decode())))
        except Exception as e:
            err = e; time.sleep(5)
    raise err


def resolve(ids, chunk=100):
    out = {}
    ids = list(dict.fromkeys(" ".join(i.split()) for i in ids if i and i.strip()))
    for k in range(0, len(ids), chunk):
        if k and k % 1000 == 0: print("simbad", k, "/", len(ids), flush=True)
        sub = ids[k:k + chunk]
        lst = ",".join("'" + s.replace("'", "''") + "'" for s in sub)
        rows = _q(f"""SELECT i.id AS qid, b.main_id, b.ra, b.dec, g.id AS gaia
            FROM ident AS i JOIN basic AS b ON b.oid=i.oidref
            LEFT JOIN ident AS g ON (g.oidref=b.oid AND g.id LIKE 'Gaia DR3 %')
            WHERE i.id IN ({lst})""")
        for r in rows:
            g = r["gaia"].replace("Gaia DR3 ", "").strip() if r["gaia"] else None
            out[" ".join(r["qid"].split())] = (r["main_id"], float(r["ra"]) if r["ra"] else None,
                             float(r["dec"]) if r["dec"] else None, g or None)
    return out


if __name__ == "__main__":
    import sys
    for k, v in resolve(sys.argv[1:]).items():
        print(k, v)
