@echo off
rem HyperFrames CLI pinned for Media Studio: portable Node 22, telemetry off, never installs skills by itself.
set "HYPERFRAMES_NO_TELEMETRY=1"
set "DO_NOT_TRACK=1"
set "HYPERFRAMES_SKIP_SKILLS=1"
set "HYPERFRAMES_PYTHON=%~dp0..\.venv\Scripts\python.exe"
"%~dp0node22\node.exe" "%~dp0hf\node_modules\hyperframes\bin\hyperframes.mjs" %*
