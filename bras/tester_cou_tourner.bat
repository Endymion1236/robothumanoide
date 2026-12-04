@echo off
rem COU : essai de la rotation (servo n 7, socle tournant). Les bras doivent etre DEBRANCHES de la carte. FERMER FD AVANT.
cd /d "%~dp0"
.venv\Scripts\python test_socle.py --id 7 %*
pause
