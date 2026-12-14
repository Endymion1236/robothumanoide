# Tête de Câlin : un poney palomino (idée du 16/11/2026)

Aperçu de la forme : `sortie/apercu_tete_poney.png` (`python apercu_tete_poney.py`). **Maquette en formes simples,
rien n'est encore dessiné en pièces.**

## Le principe
- **Crâne imprimé** léger en forme de tête de poney (≈ 23 cm du chignon au bout du nez, proportionné au bras de 35 cm),
  qui porte tout et se fixe sur le cou.
- **Habillage en tissu** doux (robe palomino dorée, crinière et toupet crème, liste blanche), à enfiler, cousu sur
  mesure par une couturière d'après la forme du crâne ; retirable pour le lavage et l'accès à l'électronique.
- **Yeux lumineux** : anneaux de LED derrière deux dômes translucides qui traversent le tissu ; animations selon
  l'humeur (écoute, réflexion, parole, repos).
- **Oreilles mobiles** : 2 MG90S. Dressées en avant quand il écoute, l'une qui pivote vers un bruit, détendues au
  repos. **Jamais plaquées en arrière** (méfiance, colère : à éviter devant les enfants).
- **Caméra** au milieu du front (dans la liste), **micro** sous le menton, **haut-parleur** dans la tête.
- **Cou** : les 2 STS3215 de rechange (tourner, hocher) ; tête de 400 à 500 g.
- Plus tard, en option : mâchoire qui s'ouvre un peu quand il parle (un petit servo de plus).

## Choix du 16/11/2026 (Nicolas : « fais comme tu le sens »)
- **Style peluche** plutôt que réaliste : front bombé, nez plus court et rond. Plus rassurant pour les enfants, plus
  facile à habiller, et la tête est plus compacte (moins lourde au bout du cou).
- **Grands yeux tournés de 35° vers l'avant** (au lieu des côtés comme un vrai poney) : Câlin a l'air de regarder
  la personne en face.

## Matériel envisagé (à confirmer avec ce que Nicolas a déjà)
| Quoi | Proposition | Pourquoi |
|---|---|---|
| Caméra | **Logitech C270** (720p, **micro intégré** : le micro de la tête est réglé), déjà utilisée par `tete/` | mesurée le 16/11/2026, voir plus bas |
| Yeux | 2 anneaux de LED adressables WS2812B, 12 ou 16 LED (Ø ext. 37 ou 44 mm), derrière un dôme imprimé en blanc translucide | couleurs et animations par programme |
| Oreilles | 2 MG90S (du premier projet de main) | légers, assez forts pour des oreilles creuses |
| Pilotage yeux + oreilles | l'ESP32 déjà en stock, relié au PC en USB | le PC reste le cerveau (vision, voix, IA) |
| Haut-parleur, micro | pour commencer, ceux déjà branchés au PC ; plus tard un haut-parleur 40 mm 3 W + petit ampli, et un micro USB dans la tête | rien à acheter tout de suite |
| Cou | les 2 STS3215 de rechange (n° 7 tourner, n° 8 hocher, sur le bus des servos) | même carte, mêmes sécurités |

## Mesures de la caméra (Logitech C270, sans son pied, 16/11/2026)
- Face avant : **70,5 × 31** mm ; épaisseur **18,1** mm ; l'arrière est bombé et se rétrécit jusqu'à **26,1** mm.
- Objectif : rond noir **Ø 12**, centre à **17,3 mm du bord gauche** (pas au milieu) ; trous du micro à côté.
- Logement prévu : poche rectangulaire 71,5 × 32 × 19 (0,5 mm de jeu), couchée derrière le front ; l'objectif et le micro
  passent par une ouverture dans la liste blanche du tissu.

## Ce que le cou permettra
Tourner la tête vers la personne qui parle ou un visage reconnu, faire oui / non, regarder l'objet que le bras va saisir.

## Prochaines étapes
1. Valider la forme générale (cet aperçu).
2. Choisir caméra, anneaux de LED, haut-parleur, micro (mesures exactes avant de dessiner).
3. Dessiner le crâne en deux coques (dessus, dessous) avec les supports intérieurs, le cou et les oreilles.
4. Patron de l'habillage pour la couturière, tiré de la forme du crâne.

## Crâne V1 (14/12/2026) : PROTOTYPE, jamais imprimé

Dessiné d'après la maquette `sortie/apercu_implantation.png`, validée par Nicolas. Générateur : `generer_crane.py`
(contrôles dans `sortie/verification_crane.json`), aperçu : `sortie/apercu_crane.png` (`apercu_crane.py`).

| Fichier | Nombre | Rôle | Impression |
|---|---|---|---|
| `tete_coque.stl` | 1 | la boîte du crâne, 160 × 120 × 150, ouverte à l'arrière | **la face sur le plateau**, sans support |
| `tete_dos.stl` | 1 | cadre arrière, grande fenêtre d'accès, encoche des câbles | à plat |
| `tete_oeil_coupelle.stl` | 2 | porte un anneau de LED, glissée par l'intérieur dans le trou d'œil | le fond sur le plateau |
| `tete_oeil_pupille.stl` | 2 | disque (en noir) qui serre l'anneau par son bord intérieur | à plat |
| `tete_bride_webcam.stl` | 1 | cadre vissé derrière la webcam (2 vis M3 × 25), le câble passe entre ses deux lisses | les lisses sur le plateau |

