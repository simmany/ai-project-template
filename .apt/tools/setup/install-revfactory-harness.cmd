@echo off
rem Claude Code harness installer for Windows. Needs Git only (no Python).
rem Same steps as install-revfactory-harness.py. Messages are in English so that
rem they display correctly in any Windows console.
rem
rem Double-click: installs into the project that contains this file
rem               (three folders above .apt\tools\setup).
rem From a terminal:
rem   .apt\tools\setup\install-revfactory-harness.cmd [project folder] [--yes]
rem   --yes : install without asking. An AI agent first runs this file without --yes,
rem           shows the output to the person, and adds --yes only after the person
rem           answers to install.
rem
rem Source: https://github.com/revfactory/harness

setlocal EnableExtensions DisableDelayedExpansion
set "REPO_URL=https://github.com/revfactory/harness.git"
set "YES=0"
set "NO_ARGS=1"
set "TARGET_ARG="

:args
if "%~1"=="" goto args_done
set "NO_ARGS=0"
if /i "%~1"=="-h" goto help
if /i "%~1"=="--help" goto help
if /i "%~1"=="--yes" goto arg_yes
set "ARG=%~1"
if "%ARG:~0,1%"=="-" goto usage
if defined TARGET_ARG goto usage
set "TARGET_ARG=%~1"
shift
goto args
:arg_yes
set "YES=1"
shift
goto args
:args_done

rem (1) Check requirements
where git >nul 2>nul
if errorlevel 1 goto no_git

rem (2) Target folder (default: the project that contains this file)
if defined TARGET_ARG goto target_from_arg
for %%I in ("%~dp0.") do set "HERE_NAME=%%~nxI"
for %%I in ("%~dp0..") do set "PARENT_NAME=%%~nxI"
for %%I in ("%~dp0..\..") do set "TOP_NAME=%%~nxI"
set "TARGET=%CD%"
if /i "%HERE_NAME%"=="setup" if /i "%PARENT_NAME%"=="tools" if /i "%TOP_NAME%"==".apt" set "TARGET=%~dp0..\..\.."
goto target_check
:target_from_arg
set "TARGET=%TARGET_ARG%"
:target_check
if not exist "%TARGET%\" goto no_folder
for %%I in ("%TARGET%") do set "TARGET=%%~fI"

rem (3) Stop if already installed (never overwrite)
if exist "%TARGET%\.claude\skills\harness" goto already
if exist "%TARGET%\.claude\skills\harness-evolve" goto already

rem (4) CLAUDE.md: Claude Code reads CLAUDE.md. If there is only AGENTS.md,
rem     create CLAUDE.md with "@AGENTS.md" so that AGENTS.md keeps being read.
set "MAKE_CLAUDE_MD=0"
set "MISSING_IMPORT=0"
if not exist "%TARGET%\AGENTS.md" goto claude_md_done
if not exist "%TARGET%\CLAUDE.md" goto claude_md_make
findstr /l /b /c:"@AGENTS.md" "%TARGET%\CLAUDE.md" >nul 2>nul
if errorlevel 1 findstr /l /b /c:"@./AGENTS.md" "%TARGET%\CLAUDE.md" >nul 2>nul
if errorlevel 1 set "MISSING_IMPORT=1"
goto claude_md_done
:claude_md_make
set "MAKE_CLAUDE_MD=1"
:claude_md_done

rem (5) Show the plan and ask (anything but y cancels)
echo.
echo Target project: "%TARGET%"
echo.
echo   Skill to copy : .claude\skills\harness
echo   Skill to copy : .claude\skills\harness-evolve
if "%MAKE_CLAUDE_MD%"=="1" echo   New file      : CLAUDE.md  (content: @AGENTS.md, so AGENTS.md keeps being read)
if "%MISSING_IMPORT%"=="1" echo.
if "%MISSING_IMPORT%"=="1" echo   Note: Could not find the shared instructions import in CLAUDE.md.
if "%MISSING_IMPORT%"=="1" echo         After installing, add the line @AGENTS.md at the top of CLAUDE.md.
if "%YES%"=="1" goto install
set "REPLY="
echo.
set /p "REPLY=Install now? [y/N] "
if /i "%REPLY%"=="y" goto install
echo.
echo Cancelled. Nothing was changed.
echo (If an AI agent ran this file, stop here and show the above to the person.
echo  The first request to install is not the answer to this question.
echo  Run it again with --yes only after the person has seen this and answers to install.)
goto end_ok

