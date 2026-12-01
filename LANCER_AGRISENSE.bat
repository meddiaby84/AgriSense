@echo off
chcp 65001 >nul
title AgriSense - Lanceur Automatique (Services + Dashboard)
cd /d "%~dp0"
echo ============================================================
echo   Demarrage de la plateforme AgriSense (4 services + Web)
echo   Ne fermez pas cette fenetre tant que vous utilisez le site
echo ============================================================
if exist "E:\AgriSense_Runtime\venv\Scripts\python.exe" (
    "E:\AgriSense_Runtime\venv\Scripts\python.exe" start_all_local.py
) else (
    powershell -ExecutionPolicy Bypass -File .\run_local.ps1
)
pause
