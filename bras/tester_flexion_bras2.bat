@echo off
rem BRAS 2 : essai de la flexion du poignet (servo n 16). Le bras 1 doit etre DEBRANCHE de la carte. FERMER FD AVANT.
cd /d "%~dp0"
.venv\Scripts\python test_flexion.py --id 16 %*
pause
