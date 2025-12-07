@echo off
cd /d "e:\AI DEMO\TradePilot_AI"
echo Installing dependencies...
pip install -r requirements.txt
echo Starting TradePilot AI Dashboard...
streamlit run app.py
pause
