@echo off
rem BRAS 2 : essai de la rotation du poignet (servo n 15). Le bras 1 doit etre DEBRANCHE de la carte. FERMER FD AVANT.
cd /d "%~dp0"
.venv\Scripts\python test_poignet.py --id 15 %*
pause
