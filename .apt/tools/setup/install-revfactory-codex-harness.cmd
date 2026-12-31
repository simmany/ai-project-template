@echo off
rem codex-harness installer launcher for Windows.
rem The Codex harness needs Python 3.11 or later, both to install (the source's
rem installer) and while it is used (its helper scripts). This file finds
rem Python 3.11+ or uv and runs install-revfactory-codex-harness.py in the same
rem folder. If neither is found, it explains how to get one and changes nothing.
rem
rem Double-click: installs into the project that contains this file
rem               (three folders above .apt\tools\setup).
rem From a terminal:
rem   .apt\tools\setup\install-revfactory-codex-harness.cmd [project folder] [--yes=TOKEN]
rem   --yes=TOKEN : install without asking, only if the source commit, target and
rem           preview still match. An AI agent first runs this file without --yes,
rem           shows the output to the person, and adds it only after the person
rem           answers to install.
rem
rem Source: https://github.com/revfactory/codex-harness

setlocal EnableExtensions DisableDelayedExpansion
set "PY_FILE=%~dp0install-revfactory-codex-harness.py"
set "NO_ARGS=1"
if not "%~1"=="" set "NO_ARGS=0"
if /i "%~1"=="-h" goto help
if /i "%~1"=="--help" goto help
if not exist "%PY_FILE%" goto no_py_file

rem (1) Python launcher "py" (installed with Python from python.org)
py -3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)" >nul 2>nul
if errorlevel 1 goto try_python
echo Python: py -3
py -3 "%PY_FILE%" %*
goto finish

rem (2) "python" on PATH (skips the Microsoft Store shortcut, which fails this check)
:try_python
python -c "import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)" >nul 2>nul
if errorlevel 1 goto try_uv
echo Python: python
python "%PY_FILE%" %*
goto finish

rem (3) uv (downloads a matching Python if needed)
:try_uv
set "UV="
where uv >nul 2>nul
if not errorlevel 1 set "UV=uv"
if not defined UV if exist "%USERPROFILE%\.local\bin\uv.exe" set "UV=%USERPROFILE%\.local\bin\uv.exe"
if not defined UV if exist "%USERPROFILE%\.cargo\bin\uv.exe" set "UV=%USERPROFILE%\.cargo\bin\uv.exe"
if not defined UV goto no_python
echo uv: %UV%
"%UV%" run --python ">=3.11" "%PY_FILE%" %*
goto finish

:help
echo Usage: install-revfactory-codex-harness.cmd [project folder] [--yes=TOKEN]
set "CODE=0"
goto end

:no_python
echo.
echo Python 3.11 or later, or uv, is required. Nothing was changed.
echo The Codex harness also runs its helper scripts with Python 3.11+ while you use it.
echo Install one of these, then run this file again:
echo   1) uv     : winget install astral-sh.uv
echo               or: powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
echo   2) Python : https://www.python.org/downloads/  (or: winget install Python.Python.3.12)
set "CODE=1"
goto end

:no_py_file
echo.
echo install-revfactory-codex-harness.py was not found next to this file.
set "CODE=1"
goto end

:finish
set "CODE=%ERRORLEVEL%"
:end
if "%NO_ARGS%"=="1" pause
endlocal & exit /b %CODE%
