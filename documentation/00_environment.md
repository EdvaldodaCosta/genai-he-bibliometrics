# Environment (venv, conda, pyenv) and test record

The project runs on **Python 3.12**. Packages and versions are pinned in `requirements.txt`
(pandas 3.0.6, numpy 2.5.4, matplotlib 3.11.2, networkx 3.7; plus tabulate, jupyter and pyyaml for the Quarto site).

## Option 1: venv (recommended)
```bash
python -m venv .venv
source .venv/bin/activate          # Windows (cmd): .venv\Scripts\activate
pip install -r requirements.txt
python tests/check_environment.py  # compares installed versions with the pins
bash run_all.sh                    # Windows without bash: run_all.bat
```

## Option 2: conda
```bash
conda env create -f environment.yml
conda activate genai-he-bibliometrics
python tests/check_environment.py
bash run_all.sh
```

## Option 3: pyenv
```bash
pyenv install 3.12            # the version in .python-version
pyenv local 3.12
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

## What "tested" means here
1. `tests/check_environment.py` ends with `ENVIRONMENT OK`.
2. `run_all.sh` (or `run_all.bat`) ends with `20/20 reference values reproduced`.
3. `quarto render` builds the site without errors.

## Test record
| Date | OS | Python | Environment | check_environment | reference values | quarto render |
|---|---|---|---|---|---|---|
| 2026-12 | Linux (Ubuntu 24) | 3.12.3 | installed packages, not a fresh environment | pins OK; jupyter not installed (needed only for the site) | 20/20 | not run |
| 2026-12-16 | Windows 11 (10.0.26300) | 3.12.10 | venv (fresh) | ENVIRONMENT OK | 20/20 | OK |
| not tested | | | conda (fresh) | | | |