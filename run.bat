@echo off
rem ShareURL — run from source (dev mode)
rem Uses pythonw so no console window stays open.

cd /d "%~dp0"
start "" pythonw main.py
