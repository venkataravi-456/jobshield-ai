@echo off
cd /d C:\JobShield-AI
echo Starting JobShield AI Streamlit Frontend on http://localhost:8501 ...
"C:\Users\laksh\AppData\Local\Programs\Python\Python310\python.exe" -m streamlit run frontend/app.py --server.port 8501
pause
