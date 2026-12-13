# Step 4. Science mapping (`scripts/03_mapping.py`)

The indicators follow the definitions of the R package **bibliometrix**; they are computed in Python (pandas, networkx) so that the whole pipeline is scripted and testable. `scripts/` does not need R. (An optional R script for bibliometrix is not part of this repository.)

| Analysis | Method | Output |
|---|---|---|
| Sources | documents, citations, local h-index per source | `sources_all.csv`, `sources_top12.png` |
| Bradford's law | sources sorted by documents; three zones with about N/3 documents each | `bradford.png` |
| Lotka's law | share of authors by number of documents, log-log least-squares fit (beta; theoretical value 2) | `lotka.png`, `mapping.json` |
| Authors | documents, citations, local h-index; co-authorship network of the whole corpus; groups of authors with at least 3 documents | `authors_top20.csv`, `authors_network.png` |
| Countries | SCP (all authors in one country) and MCP (several countries), mean citations, collaboration network of the 14 most productive countries | `countries_scp_mcp.csv`, `countries_*.png` |
| Keywords | thesaurus-normalised author keywords; share of documents in 2023 vs 2025 | `keywords_top15.png`, `keyword_trend.png` |
| Co-word network | keywords with at least 6 documents, **query terms removed** (higher education, generative AI, ChatGPT, LLM, AI, education); links = co-occurrences; Louvain communities (`seed=3`) | `coword_network.png` |
| Thematic map | per community: centrality = sum of links to other communities, density = 100 x internal links / number of keywords; quadrants cut at the **mean**, as bibliometrix | `thematic_map.csv`, `thematic_map.png` |
| Thematic evolution | same method per year (minimum 3, 4 and 8 documents for 2023, 2024, 2025) | `thematic_evolution.csv` |

**Determinism.** Louvain uses fixed seeds and sorted node lists. Run with `PYTHONHASHSEED=0` (done by `run_all.sh`). The result was verified to be identical with `PYTHONHASHSEED=0` and `7`.

**Not possible.** Co-citation and historiograph analyses need the cited references, which the export does not have.
