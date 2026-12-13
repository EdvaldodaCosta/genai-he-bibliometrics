"""Step 3. Science mapping: sources (Bradford), authors (Lotka), countries, keywords, co-word network, thematic map/evolution.
Indicators follow the definitions of the R package bibliometrix. Run with PYTHONHASHSEED=0 for identical clusters."""
import itertools
from collections import Counter, defaultdict
import numpy as np, pandas as pd, networkx as nx
from networkx.algorithms.community import louvain_communities
import matplotlib.pyplot as plt
from common import *
style(); d = load_corpus(); N = len(d); S = {}

# ---------- sources: production, local h-index, Bradford zones
sg = d.groupby("Source title").agg(docs=("Title", "count"), tc=("Cited by", "sum")).reset_index()
sg["h"] = [h_index(d[d["Source title"] == s]["Cited by"].tolist()) for s in sg["Source title"]]
sg["avg_cit"] = (sg.tc / sg.docs).round(1)
sg["type"] = sg["Source title"].map(d.groupby("Source title")["Document Type"].agg(lambda x: x.value_counts().index[0]))
sg = sg.sort_values(["docs", "tc", "Source title"], ascending=[False, False, True]).reset_index(drop=True)
sg["rank"] = sg.index + 1; sg["cum"] = sg.docs.cumsum()
n_core = int((sg.cum <= N / 3).sum()) + 1                       # zone 1 includes the source that crosses N/3
sg["zone"] = np.where(sg.index < n_core, 1, np.where(sg.cum <= 2 * N / 3, 2, 3)); sg["zone"] = np.maximum.accumulate(sg["zone"])
sg.to_csv(TAB / "sources_all.csv", index=False)
S["bradford"] = {int(k): [int((sg.zone == k).sum()), int(sg[sg.zone == k].docs.sum())] for k in (1, 2, 3)}
S["sources_single_doc"] = int((sg.docs == 1).sum()); S["n_sources"] = len(sg)
z1 = sg[sg.zone == 1]; S["zone1_types"] = z1.type.value_counts().to_dict(); S["zone1_citation_share"] = round(100 * z1.tc.sum() / sg.tc.sum(), 1)
zj = z1[z1.type == "Article"]; S["zone1_journals"] = [len(zj), int(zj.docs.sum()), int(zj.tc.sum())]
fig, ax = plt.subplots(figsize=(4.2, 3)); ax.plot(np.log10(sg["rank"]), sg.docs, color=BLUE, lw=1.3)
n1 = S["bradford"][1][0]; n2 = n1 + S["bradford"][2][0]
ax.axvspan(0, np.log10(n1), color=ORANGE, alpha=.25, label=f"Zone 1 ({n1} sources)"); ax.axvspan(np.log10(n1), np.log10(n2), color=GREEN, alpha=.2, label=f"Zone 2 ({S['bradford'][2][0]} sources)")
ax.legend(frameon=False, fontsize=8, loc="upper right"); ax.set_xlabel("log10(source rank)"); ax.set_ylabel("Documents per source"); save(fig, "bradford")
t = sg.head(12).iloc[::-1]; fig, ax = plt.subplots(figsize=(5, 3.6)); ax.barh(t["Source title"].str.slice(0, 45), t.docs, color=BLUE)
for i, v in enumerate(t.docs): ax.text(v + .4, i, str(v), va="center", fontsize=8)
ax.set_xlabel("Documents"); save(fig, "sources_top12")

# ---------- authors: Lotka, productivity, local h-index
names = {}
for _, r in d.iterrows():
    for i, f in zip(r.ids, str(r["Author full names"]).split(";")): names[i] = re.sub(r"\s*\(\d+\)", "", f).strip()
ad = defaultdict(list)
for _, r in d.iterrows():
    for i in r.ids: ad[i].append(r["Cited by"])
