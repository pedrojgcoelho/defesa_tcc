@echo off
cd /d "%~dp0"
python acumulado.py
echo.
choice /C SN /N /M "Recalcular os oito meses agora? Pode levar varios minutos. [S/N] "
if errorlevel 2 exit /b
python acumulado.py --recalcular
pause
