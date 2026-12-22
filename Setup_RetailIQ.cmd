@echo off
setlocal
pushd "%~dp0"
echo RetailIQ setup - keep Power BI Desktop closed
where py >nul 2>nul || (echo Install Python 3.12 x64 and enable Python launcher first. & goto fail)
if not exist ".venv\Scripts\python.exe" (
  py -3.12 -m venv .venv || goto fail
)
".venv\Scripts\python.exe" -m pip install -r requirements.txt || goto fail
".venv\Scripts\python.exe" scripts\prepare_powerbi.py --download || goto fail
".venv\Scripts\python.exe" scripts\configure_powerbi_path.py || goto fail
".venv\Scripts\python.exe" scripts\check_powerbi.py || goto fail
echo.
echo Import files and Power BI project are prepared.
echo Now open powerbi\RetailIQ\RetailIQ.pbip in Power BI Desktop and select Refresh.
echo Read docs\PHASE_04_POWERBI.md for the verification checklist.
popd
pause
exit /b 0
:fail
echo.
echo Setup did not finish. See the error above. If Kaggle requires sign in, download the original ZIP from the publisher and extract nine CSVs into data\raw, then rerun.
popd
pause
exit /b 1