at = pd.DataFrame([(names.get(i, i), len(v), sum(v), h_index(v)) for i, v in ad.items()], columns=["author", "docs", "citations", "h"])
at = at.sort_values(["docs", "citations", "author"], ascending=[False, False, True]).reset_index(drop=True); at.head(20).to_csv(TAB / "authors_top20.csv", index=False)
fc = Counter(at.docs); xs = np.array(sorted(fc)); ys = np.array([fc[x] / len(at) for x in xs])
slope, _ = np.polyfit(np.log(xs), np.log(ys), 1); r2 = np.corrcoef(np.log(xs), np.log(ys))[0, 1] ** 2
S["lotka"] = {"beta": round(-slope, 2), "r2": round(r2, 3), "docs_per_author": {int(k): int(v) for k, v in sorted(fc.items())}}
fig, ax = plt.subplots(figsize=(4.2, 3)); ax.loglog(xs, ys, "o-", color=BLUE, label="Observed"); ax.loglog(xs, (6 / np.pi ** 2) / xs ** 2, "--", color=ORANGE, label="Lotka (beta = 2)")
ax.set_xlabel("Documents written"); ax.set_ylabel("Share of authors"); ax.legend(frameon=False); save(fig, "lotka")
fullg = nx.Graph()
for l in d.ids:
    for a, b in itertools.combinations(sorted(l), 2): fullg.add_edge(a, b)
comps = sorted(nx.connected_components(fullg), key=len, reverse=True)
S["coauthor_network"] = {"authors": fullg.number_of_nodes(), "links": fullg.number_of_edges(), "components": len(comps), "largest": len(comps[0]), "density": round(nx.density(fullg), 5)}
aa = sorted(n for n, v in ad.items() if len(v) >= 3); ga = nx.Graph(); ga.add_nodes_from(aa); aset = set(aa)
for l in d.ids:
    for a, b in itertools.combinations(sorted(i for i in l if i in aset), 2): ga.add_edge(a, b)
