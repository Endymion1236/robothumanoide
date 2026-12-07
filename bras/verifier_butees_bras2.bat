@echo off
rem BRAS 2 (servos 11 a 16) : verifie les butees, sans rien bouger. FERMER FD AVANT.
cd /d "%~dp0"
.venv\Scripts\python bras2.py butees %*
pause
