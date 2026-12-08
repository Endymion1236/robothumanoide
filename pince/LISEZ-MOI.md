# Pince à mâchoires parallèles (V3)

## Grande pince à engrenages V5, bras 2 (06/12/2026) — PROTOTYPE, rien d'imprimé

Demande de Nicolas : une grande pince à engrenages pour le bras 2, **dans le même esprit que la pince « échecs »**, pour la
comparer à la V4 du bras 1 (mâchoire fixe). Ici **les deux mâchoires bougent** : l'objet reste au milieu, sur l'axe du bras.
Fichiers : `generer_pince_v5.py`, `sortie/pince_v5_*.stl`, `sortie/apercu_pince_v5.png`, `sortie/verification_pince_v5.json`.

On garde : **`poignet_base_pince.stl`** (base sur le servo de rotation n° 15), la **bride** (`pince_bride.stl`), le servo de la pince
(STS3215 n° 14) debout dans la base, comme la V4. Les poteaux des anciens bras libres portent maintenant la plaque du dessus.

| Défaut de la V3 | V5 |
|---|---|
| engrenages qui montent / descendent, dents qui sautent | engrenages entre le palonnier / le poteau en dessous et une **plaque du dessus** (0,5 mm de jeu) |
| B qui bascule sur son unique roulement | **deux 623 dans B**, sur une vis M3 × 20 fixe tenue en bas par le poteau, en haut par la plaque ; A tenu par le servo et un 623 dans la plaque |
| bras libres qui sortent | **plus de bras libres** : chaque doigt est d'une pièce avec son engrenage |
| petites dents | **module 2, 15 dents**, 10 mm de large |

Les doigts pivotent : les mâchoires (mêmes que la V3/V4 : arc de rayon 45, 40 mm de long, bas à −20) restent parallèles pour
72 mm et penchent de −12° (pion de 28) à +10° (gobelet de 90). Leur milieu est **au même endroit que la V4** : la géométrie
du bras ne change pas, seule la mâchoire fixe disparaît (`--machoire-fixe 0` pour ce bras).

**À imprimer (PETG)** :

