@echo off
rem Media Studio Review: watch projects live before rendering and leave timestamped notes for Claude.
cd /d "%~dp0"
".venv\Scripts\python.exe" tools\review.py %*
