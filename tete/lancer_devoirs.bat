@echo off
rem Calin aide aux devoirs (Ambre et Eliot). Le visage s affiche sur la TABLETTE du robot : ouvrir sur la tablette l adresse ecrite dans cette fenetre.
rem Montrer son cahier a la camera et dire "regarde". Dire "c'est fini" ou "au revoir" pour arreter.
rem Options : --sur-pc (visage sur le PC), --sans-camera, --clavier, --ecoute whisper (la voix reste sur le PC), --precis (plus sur, plus lent)
cd /d "%~dp0"
set HF_HUB_DISABLE_SYMLINKS_WARNING=1
set HF_HUB_VERBOSITY=error
set PYTHONWARNINGS=ignore
.venv\Scripts\python devoirs.py --voix-rapide %*
pause