| Fichier | Nombre | Position | Support |
|---|---|---|---|
| **`pince_v5_engrenage_a_m3.stl`** (≈ 26 g) — vis M3 (07/12/2026) ; l'ancien `pince_v5_engrenage_a.stl` (trous M2,5) est retiré | 1 | telle quelle (dessus de l'engrenage sur le plateau) | non |
| `pince_v5_engrenage_b.stl` (≈ 26 g) | 1 | telle quelle | non |
| `pince_v5_plaque_haut.stl` (≈ 21 g) | 1 | telle quelle | non |
| **`pince_v5_machoire_inserts.stl`** (≈ 26 g) — corrigée le 08/12/2026 : l'ancienne `pince_v5_machoire.stl` était dessinée à l'envers et n'avait PAS ses trous d'insert ; on la reconnaît à ses 2 trous Ø 4 sur un petit côté et à son dos plat | **2** (les deux sont identiques, l'une retournée) | couchée sur le dos (face plate sur le plateau), creux vers le haut | non |
| `pince_v5_entretoise.stl` (petit tube Ø 5 × 2,5) | 1 (en faire 2, c'est petit) | debout | non |
| `poignet_base_pince_m3.stl` (trous de 3,4 pour les vis M3 fournies ; l'ancienne `poignet_base_pince.stl` avait des trous de 2,9), `pince_bride.stl` | 1 chacun | comme pour la V4 | voir leur fiche |

On reconnaît A à ses 4 trous de vis autour du centre ; B a un grand trou au centre (deux roulements).

**Visserie** : 4 × **M3 × 8** (A sur le palonnier : ses trous sont filetés en M3, constaté par Nicolas le 07/12/2026) ; 4 × **M3 de 5,3 mm** (vis fournies avec les servos, PAS plus longues) pour la base sur le servo de rotation ; 1 × M3 × 10 (axe de A) ; 1 × M3 × 20 + 1 rondelle M3 (axe de B) ; 2 × M3 × 10
(plaque sur les poteaux) ; 4 × M3 × 16 (mâchoires) ; bride comme la V4 ; inserts M3 longs : 1 dans A, 2 par mâchoire ;
**3 roulements 623**.

**Plan de montage illustré : `sortie/plan_montage_pince_v5.pdf`** (pièces + 8 étapes, `python plan_montage_v5.py`).

**Montage (ordre)** : inserts → base sur le servo de rotation → servo n° 14 (numéroté seul, mis au milieu) + bride → rondelle sur
le poteau de B, B avec ses deux roulements et l'entretoise entre eux → A sur le palonnier, doigts symétriques → roulement dans
la plaque, plaque posée : M3 × 10 dans A, M3 × 20 dans le poteau de B, 2 M3 × 10 sur les poteaux → mâchoires sous les doigts
→ à la main, servo NON alimenté : ça s'ouvre et se ferme sans point dur.

**Vérifié par le calcul** (`python generer_pince_v5.py`) : course de **33° au servo** (−18° à +15° par engrenage) ; 22 mm au creux
fermée (les bouts des mâchoires se touchent), 110 mm ouverte ; 0,33 mm entre les dents sur toute la course ; ≥ 0,5 mm entre les
pièces mobiles et tout le reste ; objets ronds de 28, 36, 53, 70 et 90 mm tenus par les deux mâchoires seulement ; rotation du
poignet de −90° à +90° sans contact ; largeur 82 mm fermée, 136 ouverte ; **≈ 250 g** avec le servo et la base (V4 ≈ 220).
Non vérifié : rigidité, frottement réel, le doigt de B tenu par 2 roulements seulement (à essayer en serrant un gobelet).
**Essai au moteur : `bras\tester_pince_bras2.bat`** (`bras/test_pince_v5.py`, 07/12/2026, servo simulé seulement) : mêmes commandes que
`tester_pince`, mais butées 1866–2230 (16° de chaque côté) et étalonnage à **68 mm** au creux des mâchoires. NE PAS lancer
`tester_pince.bat` sur la V5 : ses butées (68° de course) feraient forcer la pince en bout de course.


## Petite pince à engrenages « échecs », bras 2 (05/12/2026) — PROTOTYPE, rien d'imprimé

Pour le jeu d'échecs « spécial Câlin » (`objets/generer_echecs.py` : col Ø 14 commun à toutes les pièces, têtes Ø 22 au plus).
Demande de Nicolas : **tout fixé, rien qui sort, ni les bras ni les engrenages**. Fichiers : `generer_pince_echecs.py`,
`sortie/pince_echecs_*.stl`, `sortie/apercu_pince_echecs.png`, `sortie/verification_pince_echecs.json`.

Ce qui change par rapport à la V3 :

| Défaut de la V3 | Ici |
|---|---|
| engrenages qui montent / descendent, dents qui sautent | engrenages pris **entre deux plaques** (0,5 mm de jeu de chaque côté), entraxe tenu par les plaques |
| B qui bascule sur son unique roulement | axe de B tenu **des deux côtés** : un 623 dans la plaque du bas, un dans celle du haut, vis M3 × 25 + écrou frein ; A tenu par le servo dessous et un 623 au-dessus |
| bras libres qui sortent | **plus de bras libres** : chaque doigt est d'une seule pièce avec son engrenage |
| petites dents | module 1,5, 16 dents, 10 mm de large |

Les doigts pivotent (ils ne restent pas parallèles) : sur un col toujours de Ø 14 ce n'est pas gênant. Mâchoires à **rainure en V**
(le col se centre des deux côtés) ; la collerette sous le col (Ø 18) empêche la pièce de glisser vers le bas.

**À imprimer (PETG)** :

| Fichier | Position | Support |
|---|---|---|
| `pince_echecs_base.stl` (≈ 48 g) | telle quelle, plancher sur le plateau | **oui, sur le plateau uniquement** : sous la plaque du bas (côté B) et sous le petit col arrière |
| `pince_echecs_plaque_haut.stl` (≈ 17 g) | telle quelle (posée sur sa face du dessus) | non |
| `pince_echecs_engrenage_a.stl` (≈ 8 g) | telle quelle (patin en l'air) | non |
| `pince_echecs_engrenage_b.stl` (≈ 8 g) | telle quelle | non |

On reconnaît A à ses 4 trous de vis autour du centre ; B n'a qu'un trou au centre.

**Visserie** : 8 × M2,5 × 8 (coffret Okeno) ; 1 × M3 × 10 (axe du haut de A) ; 1 × M3 × 25 + 1 écrou frein M3 (axe de B) ;
4 × M3 × 10 (plaque du haut) ; 5 inserts M3 longs (5,7 × Ø 4,6 : 4 poteaux + centre du dessus de A) ; **3 roulements 623**.

**Plan de montage illustré : `sortie/plan_montage_pince_echecs.pdf`** (pièces + 8 étapes, images `sortie/plan_montage_echecs_00.png`
à `_08.png`), refait par `python plan_montage_echecs.py`. Résumé :

**Montage (ordre)** :
1. Inserts : 4 en tête des poteaux, 1 au centre du dessus de l'engrenage A.
2. Servo de rotation du poignet (n° 15) au milieu ; base vissée sur son palonnier par 4 M2,5 × 8, **avant** de mettre le servo
   de la pince (les têtes sont derrière lui).
3. Un 623 enfoncé dans la plaque du bas (logement ouvert vers le haut), deux 623 dans la plaque du haut (par en dessous).
4. Servo de la pince (STS3215, **n° 14, numéroté seul sur la carte, mis au milieu avant**) : câble branché côté poteaux
   (+Y), il descend par le haut dans le berceau, le câble sort par la fente.
5. Engrenage A sur son palonnier (4 M2,5 × 8), doigt dans l'axe ; engrenage B posé à côté, doigts symétriques, vis M3 × 25
   passée par-dessous dans le roulement du bas.
6. Plaque du haut : la vis de B traverse son roulement ; M3 × 10 dans l'insert de A ; écrou frein sur B (serré sans écraser :
   B doit tourner librement) ; 4 M3 × 10 dans les poteaux.
7. À la main, servo NON alimenté : les doigts s'ouvrent et se ferment sans point dur, aucun jeu en hauteur.

**Vérifié par le calcul** (`python generer_pince_echecs.py`) : servo qui descend dans son berceau ; course de −7° à +14° par
engrenage sans contact (0,5 mm des plaques, 1,1 mm du servo, 0,33 mm entre les dents) ; ouverture 36 mm au milieu des
mâchoires, soit **11 mm de marge de visée** de chaque côté d'un col de 14 ; les 6 pièces tenues par les deux mâchoires
et par rien d'autre (≥ 3,9 mm de la partie fixe), et elles entrent entre les mâchoires ouvertes même décalées de 5 mm ;
mâchoires à 94,7 mm du palonnier de rotation ; ≈ 148 g avec le servo.

**À savoir** : les doigts ne touchent jamais les pièces des cases voisines (≥ 10 mm). Mais le **berceau du servo** descend à
41 mm de l'axe : quand on saisit une pièce basse (pion, tour, cavalier) juste à côté d'une **dame ou d'un roi**, il peut
toucher leur tête. Il faudra que le programme tourne le poignet pour que le berceau regarde une case libre ou basse.
Non vérifié : la rigidité, le frottement réel des engrenages imprimés.
Roulements 623 : cotes du catalogue confirmées par Nicolas (05/12/2026). Écrou frein : non mesuré (logement large, sans risque).

## Pince V4, sans engrenages (19/11/2026) — prototype, pas encore imprimée

Les deux engrenages de la V3 se décalent en hauteur et sautent des dents ; l'engrenage B bascule sur son petit roulement ;
les bras libres sortent. La V4 supprime tout cela : **une mâchoire fixe, une mâchoire mobile vissée sur le palonnier**.
Fichiers : `generer_pince_v4.py`, `apercu_pince_v4.py`, `sortie/apercu_pince_v4.png`, `sortie/verification_pince_v4.json`.

**On garde** : la base, la bride, le servo, les **deux mâchoires** (identiques, avec leurs inserts).
**On retire** : engrenages A et B, bras libres, plaques des doigts, roulements 623, bouchons, chapeaux.
**À imprimer (2 pièces, PETG, 100 % de remplissage, à plat, sans support)** : `pince_v4_plaque_mobile.stl` (≈ 14 g),
`pince_v4_plaque_fixe.stl` (≈ 12 g).

| Vis | Où |
|---|---|
| 4 × M2,5 de 5,3 mm (celles du servo) | plaque mobile sur le palonnier, têtes au fond de 4 puits (2,8 mm de plastique, 2,5 mm dans le palonnier) |
| 4 × M3 × 10 | les 2 mâchoires sous leurs plaques (4 mm dans l'insert) |
| 1 × M3 × 16 | plaque fixe sur le poteau de l'ancien engrenage B, tête noyée |
| 1 × M3 × 10 | plaque fixe sur le poteau du bras libre du même côté |

Montage : 1) démonter engrenages, bras libres et plaques des doigts ; dévisser les 2 mâchoires de leurs plaques. 2) Une
mâchoire sous la plaque fixe, creux vers l'intérieur, puis la plaque fixe sur ses 2 poteaux. 3) L'autre mâchoire sous la
plaque mobile, puis la plaque mobile sur le palonnier, là où les trous tombent. 4) Coller le tapis antidérapant de 2 mm sur
les deux creux. 5) `tester_pince.bat`, commande **e**, répondre **4** : régler à la main **58 mm** entre les deux mâchoires
au creux (54 mm avec les tapis), valider. Les butées restent 1663–2433.

