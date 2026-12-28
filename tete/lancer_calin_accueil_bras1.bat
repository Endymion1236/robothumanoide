@echo off
rem Calin ROBOT D ACCUEIL avec les gestes du BRAS 1 : la borne en plein ecran + une fenetre noire qui commande le bras.
rem L autre bras HORS TENSION. Dans la fenetre noire : A = autoriser 10 minutes, B = bloquer, ESPACE = ARRET, Q = quitter.
start "Calin - gestes du bras 1" cmd /k "cd /d "%~dp0..\bras" && .venv\Scripts\python gestes_accueil.py bras1"
call "%~dp0lancer_calin_accueil.bat" ?robot=1
