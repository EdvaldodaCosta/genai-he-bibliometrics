# Step 3. Quantitative metrics (`scripts/02_metrics.py`)

**Input:** `data/processed/Dataset1_cleaned.csv`. **Output:** `results/tables/metrics.json` and CSV tables, figures in `results/figures/`.

| Metric | Definition |
|---|---|
| TP | total publications (records) |
| NCA | contributing authors (distinct Scopus IDs) |
| SA / CA | sole-authored / co-authored publications |
| NAY, PAY | active years, productivity per active year (TP / NAY) |
| TC, AC | total citations, average citations per record |
| NCP, PCP, CCP | cited records, proportion of cited records, citations per cited record |
| h, g | h-index and g-index of the corpus |
| i-10 / i-100 / i-200 | records with at least 10 / 100 / 200 citations |
| CI | collaboration index: authors per co-authored record |
| CC | collaboration coefficient: 1 - (1/N) * sum(f_j / j), with f_j records with j authors |
| Countries | records with at least one author from the country; multi-country share |
| Keywords | author keywords, lower-cased, counted once per record |

Outputs: `by_year.csv`, `by_type.csv`, `top10_cited.csv`, `countries_top15.csv`, `institutions_top12.csv`, `keywords_raw_top25.csv`.
Citation counts are those of Scopus on the export date; older records have had more time to be cited, so compare years with care.