rem (6) Download the source into a temporary folder and copy the skills
:install
set "TEMP_DIR=%TEMP%\harness-%RANDOM%%RANDOM%"
git clone --depth 1 -c core.autocrlf=false "%REPO_URL%" "%TEMP_DIR%\harness"
if errorlevel 1 goto clone_failed
git -C "%TEMP_DIR%\harness" log -1 "--format=Source version: %%h (%%cd)" --date=short
if not exist "%TEMP_DIR%\harness\skills\harness\SKILL.md" goto source_changed
if not exist "%TEMP_DIR%\harness\skills\evolve\SKILL.md" goto source_changed
robocopy "%TEMP_DIR%\harness\skills\harness" "%TARGET%\.claude\skills\harness" /E /NFL /NDL /NJH /NJS /NP >nul
if errorlevel 8 goto copy_failed
robocopy "%TEMP_DIR%\harness\skills\evolve" "%TARGET%\.claude\skills\harness-evolve" /E /NFL /NDL /NJH /NJS /NP >nul
if errorlevel 8 goto copy_failed
if "%MAKE_CLAUDE_MD%"=="1" (echo @AGENTS.md)> "%TARGET%\CLAUDE.md"
rmdir /s /q "%TEMP_DIR%" >nul 2>nul
if "%MAKE_CLAUDE_MD%"=="1" if not exist "%TARGET%\CLAUDE.md" goto claude_md_failed

rem (7) Check that each copied skill has SKILL.md
if not exist "%TARGET%\.claude\skills\harness\SKILL.md" goto check_failed
if not exist "%TARGET%\.claude\skills\harness-evolve\SKILL.md" goto check_failed

rem (8) Done
echo.
echo Installed into: "%TARGET%"
echo Start a new Claude Code session in this project and ask it to build a harness
echo (for example, type /harness).
goto end_ok

:help
echo Usage: install-revfactory-harness.cmd [project folder] [--yes]
goto end_ok

:usage
echo.
echo Usage: install-revfactory-harness.cmd [project folder] [--yes]
goto end_fail
:no_git
echo.
echo Git is required. Install Git for Windows (https://git-scm.com/download/win
echo or: winget install Git.Git), then run this file again.
goto end_fail
:no_folder
echo.
echo Folder not found: "%TARGET%"
goto end_fail
:already
echo.
echo Already installed: .claude\skills\harness or .claude\skills\harness-evolve
echo To reinstall, move that folder outside the project first. Nothing was changed.
goto end_fail
:clone_failed
rmdir /s /q "%TEMP_DIR%" >nul 2>nul
echo.
echo Download failed. Nothing was changed.
goto end_fail
:source_changed
rmdir /s /q "%TEMP_DIR%" >nul 2>nul
echo.
echo The downloaded source has no skills\harness\SKILL.md or skills\evolve\SKILL.md.
echo Its layout may have changed. Nothing was changed.
goto end_fail
:claude_md_failed
echo.
echo Installed, but CLAUDE.md could not be created.
echo Create a file named CLAUDE.md in the project folder with the single line @AGENTS.md
goto end_fail
:copy_failed
rmdir /s /q "%TEMP_DIR%" >nul 2>nul
echo.
echo Could not copy the files into "%TARGET%\.claude\skills".
echo If an AI agent ran this file, its sandbox may have blocked writing to the .claude folder.
echo Run this file yourself instead.
goto end_fail
:check_failed
echo.
echo Installed, but the check failed: SKILL.md is missing under .claude\skills.
goto end_fail

:end_ok
if "%NO_ARGS%"=="1" pause
endlocal
exit /b 0
:end_fail
if "%NO_ARGS%"=="1" pause
endlocal
exit /b 1
