@echo off
setlocal
cd /d "%~dp0"
set "CLUB_PYTHON=%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
if exist ".venv\Scripts\python.exe" set "CLUB_PYTHON=%CD%\.venv\Scripts\python.exe"
if not exist "%CLUB_PYTHON%" set "CLUB_PYTHON=python"
"%CLUB_PYTHON%" committee\start.py
if errorlevel 1 (
  if "%CLUB_PRACTICE%"=="1" (echo Meeting preview uses http://localhost:4182/committee/) else (echo Club preview uses http://localhost:4181/committee/)
  echo For installation instructions, see docs/COMMITTEE-SITE.md.
  pause
)
