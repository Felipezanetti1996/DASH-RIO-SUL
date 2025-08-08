@echo off
REM Script para criar um executável usando PyInstaller (Windows)
REM Requisitos: Python 3.8+, pip install pyinstaller
echo Instalando dependências...
pip install -r requirements.txt
pip install pyinstaller
echo Construindo executável...
pyinstaller --onefile --add-data "app.py;." --name "DashboardEmpresas" app.py
echo Pronto. Verifique a pasta dist\DashboardEmpresas.exe
pause