Vérifié par le calcul : course de 54° (67,7 permis) ; mâchoires parallèles à 72 mm ; inclinaison de la mâchoire mobile :
−14° à 53 mm, +6° à 80 mm, +14° à 90 mm ; fermée à vide, les bouts se touchent (petits objets pris en pincette) ; aucun
contact avec la base, la bride et le servo sur toute la course ; un verre haut de 53 à 90 mm ne touche que les mâchoires
(bras coudés pour lui laisser la place). L'objet de 72 mm est centré sur l'axe de l'avant-bras ; les autres sont décalés vers
la mâchoire fixe. Non vérifié : la rigidité, la tenue du palonnier seul face au serrage, l'effet de l'inclinaison sur un verre plein.

**V3 (14/11/2026) : sans point mort.** Essai réel de la V2 le 14/11/2026 : en se refermant à vide, un doigt s'est
retourné d'un quart de tour ; à la réouverture la pince s'est coincée et les dents des engrenages ont sauté
(« clac clac »). Cause : en V2, le pivot du bras libre était juste **derrière** celui du bras de l'engrenage.
Vers 20 mm d'écart entre les mâchoires, les deux bras s'alignaient avec le doigt : à ce **point mort**, plus rien
ne tenait le doigt droit. Le contrôle de collision ne pouvait pas le voir : il supposait les doigts toujours parallèles.

