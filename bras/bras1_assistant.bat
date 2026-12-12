@echo off
rem MORPION A DEUX BRAS, programme du BRAS 1 (sans camera) : a lancer EN PREMIER, puis morpion_deux_bras.bat.
rem 12 V et USB des DEUX cartes branches. FD et les autres programmes des bras fermes. La carte du bras 1 est trouvee toute seule (servo n 1).
cd /d "%~dp0"
if exist ..\tete\.venv\Scripts\python.exe (
  ..\tete\.venv\Scripts\python bras1_assistant.py %*
) else (
  .venv\Scripts\python bras1_assistant.py %*
)
pause
