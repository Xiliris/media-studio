@echo off
rem Media Studio setup for a new Windows machine: Python venv, Playwright Chromium, portable Node 22 and the pinned HyperFrames CLI.
rem Needs: Python 3.11+, Git with LFS, FFmpeg on PATH (winget install Gyan.FFmpeg). Safe to run again.
setlocal
cd /d "%~dp0"
set "NODEVER=v22.24.0"
set "NODEZIP=node-%NODEVER%-win-x64"

where ffmpeg >nul 2>nul || echo [!] FFmpeg nije na PATH-u: winget install Gyan.FFmpeg
git lfs install >nul 2>nul && git lfs pull

if not exist ".venv\Scripts\python.exe" python -m venv .venv || goto :fail
".venv\Scripts\python.exe" -m pip install -q --upgrade pip || goto :fail
".venv\Scripts\python.exe" -m pip install -q -r requirements.txt || goto :fail
".venv\Scripts\python.exe" -m playwright install chromium || goto :fail

if exist "tools\node22\node.exe" goto :hf
echo Preuzimam Node %NODEVER% (portable, SHA-256 provjera)...
powershell -NoProfile -ExecutionPolicy Bypass -Command ^
  "$ErrorActionPreference='Stop'; $b='https://nodejs.org/dist/%NODEVER%'; $t=Join-Path $env:TEMP '%NODEZIP%.zip';" ^
  "Invoke-WebRequest \"$b/%NODEZIP%.zip\" -OutFile $t; $sums=(Invoke-WebRequest \"$b/SHASUMS256.txt\").Content;" ^
  "$want=($sums -split \"`n\" | Where-Object { $_ -match '%NODEZIP%.zip$' }).Split(' ')[0];" ^
  "$got=(Get-FileHash $t -Algorithm SHA256).Hash.ToLower(); if ($got -ne $want) { throw 'SHA-256 ne odgovara' };" ^
  "Expand-Archive $t -DestinationPath tools -Force; Rename-Item 'tools\%NODEZIP%' 'node22'; Remove-Item $t" || goto :fail

:hf
pushd tools\hf
"..\node22\node.exe" "..\node22\node_modules\npm\bin\npm-cli.js" ci --ignore-scripts --no-audit --no-fund || (popd & goto :fail)
popd
call tools\hf.cmd --version
echo.
echo Gotovo. Review: review.cmd  ^|  Claude Code u ovom folderu automatski ucitava .claude\skills\media-studio
exit /b 0

:fail
echo Setup nije uspio (vidi gresku iznad).
exit /b 1