Ce qui change :

| | V2 | **V3** |
|---|---|---|
| Pivot du bras libre | 24 mm derrière le pivot de l'engrenage, sur la bride d'un côté | **en diagonale** : 38 mm derrière et 19 mm vers l'extérieur, sur **deux grands poteaux de la base**, appuyés contre le manchon |
| Point mort | à 20 mm d'écart : **dans la course** | à un angle que la pince ne peut pas atteindre (les mâchoires se touchent 20° avant) |
| Bras de levier qui tient le doigt droit | 0 à 21,6 mm (8,4 mm sur un gobelet de 55) | **16,7 à 42,5 mm** (31 mm sur un gobelet de 55) |
| Fond des dents des engrenages | en V : la tête de la dent d'en face passait à **0,03 mm** | plat : **0,33 mm** de place |
| Poteau de l'engrenage B | Ø 12 | **Ø 16**, appuyé contre le mur du servo |
| Bride | portait un pivot | simple barre |
| Programme (`bras/`) | pince coincée : le servo poussait 8 s | **force coupée en 1 s** |

Inchangé : bras de 50 mm, ouverture 14 à 110 mm, mâchoires creusées, butées du servo **1663–2433**, étalonnage à
**81 mm** entre les vis du bout des bras (71 mm au creux des mâchoires), toute la visserie.
Les **bouchons** sont les mêmes pièces qu'en V2. Les **bras libres** sont élargis à 15 mm (14/11/2026) : à 12 mm il ne
restait que 0,95 mm de paroi autour des roulements, et le roulement l'a fendue en entrant. Il y a maintenant 2,45 mm,
et `generer_pince.py` refuse toute paroi de moins de 1,8 mm autour d'un roulement.

