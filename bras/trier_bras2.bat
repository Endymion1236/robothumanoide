@echo off
rem BRAS 2 (servos 11 a 16) : tri des objets, reglages dans mes_reglages_bras2.txt. Autre webcam : --camera 0
rem Le bras 1 doit etre HORS TENSION. FERMER FD et la fenetre de controle AVANT.
cd /d "%~dp0"
.venv\Scripts\python -c "import cv2" 2>nul || (echo Installation de la vision, une seule fois... & .venv\Scripts\python -m pip install opencv-python)
.venv\Scripts\python bras2.py trier --camera 1 --reglages %*
pause
