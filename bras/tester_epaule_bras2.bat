@echo off
rem BRAS 2 : essai de l epaule (servo STS3095, n 12, force limitee a 40 %%). Le bras 1 doit etre DEBRANCHE de la carte. FERMER FD AVANT.
cd /d "%~dp0"
.venv\Scripts\python test_epaule.py --id 12 --force 40 %*
pause
