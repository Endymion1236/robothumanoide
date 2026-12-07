@echo off
rem BRAS 2 (servos 11 a 16) : protocole. Le bras 1 doit etre HORS TENSION. FERMER FD AVANT. 12 V et USB branches.
cd /d "%~dp0"
.venv\Scripts\python bras2.py protocole %*
pause
