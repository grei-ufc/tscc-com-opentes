@echo off
cd /d "%~dp0"
uv run mkdocs serve %*
