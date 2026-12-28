# Câlin 3D v2 : où on en est (résumé pour la prochaine session Claude)

Écrit le 28/12/2026 par la session cloud qui a fabriqué la v2. À lire avant de toucher à `visage-tablette/`.
Nicolas débute en électronique et en programmation : réponses en français, simples, pas à pas.

## L'idée

La tête du robot pourrait être une **tablette** (8 pouces, paysage) posée sur le plateau de tête du cou. Le cou garde
« tourner » et « hocher ». La tablette affiche le visage animé de Câlin, reçu du PC par Wi-Fi. La webcam UGREEN est posée dessus
pour suivre les gens. L'idée n'est pas encore décidée et aucune tablette n'est achetée. Le conseil donné est la Lenovo Legion
Tab Gen 3 8,8" si la 3D saccade sur une tablette d'entrée de gamme (Galaxy Tab A11). Voir le paragraphe « Tête = TABLETTE ? »
de `CLAUDE.md`.

## Ce qui est fait

- **`calin_v2.glb`** : prototype **validé tel quel par Nicolas** le 28/12/2026.
  - 2,8 Mo, 22 729 triangles, sans compression (ni Draco, ni Meshopt, ni KTX2).
  - Il part de la v1 du club, copiée dans `source/calin_v1.glb`.
  - Cahier des charges : `CAHIER-CALIN-3D-V2.md`.
- **Yeux mobiles.**
  - L'œil peint de la v1 est découpé ; un globe texturé (blanc, iris, pupille, reflets) est logé derrière le trou.
  - Os `oeil.G` / `oeil.D` au centre des globes, pris en charge par l'os `tete`.
  - Le programme les tourne de ±30° à l'horizontale et ±20° à la verticale.
  - Dans three.js, le chargeur enlève les points : les os s'appellent `oeilG` et `oeilD`.
- **Paupières.** Ce sont celles de la v1 (os `paupiere.G/D`) : échelle Y à 0,03 = ouvertes, à 1 = fermées.
  - Attention : le squelette au repos a les paupières FERMÉES. Il faut toujours jouer une animation.
  - Elles sont agrandies (`agrandir_paupieres`) pour couvrir le nouveau globe. C'était la cause d'un clignotement blanc vu
    par Nicolas sur « réflexion ». Corrigé sur rendu ; Nicolas ne l'a pas encore revérifié.
- **Formes clés de la tête (maillage `Calin`)**, toutes mélangeables :
  - `bouche` : celle de la v1, pilotée par l'amplitude de la voix ;
  - `bouche_O`, `bouche_M`, `sourire`, `triste`, `sourcils_haut`, `sourcils_bas`, `sourcils_triste`, `naseaux`.
  - Des sourcils foncés en relief font partie du maillage de la tête et suivent ces formes.
- **12 animations, à 24 images/s comme la v1.**
  - En boucle : `repos`, `ecoute`, `reflexion`, `parle`, `dodo`.
  - Une fois : `joie`, `rire`, `etonne`, `desole`, `clin`, `boude`, `content_de_lui`.
  - Aucune n'anime `bouche` : la page la règle à chaque image d'après la voix (comme `BorneVisage3D.tsx` du site du club).
  - Seules `reflexion` et `desole` tournent les yeux.
- **Caméra `camera_tablette`** : de face, 16/10, tête entière.
- **Défauts connus, acceptés par Nicolas** :
  - regard un peu « endormi » ;
  - sourire et tristesse discrets vus de face ;
  - liseré blanc du globe quand l'œil tourne à fond ;
  - paupière ouverte = fine visière visible au-dessus de l'œil (déjà là sur la v1).

## Fichiers

| Fichier | Rôle |
|---|---|
| `fabriquer_calin_v2.py` | Refait `calin_v2.glb` depuis `source/calin_v1.glb` (Blender 5.3 en module Python : `pip install bpy numpy`, puis `python fabriquer_calin_v2.py`) |
| `calin_yeux.py` | Découpe des yeux, globes, os des yeux, texture de l'œil, agrandissement des paupières |
| `calin_visage.py` | Formes clés du visage et sourcils en relief |
| `planche_calin_v2.js` + `.html` | Planche de contrôle `sortie/calin_v2_poses.png`, rendue par three.js 0.170 (`THREE_DIR=<paquet three> node planche_calin_v2.js`, Playwright requis) |
| `essai/index.html` | Page d'essai (voir plus bas) ; elle charge `calin_v2.glb` posé à côté d'elle (copie ignorée par git) |
| `sortie/calin_v1_poses.png` | Les poses de la v1, pour comparer |

## Page d'essai

Une copie est sur claude.ai (privée, au nom de Nicolas : « Essai de Câlin v2 »).

**Ce qu'on peut y faire :**
- un bouton par animation ;
- une voix simulée ;
- **un fichier son** (MP3 ElevenLabs ou autre) : la bouche suit le volume, mesuré par un `AnalyserNode` ;
- les yeux qui suivent le doigt ou la souris ;
- des curseurs d'expressions qui s'ajoutent à l'animation en cours.

**Essayée par Nicolas sur son PC : « fluide ».** Pas encore essayée sur une tablette.

**Lancer la page en local** (elle a besoin d'un petit serveur web) :
1. Copier `calin_v2.glb` dans `essai/`.
2. Lancer `python -m http.server` dans `essai/`.
3. Ouvrir `http://localhost:8000`.

## Fait ensuite sur le PC (28/12/2026)

Conversation avec le visage sur le PC : `tete/lancer_calin_visage.bat` (`tete/visage.py` + `visage.html`), voix `eleven_v4`. Voir la fin de
`CLAUDE.md`. La liaison PC → page (« server-sent events ») existe donc ; restent la tablette, le son sur la tablette et le regard.

## Ce qui n'est PAS fait (piste, rien de décidé)

- Le programme de la tablette pour le robot :
  - la page du visage servie par le PC ;
  - une liaison (WebSocket, par exemple) qui reçoit « animation », « expressions », « regard (x, y) » et la voix.
- La voix : le PC fabrique la voix ElevenLabs (la clé reste sur le PC, jamais dans le dépôt) et l'envoie à la tablette, qui la
  joue et en tire l'ouverture de bouche. Nicolas a demandé « ElevenLabs v4 » : n'importe quel modèle convient au visage, mais
  le nom exact n'a pas été vérifié.
- Le regard qui suit une personne vue par la webcam (`camera/` du dépôt) : il reste à envoyer sa position à la tablette.
- `public/borne/calin.glb` du site du club n'est **pas** remplacé, et ne doit l'être que sur demande de Nicolas. La borne
  prendrait alors la caméra `camera_tablette` (16/10), pas prévue pour son écran.

## Pièges rencontrés

- Une forme clé modifiée dans Blender n'a d'effet qu'après `bpy.context.view_layer.update()`.
- Ne pas changer les images/s de la scène après l'import de la v1 : les durées des animations changent.
- L'export glTF réunit dans une même animation les os et les formes clés d'une action qui a deux « slots » (Blender 5).
- Dans la page, remettre les os des yeux à leur position de repos AVANT `mixer.update()`, puis appliquer le regard : sinon les
  rotations s'additionnent d'une image à l'autre.
