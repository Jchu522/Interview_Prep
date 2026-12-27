@echo off
title Interview practice
cd /d "%~dp0"
set "PYEXE="
for /d %%D in ("%LOCALAPPDATA%\Programs\Python\Python31*") do if exist "%%D\python.exe" set "PYEXE=%%D\python.exe"
if defined PYEXE (
  "%PYEXE%" server.py %*
  goto done
)
where py >nul 2>nul
if not errorlevel 1 (
  py -3 server.py %*
  goto done
)
python server.py %*
:done
if errorlevel 1 (
  echo.
  echo If Python is missing or too old, get 3.12 or newer from https://www.python.org/downloads/
  pause
)
