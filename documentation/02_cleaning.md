# Step 2. Cleaning (`scripts/01_clean.py`, helpers in `scripts/common.py`)

**Input:** `data/raw/Dataset_1_Broad_Literature_1500.csv` (1,500 records). **Output:** `data/processed/Dataset1_cleaned.csv` (1,498), `data/processed/duplicates_removed.csv`, `results/tables/cleaning_counts.json`.

1. **Duplicates.** Titles are lower-cased and stripped of punctuation. For each repeated title the copy with more citations is kept. Result: 2 records removed (two papers published at two conferences each). A check makes sure no Dataset 2 record is removed.
2. **Identifiers.** All EIDs are unique (checked).

Cleaning that is applied while loading the data (`common.load_corpus`), not stored in the CSV:

| Item | Rule |
|---|---|
| Authors | Scopus author IDs (`Author(s) ID`), so spelling variants of a name do not matter |
| Keywords | Lower-cased author keywords. A **thesaurus** (`norm_keyword`) merges variants (generative AI / GenAI / generative artificial intelligence; ChatGPT-x; LLM; HEIs; ...). It reduces 2,923 distinct keywords to 2,850 |
| Countries | Last element of each affiliation string |
| Institutions | The first element with *univers, politecn, polytech, hochschule, tecnol, academy* (else *institut, college, school, hospital*), accents removed, lower-cased |
| Citations per year | citations / (2027 - year), as in bibliometrix (current year - year + 1) |

**Limits.** Institution names are heuristic and approximate (for example a department can be taken for an institution when no university name is present). Hong Kong is a separate country, as in Scopus. A full clean-up would use OpenRefine.
