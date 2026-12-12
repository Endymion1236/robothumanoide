@echo off
rem BRAS 1 : garde une copie datee des reglages et de la visee qui marchent (dossier bras\references). Rien ne bouge.
cd /d "%~dp0"
if exist ..\tete\.venv\Scripts\python.exe (..\tete\.venv\Scripts\python garder_reference.py --bras 1 %*) else (.venv\Scripts\python garder_reference.py --bras 1 %*)
pause
