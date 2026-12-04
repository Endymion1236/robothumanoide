@echo off
rem BRAS 2 : essai du socle tournant (servo n 11). Le bras 1 doit etre DEBRANCHE de la carte. FERMER FD AVANT.
cd /d "%~dp0"
.venv\Scripts\python test_socle.py --id 11 %*
pause
