@echo off
REM Windows version of run_all.sh. Usage: run_all.bat   (with the environment activated)
set PYTHONHASHSEED=0
python scripts\01_clean.py || exit /b 1
python scripts\02_metrics.py || exit /b 1
python scripts\03_mapping.py || exit /b 1
python scripts\04_prisma.py || exit /b 1
python tests\check_reference_values.py || exit /b 1
echo ALL STEPS OK
