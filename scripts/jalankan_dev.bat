@echo off
cd /d "%~dp0.."
set SALATIFY_ENV=development
echo Backend SALATIFY (development, database SQLite). Buka http://127.0.0.1:8000/web/quran.html
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
