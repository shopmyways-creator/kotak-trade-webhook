# scripmaster.py
# Small helper utilities for parsing the scripmaster CSV.
import io, csv

def parse_csv_text(csv_text):
    rows = list(csv.DictReader(io.StringIO(csv_text)))
    return rows

def find_nifty_entries(rows):
    out = []
    for r in rows:
        sym = r.get('pTrdSymbol') or r.get('pSymbol') or r.get('symbol') or ''
        if sym and 'NIFTY' in sym.upper():
            out.append(r)
    return out
