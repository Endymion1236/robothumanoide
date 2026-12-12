# La main à doigts — doigt d'essai (21/11/2026)

**Prototype : vérifié par le calcul, rien n'est imprimé.** Aperçu : `sortie/apercu_doigt.png`.

Mécanisme retenu le 18/11/2026 : **deux fils par doigt**, un qui ferme, un qui ouvre, sans élastique ni ressort.
**Remplacé le 05/12/2026 (décision de Nicolas) : UN fil (celui du bas, qui plie) + un ÉLASTIQUE de rappel** dans le canal du haut.
Programme (`tester_doigt.bat`) : `b` met le servo au bout de sa course et montre le sens qui enroulera le fil ; on accroche le fil
doigt droit, juste tendu ; puis `e` apprend la course (une seule butée, côté plié). Essayé sur le servo simulé seulement (07/12/2026).
Première étape, comme prévu dans la feuille de route : **un seul doigt, essayé à la main, sans servo**. Il sert à valider
les charnières, les butées et le passage des fils. La poulie et le support du petit servo ne sont PAS dessinés : le servo
n'est pas encore reçu ni mesuré.

## Les pièces (`sortie/`)

| Fichier | Rôle |
|---|---|
| **`doigt_base_serre_elastique.stl`** | base du doigt — **version du 08/12/2026** : un talon derrière porte une vis M3 × 8 + rondelle (insert M3 long) qui pince l'élastique, plus de nœud ; rainure sur le dessus pour le passage haut. Imprimée DEBOUT sur ses pattes, sans support. Remplace `doigt_base_elastique15.stl` (jamais imprimée) |
| **`doigt_phalange_1_tranchee.stl`** | phalange 1 (30 mm d'axe en axe) — **version du 08/12/2026** : son dos est ouvert en tranchée sur 6 mm, l'élastique y plonge après être passé PAR-DESSUS le pont de la base (levier de 8,5 mm doigt tendu au lieu de 3,6). Remplace `doigt_phalange_1_elastique15.stl` |
| **`doigt_phalange_2_gorge_profonde.stl`**, `_3_` | phalanges 2 et 3 (22 et 18 mm) — **version du 10/12/2026** : la gorge du dos de la languette est creusée jusqu'à 3 mm de l'axe (4,2 avant), pour que l'élastique passe sous le pont de butée quand la charnière est pliée (avant : 0,95 mm de place, la dernière phalange restait pliée). On les reconnaît à la gorge du milieu, derrière le trou d'axe : son fond est à 1,75 mm du trou (3 mm avant). Couchées sur le flanc, comme les précédentes. Prototype jamais imprimé. |
| `doigt_base.stl`, `doigt_phalange_1.stl`, `_2`, `_3` | ANCIENNE version (deux fils de pêche), plus produite par `generer_doigt.py` |

**Version à élastique de 1,5 mm (07/12/2026, prototype jamais imprimé)** : un fil de pêche dans le canal du BAS (il plie), un élastique de
1,5 mm dans le canal du HAUT (il rouvre). Essai du 1 mm dans l'ancien canal de 1,6 : trop de frottement, la dernière phalange ne se
redressait pas et l'élastique s'effilochait. Ce qui change : canal du haut de **2,6 mm** dessiné (celui du bas reste à 1,6), **ouvert en
gouttière** sur le dessus de la languette, gorge du dos de la languette élargie à 2,6, **toutes les bouches du canal du haut évasées en
cône** (plus d'arête vive), puits du bout de 3,4 mm avec son bord adouci au dos. On reconnaît les nouvelles pièces au trou du HAUT
nettement plus gros que celui du bas, et à la gouttière ouverte sur la languette. Charnières, longueurs et butées inchangées (vérifié :
butées −3° / 90°, doigt plié à 85° sans contact) ; parois d'au moins 1,05 mm autour du canal agrandi. **Arêtes cassées à 45° (0,6 mm)**
le long du chemin de l'élastique : bords de la gouttière et bords de la gorge du dos (`chanfreins_languette`).

**Où accrocher l'élastique (07/12/2026)** : PAS sur le banc. Derrière la base, l'élastique passerait au ras du haut de la poulie
(même hauteur, à 25 mm seulement). On l'arrête à l'ARRIÈRE DE LA BASE, à la sortie du canal du haut (bouche évasée) : nœud autour d'un
bout de filament de 1,75 mm d'environ 15 mm posé en travers du trou. Longueur d'élastique entre ce bout de filament et le nœud du bout
du doigt : ≈ 32 (base) + 61 (phalanges) ≈ 93 mm ; il s'allonge d'environ 19 mm quand le doigt plie (≈ 20 %, ce qu'il faut).
Réglage : doigt droit, élastique tiré de 3 à 5 mm seulement avant de faire le nœud.

Doigt de 73 mm, 14 × 14 mm de section, 23 g. Les phalanges s'impriment couchées sur le flanc (trous des axes à la verticale). Il FAUT un support sous la languette, qui est à 4,5 mm au-dessus du plateau (« supports sur le plateau uniquement » suffit) ; la fente entre les deux oreilles (5,5 mm) s'imprime en pont : vérifier après impression que la languette voisine y glisse librement.

## Ce qu'il faut en plus

- 3 morceaux de **filament de 1,75 mm**, de 17 mm de long : ce sont les axes. Ils entrent sans forcer ; on les retient en
  écrasant leurs deux bouts avec la panne chaude du fer à souder (une petite tête de chaque côté) ;
- environ 40 cm de **fil de pêche tressé** (un seul brin : il descend par le canal du dessous, se noue au bout du doigt
  dans le puits vertical, et revient par le canal du dessus) ;
- 2 vis pour fixer la base sur une planchette.

## Plan de montage du doigt (26/11/2026)

`sortie/plan_montage_phalanges.pdf` (`plan_montage_phalanges.py`), 7 étapes illustrées : reconnaître les 4 pièces, le sens de
chacune (languette vers la base, pont de la fourche côté DOS, le doigt plie vers la PAUME), emboîter et vérifier une
articulation sans axe, poser les axes en filament (17 mm, une tête écrasée au fer de chaque côté), passer les fils.
**Les fils : deux brins de 30 cm**, un par canal, entrés par l'arrière de la base ; ils ressortent par le puits de la phalange 3,
côté paume, où on les noue ensemble ; le nœud rentre dans le puits et y est collé (une goutte de cyano). Sans colle, le nœud
aurait 7 mm de jeu dans le puits. Fil du dessous = ferme, fil du dessus = ouvre. Prototype : jamais monté.

## Ce que le calcul a vérifié (`generer_doigt.py`)

- chaque charnière bute doigt tendu (à −2° près) et plie jusqu'à 90° ;
- plié à 85° par charnière, aucune pièce ne touche une pièce non voisine ;
- il faut tirer **16 mm** de fil pour plier le doigt à fond (bras de levier du fil : 3,6 mm).

## Ce que l'essai à la main doit dire

- les charnières tournent-elles librement, sans jeu excessif ? (trous de 2,15 et 2,5 mm depuis le 22/11/2026 : à 1,9 et 2,3 le filament n'entrait presque pas) ;
- le fil coulisse-t-il sans accrocher aux sorties des canaux ?
- le doigt se ferme-t-il en entier, et dans quel ordre plient les phalanges ?
- faut-il beaucoup de force sur le fil ?

## Ensuite

Poulie et support du petit servo (après mesure du servo : boîtier, axe, palonnier, vis), puis la paume et les 5 doigts.
**5 Feetech SCS0009 commandés le 21/11/2026** (un par doigt). Ils sont en **6 V** : jamais sur le bus 12 V des autres servos ;
il leur faut leur propre carte (la deuxième Waveshare) et une alimentation 6 V. Leur programme sera différent de `bras/servos.py`.

## Banc d'essai du doigt motorisé (25/11/2026)

**Prototype : vérifié par le calcul, rien n'est imprimé ni monté.** `generer_banc_doigt.py`, aperçu `sortie/apercu_banc_doigt.png`.
Un SCS0009 tire le doigt d'essai par ses deux fils. Le servo est couché, axe horizontal ; sa poulie à deux gorges (fond Ø 8) tombe
juste dans le plan des deux canaux du doigt : le fil du dessous (paume) ferme, celui du dessus ouvre, enroulés en sens inverse.

| Fichier (`sortie/`) | Pièce | Environ |
|---|---|---|
| `banc_doigt_platine.stl` | platine, montant, cloison à fenêtre pour le servo | 25 g |
| `banc_doigt_console_reglable.stl` | console qui porte la base du doigt au-dessus du vide : 42 × 41 mm, 2 trous OBLONGS (l'ancienne, `banc_doigt_console.stl`, 42 × 36 à trous ronds, ne sert plus) | 7 g |
| `banc_doigt_console_tendeur.stl` | console à TENDEUR (04/12/2026, remplace la console réglable) : coulisse de 8 mm dans le sens du doigt, une vis M2,5 × 20 tend les deux fils ; on la reconnaît au talon carré dessous et aux trous oblongs en long | 11 g |
| `banc_doigt_etrier.stl` | étrier qui plaque le servo contre la cloison | 3 g |
| `banc_doigt_poulie_trous_traversants.stl` | poulie, coiffe le palonnier ROND ; s'imprime SANS support, creux en dessous (on la reconnaît aux DEUX TROUS RONDS de 2,4 mm qui traversent le tambour, un par gorge) | 4 g |
| `banc_doigt_rondelles.stl` | 2 rondelles de 2 mm | |

Impression : PETG, 4 périmètres, 40 %, sans supports, pièces déjà posées (poulie creux en dessous : le plafond du creux se fait en pont).

Visserie : 6 vis M3 × 10 et 6 inserts M3 (base du doigt sur la console, console sur le montant, étrier par l'avant de la cloison) ;
1 vis fournie Ø 1,3 × 6,1 pour la poulie ; la vis centrale du palonnier, posée AVANT la poulie.

**Le banc se pose au bord de la table, la console et le doigt dans le vide** (serre-joint sur la platine) : plié à fond, le doigt
s'enroule et repasse 13 mm sous ses axes, jusqu'à 40 mm en arrière de sa charnière.

Ce que le calcul a vérifié : la poulie tourne sur 360° sans rien toucher ; le servo entre dans la fenêtre, ses pattes s'appuient sur
la cloison ; le doigt, sur 54 positions de tendu à plié à fond, ne touche ni le banc ni les vis de sa base ; les fils vont droit dans
leurs canaux (2,3° d'écart). Il faut tourner le servo de **221°** pour plier le doigt à fond (il en fait environ 300). Force dans le fil :
environ 18 N en usage, 54 N au blocage (couple de la fiche revendeur, 2,3 kg·cm à 6 V).

**Poulie corrigée le 26/11/2026** : les deux petits trous d'ancrage des fils (Ø 1,2, fermés) ne se formaient pas à l'impression.
Ils sont remplacés par deux **fentes ouvertes** de 1,4 mm, une par gorge, de part et d'autre du tambour : le fil s'y glisse par le
côté et se noue sur le dessus du tambour. Réimprimer `banc_doigt_poulie.stl`.

**Poulie à chapeau de serrage (28/11/2026)** : premier essai réel de Nicolas, nouer et tendre les fils sur le tambour était trop
difficile (« j'ai beaucoup de mal à coincer les fils »), et la course n'a pas été trouvée (fil détendu). Le tambour porte maintenant
un **chapeau évasé avec 2 vis M2,5 des servos** (5,3 mm, avant-trous de 2,1 mm dans le plastique) : chaque fil remonte par sa fente,
fait DEUX tours sous la tête de sa vis (tresse de 0,28 mm, glissante), on tire et on serre. Plus de nœud ni de colle ; la tension se reprend en desserrant d'un quart
de tour. Deux encoches laissent passer le tournevis vers les vis du palonnier. Poulie de 19 mm de haut, 4 g ; tourne toujours sur
360° sans rien toucher (calcul). Aperçu : `sortie/apercu_poulie_chapeau.png`. **Prototype, à réimprimer : `banc_doigt_poulie.stl`.**
Autre cause de l'échec : le servo était resté en bout de course (position 1002) au lieu du milieu : commande `m` AVANT de monter les fils.

**Passage des fils refait dans les 3 phalanges (29/11/2026)** : premier doigt monté par Nicolas, il plie à 90° à la main mais à 45°
seulement en tirant le fil du dessous, fils détachés de la poulie, et « la deuxième phalange se redresse un petit peu ». Cause, trouvée
par le calcul : le fil du dessous traversait la languette dans un tunnel droit dont l'entrée remonte derrière l'axe quand le doigt
plie ; son bras de levier tombait à zéro vers 20° puis s'inversait (−4,9 mm à 85°). Et les deux fils ne bougeaient pas d'autant
(2 à 5 mm pris en bas, 7,5 mm à rendre en haut par charnière) : celui du dessus retenait le doigt.
Correction (`generer_doigt.py`) : sous l'axe, la languette est dégagée dans le plan des fils et le canal du dessous ne commence
que **3 mm devant l'axe** (le fil saute en ligne droite d'un canal à l'autre) ; le fil du dessus s'enroule dans une **gorge de
rayon 4,2** sur le dos de la languette. Résultat du calcul : 6,31 mm pris et 6,33 mm rendus par charnière de 85°, écart de 0,14 mm
au plus sur toute la course, bras de levier du fil du dessous de 3,1 à 4,7 mm ; aucun fil ne traverse de plastique de 0 à 85°.
Il faut maintenant **18,9 mm de fil** (16 avant) : la poulie du servo passe à un fond de **Ø 9,5** (Ø 8), soit 222° de servo.
Aperçu en coupe : `sortie/apercu_charniere_fils.png`. **À réimprimer : `doigt_phalange_1/2/3.stl` et `banc_doigt_poulie.stl`**
(la base du doigt et le banc ne changent pas). Prototype : vérifié par le calcul, jamais monté.

**À vérifier par Nicolas AVANT d'imprimer** :
1. une vis fournie (Ø 1,3) se visse-t-elle dans un des deux trous les plus écartés du palonnier rond (trous de 0,7) ? Sinon, les
   agrandir avec une aiguille chauffée ou un foret de 1 mm ;
2. palonnier rond posé sur le servo : est-ce bien sa face PLATE en haut, au ras du bout de l'axe doré (moyeu côté servo) ?

Supposés au dessin (non mesurés) : dessus du boîtier à 19,0 du dessous ; moyeu du palonnier côté servo.
Montage des fils et programme d'essai : à venir (le servo parle le protocole SCS, pas celui du bras).

### Plan de montage et programme (25/11/2026)

- **Plan de montage** : `sortie/plan_montage_doigt.pdf` (une page des pièces + 7 étapes : servo préparé seul, inserts, console et
  doigt, servo et étrier, palonnier et poulie, les deux fils, essai).
- **Programme** : `tester_doigt.bat` (utilise l'installation du bras, `bras\installer.bat`). **Essayé sur un servo simulé seulement.**
  `doigt_servo.py` parle le protocole SCS (0 à 1023 pour 300°) ; il **refuse toute carte dont les servos reçoivent plus de 8 V** (la
  carte du bras est donc écartée d'office) et relâche un servo qui annonce plus de 8 V. Pendant un mouvement, un doigt bloqué
  s'arrête et tient sa place.
  Commandes : `i` état · `n 22` changer le numéro · `v` ± 20° à vide · `m` milieu (pour monter les fils) · `c` apprendre la course
  (le servo cherche lui-même les deux butées du doigt, doucement) · `t` / `p` tendu / plié · `a 50` · `+` / `-` · `r` relâcher · `q`.
  Course apprise gardée dans `main/doigts.json` (sur le PC, pas dans le dépôt).
- **Numéros des servos de la main** : pouce 21, index 22, majeur 23, annulaire 24, auriculaire 25 (le doigt d'essai = 22).

### Alimentation de la carte de la main

La deuxième carte Waveshare reçoit le **6 V de l'UBEC** (cavalier enlevé, mesuré au multimètre avant tout servo) ; pour un premier
essai d'un seul doigt, le petit boîtier 12 V → 5 V 3 A convient (servo moins fort à 5 V). Le servo est alimenté PAR la carte, par son
câble. **Vérifié le 28/11/2026** : la carte de Nicolas est une Waveshare « Bus Servo Adapter (A) V1.1 », marquée « DC 9~12.6V »,
avec prise ronde ET bornier à vis (DC+, DC−), USB-C, cavaliers A (UART) / B (USB). D'après la documentation Waveshare, ce marquage
vaut pour les servos ST : la tension d'entrée doit être celle des servos, et 5 à 8,4 V conviennent pour les servos SC. Les servos
reçoivent donc la tension d'entrée telle quelle. Cavaliers sur B (USB – SERVO). Reste à voir : la prise de sortie du boîtier 5 V.

**Poulie sans support (02/12/2026)** : avec des supports dans le creux du palonnier (1,4 mm de profondeur), Nicolas n'arrivait pas à
les retirer ; sans, PrusaSlicer annonçait « points d'ancrage de pont en l'air ». Le plafond du creux se construit maintenant en
trois couches de ponts droits (une bande de 6 mm d'abord ouverte, puis refermée en travers, trou carré au centre). Fichier :
`banc_doigt_poulie_fentes_larges.stl`, à imprimer **sans aucun support**, couches de 0,2 mm, creux vers le plateau. Le plafond est à
0,6 mm au-dessus du disque du palonnier au dessin, pour laisser pendre le pont. Contrôle par le calcul, couche par couche : tout
ce qui s'imprime au-dessus du vide est un pont appuyé des deux côtés (17 mm au plus). Prototype, pas encore imprimé.

**Poulie à fentes larges (03/12/2026)** : après une matinée d'essais, Nicolas : « l'encoche est trop fine et le fil ne rentre pas
dans la gorge de bas en haut, il ressort juste par la fente du haut ». Les fentes passent de 1,4 à **2,4 mm** et les logements des
fils de 1,5 à **2,0 mm** ; le plan médian des deux fils ne bouge pas (console et banc inchangés). Hauteur 19,6 mm. Fichier :
`banc_doigt_poulie_fentes_larges.stl`, toujours SANS support, couches de 0,2 mm. Les fils se bloquent par un nœud + une rondelle
M2,5 sous une vis M2,5 × 6 (un simple serrage sous la tête laisse filer la tresse). Imprimée et essayée le 04/12/2026 : le fil ressort en biais (voir ci-dessous) ; fichier retiré.

**Poulie à trous traversants (04/12/2026)** : Nicolas : « le fil n'arrive pas à être bloqué dans la gorge, il ressort systématiquement en
diagonale » (photo : le fil part de la vis du chapeau et file en biais sur le cône jusqu'au tambour). Défaut de principe : ancré en
haut, le fil tendu prend le plus court et rien ne l'oblige à descendre à sa gorge. Maintenant chaque fil **traverse le tambour par un
trou rond de 2,4 mm à la hauteur de SA gorge** : il arrive du doigt, fait un demi-tour dans sa gorge (servo au milieu), entre dans le
trou, ressort dans sa fente de l'autre côté et monte à sa vis (nœud + rondelle M2,5 + vis M2,5 × 6, inchangé). Plan des fils, console
et banc inchangés. Par le calcul : une tige de 2 mm traverse chaque trou sans toucher, il reste toujours au moins 49° de fil enroulé
sur toute la course, pièce d'un seul morceau, tourne sans rien toucher. Fichier : `banc_doigt_poulie_trous_traversants.stl`, SANS
support, creux vers le plateau. Aperçu : `sortie/apercu_poulie_trous_traversants.png`. Prototype, pas encore imprimée.

**Console à tendeur (04/12/2026)** : Nicolas voulait « quelque chose de simple pour retendre ou desserrer le fil ». La console coulisse
maintenant dans le sens du doigt (2 trous oblongs, 8 mm de course). Sous la console, un talon porte un écrou M2,5 prisonnier ; la vis
M2,5 × 20 qui le traverse bute sur la face avant du montant. **Visser = le doigt s'éloigne de la poulie = les deux fils se tendent
ensemble** (un tour = 0,45 mm) ; dévisser = ils se détendent. Pour régler : desserrer d'un quart de tour les 2 vis M3 de la console,
tourner la vis du tendeur, resserrer les 2 vis M3. Le doigt est placé 3 mm plus loin du servo que sur la console réglable (là où
Nicolas l'avait poussée) ; il n'y a plus de réglage de côté. L'écrou M2,5 n'a pas été mesuré (logement de 5,4 × 2,6 pour un écrou
standard de 5,0 × 2,0). Impression : dessus de la console sur le plateau, talon en l'air, SANS support. Vérifié par le calcul sur
toute la course (banc, poulie, doigt plié). Aperçu : `sortie/apercu_console_tendeur.png`. Prototype, pas encore imprimée.
Le tendeur tend les DEUX fils à la fois : la différence entre les deux (un nœud fait plus loin que l'autre) ne fait que décaler le
milieu du servo, que la commande `c` de `tester_doigt` apprend.

## Trajet de l'élastique (08/12/2026) : `sortie/apercu_doigt_passage_haut.png`

Vis du talon → rainure sur le dessus de la base → par-dessus le petit pont → tranchée de la phalange 1 → canal du haut des
phalanges 2 et 3 → puits du bout (nœud). Le fil du bas ne change pas. Commencer avec UN brin de 1,5 mm (ou deux de 1 mm) peu
tendu : avec ce passage, l'élastique a 2,4 fois plus de levier sur la première articulation, il n'a plus besoin d'être tiré fort.
Le passage bas (canal de la base, sous le pont) reste possible pour comparer. Dessin : `apercu_passage_haut.py`.

## Paume, étape 1 (10/12/2026, PROTOTYPE jamais imprimé)

`generer_paume.py` : 4 doigts et 4 servos SCS0009 debout derrière eux, corps du côté du dos de la main ; le fil qui plie va tout droit
de la base du doigt à la gorge « ferme » de la poulie du banc (`banc_doigt_poulie_trous_traversants.stl`, inchangée).

| Fichier | Quoi | Impression |
|---|---|---|
| `essai_cadre.stl`, `essai_bloc_doigt.stl`, `essai_capot.stl` | le même montage pour UN doigt : **à imprimer d'abord** | cadre et capot le dos sur le plateau, bloc à plat ; sans support |
| `main_cadre.stl` | dalle des 4 servos, flancs, cloison fendue, joues du poignet | le dos sur le plateau, sans support |
| `main_bloc_doigts.stl` | les 4 bases à serre-élastique d'un seul bloc | à plat, comme la base du banc |
| `main_capot.stl` | plaque sur 4 colonnes, un patin par servo | plaque sur le plateau |
| `main_adaptateur_poignet.stl` | se visse sur le palonnier du servo de rotation | grande face sur le plateau |

Visserie : 4 inserts + 4 M3 × 25 (capot), 4 inserts + 4 M3 × 8 (bloc des doigts, par les côtés), 4 inserts + 4 M3 × 8 (poignet),
4 M3 de 5,3 fournies (palonnier), 4 inserts sous le cadre pour la future plaque de paume (pouce). Par doigt : comme sur le banc.
Encombrement : 85 de large, 54 d'épais (dos à +37, paume à −17 ; les vis des fils descendent à −20), 108 mm du palonnier du poignet
à l'axe des doigts. Pas encore dessinés : le pouce (2 servos), le rangement des câbles et des cartes de dérivation.
Aperçu : `sortie/apercu_paume_pieces.png` (`apercu_paume_pieces.py`).

**Plan de montage du jeu d'essai à un doigt : `sortie/plan_montage_essai_paume.pdf`** (`plan_montage_essai_paume.py`, page des pièces +
8 étapes : inserts, doigt sur son bloc, bloc dans le cadre, servo, capot, poulie, fil, essai `b` / `e` / `x 20`). Copie dans `PLANS/07c`.

**Plan de montage de la main complète (4 doigts) : `sortie/plan_montage_main.pdf`** (`plan_montage_main.py`, 11/12/2026, page des pièces +
9 étapes : 16 inserts, 4 doigts sur le bloc, bloc dans le cadre, numéros des servos UN PAR UN (servo du banc passé en 26, puis
22 index, 23 majeur, 24 annulaire, 25 auriculaire, comme prévu dans `tester_doigt.py`), servos et capot, palonniers et poulies,
fils, essai de chaque doigt sur la table, main sur le poignet du bras 2 à la place de la pince V5). Copie dans `PLANS/07d`.
PROTOTYPE jamais monté. Calcul : le fil du majeur passe à 2,3 mm de la poulie de l'annulaire. Non mesuré : sortie du câble du
SCS0009 (patins du capot). Pas dessinés : pouce, rallonges et rangement des câbles de 15 cm.

**Piloter la main entière : `piloter_main.bat`** (`piloter_main.py`, 12/12/2026, **essayé sur des servos simulés seulement**). Chaque doigt
apprend d'abord sa course UN PAR UN avec `tester_doigt.bat` (`b` puis `e`) ; ce programme lit `doigts.json` et ne bouge que les doigts
prêts. Commandes : `i` état, `ouvre`, `poing`, `index p` / `index t` / `index 50` (un doigt), `montre`, `pouce` (pouce levé), `v`,
`compte 3`, `coucou` (vague des doigts, 3 fois), `honneur` (demande « oui » : des enfants au club), `r` relâcher, `q` quitter. Tous les
doigts partent ensemble ; un doigt qui force (fil coincé) s'arrête et tient sa place, les autres continuent. Le pouce ne bouge que
s'il a son servo n° 21 et sa course ; son 2e servo (écarter) n'est pas encore géré.
