@echo off
cd /d C:\JobShield-AI
echo Starting JobShield AI FastAPI Backend on http://127.0.0.1:8000 ...
"C:\Users\laksh\AppData\Local\Programs\Python\Python310\python.exe" -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
pause
