"""Shared helpers: paths, data loading, keyword thesaurus, affiliation parsing, plot style."""
import re, json, unicodedata
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
RAW, PROC = ROOT / "data" / "raw", ROOT / "data" / "processed"
FIG, TAB = ROOT / "results" / "figures", ROOT / "results" / "tables"
for p in (PROC, FIG, TAB): p.mkdir(parents=True, exist_ok=True)

BLUE, ORANGE, GREEN = "#2a5d9f", "#c0622d", "#3b8a5a"
PALETTE = [BLUE, ORANGE, GREEN, "#8e44ad", "#c0392b", "#16a085", "#7f8c8d", "#d4a017", "#2c3e50", "#e67e22"]
QUERY_TERMS = {"higher education", "generative ai", "chatgpt", "large language models", "artificial intelligence", "education"}

def style():
    plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.titlesize": 9, "figure.dpi": 100, "savefig.dpi": 200})

def save(fig, name):
    fig.tight_layout(); fig.savefig(FIG / f"{name}.png"); plt.close(fig)

def write_json(obj, path):
    Path(path).write_text(json.dumps(obj, indent=1, default=str, ensure_ascii=False), encoding="utf-8")

def h_index(values):
    v = sorted(values, reverse=True)
    return max([i + 1 for i, x in enumerate(v) if x >= i + 1], default=0)

def g_index(values):
    v = np.sort(np.asarray(values))[::-1]; cs = np.cumsum(v)
    return int(max([i + 1 for i in range(len(v)) if cs[i] >= (i + 1) ** 2], default=0))

# ---- keyword thesaurus (merges spelling variants of the same concept)
def norm_keyword(k):
    k = unicodedata.normalize("NFKD", k.lower()).encode("ascii", "ignore").decode().strip()
    k = re.sub(r"\s+", " ", k)
    k = re.sub(r"\s*\((ai|llm|llms|genai|hei|heis)\)$", "", k)
    if re.fullmatch(r"(generative (ai|artificial intelligence)|genai|gen ?ai|generative ai tools?|generative artificial intelligence \(genai\)|gai|genai tools?)", k): return "generative ai"
    if k.startswith("chatgpt") or k.startswith("chat gpt") or k in ("gpt", "gpt-4", "gpt-3.5", "openai"): return "chatgpt"
    if re.fullmatch(r"(large language models?|llms?|large language models? \(llms?\))", k): return "large language models"
    if k in ("ai", "artificial intelligence", "artificial intelligence (ai)", "a.i."): return "artificial intelligence"
    if k in ("higher education", "higher education institutions", "higher education institution", "heis", "hei", "university education", "tertiary education", "higher-education", "higher education (he)"): return "higher education"
    table = {"chatbot": "chatbots", "chat bot": "chatbots", "chat-bot": "chatbots", "student": "students", "teacher": "teachers", "teachers": "teachers",
             "assessments": "assessment", "ethic": "ethics", "ethical issues": "ethics", "ethical considerations": "ethics", "ethical concerns": "ethics",
             "artificial intelligence literacy": "ai literacy", "ai literacies": "ai literacy", "academic misconduct": "academic integrity",
             "educational technologies": "educational technology", "education technology": "educational technology",
             "artificial intelligence in education": "ai in education", "aied": "ai in education", "aie": "ai in education",
             "personalised learning": "personalized learning"}
    return table.get(k, k)

def parse_affiliations(a):
    """Scopus affiliation string -> list of (institution, country). Heuristic, see documentation/02_cleaning.md."""
    out = []
    if pd.isna(a): return out
    for part in str(a).split(";"):
        t = [x.strip() for x in part.split(",") if x.strip()]
        if len(t) < 2: continue
        inst = None
        for pat in (r"univers|politecn|polytech|hochschule|tecnol|academy", r"institut|college|school|hospital"):
            inst = next((x for x in t[:-1] if re.search(pat, x, re.I)), None)
            if inst: break
        inst = inst or t[1]
        inst = re.sub(r"^the ", "", unicodedata.normalize("NFKD", inst).encode("ascii", "ignore").decode().lower()).strip()
        out.append((inst, t[-1]))
    return out

def load_corpus():
    """Cleaned Dataset 1 (output of 01_clean.py) with derived columns."""
    d = pd.read_csv(PROC / "Dataset1_cleaned.csv")
    d["ids"] = d["Author(s) ID"].apply(lambda s: [x.strip() for x in str(s).split(";") if x.strip()] if pd.notna(s) else [])
    d["na"] = d.ids.apply(len)
    raw_kw = [[k.strip() for k in str(s).split(";") if k.strip()] if pd.notna(s) else [] for s in d["Author Keywords"]]
    d["kw_raw"] = [sorted(set(k.lower() for k in l)) for l in raw_kw]
    d["kw"] = [sorted(set(norm_keyword(k) for k in l)) for l in raw_kw]
    d["aff"] = d["Affiliations"].apply(parse_affiliations)
    d["ctry"] = d.aff.apply(lambda l: sorted(set(c for _, c in l)))
    d["inst"] = d.aff.apply(lambda l: sorted(set(i for i, _ in l)))
    d["age"] = 2027 - d.Year   # bibliometrix convention: citations / (current year - year + 1)
    return d
