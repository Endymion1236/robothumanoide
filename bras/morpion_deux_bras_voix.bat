@echo off
rem AVEC LA VOIX : micro du PC. Dis "nouvelle partie", "je joue en case 5", "j ai joue", "stop", ou parle a Calin. Autre micro : --micro N
rem MORPION A DEUX BRAS, programme du BRAS 2 (camera, partie, choix du bras) : lancer bras1_assistant.bat AVANT.
rem Reglages du bras 2 dans mes_reglages_bras2.txt (PLATEAU_X=225, PLATEAU_Y=230). Niveau : morpion_deux_bras.bat --niveau facile
cd /d "%~dp0"
if exist ..\tete\.venv\Scripts\python.exe (
  ..\tete\.venv\Scripts\python -c "import serial, cv2" 2>nul || (echo Installation des servos et de la vision dans la tete, une seule fois... & ..\tete\.venv\Scripts\python -m pip install pyserial opencv-python)
  ..\tete\.venv\Scripts\python bras2.py morpion2 --camera 1 --reglages --voix %*
) else (
  .venv\Scripts\python bras2.py morpion2 --camera 1 --reglages --muet --clavier %*
)
pause
