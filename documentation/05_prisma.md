# Step 5. PRISMA 2020 flow and checklist (`scripts/04_prisma.py`)

This is a **bibliometric mapping**, not a systematic review, so PRISMA 2020 is applied as an *adapted* reporting aid:

* `results/figures/prisma_flow.png` is the flow diagram, drawn from `results/tables/prisma_counts.json` (Scopus 1,586, omitted by the cap 86, ranked 1,500, duplicates 2, analysed 1,498; Dataset 2: 50 candidates).
* `data/prisma_checklist.csv` maps the PRISMA items that apply to the section of the website or documentation where they are reported. Items that do not apply (risk of bias, effect measures) are marked *not applicable*. No protocol was registered.
* The selection is **lexical and automated**; no human screening of titles or abstracts was done. This is stated as a limitation.

The R package *PRISMA2020* produces similar diagrams; the Python version avoids an R dependency.
