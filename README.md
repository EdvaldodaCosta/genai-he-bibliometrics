# GenAI in higher education: a reproducible bibliometric analysis

Scripts, documentation and a Quarto website for a bibliometric study of **generative AI and large language models in higher education** (Scopus, 1,498 documents, 2023-2025).

* **Website:** `https://YOUR-USER.github.io/genai-he-bibliometrics/` (after publishing, see below)
* **Question:** which sources, authors and topics matter in this literature?

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
bash run_all.sh        # cleans, computes, draws figures, checks 20 reference values
quarto render          # builds the website in docs/ (needs Quarto: https://quarto.org)
```

## Structure

```
data/raw/            Scopus datasets as received (Dataset 1: 1,500 ranked records; Dataset 2: 50 candidates; selection log)
data/processed/      Dataset1_cleaned.csv (1,498), duplicates_removed.csv  (generated)
data/reference_values.json   Scopus values as retrieved + values the scripts must reproduce
scripts/             01_clean.py, 02_metrics.py, 03_mapping.py, 04_prisma.py, common.py
tests/               check_reference_values.py
documentation/       one Markdown file per step
results/             figures/ and tables/ (generated)
*.qmd, _quarto.yml   Quarto website (docs/ is the build output)
```

## Publishing the site on GitHub Pages

1. Create the repository on GitHub and push (replace `YOUR-USER` in `_quarto.yml` and here).
2. Run `quarto publish gh-pages` once (or render to `docs/`, commit it and set *Pages* to *main / docs*).
3. Optional: `.github/workflows/publish.yml` republishes on every push.

## Notes

* The query, date and reference values are in `documentation/01_search.md`.
* The cap from 1,586 to 1,500 records (automated relevance ranking) is documented but not scripted: the raw export is not included.
* The Scopus data may have licence limits: check before making `data/raw/` public.
