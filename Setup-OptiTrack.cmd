@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
 py -3 -m venv .venv
 if errorlevel 1 goto fail
)
.venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 goto fail
pushd frontend
call npm install
if errorlevel 1 (popd & goto fail)
call npm run build
if errorlevel 1 (popd & goto fail)
popd
echo Setup complete. Run Launch-OptiTrack.cmd.
pause
exit /b 0
:fail
echo Setup failed. Review the error above.
pause
exit /b 1
