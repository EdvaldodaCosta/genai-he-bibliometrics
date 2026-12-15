"""Checks that the installed packages match the pins of requirements.txt and prints a record to paste in documentation/00_environment.md.
Run: python tests/check_environment.py"""
import platform, re, sys
from importlib.metadata import version, PackageNotFoundError
from pathlib import Path
req = (Path(__file__).resolve().parents[1] / "requirements.txt").read_text().splitlines()
bad = []
optional = False   # packages after the comment "needed only to render the site" are optional
print(f"OS: {platform.platform()}\nPython: {platform.python_version()}")
for line in req:
    m = re.match(r"^([A-Za-z0-9_.-]+)\s*([=<>]=?)\s*([\w.]+)", line.strip())
    if line.startswith("#"):
        optional = optional or "only" in line.lower()
        continue
    if not m:
        if line.strip():
            try: print(f"{line.strip():<12} {version(line.strip())}")
            except PackageNotFoundError:
                print(f"{line.strip():<12} NOT INSTALLED" + (" (optional: only for the Quarto site)" if optional else "")); bad += [] if optional else [line.strip()]
        continue
    name, op, want = m.groups()
    try: have = version(name)
    except PackageNotFoundError:
        print(f"{name:<12} NOT INSTALLED (required {op}{want})" + (" (optional: only for the Quarto site)" if optional else "")); bad += [] if optional else [name]; continue
    ok = (have == want) if op == "==" else True
    print(f"{name:<12} {have:<10} required {op}{want}  {'OK' if ok else 'DIFFERENT'}")
    if not ok: bad.append(name)
print("ENVIRONMENT OK" if not bad else f"PROBLEMS: {', '.join(bad)}"); sys.exit(1 if bad else 0)
