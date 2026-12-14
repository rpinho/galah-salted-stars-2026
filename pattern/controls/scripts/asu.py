"""Parse VizieR ASU-TSV files (possibly multi-table) into pandas DataFrames."""
import pandas as pd


def read_tables(fn):
    """Return list of (table_name, title, DataFrame[str])."""
    out, cur, title, hdr, rows, state = [], None, "", None, [], 0
    def flush():
        if cur is not None and hdr is not None:
            df = pd.DataFrame([r + [""] * (len(hdr) - len(r)) for r in rows], columns=hdr)
            out.append((cur, title, df.apply(lambda s: s.str.strip())))
    for line in open(fn, encoding="latin-1").read().splitlines():
        if line.startswith("#Table"):
            flush(); cur = line.split("\t")[1].rstrip(":"); title = ""; hdr = None; rows = []; state = 0
            continue
        if line.startswith("#Title:") and cur is not None and not title:
            title = line[7:].strip(); continue
        if line.startswith("#") or not line.strip():
            if not line.strip() and hdr is not None and state >= 3:
                state = 4  # end of table block
            continue
        if cur is None:
            continue
        if hdr is None:
            hdr = line.split("\t"); state = 1; continue
        if state in (1, 2):
            state += 1; continue  # units, dashes
        if state == 3:
            rows.append(line.split("\t"))
    flush()
    return out


if __name__ == "__main__":
    import sys
    for fn in sys.argv[1:]:
        print("####", fn.split("/")[-1])
        for n, t, df in read_tables(fn):
            print(f"  {n} | {t[:70]} | rows={len(df)}")
            print("     ", list(df.columns))