Visserie : 4 vis M3 × 10 (crâne sur le plateau de tête du cou, serrées par 4 trous de clé dans le toit), 8 inserts M3
(4 pour le dos, 4 pour le futur support de webcam), 4 vis M3 × 8 (dos), 6 vis M3 × 10 + 6 écrous frein (yeux),
4 vis Ø 1,6 des sachets des MF90 (2 par servo d'oreille).

Vérifié par le calcul : trous du fond en face des inserts du plateau de tête, micro-servos d'oreille qui descendent par le
toit et dont les pattes portent, anneau dans sa coupelle, coupelle dans son trou, volume de la webcam libre, aucun contact
avec le cou de −40 à +40°, pas de porte-à-faux hors de petits ponts.

**Pas encore dessinés** (il manque des mesures) : le museau et la mâchoire, le support de l'ESP32 (carte jamais mesurée), les oreilles, les dômes des yeux.

**Non vérifié, à contrôler à l'essai** : épaisseur du circuit de l'anneau de LED et place exacte des LED sur la couronne (la
pupille recouvre le bord intérieur de 0,65 mm : elle peut toucher le coin des LED) ; tête des vis Ø 1,6 des servos.

Webcam : montée TÊTE EN BAS (pince au-dessus du corps, 48 mm de profondeur mesurés), corps plaqué autour de la fenêtre par la
bride ; l'arrière du corps est supposé plat sur ± 10 mm autour du milieu (vu sur photo, pas mesuré) : mousse à prévoir sinon.

Poids : 286 g de pièces imprimées (calcul, plein) + webcam 88 g + 4 servos 48 g = 422 g, avant museau, oreilles, LED, ESP32,
câbles et tissu. Le cou était calculé pour 500 g (14 % du couple) : la tête complète dépassera sans doute 500 g.

## Museau, mâchoire et oreilles (14/12/2026) : PROTOTYPES, jamais imprimés

`python generer_museau_oreilles.py` (contrôles par le calcul, puis les STL) ; aperçu : `python apercu_museau_oreilles.py` → `sortie/apercu_museau_oreilles.png`.

| Pièce | Nombre | Impression (sans support) | Rôle |
|---|---|---|---|
| `tete_museau.stl` | 1 | debout, la face qui touche le crâne sur le plateau | museau « cheval » de 123 mm : nez qui se resserre, chanfrein qui monte entre les yeux, 2 naseaux ; coque de 1,6 mm ; porte le micro-servo de la mâchoire sur une cloison |
| `tete_machoire.stl` | 1 | sur son fond | deux joues ; la droite se visse sur la croix du servo, la gauche tourne sur une vis M3 |
| `tete_oreille.stl` | 2 | sur son disque | se visse sur la croix du micro-servo d'oreille |

Visserie : 3 inserts M3 dans la face du crâne + 3 vis M3 × 8 ; 2 vis Ø 1,6 du sachet (servo sur la cloison) ; 2 vis Ø 1,6 (joue sur la croix) ;
1 vis M3 × 12 + écrou frein (pivot) ; 2 vis Ø 1,6 par oreille.

Contrôlé par le calcul : vis du museau en face des inserts de la coque, passage du câble, entrée du servo par le flanc droit du museau,
mâchoire libre de 0 à 22° (butée conseillée : 20°, le menton descend de 30 mm), tête qui hoche de −40 à +40° bouche ouverte sans toucher le cou, oreilles libres sur un tour, rien devant les yeux.

Forme refaite le 14/12/2026 à la demande de Nicolas (« quelque chose qui ressemble à un cheval ») ; le crâne, lui, reste une boîte.
Non mesuré : le champ de la webcam (le bout du nez peut entrer en bas de l'image).

**Non mesuré, contourné par des fentes** : largeur des bras de la croix du MF90 (7 mm supposés au plus), place de ses trous, tête des vis Ø 1,6.
La coque a changé avec ce museau (3 inserts au lieu de 4 trous) : imprimer la `tete_coque.stl` de cette date.
Reste à dessiner : support de la carte ESP32 (77,2 × 62,7 × 19,1 mm ; ses 4 trous ne sont pas mesurés), dômes des yeux.

## Crâne « cheval » (14/12/2026) : PROTOTYPE, jamais imprimé

Choix de Nicolas : webcam DEBOUT, carte ESP32 au pied du cou (pas dans la tête), yeux tournés vers l'avant.
Générateur : `generer_crane_cheval.py` ; aperçu : `sortie/apercu_tete_cheval.png` (`apercu_tete_cheval.py`).

| Fichier | Nombre | Ce que c'est |
|---|---|---|
| `tete_crane_cheval.stl` | 1 | coque arrondie 156 × 120 × 150 mm ; s'imprime la FACE sur le plateau, sans support |
| `tete_dos_cheval.stl` | 1 | couvercle arrière, 4 vis M3 × 8 |
| `tete_bride_webcam_debout.stl` | 2 | barrettes qui plaquent la webcam debout contre la face, 2 vis M3 × 25 chacune |

Museau, mâchoire, oreilles, coupelles et pupilles des yeux : fichiers inchangés. L'ancien crâne en boîte (`tete_coque.stl`,
`tete_dos.stl`, `tete_bride_webcam.stl`) ne sert plus si cette forme est retenue.
Les yeux sont sur deux pans coupés à 45° (c'est la pente maximale sans support) ; centres à 111 mm l'un de l'autre.
Non vérifié : ce que voit la webcam par sa fente de 22 mm (image tournée d'un quart de tour, à redresser dans le programme) ;
le micro du bas de la webcam est caché derrière la face.
