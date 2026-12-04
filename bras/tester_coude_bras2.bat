@echo off
rem BRAS 2 : essai du coude (servo n 13). Le bras 1 doit etre DEBRANCHE de la carte. FERMER FD AVANT.
cd /d "%~dp0"
.venv\Scripts\python test_coude.py --id 13 %*
pause
