# Câlin 3D, version 2 — cahier des charges pour la session Blender

Destiné à la session Claude Code qui pilote Blender sur le PC de Nicolas.
Demande de Nicolas (28/12/2026) : **refaire le personnage**, plus vivant, pour qu'il
serve de visage au robot (tablette 8 pouces sur le cou) ET à la borne du club.

## Point de départ : la version 1

Fichier `public/borne/calin.glb` du dépôt du club (`centre-equestre-agon`, mis en ligne
le 29/11/2026). Lu le 28/12/2026 :

- tête + cou de poney alezan, crinière, étoile en tête ; 19 815 triangles, 3 textures
  JPEG (`horse_head_3d_model_*`), 1,9 Mo ;
- squelette de 7 os : `racine`, `cou`, `tete`, `oreille.G/D`, `paupiere.G/D` ;
- une seule forme clé, `bouche` (sur le maillage `Calin`) ;
- 9 animations : `repos`, `ecoute`, `reflexion`, `parle`, `joie`, `clin`, `rire`,
  `desole`, `etonne`.

Rendu des poses : `sortie/calin_v1_poses.png` (repos, profil, parle bouche ouverte,
joie, étonné, désolé, clin d'œil, réflexion).

**Ce qui manque, vu sur ce rendu :**

1. **Les yeux sont peints dans la texture** : ils ne peuvent pas bouger. Câlin ne peut
   donc ni suivre un visage, ni regarder le plateau.
2. **Les expressions se ressemblent** : joie, étonné, repos ne diffèrent que par les
   paupières ; désolé n'est qu'une tête penchée. Pas de sourcils, pas de sourire.
3. **La bouche n'a qu'une forme** (elle s'abaisse) : la parole est peu lisible.

**À garder :** le visage lui-même (c'est Câlin, l'identité du club), ses couleurs,
l'étoile, la crinière, le style « peluche » arrondi.

## Ce que la version 2 ajoute

### 1. Des yeux qui bougent (le plus important)

- Deux **globes oculaires séparés** (sphères aplaties, iris brun et pupille noire, reflet
  blanc peint ou petite sphère), logés dans des orbites creusées à la place des yeux peints.
- Un os par œil : **`oeil.G`** et **`oeil.D`**, pivot au centre du globe. Le programme
  les tournera lui-même (gauche-droite ±30°, haut-bas ±20°) : **aucune animation ne doit
  les tourner**, sauf `reflexion` (regard en l'air) et `desole` (regard en bas), que le
  programme laisse finir.
- Les paupières (`paupiere.G/D`) doivent couvrir le globe dans toutes ses positions
  (pas de trou ni de globe qui traverse).

### 2. Des formes clés pour le visage

Sur le maillage de la tête (base `Basis` = visage neutre, bouche fermée). Chacune de 0 à 1,
**combinables entre elles** (le programme en mélange plusieurs) :

| Forme clé | Effet à 1 |
|---|---|
| `bouche` | **Garder** : mâchoire grande ouverte (la borne s'en sert déjà) |
| `bouche_O` | Lèvres arrondies en « o » |
| `bouche_M` | Lèvres serrées (m, b, p) |
| `sourire` | Coins de la bouche relevés, joues un peu gonflées |
| `triste` | Coins de la bouche abaissés |
| `sourcils_haut` | Sourcils (ou bourrelets au-dessus des yeux) levés : surprise |
| `sourcils_bas` | Sourcils froncés : concentration |
| `sourcils_triste` | Intérieur des sourcils levé : peine |
| `naseaux` | Naseaux qui s'ouvrent (respiration, souffle) |

Il n'y a pas de sourcils sur la version 1 : les ajouter discrets, en relief ou en
couleur un peu plus foncée, dans le style du modèle.

### 3. Des expressions bien distinctes

Mêmes noms qu'aujourd'hui (la borne les connaît déjà). Chacune doit se reconnaître
**sans le son, à 2 m** :

| Animation | Une fois / boucle | Ce qu'on doit voir |
|---|---|---|
| `repos` | boucle 4-6 s | respiration, clignement, oreilles qui bougent un peu |
| `ecoute` | boucle | oreilles dressées vers l'avant, tête penchée, sourcils un peu levés |
| `reflexion` | boucle | regard en l'air sur le côté, sourcils bas, une oreille qui pivote |
| `parle` | boucle | hochements légers ; **ni bouche ni yeux animés** (le programme s'en charge) |
| `joie` | une fois, 1,5 s | grand sourire, yeux plissés, oreilles en avant, petit saut de tête |
| `rire` | une fois, 1,5 s | bouche ouverte + sourire, tête qui secoue, yeux fermés |
| `etonne` | une fois, 1,2 s | sourcils hauts, yeux grands ouverts, bouche en « o », oreilles droites |
| `desole` | une fois, 2 s | sourcils tristes, coins de bouche bas, oreilles tombantes, tête basse |
| `clin` | une fois, 1 s | clin d'œil avec un demi-sourire |
| `boude` (nouvelle) | une fois, 2 s | quand il perd : oreilles en arrière, moue, regard de côté |
| `content_de_lui` (nouvelle) | une fois, 2 s | quand il gagne : tête haute, sourire en coin, un clin d'œil |
| `dodo` (nouvelle) | boucle | yeux fermés, respiration lente, oreilles relâchées (robot en veille) |

### 4. Cadrage pour la tablette

- La tablette (8 à 8,8 pouces, posée en **paysage**, format ≈ 16/10) montre la **tête
  seule**, sans le cou : inclure une caméra nommée **`camera_tablette`**, de face, tête
  qui remplit 85 % de la hauteur.
- Garder la caméra (ou le cadrage automatique) de la borne pour le personnage entier.

## Contraintes (inchangées, celles de la borne)

| Contrainte | Limite |
|---|---|
| Fichier | **≤ 10 Mo** (viser 3 à 5 Mo) |
| Triangles | **≤ 60 000** au total (globes compris) |
| Textures | 2048 px au plus, JPEG ou PNG |
| Compression | **Pas de Draco, Meshopt, KTX2** |
| Orientation | regard vers −Y dans Blender (vue de face, pavé 1), transformations appliquées |
| Export | glTF Binary, Shape Keys cochées, Animation en mode *Actions*, caméras cochées |

## Où déposer le fichier

- **Pour l'essai : `visage-tablette/calin_v2.glb` dans ce dépôt** (`robothumanoide`).
- **Ne PAS remplacer `public/borne/calin.glb` du club** avant que Nicolas l'ait validé :
  la borne affiche ce fichier dès qu'il est en ligne. La v2 reste lisible par la borne
  telle qu'elle est (mêmes noms, `bouche` gardée ; les nouveautés y sont ignorées).

## Vérifier avant de dire « fini »

1. Rendre une planche de toutes les animations (au milieu de chacune) et des formes clés
   une par une à 1, de face, et la montrer à Nicolas.
2. Tourner `oeil.G/D` aux quatre extrêmes : paupières qui couvrent, rien qui traverse.
3. Mélanger `bouche` 1 + `sourire` 1 + `sourcils_haut` 1 : pas de déchirure du maillage.
4. Compter triangles et poids du fichier.

## Après (pas dans ce cahier)

La page plein écran de la tablette, commandée par les programmes du robot (états,
regard qui suit le visage vu par la webcam, bouche au rythme de la voix), sera écrite dans
ce dossier une fois le fichier v2 validé.
