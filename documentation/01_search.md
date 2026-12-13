# Step 1. Search and export (Scopus)

**Goal.** Retrieve the literature on generative AI and large language models (LLMs) in higher education.

## Database and date
Scopus (access through the university library network). The search was run and exported on **11 November 2026**.

## Concepts and query
Three concepts. Terms of one concept are joined with `OR`, concepts with `AND`:

| Concept | Terms |
|---|---|
| A. Generative AI | "Generative AI", "Generative Artificial Intelligence", "Large Language Model*", ChatGPT |
| B. Higher education | "Higher Education", "University Students", "University Teaching" |
| C. Application | Learning, Teaching, Assessment, "Academic Integrity", "Critical Thinking" |

Query exactly as run (advanced search):

```
TITLE-ABS-KEY(("Generative AI" OR "Generative Artificial Intelligence" OR "Large Language Model*" OR ChatGPT)
 AND ("Higher Education" OR "University Students" OR "University Teaching")
 AND (Learning OR Teaching OR Assessment OR "Academic Integrity" OR "Critical Thinking"))
AND PUBYEAR > 2020 AND PUBYEAR < 2026
AND (DOCTYPE(ar) OR DOCTYPE(cp) OR DOCTYPE(ch))
AND LANGUAGE(english)
```

Boundaries: years 2021-2025 (the current year, 2026, is excluded), article / conference paper / book chapter, English.
The broader terms behind the concepts are in the ACM CCS (*Artificial intelligence*, *Natural language processing*, *Applied computing > Education*).
CCS 2012 has no entry for generative AI, so concept A uses free terms.

## Reference values (as retrieved from Scopus)
| Item | Value |
|---|---|
| Documents found | 1,586 |
| By year | 2023: 113, 2024: 469, 2025: 1,004 (none in 2021-2022) |
| By type | Article 918, Conference paper 553, Book chapter 115 |

These values are stored in `data/reference_values.json` and checked by `tests/check_reference_values.py`.

## Export and the limit of 1,500 records
The export has all Scopus fields (authors, author IDs, affiliations, abstract, keywords, citations, source, DOI, open access).
It has **no cited references**, so co-citation analysis is not possible.

Because the course limits Dataset 1 to 1,500 records, the records were ranked by an automated relevance score
(weights x 3 for a match in the title, x 1 in abstract or keywords) and the 86 lowest-ranked records were omitted.
Technology terms (generative AI, LLM, ChatGPT: weights 5, LLM: 3), education terms (higher education: 7, universit*: 5, undergraduate: 4, student: 2, ...) and application terms (teaching, learning, assessment: 3, academic integrity: 4, ...) are listed in `data/raw/Search_Strategy_and_Selection_Log.txt`.

> **Not scripted here.** The raw 1,586-record export is not in this repository, so the ranking and cap (1,586 to 1,500) are **documented, not reproduced**.
> The pipeline starts from the ranked file `data/raw/Dataset_1_Broad_Literature_1500.csv`.

## Dataset 2
50 provisional candidates, taken from Dataset 1 with the same score, requiring a match in the technology and in the education group; ties are broken by education score, technology score and EID. Citations are not used. A manual review of abstracts is still required.

Files: `data/raw/Dataset_1_Broad_Literature_1500.csv`, `data/raw/Dataset_2_Candidate_Papers_50.csv`, `data/raw/Search_Strategy_and_Selection_Log.txt`.
