@echo off
rem Calin EN 3D : son visage s ouvre dans le navigateur. Parler au micro, il repond avec la voix ElevenLabs. Il renseigne sur le club (tarifs, planning, messages, tableau du jour) si le compte de la borne est dans le fichier des cles. Dire "au revoir" ou Ctrl + C pour arreter.
rem Options a ajouter apres parler.py : --clavier (taper au lieu de parler), --voix-pc (voix gratuite de Windows), --micro N, --ia sonnet ou --ia opus (IA plus puissante, plus lente)
cd /d "%~dp0"
set HF_HUB_DISABLE_SYMLINKS_WARNING=1
set HF_HUB_VERBOSITY=error
set PYTHONWARNINGS=ignore
.venv\Scripts\python parler.py --visage --voix-rapide --ia haiku %*
pause
