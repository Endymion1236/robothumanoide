@echo off
rem La main dans une fenetre : boutons de gestes et une reglette par doigt (servos SCS0009, carte de la main en 5-6 V). FD ferme.
rem A droite de la fenetre : regler chaque doigt (tendre, plier, plier 5 degres de plus, reapprendre la course) sans rien debrancher. Pour voir sans materiel : controle_main.bat --essai
cd /d "%~dp0"
..\bras\.venv\Scripts\python controle_main.py %*
pause
