@echo off
rem Pierre-feuille-ciseaux contre la main de Calin. Carte de la main en USB et en 5-6 V, FD ferme. La camera regarde la table.
rem Sans materiel : chifoumi.bat --essai     Sans camera : --sans-camera     Autre camera : --camera 0     Carte : --port COM5
cd /d "%~dp0"
if exist ..\tete\.venv\Scripts\python.exe (
  ..\tete\.venv\Scripts\python -c "import serial, cv2" 2>nul || ..\tete\.venv\Scripts\python -m pip install pyserial opencv-python
  ..\tete\.venv\Scripts\python chifoumi.py %*
) else (
  ..\bras\.venv\Scripts\python chifoumi.py --muet %*
)
pause