À savoir :
- La pince est **plus large** : les bras libres dépassent sur les côtés. Largeur hors tout : 77 mm fermée, 143 mm sur un
  gobelet de 80, 173 mm grande ouverte (la V2 faisait environ 134 mm grande ouverte).
- Masse : environ 98 g de pièces + 55 g de servo = **153 g** (10 g de plus que la V2).
- Le doigt de l'engrenage B a un petit jeu (environ 1 mm de chaque côté au bout du bras) : c'est la place entre les
  dents. Il disparaît dès que la pince serre.
- **Prototype : aucune validation physique de la V3.**

## Vérifications (toutes relancées le 14/11/2026)

**Une seule commande : `python tout_verifier.py`** (il faut `pip install numpy trimesh manifold3d python-fcl pyserial`).

| Programme | Ce qu'il vérifie | Résultat |
|---|---|---|
| `generer_pince.py` | pièces fermées, d'un seul bloc ; aucune collision en 24 positions ; chaque pièce posée à plat pour l'impression ; tournevis des vis du manchon et sortie du câble libres | bon |
| `verifier_cinematique.py` | **le doigt ne peut pas se retourner** : calcule les deux positions possibles du doigt (droit, retourné) et la distance au point mort, butées dépassées de 15° comprises. Refait le calcul sur la V2 : il **trouve bien le défaut** (point mort à 0°, doigt retourné de 89° pince ouverte, comme sur la photo) | V3 bonne, V2 en défaut |
| `verifier_engrenages.py` | place entre les dents sur un pas complet, et avec l'engrenage B décalé de 0,5° | 0,33 mm / 0,21 mm |
| `verifier_jeux.py` | distance la plus courte entre toutes les pièces sur toute la course (39 paires, 14 positions) ; il exige 2 mm entre deux pièces qui ne doivent pas se frôler | rien d'imprévu à moins de 3 mm |
| `verifier_visserie.py` | vis, écrous et rondelles ne touchent rien sur toute la course | bon |
| `test_gobelets.py` | gobelets de 55, 80 et 90 mm : ils ne touchent que les mâchoires (marge derrière : 29,8 / 10,5 / 1,2 mm) | bon |
| `../bras/test_securites.py` | les sécurités du programme sur un faux servo : butées, chaleur, **pince coincée → force coupée en 1 s**, serrage | bon |

Ce que les calculs ne disent pas : la tenue réelle des poteaux (hauts de 52 mm) quand la pince serre, et le
frottement des pièces imprimées. C'est l'essai à la main de l'étape 9 du plan de montage qui le dira.

## Chapeau de l'engrenage B (18/11/2026)

