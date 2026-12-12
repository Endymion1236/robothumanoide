@echo off
rem Piloter la main entiere et ses gestes (servos SCS0009 sur la carte de la main, 5-6 V). FD ferme.
rem Chaque doigt doit d abord avoir appris sa course avec tester_doigt.bat. Pour choisir la carte : piloter_main.bat --port COM5
cd /d "%~dp0"
..\bras\.venv\Scripts\python piloter_main.py %*
pause
