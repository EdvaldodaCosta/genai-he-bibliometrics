"""Step 1. Clean Dataset 1: remove duplicate titles and write the PRISMA counts."""
import pandas as pd
from common import RAW, PROC, TAB, write_json

d = pd.read_csv(RAW / "Dataset_1_Broad_Literature_1500.csv")
e = pd.read_csv(RAW / "Dataset_2_Candidate_Papers_50.csv")
n_raw = len(d)

d["tkey"] = d.Title.str.lower().str.replace(r"[^a-z0-9]+", " ", regex=True).str.strip()
srt = d.sort_values(["tkey", "Cited by"], ascending=[True, False])      # keep the more cited copy
dups = srt[srt.tkey.duplicated(keep="first")]
assert not e.EID.isin(dups.EID).any(), "a Dataset 2 record would be removed"
dups[["Title", "Year", "Document Type", "Source title", "Cited by", "EID"]].to_csv(PROC / "duplicates_removed.csv", index=False)
clean = d[~d.EID.isin(dups.EID)].drop(columns="tkey").reset_index(drop=True)
clean.to_csv(PROC / "Dataset1_cleaned.csv", index=False, encoding="utf-8-sig")

counts = {"dataset1_file": n_raw, "duplicates_removed": len(dups), "dataset1_cleaned": len(clean), "dataset2_candidates": len(e),
          "dataset2_in_dataset1": int(e.EID.isin(clean.EID).sum()), "unique_eids": int(clean.EID.is_unique)}
write_json(counts, TAB / "cleaning_counts.json")
print(counts)
