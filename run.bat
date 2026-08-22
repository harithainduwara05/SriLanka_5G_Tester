@echo off
title 5G NR Signal Generator ^& Carrier Diagnostic Suite
color 0b
echo =====================================================================
echo  5G NR SIGNAL GENERATOR ^& SRI LANKA CARRIER DIAGNOSTIC SUITE
echo  Dialog Axiata (413-02) ^& SLT-Mobitel (413-01) 5G Compatibility
echo =====================================================================
echo.
echo Launching 5G Studio Desktop Application...
python main.py
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo Application exited with error code %ERRORLEVEL%.
    pause
)
