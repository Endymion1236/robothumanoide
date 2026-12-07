@echo off
rem BRAS 2 (servos 11 a 16) : position des 4 marqueurs par rapport au socle du bras 2 (regle, en mm). Rien ne bouge.
rem Le bras 1 doit etre HORS TENSION. FERMER FD et la fenetre de controle AVANT.
cd /d "%~dp0"
.venv\Scripts\python -c "import cv2" 2>nul || (echo Installation de la vision, une seule fois... & .venv\Scripts\python -m pip install opencv-python)
.venv\Scripts\python bras2.py table
pause
