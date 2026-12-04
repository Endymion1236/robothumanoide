@echo off
rem COU : essai du hochement (servo n 8), butees a 35 degres. Les bras doivent etre DEBRANCHES de la carte. FERMER FD AVANT.
cd /d "%~dp0"
.venv\Scripts\python test_coude.py --id 8 --course 35 --aligne "le plateau de tete bien A PLAT (a l'horizontale)" %*
pause
