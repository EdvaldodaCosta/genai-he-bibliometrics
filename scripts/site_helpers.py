"""Helpers used by the Quarto pages: print result tables as Markdown (use with `#| output: asis`)."""
import json
from pathlib import Path
import pandas as pd
T = Path(__file__).resolve().parents[1] / "results" / "tables"
D = Path(__file__).resolve().parents[1] / "data"

def show(name, caption=None, cols=None, rename=None, n=None, base=T):
    df = pd.read_csv(base / name)
    if cols: df = df[cols]
    if n: df = df.head(n)
    if rename: df = df.rename(columns=rename)
    print(df.to_markdown(index=False))
    if caption: print(f"\n: {caption}\n")

def key_numbers():
    m = json.loads((T / "metrics.json").read_text())
    rows = [("Documents analysed", m["TP"]), ("Authors", m["NCA"]), ("Sources", m["sources"]), ("Countries", m["n_countries"]),
            ("Total citations", m["TC"]), ("Mean / median citations", f"{m['AC']} / {m['median_cit']:.0f}"), ("h-index / g-index", f"{m['h']} / {m['g']}"),
            ("Records with >= 10 citations (i-10)", m["i10"]), ("Co-authored records", f"{m['CA']} ({100 * m['CA'] / m['TP']:.1f}%)"),
            ("Records with authors from several countries", f"{m['multi_country']} ({m['multi_country_pct']}%)")]
    print(pd.DataFrame(rows, columns=["Indicator", "Value"]).to_markdown(index=False)); print("\n: Key figures of the corpus.\n")