ga = ga.subgraph([n for n in sorted(ga) if ga.degree(n) > 0]).copy(); gc = sorted(nx.connected_components(ga), key=len, reverse=True)
S["prolific_authors"] = {"n": len(aa), "connected": ga.number_of_nodes(), "links": ga.number_of_edges(), "groups": len(gc), "groups_3plus": sum(len(c) >= 3 for c in gc), "largest": len(gc[0])}
cm = louvain_communities(ga, seed=2); cmap = {n: PALETTE[i % len(PALETTE)] for i, c in enumerate(sorted(cm, key=lambda c: sorted(c))) for n in c}
big = [c for c in gc if len(c) >= 3]; pos = {}
for j, c in enumerate(big):
    p = nx.spring_layout(ga.subgraph(sorted(c)), seed=4, k=.5)
    for n, (x, y) in p.items(): pos[n] = (x * .42 + (j % 4) * 1.2, y * .42 - (j // 4) * 1.2)
gb = ga.subgraph(sorted(n for c in big for n in c)); fig, ax = plt.subplots(figsize=(4.6, 4))
nx.draw_networkx_edges(gb, pos, edge_color="#999", width=.8, ax=ax); nx.draw_networkx_nodes(gb, pos, node_size=[len(ad[n]) * 30 for n in gb], node_color=[cmap[n] for n in gb], ax=ax)
for n in sorted(gb, key=lambda n: (-len(ad[n]), n))[:10]:
    x, y = pos[n]; ax.text(x, y - .13, names.get(n, n).split(",")[0], fontsize=6.5, ha="center")
ax.axis("off"); save(fig, "authors_network")

# ---------- countries: SCP/MCP, impact, collaboration network
ha = d[d.ctry.apply(len) > 0]; cs = defaultdict(lambda: [0, 0, 0])
for _, r in ha.iterrows():
    for c in r.ctry: cs[c][0 if len(r.ctry) == 1 else 1] += 1; cs[c][2] += r["Cited by"]
ct = pd.DataFrame([(k, v[0], v[1], v[0] + v[1], v[2]) for k, v in cs.items()], columns=["country", "scp", "mcp", "docs", "citations"])
ct["mcp_ratio"] = (ct.mcp / ct.docs).round(2); ct["avg_cit"] = (ct.citations / ct.docs).round(1)
ct = ct.sort_values(["docs", "country"], ascending=[False, True]).reset_index(drop=True); ct.to_csv(TAB / "countries_scp_mcp.csv", index=False)
t = ct.head(12).iloc[::-1]; fig, ax = plt.subplots(figsize=(4.6, 3.6)); ax.barh(t.country, t.scp, color=BLUE, label="SCP (single country)"); ax.barh(t.country, t.mcp, left=t.scp, color=ORANGE, label="MCP (multi-country)")
ax.legend(frameon=False, fontsize=8, loc="lower right"); ax.set_xlabel("Documents"); save(fig, "countries_scp_mcp")
t = ct[ct.docs >= 30].sort_values("avg_cit", ascending=False).head(10).iloc[::-1]; fig, ax = plt.subplots(figsize=(4.6, 3.2)); ax.barh(t.country, t.avg_cit, color=GREEN)
for i, v in enumerate(t.avg_cit): ax.text(v + .5, i, f"{v:.0f}", va="center", fontsize=8)
ax.set_xlabel("Mean citations per document (countries with >= 30 documents)"); save(fig, "countries_avg_citations")
ew = Counter()
for l in ha.ctry:
    for a, b in itertools.combinations(l, 2): ew[(a, b)] += 1
topc = list(ct.head(14).country); cg = nx.Graph(); cg.add_nodes_from(topc)
for (a, b), w in sorted(ew.items()):
    if a in topc and b in topc: cg.add_edge(a, b, weight=w)
S["top_country_pairs"] = [(a, b, w) for (a, b), w in ew.most_common(8)]; S["n_countries"] = len(ct)
pos = nx.circular_layout(cg); fig, ax = plt.subplots(figsize=(4.6, 4.6)); dm = ct.set_index("country").docs
nx.draw_networkx_edges(cg, pos, width=[.4 + cg[u][v]["weight"] / 6 for u, v in cg.edges], edge_color="#888", alpha=.6, ax=ax)
nx.draw_networkx_nodes(cg, pos, node_size=[dm[c] * 2 for c in cg.nodes], node_color=BLUE, ax=ax)
for c, (x, y) in pos.items(): ax.text(x * 1.18, y * 1.18, c.replace("United States", "USA").replace("United Kingdom", "UK").replace("United Arab Emirates", "UAE"), ha="center", va="center", fontsize=8)
ax.set_xlim(-1.5, 1.5); ax.set_ylim(-1.5, 1.5); ax.axis("off"); save(fig, "countries_network")

# ---------- keywords: frequency, trend 2023 -> 2025
kc = Counter(k for l in d.kw for k in l); S["n_keywords_thesaurus"] = len(kc)
other = Counter({k: v for k, v in kc.items() if k not in QUERY_TERMS})
pd.DataFrame(kc.most_common(40), columns=["keyword", "records"]).to_csv(TAB / "keywords_thesaurus_top40.csv", index=False)
t = pd.DataFrame(other.most_common(15), columns=["k", "n"]).iloc[::-1]; fig, ax = plt.subplots(figsize=(4.6, 3.6)); ax.barh(t.k, t.n, color=GREEN)
for i, v in enumerate(t.n): ax.text(v + .8, i, str(v), va="center", fontsize=8)
ax.set_xlabel("Documents (query terms excluded)"); save(fig, "keywords_top15")
nyr = {y: int((d.Year == y).sum()) for y in (2023, 2024, 2025)}; ky = {y: Counter(k for l in d[d.Year == y].kw for k in l) for y in nyr}
cand = [k for k, v in sorted(other.items(), key=lambda x: (-x[1], x[0])) if v >= 18][:14]
sh = pd.DataFrame({y: [100 * ky[y][k] / nyr[y] for k in cand] for y in nyr}, index=cand); sh["change"] = sh[2025] - sh[2023]; sh = sh.sort_values("change")
sh.round(1).to_csv(TAB / "keyword_trend_2023_2025.csv")
fig, ax = plt.subplots(figsize=(4.6, 3.8))
for i, (k, r) in enumerate(sh.iterrows()): ax.plot([r[2023], r[2025]], [i, i], color="#bbb", lw=1.5); ax.plot(r[2023], i, "o", color=BLUE); ax.plot(r[2025], i, "o", color=ORANGE)
ax.set_yticks(range(len(sh))); ax.set_yticklabels(sh.index); ax.plot([], [], "o", color=BLUE, label="2023"); ax.plot([], [], "o", color=ORANGE, label="2025")
ax.legend(frameon=False, fontsize=8, loc="upper right"); ax.set_xlabel("% of documents of the year"); save(fig, "keyword_trend")

# ---------- conceptual structure: co-word network, thematic map, thematic evolution
def cooc(df, minf, excl):
    cnt = Counter(k for l in df.kw for k in l if k not in excl); keep = {k for k, v in cnt.items() if v >= minf}; W = Counter()
    for l in df.kw:
        for a, b in itertools.combinations(sorted(k for k in l if k in keep), 2): W[(a, b)] += 1
    g = nx.Graph(); g.add_nodes_from((k, {"f": cnt[k]}) for k in sorted(keep))
    for (a, b), w in sorted(W.items()): g.add_edge(a, b, weight=w)
    return g
def clusters(g, seed=3):
    return [set(c) for c in louvain_communities(g.subgraph([n for n in sorted(g) if g.degree(n) > 0]), weight="weight", seed=seed, resolution=1.0)]
g = cooc(d, 6, QUERY_TERMS); cl = sorted(clusters(g), key=lambda c: (-sum(g.nodes[n]["f"] for n in c), sorted(c)[0]))
S["coword_network"] = {"nodes": g.number_of_nodes(), "links": g.number_of_edges(), "communities": len(cl)}
col = {n: PALETTE[i % len(PALETTE)] for i, c in enumerate(cl) for n in c}
top = [n for n, _ in sorted(g.nodes(data="f"), key=lambda x: (-x[1], x[0]))[:32]]; h = g.subgraph(top); h = h.subgraph([n for n in h if h.degree(n) > 0])
pos = nx.spring_layout(h, weight="weight", seed=7, k=2.2 / np.sqrt(len(h)), iterations=400); fig, ax = plt.subplots(figsize=(8, 5.4))
nx.draw_networkx_edges(h, pos, width=[.3 + h[u][v]["weight"] / 5 for u, v in h.edges], edge_color="#999", alpha=.45, ax=ax)
nx.draw_networkx_nodes(h, pos, node_size=[h.nodes[n]["f"] * 5 for n in h], node_color=[col[n] for n in h], alpha=.9, ax=ax)
nx.draw_networkx_labels(h, pos, font_size=7, ax=ax, bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=.7)); ax.axis("off"); save(fig, "coword_network")
rows = []
for i, c in enumerate(cl):
    inn = sum(g[u][v]["weight"] for u, v in g.subgraph(c).edges); out = sum(w["weight"] for u, v, w in g.edges(c, data=True) if (u in c) != (v in c))
    nn = sorted(c, key=lambda n: (-g.nodes[n]["f"], n)); rows.append(dict(i=i, theme=nn[0], keywords="; ".join(nn[:5]), size=len(c), occurrences=sum(g.nodes[n]["f"] for n in c), centrality=out, density=100 * inn / len(c)))
tm = pd.DataFrame(rows); mc, md = tm.centrality.mean(), tm.density.mean()       # bibliometrix cuts at the mean
tm["quadrant"] = [("motor" if r.centrality > mc else "niche") if r.density > md else ("basic" if r.centrality > mc else "emerging/declining") for _, r in tm.iterrows()]
tm.drop(columns="i").round(1).to_csv(TAB / "thematic_map.csv", index=False)
fig, ax = plt.subplots(figsize=(4.8, 4.2))
for _, r in tm.iterrows(): ax.scatter(r.centrality, r.density, s=r.occurrences * 1.6, color=PALETTE[int(r.i) % len(PALETTE)], alpha=.6)
for _, r in tm.iterrows(): ax.annotate(r.theme, (r.centrality, r.density), fontsize=8, ha="center")
ax.margins(.18); ax.axvline(mc, color="#999", ls="--", lw=.7); ax.axhline(md, color="#999", ls="--", lw=.7); ax.set_xlabel("Centrality (relevance)"); ax.set_ylabel("Density (development)")
for x, y, s, ha_, va in ((.98, .98, "motor", "right", "top"), (.02, .98, "niche", "left", "top"), (.98, .02, "basic", "right", "bottom"), (.02, .02, "emerging / declining", "left", "bottom")):
    ax.text(x, y, s, transform=ax.transAxes, ha=ha_, va=va, color="#777")
save(fig, "thematic_map")
ev = []
for y, mf in ((2023, 3), (2024, 4), (2025, 8)):
    gy = cooc(d[d.Year == y], mf, QUERY_TERMS)
    for c in sorted(clusters(gy), key=lambda c: (-sum(gy.nodes[n]["f"] for n in c), sorted(c)[0]))[:4]:
        ev.append((y, "; ".join(sorted(c, key=lambda n: (-gy.nodes[n]["f"], n))[:4])))
pd.DataFrame(ev, columns=["year", "main_keywords"]).to_csv(TAB / "thematic_evolution.csv", index=False)
write_json(S, TAB / "mapping.json"); print({k: S[k] for k in ("bradford", "coword_network", "n_countries")}, list(tm.theme), list(tm.quadrant))
