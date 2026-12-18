@echo off
rem AVEC LA VOIX : micro du PC. Dis "nouvelle partie", "je joue en case 5", "j ai joue", "stop", ou parle a Calin. Autre micro : --micro N
rem BRAS 2 (servos 11 a 16) : morpion, reglages dans mes_reglages_bras2.txt. Niveau : morpion_bras2.bat --niveau facile (ou normal, imbattable)
rem Le bras 1 doit etre HORS TENSION. FERMER FD et la fenetre de controle AVANT.
cd /d "%~dp0"
if exist ..\tete\.venv\Scripts\python.exe (
  ..\tete\.venv\Scripts\python -c "import serial, cv2" 2>nul || (echo Installation des servos et de la vision dans la tete, une seule fois... & ..\tete\.venv\Scripts\python -m pip install pyserial opencv-python)
  ..\tete\.venv\Scripts\python bras2.py morpion --camera 1 --reglages --voix %*
) else (
  .venv\Scripts\python bras2.py morpion --camera 1 --reglages --muet --clavier %*
)
pause
