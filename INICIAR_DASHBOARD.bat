@echo off
title Argentum Market Intelligence
cd /d "%~dp0"

echo ============================================
echo ARGENTUM MARKET INTELLIGENCE
echo ============================================
echo.
echo Instalando dependencias...
py -m pip install -r requirements.txt

echo.
echo Iniciando dashboard...
echo Si no se abre solo, entra a:
echo http://localhost:8501
echo.
py -m streamlit run app.py

pause
