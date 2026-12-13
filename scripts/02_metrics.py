"""Step 2. Quantitative metrics (volume, citations, authors, countries, keywords) -> results/tables/metrics.json."""
from collections import Counter
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from common import *
style(); d = load_corpus(); N = len(d); M = {}

# --- publication metrics
au = Counter(i for l in d.ids for i in l)
M.update(TP=N, NCA=len(au), SA=int((d.na == 1).sum()), CA=int((d.na > 1).sum()), NAY=int(d.Year.nunique()), PAY=round(N / d.Year.nunique(), 1),
         authors_per_doc=round(d.na.mean(), 2), max_authors=int(d.na.max()), authors_one_doc=sum(1 for x in au.values() if x == 1))
# --- citation metrics
c = d["Cited by"]
M.update(TC=int(c.sum()), AC=round(c.mean(), 1), median_cit=float(c.median()), NCP=int((c > 0).sum()), PCP=round(100 * (c > 0).mean(), 1),
         CCP=round(c.sum() / (c > 0).sum(), 1), uncited=int((c == 0).sum()), max_cit=int(c.max()))
M.update(h=h_index(c), g=g_index(c), i10=int((c >= 10).sum()), i100=int((c >= 100).sum()), i200=int((c >= 200).sum()))
multi = d[d.na > 1]
M.update(CI=round(multi.na.sum() / len(multi), 2), CC=round(1 - sum(1 / n for n in d.na) / N, 3))
# --- countries
ha = d[d.ctry.apply(len) > 0]
M.update(n_with_affiliation=len(ha), multi_country=int((ha.ctry.apply(len) > 1).sum()))
M["multi_country_pct"] = round(100 * M["multi_country"] / len(ha), 1)
cc = Counter(x for l in d.ctry for x in l); ic = Counter(x for l in d.inst for x in l)
M.update(n_countries=len(cc), n_institutions=len(ic))
# --- keywords (lower-cased, no thesaurus)
kc = Counter(k for l in d.kw_raw for k in l); M.update(n_keywords_raw=len(kc), kw_per_doc=round(d.kw_raw.apply(len).mean(), 1))
M["open_access"] = int(d["Open Access"].notna().sum()); M["sources"] = int(d["Source title"].nunique())
M["years"] = d.Year.value_counts().sort_index().to_dict(); M["types"] = d["Document Type"].value_counts().to_dict()
write_json(M, TAB / "metrics.json")

# --- tables
t = d.groupby("Year").agg(records=("Title", "count"), total_citations=("Cited by", "sum"), mean=("Cited by", "mean"), median=("Cited by", "median")).round(1)
t.to_csv(TAB / "by_year.csv")
d.groupby("Document Type").agg(records=("Title", "count"), total_citations=("Cited by", "sum"), mean=("Cited by", "mean"), median=("Cited by", "median")).round(1).to_csv(TAB / "by_type.csv")
d.nlargest(10, "Cited by")[["Title", "Year", "Cited by", "Source title", "Document Type"]].to_csv(TAB / "top10_cited.csv", index=False)
pd.DataFrame(cc.most_common(15), columns=["country", "records"]).to_csv(TAB / "countries_top15.csv", index=False)
pd.DataFrame([(k, v, int(d[d.inst.apply(lambda l: k in l)]["Cited by"].sum())) for k, v in ic.most_common(12)], columns=["institution", "records", "citations"]).to_csv(TAB / "institutions_top12.csv", index=False)
pd.DataFrame(kc.most_common(25), columns=["keyword", "records"]).to_csv(TAB / "keywords_raw_top25.csv", index=False)

# --- figures
ty = pd.crosstab(d.Year, d["Document Type"]); cols = {"Article": BLUE, "Conference paper": ORANGE, "Book chapter": "#7a7a7a"}
fig, ax = plt.subplots(figsize=(4.2, 3)); bot = np.zeros(len(ty))
for k in cols: ax.bar(ty.index.astype(str), ty[k], bottom=bot, color=cols[k], label=k); bot += ty[k].values
for i, v in enumerate(bot): ax.text(i, v + 12, str(int(v)), ha="center")
ax.set_ylabel("Records"); ax.legend(frameon=False, fontsize=8, loc="upper left"); save(fig, "annual_by_type")
bins = [0, 1, 5, 10, 20, 50, 100, 200, 3000]; lab = ["0", "1-4", "5-9", "10-19", "20-49", "50-99", "100-199", "200+"]; hh = np.histogram(c, bins=bins)[0]
fig, ax = plt.subplots(figsize=(4.2, 3)); ax.bar(lab, hh, color=ORANGE)
for i, v in enumerate(hh): ax.text(i, v + 8, str(v), ha="center", fontsize=8)
ax.set_xlabel("Citations per record"); ax.set_ylabel("Records"); plt.xticks(rotation=40, ha="right"); save(fig, "citation_histogram")
for items, name, xl, off in ((kc.most_common(15), "keywords_raw_top15", "Records containing the keyword", 8), (cc.most_common(12), "countries_top12", "Records with at least one author from the country", 2)):
    it = items[::-1]; fig, ax = plt.subplots(figsize=(5, 3.4)); ax.barh([k for k, _ in it], [n for _, n in it], color=GREEN if "kw" in name or "keyword" in name else BLUE)
    for i, (k, n) in enumerate(it): ax.text(n + off, i, str(n), va="center", fontsize=8)
    ax.set_xlabel(xl); save(fig, name)
print({k: M[k] for k in ("TP", "NCA", "TC", "h", "g", "i10", "n_countries", "n_keywords_raw")})
