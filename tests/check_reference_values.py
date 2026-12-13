"""Checks that the scripts reproduce the reference values. Run: python tests/check_reference_values.py"""
import json, sys
from pathlib import Path
R = Path(__file__).resolve().parents[1]
ref = json.loads((R / "data" / "reference_values.json").read_text())
exp, scopus = ref["expected_outputs"], ref["scopus_as_retrieved"]
load = lambda p: json.loads((R / "results" / "tables" / p).read_text())
cl, m, mp = load("cleaning_counts.json"), load("metrics.json"), load("mapping.json")
got = {"dataset1_file": cl["dataset1_file"], "duplicates_removed": cl["duplicates_removed"], "dataset1_cleaned": cl["dataset1_cleaned"], "dataset2_candidates": cl["dataset2_candidates"],
       **{k: m[k] for k in ("TP", "NCA", "TC", "h", "g", "i10", "i100", "i200", "n_countries", "n_keywords_raw", "multi_country")},
       "bradford_zone1_sources": mp["bradford"]["1"][0], "bradford_zone1_docs": mp["bradford"]["1"][1],
       "coword_nodes": mp["coword_network"]["nodes"], "coword_links": mp["coword_network"]["links"], "coword_communities": mp["coword_network"]["communities"]}
bad = [(k, v, got[k]) for k, v in exp.items() if got[k] != v]
assert scopus["documents_found"] - scopus["omitted_by_cap"] == cl["dataset1_file"], "Scopus count and cap do not match the file"
assert sum(scopus["by_year"].values()) == sum(scopus["by_type"].values()) == scopus["documents_found"]
for k, exp_v, got_v in bad: print(f"MISMATCH {k}: expected {exp_v}, got {got_v}")
print(f"{len(exp) - len(bad)}/{len(exp)} reference values reproduced"); sys.exit(1 if bad else 0)
