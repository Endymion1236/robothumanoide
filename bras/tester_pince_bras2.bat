@echo off
rem BRAS 2 : essai de la pince V5 a engrenages (servo n 14). Le bras 1 doit etre DEBRANCHE de la carte. FERMER FD AVANT.
cd /d "%~dp0"
.venv\Scripts\python test_pince_v5.py %*
pause