Essai réel avec un verre de 25 cl tenu à 20 % : l'engrenage B monte ou descend par rapport à A, les dents ne se touchent
plus sur toute leur hauteur. B ne tient que sur un roulement 623 de 4 mm : l'effort sur la mâchoire, 20 mm plus bas que
les engrenages, le fait basculer (A, lui, est sur l'arbre du servo). `pince_chapeau_B.stl` : un disque fixe de 20 mm,
serré par la vis du pivot sur la bague intérieure du roulement ; B tourne dessous avec 0,25 mm de jeu et ne peut plus
basculer de plus de ± 0,4 mm aux dents. Vis **M3 × 16** à la place de la M3 × 10, sans rondelle. Imprimé pied en l'air,
100 % de remplissage. Rayon limité à 10 mm par la plaque du doigt, qui passe à 0,8 mm pince fermée. Pas encore essayé.

## Chapeaux des bras libres (18/11/2026)

Les bras libres sortent souvent de leur logement : le roulement est enfoncé par-dessous, et seul le serrage du plastique
retient le bras vers le haut (la tête de vis passe dans le trou de 6,5). `pince_chapeau_bras_libre.stl` **× 4** (un par
roulement, aux deux bouts de chaque bras) : disque de 14 mm serré par la vis sur la bague intérieure, 0,25 mm au-dessus du
bras. Vis : **M3 × 12 partout** (au lieu de M3 × 10 aux pivots et M3 × 8 au bout côté doigt) : 3,85 mm de prise dans l'insert
du poteau comme dans celui du doigt, et la pointe reste 0,15 mm à l'intérieur de la plaque du doigt (rien ne dépasse dessous).
100 % de remplissage, pied en l'air.
Aucun contact sur toute la course. Pas encore essayé.

## Doigts en deux pièces (15/11/2026)

Le doigt d'un bloc s'imprimait debout : une mâchoire de 11 mm d'épaisseur sur 65 mm de haut. À l'impression, la buse l'a
accrochée et les couches se sont décalées. Et debout, les couches étaient dans le mauvais sens pour serrer.
Chaque doigt est maintenant une **plaque** (imprimée à plat, 6 mm de haut) et une **mâchoire** (imprimée couchée sur le
dos, 11 mm de haut), assemblées par 2 vis M3 × 10 dans 2 inserts. La nervure du dos de la mâchoire a disparu.
Forme, cotes de serrage et mouvement : inchangés. `generer_pince.py` refuse maintenant toute pièce de plus de 60 mm de haut
à l'impression. Les variantes `_insert` concernent seulement le trou arrière de la plaque.

## Principe

Le servo tourne l'**engrenage A** ; l'**engrenage B**, identique, tourne en sens inverse. Chaque engrenage
porte un **bras moteur**, doublé d'un **bras libre** parallèle et de même longueur : chaque **doigt** reste parallèle
à l'autre et ils se rapprochent ensemble, gobelet au centre. Les doigts descendent pour prendre un gobelet debout.

En se fermant, les doigts **avancent un peu** (environ 28 mm entre grand ouvert et fermé), comme une main qui
glisse le long du gobelet. Fermée au maximum : 14 mm au creux, 4,6 mm entre les bouts des mâchoires (butée du
servo). Objets plus fins que 5 mm : pas pour cette pince.

## À imprimer (PLA ou PETG, 4 périmètres, remplissage 40 %)

| Pièce | Fichier |
|---|---|
| Base (logement du servo + manchon sur l'avant-bras + 3 poteaux) — **nouvelle en V3** | `pince_base.stl` |
| Bride (simple barre) — **nouvelle en V3**, rétrécie le 15/11/2026 (elle passait à 1,5 mm des dents de l'engrenage A, maintenant 4 mm) | `pince_bride.stl` |
| Engrenage A (sur le palonnier) — **dents refaites en V3** | `pince_engrenage_A.stl` pour des vis M2,5 × 8 ; avec les vis courtes fournies avec le servo : `pince_engrenage_A_vis4mm.stl`, `_vis5mm` ou `_vis6mm` selon leur longueur sous tête (logement des têtes plus profond : la vis entre de 2 à 2,5 mm dans le palonnier) |
| Engrenage B — **dents refaites en V3** | `pince_engrenage_B.stl` |
| Bras libres (élargis à 15 mm le 14/11/2026, les deux fichiers sont identiques) | `pince_bras_libre_+Y.stl`, `pince_bras_libre_-Y.stl` |
| Plaques des doigts — **en deux pièces depuis le 15/11/2026** | `pince_doigt_plaque_+Y.stl`, `pince_doigt_plaque_-Y.stl` |
| Mâchoires des doigts (imprimées couchées, creux vers le haut) | `pince_doigt_machoire_+Y.stl`, `pince_doigt_machoire_-Y.stl` |
| Bouchons du trou arrière des doigts (× 2, inchangés) | `pince_bouchon_doigt.stl` |
| Variantes à insert (inserts M3 × 5 × 4 : Ø ext. 5, 4 mm de long, trou de 4,3) | `pince_bouchon_doigt_insert.stl` (× 2, insert posé au fer dans le bouchon, puis bouchon dans le doigt actuel), ou doigts `pince_doigt_+Y_insert.stl` / `_-Y_insert.stl` (insert directement dans le trou arrière) : filetage en laiton au lieu du plastique |

**Toutes les pièces sont déjà orientées pour l'impression, sans support** (vérifié : chaque pièce repose à
plat sur le plateau). Corrigé le 11/11/2026 : les doigts, l'engrenage A et la bride étaient mal posés dans
la première version des fichiers. Les doigts s'impriment debout (plaque sur le plateau, mâchoire vers le
haut) ; la bride a maintenant un dessous plat : ses piliers s'arrêtent 0,5 mm sous le dessus du servo, et
c'est le vissage qui serre.

### Conseils pour les engrenages

- Couches fines : **0,12 à 0,16 mm** (dents plus régulières) ; buse 0,4 : très bien pour ce module 1,5.
- **4 périmètres** au moins, ou remplissage 100 % : les dents sont petites.
- Vitesse lente sur les parois extérieures ; pas de « ironing ».
- Si la première couche est écrasée (« pied d'éléphant »), les dents frottent : activer la compensation
  dans le trancheur, ou ébavurer au cutter.
- **Essai rapide** : imprimer d'abord les deux engrenages seuls et vérifier, posés sur une table l'un
  contre l'autre (entraxe 30 mm), qu'ils tournent sans accrocher.
- **Roulements** : logement de 10,1 mm pour des roulements de 10 mm. Ils doivent entrer en forçant un peu
  au doigt. Trop dur : passer un coup de foret de 10 à la main ; trop lâche : une goutte de colle.

## Visserie

| Quoi | Combien | Où |
|---|---|---|
| Roulements 623ZZ (commandés) | 7 | engrenage B (1), bras libres (2 chacun, un à chaque bout), doigts (1 chacun, trou avant) |
| Inserts M3 à chaud | 9 | base (5) : piliers de la bride (2), poteau de l'engrenage B, poteaux des 2 bras libres ; mâchoires (4) : 2 dans le dessus de chacune |
| Vis M3 × 10 | 9 | bride (2), engrenage B (1), pivots des bras libres (2), mâchoires sous leurs plaques (4) |
| Vis M3 × 8 | 2 | bout des bras libres : à travers le roulement du bras, vissées dans le bouchon du doigt (pas de M3 × 10 : elle dépasserait) |
| Vis M3 × 16 (14 à 20 conviennent) + écrou frein | 2 | doigt sur le bras de l'engrenage |
| Rondelles M3 (DIN 125, 0,5 mm) | 7 | entre doigt et bras d'engrenage (2), entre bras libre et doigt (2), **sur le dessus des 3 poteaux, sous le roulement (3)** |
| Vis M2,5 × 8 (ou les vis fournies avec le servo, avec la variante d'engrenage A à leur longueur) | 4 | engrenage A sur le palonnier |
| Les 2 vis M3 × 30 de l'entretoise du bout de l'avant-bras | (déjà là) | traversent le manchon de la pince |

Correction du 11/11/2026 : au bout des bras libres, un écrou sous le doigt aurait tapé dans le bras de
l'engrenage pince presque fermée. Une vis M3 × 8 s'y visse maintenant directement dans le bras (trou de 2,8) ; une M3 × 10 seule arriverait au ras du bras
de l'engrenage. Vérifié par `verifier_visserie.py` (vis, écrous, rondelles sur toute la course : aucun contact, 2 mm de marge).
Les passages de tête au-dessus des roulements font 6,5 mm : la vis n'appuie que sur la bague intérieure, sans rondelle sous la tête.

Correction du 14/11/2026 (montage de la V3) : en haut des 3 poteaux (engrenage B, 2 bras libres), le roulement reposait sur une petite
bague de plastique de 0,6 mm autour de l'insert. Le fer à souder l'écrasait en posant l'insert : l'engrenage B descendait et se mettait
de travers. Le dessus des poteaux est maintenant **plat**, et le roulement repose sur **une rondelle M3** (0,5 mm) posée sur l'insert.
Sur une base imprimée avant cette correction : limer le dessus du poteau à plat (laiton compris), puis une rondelle.
**Pièces à réimprimer si elles l'ont déjà été : les 2 bras libres et l'engrenage B.**

Correction du 13/11/2026 (essai réel) : au bout des bras libres, la vis vissée dans le bras n'entrait que de 2,5 mm
dans le roulement arrière du doigt ; en serrant un objet, le doigt basculait, soulevait le bras, la vis sortait et la
mâchoire tournait (la pince s'ouvrait). Maintenant le roulement est dans le **bras** (un à chaque bout) et la vis M3 × 8
le **serre** sur un **bouchon imprimé** placé dans le trou arrière du doigt : même principe que les pivots.
**À réimprimer : les 2 bras libres + 2 bouchons** (les doigts restent bons).

## Montage

**Plan illustré, une page par étape : `sortie/plan_montage.pdf`** (aussi en images `sortie/plan_montage_00.png` à `_09.png`),
refait par `python plan_montage.py` après `generer_pince.py`. Il remplace l'ancienne liste d'étapes.
Pour vérifier le montage : `sortie/vue_dessus_montee.png` (vue de dessus, quel bras va dans quel trou du doigt ; `vue_dessus.py`).

**Premier essai motorisé** : `bras/tester_pince.bat` (voir `bras/LISEZ-MOI.md`) : ouvrir, fermer, serrer avec une force limitée.

## Limites à connaître

- **Poids au bout du bras** : pince 143 g + un gobelet moyen plein (300 g environ) = plus de 400 g à
  25 cm de l'épaule. C'est beaucoup pour un STS3215 en continu : servir d'abord des **gobelets vides ou
  petits**, et prévoir peut-être un servo plus fort pour l'épaule.
- **Force de serrage** : le servo peut écraser un gobelet en carton. Il faudra limiter son couple
  (réglage dans le servo) avant les essais avec de vrais gobelets.
- Le sens « ouvrir » (vers la butée min ou max) se vérifie au premier essai.

**Plan de montage de la V4** : `sortie/plan_montage_pince_v4.pdf` (6 étapes, une page chacune), produit par `plan_montage_v4.py`.

**Première prise réelle avec la pince V4 (23/11/2026)** : sur le bras complet (poignet à deux mouvements), Nicolas a saisi un rouleau
d'essuie-tout couché sur la table, piloté depuis la fenêtre de contrôle. Le calcul le donnait trop gros (11 à 12 cm pour une
pince prévue jusqu'à 9 cm) : le rouleau est souple et s'écrase. Détails de la prise (sens de la pince, force) à noter.
