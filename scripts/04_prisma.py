"""Step 4. PRISMA 2020-style flow diagram (adapted to a bibliometric mapping) from the counts of the previous steps."""
import json
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from common import ROOT, TAB, FIG, BLUE, ORANGE, write_json, style
style()
ref = json.loads((ROOT / "data" / "reference_values.json").read_text())["scopus_as_retrieved"]
cl = json.loads((TAB / "cleaning_counts.json").read_text())
P = {"identified": ref["documents_found"], "omitted_by_cap": ref["omitted_by_cap"], "screened_ranked": cl["dataset1_file"],
     "duplicates": cl["duplicates_removed"], "included": cl["dataset1_cleaned"], "dataset2": cl["dataset2_candidates"]}
assert P["identified"] - P["omitted_by_cap"] == P["screened_ranked"] and P["screened_ranked"] - P["duplicates"] == P["included"]
write_json(P, TAB / "prisma_counts.json")

fig, ax = plt.subplots(figsize=(7.2, 6.2)); ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
def box(x, y, w, h, text, fc="#eaf0f8"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05", fc=fc, ec=BLUE, lw=1.2)); ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=8.5)
def arrow(x1, y1, x2, y2): ax.annotate("", (x2, y2), (x1, y1), arrowprops=dict(arrowstyle="->", color="#444", lw=1.3))
ax.text(0.2, 9.55, "IDENTIFICATION", fontweight="bold", color=BLUE); ax.text(0.2, 6.35, "SCREENING", fontweight="bold", color=BLUE); ax.text(0.2, 2.45, "INCLUDED", fontweight="bold", color=BLUE)
box(0.5, 8.1, 5, 1.2, f"Records identified from Scopus\n(n = {P['identified']:,}; search of 11 Nov 2026)\nOther sources: none (n = 0)")
box(0.5, 4.9, 5, 1.2, f"Records ranked by the automated\nrelevance score and kept up to the limit\n(n = {P['screened_ranked']:,})")
box(6.2, 4.9, 3.6, 1.2, f"Omitted: lowest-ranked records,\nlimit of 1,500\n(n = {P['omitted_by_cap']})", fc="#fbeee6")
box(0.5, 3.0, 5, 1.2, f"Records after duplicate check\n(same title, n = {P['duplicates']} removed)")
box(6.2, 3.0, 3.6, 1.2, f"Duplicates removed\n(n = {P['duplicates']})", fc="#fbeee6")
box(0.5, 0.7, 5, 1.4, f"Dataset 1: records analysed\n(n = {P['included']:,})", fc="#e6f2ea")
box(6.2, 0.7, 3.6, 1.4, f"Dataset 2: candidate\nmost relevant records\n(n = {P['dataset2']}, provisional)", fc="#e6f2ea")
arrow(3, 8.1, 3, 6.1); arrow(5.55, 5.5, 6.15, 5.5); arrow(3, 4.9, 3, 4.2); arrow(5.55, 3.6, 6.15, 3.6); arrow(3, 3.0, 3, 2.1); arrow(5.55, 1.4, 6.15, 1.4)
ax.text(5, 0.05, "No manual screening of titles or abstracts: the selection is lexical (see documentation/01_search.md).", ha="center", fontsize=7.5, style="italic", color="#555")
fig.tight_layout(); fig.savefig(FIG / "prisma_flow.png"); print(P)
