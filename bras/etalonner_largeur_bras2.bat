@echo off
rem BRAS 2 (servos 11 a 16) : etalonner la largeur lue par la pince V5 (rond de 40 mm, rond de 28 mm). Le bras ne bouge pas.
rem Le bras 1 doit etre HORS TENSION. FERMER FD et la fenetre de controle AVANT.
cd /d "%~dp0"
.venv\Scripts\python bras2.py largeur
pause
