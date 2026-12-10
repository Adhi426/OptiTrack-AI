@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (echo Run Setup-OptiTrack.cmd first.& pause & exit /b 1)
if not exist frontend\dist\index.html (echo Run Setup-OptiTrack.cmd first.& pause & exit /b 1)
.venv\Scripts\python.exe launch.py
pause
