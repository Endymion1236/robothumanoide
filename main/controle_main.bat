@echo off
rem La main dans une fenetre : boutons de gestes et une reglette par doigt (servos SCS0009, carte de la main en 5-6 V). FD ferme.
rem Chaque doigt doit d abord avoir appris sa course avec tester_doigt.bat (b puis e). Pour voir sans materiel : controle_main.bat --essai
cd /d "%~dp0"
..\bras\.venv\Scripts\python controle_main.py %*
pause
