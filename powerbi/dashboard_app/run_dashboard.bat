@echo off
cd /d "%~dp0\..\.."
python -m pip install -r powerbi\dashboard_app\requirements.txt
python -m streamlit run powerbi\dashboard_app\app.py
pause
