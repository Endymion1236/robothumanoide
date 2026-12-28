@echo off
rem Calin ROBOT D ACCUEIL : ouvre la borne du site du club en plein ecran, voix immediate, planning et tarifs. Il faut internet.
rem La premiere fois : se connecter avec le compte de la borne, puis autoriser le micro. Pour quitter : Alt + F4.
set "NAV=%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe"
if not exist "%NAV%" set "NAV=%ProgramFiles%\Microsoft\Edge\Application\msedge.exe"
if not exist "%NAV%" (
  echo Microsoft Edge est introuvable. Ouvre cette page dans ton navigateur : https://www.centreequestreagon.com/borne
  pause
  exit /b 1
)
start "" "%NAV%" --user-data-dir="C:\projet robot\calin_donnees\navigateur_accueil" --no-first-run --start-fullscreen --app="https://www.centreequestreagon.com/borne%~1"
