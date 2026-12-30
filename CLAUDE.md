# Robot humanoïde de Nicolas — consignes pour toute session

Nicolas gère un centre équestre et débute en électronique : réponses en français, simples, pas à pas.
La feuille de route et l'état du projet sont dans `README.md` ; chaque dossier a son `LISEZ-MOI.md`.

## Règle de conception (demande de Nicolas, 19/11/2026)

**Avant de modéliser une pièce, demander les mesures de tout élément dont la cote n'est pas déjà mesurée et notée** :
longueur des vis (sous tête), diamètre et longueur des inserts, roulements, épaisseur d'une planche, longueur des câbles,
servo ou composant jamais mesuré. Ne pas supposer qu'une vis « fournie » a la bonne longueur.
Exemples de ce que cette règle aurait évité : vis M2,5 du servo trop courtes pour l'engrenage A puis pour le moyeu du
socle (elles font 5,3 mm sous tête), inserts trop longs pour les doigts, câble de la pince trop court.

Mesures déjà connues : voir « Repères sur le servo » et « Matériel » dans `README.md` ; vis M2,5 fournies avec les
servos : 5,3 mm sous tête ; roulements 6807 : 47 × 35 × 6,8 ; 623 : 10 × 3 × 4 (confirmées par Nicolas le 05/12/2026).
Mesuré le 19/11/2026 : **inserts M3 de Nicolas : Ø 4,7 × 3,8 mm de haut** (pas d'inserts longs : ne pas compter sur plus de
3,8 mm de filet) ; **câble de servo : 152 mm** d'une fiche à l'autre ; vis M3 : coffret jusqu'à M3 × 30 et M3 × 35 à vérifier,
Nicolas dit n'avoir que des **M3 × 30** au plus long ; tapis antidérapant pour les mâchoires : **2 mm**.
Objets à saisir (pour la pince V4) : gobelet de **70 mm en haut, 53 mm en bas** ; téléphone de **80 × 157 mm** (épaisseur à demander).

## Autres habitudes du projet

- Toute pièce est vérifiée par le calcul avant d'être proposée (collisions sur toute la course, visserie comprise) et
  annoncée comme « prototype » tant qu'elle n'a pas été montée ; tout programme est essayé sur un servo simulé et
  annoncé comme tel.
- Sécurité des servos : butées réglées avant de monter quoi que ce soit, jamais brancher ou débrancher sous tension,
  un bras qui porte du poids est RETENU, jamais lâché, par les sécurités.
- Les clés d'API et les données personnelles (visages, souvenirs) restent sur le PC de Nicolas, jamais dans le dépôt.
- Un commit par sujet, en français : le problème tel que Nicolas l'a vu, puis ce qui change.
- **Mettre SYSTÉMATIQUEMENT le travail sur GitHub, sans redemander** (consigne de Nicolas du 08/12/2026 : « oui, mets
  systématiquement sur GitHub ») : une branche par sujet, demande de fusion, fusion en « squash » dans `main`, puis lui dire que
  c'est en ligne et de mettre son dossier à jour.

Dit par Nicolas le 20/11/2026 : il a **9 câbles de servo de 90 cm** (confirmé ; les câbles fournis avec les servos font 152 mm)
et un tournevis fin. Ses mâchoires de pince V3 sont **d'un seul bloc** avec leur plaque (pas la version à inserts).

**21/11/2026 : Nicolas a commandé 2 servos « 3095 » en version 12 V** (pour l'épaule et le coude, qui limitent le bras avec le
poignet complet). Rien n'est mesuré : à réception, demander boîtier (L × l × h), position de l'axe, palonnier (diamètre,
hauteur, cercle et taille des trous), second disque, vis fournies (longueur sous tête), AVANT de dire qu'ils entrent dans
les berceaux actuels. Vérifier aussi sur l'étiquette que c'est bien du 12 V avant de les brancher sur le bus.

**21/11/2026 : les trous du manchon du support de rotation étaient décalés de 1,1 mm de côté** (Nicolas : trou à 5,9 mm du
bord sur l'avant-bras, à 4,8 mm sur le support). Cause : ce manchon n'avait que 3 faces et glissait de côté. Leçon : un manchon
sur l'avant-bras se fait FERMÉ sur 4 faces, comme celui de la pince, qui tombait juste. La distance des vis au bout de
l'avant-bras n'a toujours pas été mesurée (7,5 mm au dessin).

**Alimentation : bloc 12 V de 5 A** (dit par Nicolas le 21/11/2026). Creux de tension à 11,4 V déjà relevés avec 5 servos STS3215 :
juste pour le bras complet, insuffisant à prévoir avec les deux servos 3095 (courant à lire sur leur fiche à réception).

**21/11/2026 : 5 petits servos Feetech SCS0009 commandés pour la main** (un par doigt). Ils sont en **6 V** : jamais sur le bus
12 V ; prévoir la deuxième carte Waveshare et une alimentation 6 V à part. Rien n'est mesuré : à réception, demander boîtier,
axe, palonnier, vis, câble et connecteur AVANT de dessiner poulie et support. Leur langage de commande (série SCS) n'est pas
celui des STS3215 : `bras/servos.py` ne les pilotera pas tel quel, à vérifier sur leur fiche.

**24/11/2026 : Nicolas a commandé un Hobbywing UBEC 10A (2-6S, sorties 6 / 7,4 / 8,4 V, avec interrupteur)** pour faire le 6 V de
la main à partir du 12 V (le Pololu était trop cher). À réception, AVANT tout servo : lire la notice et la position du cavalier
(6 V attendu sans cavalier, non vérifié sur sa version), mesurer la sortie au multimètre, regarder ce qu'il y a au bout des fils.
Il tire sur le bloc 12 V : avec le bras, il faudra le bloc de 10 A. Deuxième carte Waveshare et bornier de partage du 12 V :
Nicolas n'a pas dit s'il les a.

**24/11/2026 : contrôle au niveau, articulation par articulation** (idée de Nicolas ; téléphone posé contre le flanc de chaque
pièce, bras au repos, vu de derrière). Après le nouveau berceau du coude : socle −1,4°, épaule +0,4°, coude +0,8°, flexion +1,2°,
pince +2,4°. Les écarts qui comptent : **épaule 1,8°** (encore l'ancien berceau à parois basses, à remplacer), coude 0,4° et
flexion 0,4° (bons), **rotation du poignet 1,2°** (le servo n° 5 ne bouge pas dans son support, barre serrée : Nicolas soupçonne
le manchon désaxé sur la fourche). **Décision de Nicolas : pour le deuxième bras, contrôle au niveau à chaque étape du montage.**

**25/11/2026 : les 2 servos Feetech STS3095 sont arrivés** (photos de Nicolas). Vu sur les photos, rien de mesuré : boîtier en
métal noir et rouge, nettement plus gros que le STS3215 ; un palonnier en aluminium de CHAQUE côté, avec 8 trous taraudés sur un
cercle et une vis centrale cruciforme ; une prise 3 broches marquée « SVG » sur chacun des deux petits côtés ; 4 vis à tête creuse
aux coins du couvercle. Ils n'entrent sûrement pas dans les berceaux actuels : épaule et coude seront à redessiner.
Avant tout dessin, demander : boîtier (L × l × h), position de l'axe, palonniers (diamètre, épaisseur, dépassement, cercle et
filetage des 8 trous), distance entre les deux faces de palonnier, vis fournies, tension sur l'étiquette ou la boîte.
Avant tout branchement : vérifier le 12 V, et les brancher SEULS pour changer leur numéro (neufs, ils portent sans doute le n° 1,
celui du socle).
Étiquette de la boîte (photo du 25/11/2026) : **STS3095, code ST-3095-C002, taille 30 × 65 × 48 mm, 95 kg·cm et 0,322 s/60° à 12 V**
→ c'est bien la version 12 V ; trois fois le couple d'un STS3215 (30 kg·cm), un peu plus lent. Ces trois cotes sont celles de la
boîte, pas des mesures : le détail (axe, palonniers, trous) reste à mesurer, ainsi que la masse (le servo du coude est porté par
l'épaule). Attention à la force : limiter le couple dans le programme et régler les butées AVANT de monter quoi que ce soit.
Fiches des revendeurs pour le STS3095-C002 (lues le 25/11/2026, PAS des mesures) : **masse 194,5 g** (un STS3215 : 55 g),
**courant de blocage 9,8 A à 12 V**, couple nominal 22,5 kg·cm, 31 tr/min à vide, cannelure 15 dents Ø 7,6. Conséquences à garder
en tête : au coude, 140 g de plus portés par l'épaule ; le bloc 12 V de 5 A ne suffit plus, et même 10 A ne couvre pas deux
servos bloqués à fond → limiter le couple dans le programme. Cotes des palonniers et des trous : toujours inconnues (le lien du
QR code de la boîte n'est pas joignable depuis la session).

**25/11/2026 : les SCS0009 sont arrivés** (photo d'un sachet). Vu, rien de mesuré : le servo a UN SEUL câble, fixe, à 3 fils
(noir, rouge, blanc) terminé par une fiche blanche à 3 broches ; chaque sachet contient aussi une **petite carte de dérivation à
3 prises** (pour chaîner des servos qui n'ont qu'une prise), un câble à deux fiches, des palonniers en plastique blanc (bras
simple, double, croix) et des vis. À vérifier avec Nicolas avant tout branchement : la fiche entre-t-elle dans la carte Waveshare
(même pas que les STS3215 ?), a-t-il la deuxième carte, tension d'entrée admise par cette carte (à lire dessus ou sur sa notice).
Mesures à demander avant de dessiner poulie et support : boîtier, axe, palonniers, vis, longueur du câble.
Nicolas a bien une **deuxième carte Waveshare** (dit le 25/11/2026) : elle sera la carte 6 V de la main.

**Décision du 25/11/2026 (Nicolas n'a que 2 STS3095) : un STS3095 à l'ÉPAULE de chaque bras, les coudes gardent leur STS3215.**
Seul le berceau de l'épaule est à redessiner. Calcul (masses des pièces, non mesuré) : coude à environ 35 % du couple de blocage
avant-bras à l'horizontale et à vide, 40 % avec un objet léger, près de 80 % avec une canette de 350 g → pour les canettes,
prévoir plus tard un ressort au coude, ou deux STS3095 de plus. Le ressort d'épaule deviendra sans doute inutile (à vérifier à
l'essai) ; il imposait le repos à 80°.
**Mesures du STS3095 par Nicolas (25/11/2026, en cours)** : boîtier **65 de long**, face du logo **30 de large**, **47,8 entre les
deux faces des palonniers** (mesuré au milieu de la face ; **45,8 du côté des vis**, étendue de ce décrochement à préciser). Les palonniers sont donc sur les deux faces de 30 × 65. Suite à mesurer : B à E.
Suite des mesures du STS3095 (Nicolas, 25/11/2026) : axe à **47,1 du bout opposé** → à 17,9 du bout côté palonnier (interprétation,
à confirmer) ; axe **centré en largeur** (14,3 et 14,4 aux bords, mesure difficile) ; palonnier **Ø 29,6 × 3,8**, dessus du disque à
**7,3 de la face du boîtier** ; **68,3 au total par-dessus les têtes des vis centrales** ; moyeu central **Ø 13,8**, qui dépasse du
disque de **1 mm côté logo, 0,5 de l'autre** ; trous du palonnier : bords extérieurs de deux trous opposés à 26,6, trou Ø 2,7
→ **cercle des 8 trous ≈ Ø 23,9** (calcul) ; filetage des trous non vérifié. Vis fournies : **8 de Ø 2,6 × 9 sous tête** et
**6 de Ø 2,1 × 4,3 sous tête**. Restent : épaisseur par-dessus les deux disques (sans les têtes de vis), filetage et profondeur
des trous du palonnier, étendue du décrochement à 45,8, trous de fixation du boîtier, poids, câble.
Encore (Nicolas, 25/11/2026) : le décrochement à 45,8 n'est **qu'aux 4 coins, sur des carrés de 6,6 × 6,6** (logements des têtes de
vis du couvercle) ; **câble fourni : 15 cm** ; **prises SVG sur les deux faces à bande rouge**, vers le bas, au milieu, à **22 mm du
bout côté palonnier et 29,8 du bout opposé** (donc environ 13 mm de long, par différence) : le berceau doit laisser ces deux
zones libres pour les fiches. Manquent encore : épaisseur par-dessus les disques, filetage et profondeur des trous du palonnier,
trous de fixation du boîtier, poids, confirmation du 47,1 (bout opposé au palonnier ?).
**65 mm par-dessus les deux disques** (Nicolas, 25/11/2026). Ne colle pas avec 47,8 + 2 × 7,3 = 62,4 : chaque disque dépasserait
en moyenne de 8,6 et non de 7,3. Dépassement à remesurer de CHAQUE côté avant de dessiner.
**Retenu pour le dessin : 61,4 mm entre les faces extérieures des deux disques** (Nicolas, sans compter le moyeu central), soit
6,8 de dépassement par côté en moyenne (7,3 mesuré d'un côté : écart de mesure ou disques un peu dissymétriques, ±0,5). Le 65
mesuré avant comptait le moyeu. Au dessin : une fourche qui serre les deux disques a 61,4 + jeu à l'intérieur ; creux de Ø 16 au
moins et 3,5 mm de profondeur au moins en face du moyeu et de la tête de vis (68,3 hors tout par-dessus les vis).
**Trous du palonnier : filetés sur toute l'épaisseur du disque (3,8 mm), traversants ; les vis fournies Ø 2,6 × 9 s'y vissent**
(Nicolas, 25/11/2026). Conséquence pour le dessin : une vis de 9 mm vissée à fond dépasse SOUS le disque ; entre le dessous du
disque et le boîtier il ne reste qu'environ 3 mm (6,8 − 3,8, par le calcul) → il faut au moins 3 mm de plastique sous la tête
(et au plus 5,2 pour garder tout le filetage) : viser 4 mm, pointe à 1,2 sous le disque. À vérifier : M2,5 du coffret de Nicolas
dans ces trous ? Jamais faire tourner le palonnier avec une vis de 9 mm vissée seule.
Fixations du boîtier (Nicolas, 25/11/2026) : **3 trous côté logo, 4 sur la face d'en face, les vis fournies Ø 2,1 × 4,3 s'y vissent**
(M2 probablement). Côté logo, vu sur la photo : 2 trous sous l'étiquette, à gauche et à droite, et 1 au milieu de la languette du
bout opposé au palonnier, entre les deux vis de coin ; Nicolas : « les 3 à 10,7 du centre des vis de coin » (sens exact à préciser).
La photo confirme que l'axe est à **17,9 du bout côté palonnier** (47,1 jusqu'au bout à languette). Position précise de chaque trou
de fixation, poids et côté des prises SVG : encore à demander.
Lecture des photos avec réglet (25/11/2026), à prendre avec prudence (perspective) : sur la face du logo, les 2 trous sous
l'étiquette sont dans l'alignement des vis de coin, à environ 3,3 mm des bords (écartement ≈ 23,4, comme les vis de coin) et à
10,7 au-dessus d'elles → **à ≈ 14 mm du bout à languette, ≈ 33 mm de l'axe** ; 3,3 + 10,7 + 33,1 = 47,1 : cohérent avec la mesure
axe → bout. Trou de la languette : centré, près du bout (position exacte inconnue ; le « 10,7 des deux vis » est impossible
géométriquement). Au dessin : trous OBLONGS dans le plastique, servo tenu d'abord par la forme du boîtier.
Contrôle demandé : distance du bord du disque au bout du boîtier côté palonnier (≈ 3,1 attendu si l'axe est bien à 17,9).
Photos du côté à bande rouge et du bout (25/11/2026) : elles **confirment l'axe à ≈ 17,5-18 du bout côté palonnier** et le bord du
disque à ≈ 3 mm du bout (le disque ne dépasse pas) ; la **prise SVG est collée contre la face OPPOSÉE au logo** (≈ 3 mm de son
bord), de ≈ 22 à 35 mm du bout côté palonnier ; les décrochements des coins (têtes de vis) sont du côté du LOGO. Restent : photo
de la face à 4 trous avec réglet, et poids.
**Poids mesuré : 199 g** (Nicolas, 25/11/2026 ; fiches : 194,5). Face opposée au logo (photo avec réglet, perspective forte) :
je vois **6 petits trous**, par paires à ≈ 2,3 mm des bords (écartement ≈ 25) : une paire aux coins côté palonnier, une juste
sous le disque, une près du bout à languette ; Nicolas en avait compté 4. Distances au bout à languette demandées.
Photo de face avec réglet (25/11/2026, nette) : face opposée au logo, **6 trous par paires à ≈ 2,5 des bords : ≈ 3, ≈ 39 et ≈ 62,5 mm
du bout côté palonnier** (± 1 mm) ; la paire à 3 mm est sous le disque. Plan coté de synthèse à faire valider par Nicolas :
`epaule/sts3095/sortie/plan_sts3095.png` (`plan_sts3095.py`). Prochaine étape après validation : berceau d'épaule pour le STS3095.
**Validé par Nicolas (25/11/2026)** : 3 trous côté logo, 6 face opposée, coins à vis côté logo (prise SVG : à confirmer).
**Correction de la décision « seul le berceau change »** : la fourche du haut du bras doit passer de ≈ 45 à 61,4 mm entre disques
→ berceau ET haut du bras (deux moitiés, vissés par les 8 trous M2,6 de chaque disque) sont à refaire, et le **mât du ressort
du bâti gêne** (face intérieure à Y = 72 dans `generer_epaule.py`, la fourche élargie y arriverait). Choix demandé à Nicolas :
scier le mât (conseillé, ressort sans doute inutile) ou réimprimer le bâti. Le plan du bras se décalera d'environ 1 cm de côté :
mettre à jour `DECALAGE_BRAS` (bras/geometrie.py) et refaire la correction de visée.
**SCS0009, lecture des photos avec réglet (25/11/2026, ± 1 mm, photos de biais : À CONFIRMER au pied à coulisse)** : boîtier ≈ 23 ×
12,5, hauteur ≈ 19 sans le bossage rond (≈ 23 avec, ≈ 26 avec la cannelure dorée de ≈ 3 mm) ; pattes ≈ 32 de bout en bout, dessus
des pattes ≈ 4 sous le dessus du boîtier ; axe ≈ 6 du bout le plus proche ; entraxe des trous des pattes entre 27 et 29 (photo trop
de biais). Sachet : palonnier rond, en croix, à un bras, 2 vis. La fiche du câble paraît PLUS PETITE que celle des STS3215 :
vérifier qu'elle entre dans la carte Waveshare avant tout.
Palonniers du SCS0009 (photos sous le réglet, 25/11/2026, ± 0,5 mm) : bras double ≈ 31 de bout en bout, bras simple ≈ 16 du centre au
bout, en croix ≈ 2 × 16 ; trous Ø ≈ 1 sur chaque bras à ≈ 6,5 / 9,3 / 11,7 / 13,8 mm du centre (pas ≈ 2,4). Piste retenue pour la
poulie d'un doigt : se visser sur le PALONNIER ROND du sachet (pas d'impression d'une cannelure aussi fine) → mesurer ce palonnier.
**SCS0009 au pied à coulisse (Nicolas, 25/11/2026)** : boîtier **23,1 × 12,1** ; **20,6** du dessous au dessus de la partie ronde
(interprétation, sans la cannelure, à confirmer) ; partie ronde autour de l'axe : **Ø 11,7**, dépassant de **3,7** (interprétation) →
dessus du boîtier ≈ 16,9 du dessous ; **palonnier rond Ø 17,5** ; 2 vis **Ø 1,3 × 6,1** dans le sachet. **La fiche est de la même
taille que celle des STS3215** : elle entre dans la carte Waveshare. Manquent : pattes (longueur, épaisseur, hauteur, trous),
axe → bout, cannelure (Ø, dépassement), palonnier rond (épaisseur, moyeu, trous).
SCS0009, suite (Nicolas, 25/11/2026) : **pattes 32,4 de bout en bout**, **trous des pattes Ø 2,1**, entraxe ≈ 28 (photo) ; axe ≈ 5 mm du
bout le plus proche (photo) ; deux mesures à faire préciser : « 13 » et « 10,8 ». Carte de dérivation **SCS-Y4-2012** : 3 prises en
parallèle (S, C+, C−), plus 2 pastilles C+ / C− pour souder une arrivée de courant (ne pas s'en servir).
SCS0009, encore (Nicolas, 25/11/2026) : **axe doré Ø 3,7, dépasse de 3,8** (dit par Nicolas ; le « 3,7 » d'avant était donc ce
diamètre, pas la partie ronde) ; **palonnier rond : disque 1,2 d'épaisseur, 3,8 avec le moyeu, trous Ø ≈ 0,7** ; un « 1,2 » mesuré sur
le servo (épaisseur des pattes ?) ; « 6,4 », « 13 » et « 10,8 » : sens à confirmer (6,4 = axe → bout ? 13 = hauteur des pattes ?).
Confirmé par Nicolas : axe doré Ø 3,7 dépassant de 3,8 ; pattes de 1,2 ; palonnier rond 1,2 (disque) / 3,8 (avec moyeu), trous Ø 0,7 ;
20,6 = dessous → dessus de la partie ronde. **Faux** : « 6,4 » n'est PAS axe → bout, « 13 » n'est PAS la hauteur des pattes.
Toujours inconnus : axe → bout le plus proche (≈ 5 sur photo), hauteur des pattes, sens du « 10,8 », trous du palonnier rond.
Palonnier rond du SCS0009 : **10 trous** (Nicolas, 25/11/2026), « à 9,2 du centre » : impossible sur un disque de Ø 17,5 (rayon 8,75) → sans doute 9,2 entre deux trous opposés, soit un cercle de Ø ≈ 9,2 : à confirmer.
SCS0009 : **dessous des pattes à 17,0 du dessous du boîtier** (Nicolas, 25/11/2026) → dessus des pattes à 18,2 (pattes de 1,2) ; dessus de la partie ronde à 20,6. Restent : axe → bout, cercle des trous du palonnier rond (9,2 = diamètre ?).
**SCS0009, fin des mesures (Nicolas, 25/11/2026)** : bout du boîtier → bord de l'axe doré **4,8** (« je pense », sans les pattes) →
**centre de l'axe ≈ 6,6 du bout le plus proche** (4,8 + 3,7/2 ; la partie ronde de Ø 11,7 arrive alors à 0,8 du bout). Palonnier
rond (photo) : 10 petits trous en deux arcs de 5, à des rayons différents ; **16,3 entre les deux trous opposés les plus écartés**
(rayon ≈ 8,1), **12,9 entre les plus proches du centre** (rayon ≈ 6,5) ; 2 petites empreintes de part et d'autre du trou central.
Les trous font ≈ 0,7 : les vis fournies (Ø 1,3) n'y passent pas sans repercer → la fixation de la poulie sera à choisir au dessin.
**Décision de Nicolas (25/11/2026) : réimprimer le bâti** (nouveau bâti pour le STS3095, mât repoussé pour garder la possibilité du ressort ; pas urgent).
**Prise SVG confirmée par Nicolas : côté OPPOSÉ au logo** (servo à plat logo en haut → prise en bas). Toutes les mesures du STS3095 sont validées : le dessin de l'épaule (bâti, berceau, haut du bras) peut commencer.

**26/11/2026 : épaule STS3095 dessinée** (`epaule/generer_epaule_3095.py`, 5 STL `epaule3095_*`, prototype jamais imprimé) : berceau en
boîte où le servo descend par le haut (tenu par la forme + une bride, aucune vis du boîtier), logo côté mur, fourche de 61,4 mm,
nouveau bâti (même pied et mêmes trous, mur au bord du pied). **Une fois monté : `DECALAGE_BRAS` −53,5 → −61,5** et refaire
l'apprentissage de la visée. Non mesuré, contourné au dessin : diamètre et hauteur de la tête des vis Ø 2,6 × 9 (cuvettes larges).
Ordre d'impression conseillé : le berceau d'abord, pour y essayer le servo.
**Le même jour** : tri validé sur le bras (pince étalonnée, bacs, voix avec Claude qui reconnaît les formes sur photo, humour),
apprentissage automatique de la visée (touche A, « poser et regarder »), plan de montage des phalanges, poulie du doigt à fentes.
Bacs de Nicolas : centres vers X ±385, Y 200-250, bord ≈ 14-18 cm. Sa pince s'ouvre à 133 mm.

**27/11/2026 : le socle avait pris du jeu** (les 4 vis M2,5 du moyeu sur le palonnier du servo n° 1, 5,3 mm sous tête, s'étaient
desserrées ; Nicolas les a resserrées). Symptôme : tous les objets posés 4 à 6 cm de côté, visée « de pire en pire », alors que
la veille tout tombait juste. Leçon : devant un écart de CÔTÉ apparu d'un coup, faire vérifier le jeu du socle AVANT de toucher
au programme (bras tenu, on le fait pivoter à la main). Ces vis sont le point faible du socle : frein-filet à proposer.
Pions du morpion de Nicolas : petits ronds de **28 × 40 mm** (raccourcis) ; lancer avec `--hauteur 40` (`trier_pions.bat`, `morpion_pions.bat`).
Lâcher : ouverture rapide et large, décalage de 6 mm à droite (`--decale`), montée droite de 40 mm ; l'ouverture lente a été retirée.

**Tête, décisions du 27/11/2026 (Nicolas)** : style poney peluche confirmé ; le cou s'essaie d'abord sur un **pied de table
indépendant** (comme le socle du bras) ; ordre : cou, puis crâne, puis yeux et oreilles, puis tissu. **Nicolas n'a NI anneaux de
LED, NI MG90S, NI ESP32** (contrairement à ce qu'écrit `tete-poney/LISEZ-MOI.md`) : à acheter, et à mesurer à réception avant
de dessiner leurs logements. La C270 sert à la table : une deuxième webcam sera nécessaire pour la tête. Piste pour le cou :
reprendre tel quel le socle tournant du bras (déjà monté et validé) pour « tourner », et ne dessiner que l'étage « hocher ».
À demander avant de dessiner : nombre de roulements 6807 restants, vis M2,5 plus longues que 5,3 mm (les vis du moyeu se desserrent).

**27/11/2026, cause de fond des ratés de la journée : la pince montée est la V4, SANS engrenages, avec UNE MÂCHOIRE FIXE (à droite
vu de derrière, d'après tous les symptômes : à confirmer) et une mobile.** L'objet serré est plaqué contre la mâchoire fixe, pas sur
l'axe du bras : `MACHOIRE_FIXE = 32` mm dans `bras/trier.py` (mesuré par Nicolas le 27/11/2026, 36 au dessin ; `--machoire-fixe`, négatif si elle est à gauche,
0 = pince symétrique). Conséquences codées : à la prise la visée est décalée pour centrer l'objet dans la pince ouverte
(`cote_prise`), à la pose elle est décalée de 36 − largeur/2 (`cote_pose`), au lâcher la pince s'écarte vers la droite (`--decale`).
Ne plus jamais parler d'engrenages ni de « dent sautée » pour cette pince. À mesurer par Nicolas : distance de la face de la
mâchoire fixe à l'axe de l'avant-bras. La touche A n'apprend que la distance (pas le côté), 4 ronds bleus au morpion, le pion est
appuyé sur la table avant l'ouverture.

**PC de Nicolas (dit le 27/11/2026) : portable avec RTX 5070 et 32 Go de mémoire vive** (mémoire de la carte graphique à faire
vérifier : 8 Go sur la version portable, en principe). Idées de Nicolas : Câlin joueur de jeux de société (caméra au-dessus,
caméra dans les yeux, porte-cartes, aide humaine pour les gestes fins ; après le morpion : dés, puissance 4, petits chevaux) et
IA hébergée chez lui plutôt que le cloud (piste : Ollama + petit modèle ouvert, option locale / cloud à ajouter dans
`bras/consigne_vocale.py` et `tete/parler.py` ; rien de codé).
Confirmé par Nicolas (photo du 27/11/2026 au soir) : mâchoire FIXE à droite, la mâchoire de gauche (sur le palonnier) pousse les
objets dessus ; bras coudés, tapis antidérapant à gros relief qui se décolle en bas des deux mâchoires (à recoller à plat : il
change la cote de 36 mm). Les anciennes corrections de côté (`da`) sont ignorées au chargement par `trier.py`.

**Robot complet, souhaits de Nicolas (28/11/2026)** : deux bras, tête, **base roulante qui se déplace SEULE dans le club-house**,
et possibilité d'**attraper des objets plus bas** (il pensait « se pencher en avant »). Conseils donnés, rien de décidé ni de
dessiné : rester sur secteur tant que ça ne roule pas (12 V, 10-15 A dès le STS3095, ≈ 30 A pour le robot complet) ; pour rouler,
batterie LiFePO4 12 V (vérifier que les servos « 12 V » supportent ≈ 14 V) ; une carte Waveshare par bras, fusible par branche,
arrêt d'urgence qui coupe les moteurs seuls ; petit ordinateur à bord + portable en Wi-Fi pour l'IA ; pour descendre vers un
objet bas, une COLONNE qui monte et descend plutôt qu'un buste qui se penche (stabilité) ; pour rouler seul : lidar 2D, base
large et lourde en bas, vitesse de marche lente. À demander avant tout dessin : sols et seuils du club-house, hauteurs à
atteindre (table, sol ?), largeur des portes.
**Décidé par Nicolas le 28/11/2026 : une COLONNE qui monte et descend (pas de buste qui se penche) ; on finit d'abord le morpion.**

**Commandé par Nicolas le 28/11/2026 (rien de reçu ni de mesuré)** : 3 anneaux WS2812B de 12 LED, Ø ≈ 50 mm d'après l'annonce
(trou ≈ 34 mm : pupille au centre) ; 4 micro-servos Miuzei MF90 (9 g, pignons métal, 4,8-6 V, type MG90S) ; 3 cartes ESP32
WROOM-32 à 38 broches, USB-C, CP2102 ; bloc d'alimentation fermé LEICKE 12 V 10 A, fiche 5,5 × 2,5 mm, avec un adaptateur jack
vers bornier à vis. Non confirmé : la webcam (UGREEN FineCam Lite à mise au point automatique, ou une 2e C270) et la carte
d'extension à borniers (il en fallait une pour ESP32 WROOM 38 broches, PAS celle pour ESP32-S3 44 broches qu'il avait trouvée).
À réception : tout mesurer avant de dessiner (anneaux : Ø extérieur, Ø du trou, épaisseur, fils soudés ou non ; servos : boîtier,
pattes, axe, câble) ; alimentation : mesurer 12 V et repérer le + au multimètre AVANT de câbler, arriver sur le BORNIER de la
carte Waveshare avec du fil de 1 mm² au moins. LED et micro-servos en 5 V par un convertisseur à part, jamais sur le 12 V.

**28/11/2026 : Nicolas a imprimé le berceau du STS3095 et les deux moitiés du haut du bras ; PAS la bride ni le bâti.** Plan de
montage illustré fait : `epaule/sortie/plan_montage_epaule_3095.pdf` (`epaule/plan_montage_3095.py`, 8 étapes). Sans bride ni
bâti : montage à blanc sur la table et essais À LA MAIN seulement. Avant tout mouvement au moteur : bride, bâti, bloc 12 V 10 A,
numéro du servo changé (neuf = n° 1 sans doute), butées et limite de couple. Servo à 2048 = haut du bras à l'horizontale.

**28/11/2026, essai du premier doigt** : la 2e carte de Nicolas est une **Waveshare Bus Servo Adapter (A) V1.1** (photo) : marquée
« DC 9~12.6V », prise ronde + bornier à vis DC+ / DC−, USB-C, cavaliers jaunes A (UART – SERVO) / B (USB – SERVO). Documentation
Waveshare (lue le 28/11/2026) : ce marquage vaut pour les servos ST, l'entrée doit être à la tension des servos, et 5 à 8,4 V sont
admis pour les servos SC → les servos reçoivent la tension d'entrée telle quelle. Nicolas a un **multimètre** et un convertisseur
« 15 W » (12 V → 5 V 3 A en principe : étiquette et fils PAS encore vus). Avant tout servo : mesurer la sortie du convertisseur.
Suite (28/11/2026) : convertisseur **GRELUMA U1205-03, entrée 8-22 V, sortie 5 V 3 A** ; son câble de sortie finissait par une fiche
USB que Nicolas a coupée : dedans, **deux fils NOIRS, l'un marqué de traits blancs** (polarité à repérer au multimètre, marquée par
Nicolas). Mesuré : 12 V au bloc, **5,10 V** en sortie du convertisseur puis **5,10 V entre V et G de la 2e carte**, sans servo.
Raccords par Wago à leviers (difficiles à mesurer : poser les pointes sur le cuivre). Multimètre VC830L : cordon rouge dans la
prise de DROITE (VΩmA) et bouton sur V continu 20 ; il l'avait d'abord sur la prise 10 A et sur mA (court-circuit évité de peu).

**28/11/2026, premier essai réel du doigt motorisé** : carte de la main sur COM6, servo vu (n° 1, position 1002, 4,9 V) ; course
non trouvée (« plus de 200° sans butée »). Deux causes : servo resté en bout de course (faire `m` AVANT de monter les fils) et fils
impossibles à nouer et tendre sur le petit tambour. **Poulie redessinée avec un chapeau et 2 vis M2,5 de 5,3 mm qui serrent les
fils** (`main/generer_banc_doigt.py`, `banc_doigt_poulie.stl` à réimprimer, prototype) ; plan `plan_montage_doigt.pdf` refait.
Fil de Nicolas : **tresse de pêche de 0,28 mm** (dit le 28/11/2026) ; fentes de 1,4 mm ; tresse glissante : 2 tours sous la tête de vis.

**Main HACKberry (exiii / Mission ARM Japan), fichiers lus le 28/11/2026 à la demande de Nicolas** (dépôt `mission-arm/HACKberry`,
dernière mise à jour 2018 ; rien copié dans ce dépôt). Faits : main prothétique taille adulte, mains droite et gauche, mécanisme à
BIELLETTES (pas de fils) ; **3 servos de modélisme (PWM)** : 2 Emax ES08MD (pouce, et les 3 doigts majeur-annulaire-auriculaire
couplés) et 1 Power HD 3001HB, taille standard (index) ; carte Arduino Micro d'origine (un ESP32 peut la remplacer) ; paume
111 × 84 × 53 mm, phalanges ≈ 59 et 42-55 mm ; ≈ 250 cm³ de plastique pour paume + doigts + pouce (≈ 190 à 310 g selon le
remplissage, calcul sur les STL) ; visserie spéciale : ≈ 70 vis à tôle M2, 17 axes acier Ø 2, 6 entretoises, 8 ressorts, 2 billes.
**Licence : pièces 3D en CC BY-NC-SA 4.0 (usage NON commercial), programme en GPL v3 ; usage commercial = accord d'exiii à
demander (info@exiii.jp).** Pour le club de Nicolas (entreprise), la question de la licence est à régler AVANT de la monter.
Poids au poignet à calculer (le coude STS3215 est déjà à ≈ 80 % avec une canette). Rien de décidé.

**29/11/2026 : il reste 4 roulements 6807 à Nicolas** : 2 pour le socle du deuxième bras, 2 pour la rotation de la tête (le compte y
est, sans rechange). Deuxième bras : socle identique avec PLATEAU EN MIROIR à générer, décalage du bras gardé en miroir
(`DECALAGE_BRAS` de signe opposé) ; à revoir au dessin du buste. Toujours sans réponse : a-t-il des vis M2,5 plus longues que
5,3 mm ? Aperçu de la main à 5 doigts fait (`main/apercu_main.py`, maquette, rien de dessiné) : il doit dire taille, allure, couleurs.
**29/11/2026 : le bâti de l'épaule STS3095 est imprimé** (Nicolas). Bride : pas dit. Conseil donné : essai à blanc sur la table (berceau
sur le mur du bâti, servo, bras) SANS démonter le bras actuel, qui sert au morpion ; le remplacement se fera quand le bloc 12 V
de 10 A sera là, et il imposera `DECALAGE_BRAS` = −61,5 puis une nouvelle visée.
**Précision de Nicolas (29/11/2026) : l'épaule STS3095 imprimée est pour le DEUXIÈME bras ; il veut les deux bras en parallèle**, le
premier restant tel quel. Points soulevés, sans réponse encore : les pièces imprimées (bâti, berceau, deux moitiés) sont du MÊME
côté que le bras 1, pas en miroir → décider si le bras 2 est identique (deux bras « du même côté ») ou symétrique (tout réimprimer
en miroir) ; servos : 9 STS3215 en tout, 6 sur le bras 1 → il en manque pour un bras 2 complet (5 + le STS3095) si on garde 2 pour
le cou ; une carte de servos de plus (la 2e sert à la main) ; numéros 11 à 16 proposés ; programmes à adapter (un seul bras prévu).
**Décisions de Nicolas (29/11/2026) : bras 2 IDENTIQUE au bras 1 pour l'instant (pièces déjà imprimées), commande de 4 STS3215 et
d'une carte de servos.** Il regardait la « Waveshare ESP32 Servo Driver Expansion Board » (ESP32 + écran à bord, DC 6-12 V) :
déconseillée, l'USB y parle à l'ESP32 et non directement aux servos, il faudrait un programme passerelle ; lui faire prendre la
même « Bus Servo Adapter (A) » que ses deux cartes, qui marche telle quelle avec nos programmes. À rappeler : les 4 servos neufs
portent le n° 1 → les numéroter UN PAR UN, seuls sur la carte (11 à 16 pour le bras 2) ; version 12 V (STS3215 « C001 / 12V »).

**29/11/2026 : le doigt motorisé BOUGE** (nouvelle poulie à vis, servo n° 22 recentré avec `m` courant branché). 1er essai : course de
113° (plié arrêté à 38°) ; en relâchant un peu le fil du dessus : **200°** (tendu 990, plié 306 ; 221 prévus). Restes : la butée
« tendu » est à 1000, tout près de la fin de course du servo (recentrer les fils) ; Nicolas : « pas assez enroulé en p ». Le seuil
de butée de l'apprentissage (35 %) est sans doute dépassé par le frottement en 5 V : commande **`c 50`** ajoutée (seuil réglable,
20 à 80 %), essayée sur le servo simulé seulement.

**29/11/2026, doigt : défaut de dessin trouvé et corrigé.** Nicolas : fils détachés, le doigt plie à 90° à la main mais à 45° en
tirant le fil du bas ; « la deuxième phalange se redresse un petit peu ». Cause (calcul) : le tunnel droit du fil du bas dans la
languette inversait le bras de levier au-delà de 20° ; et les deux fils ne bougeaient pas d'autant. Phalanges refaites (bouche du
canal du bas 3 mm DEVANT l'axe, gorge de rayon 4,2 pour le fil du haut : 6,31 / 6,33 mm par charnière) ; il faut 18,9 mm de fil →
poulie du servo à fond Ø 9,5 (222°). **À réimprimer : les 3 phalanges et la poulie** ; base et banc inchangés. Leçon : vérifier
le bras de levier d'un fil sur TOUTE la course, des deux côtés, avant de proposer un doigt (le premier calcul supposait 3,6 mm
constants sans le vérifier). La commande `c 50` reste disponible mais ne devrait plus être nécessaire.

**29/11/2026, morpion : « case trop entourée » alors qu'elle était libre** (capture de Nicolas). Par le calcul sur son plateau : les
deux pions de réserve du même côté (ronds à 32° et 46°, 9 cm d'écart, posés un peu de travers → 6 cm) s'empêchaient d'être
attrapés ; le message accusait la case à tort. Ronds bleus déplacés à **28° / 370 et 46° / 360** (11,5 cm d'écart, robuste à
15 mm de travers) ; Câlin distingue maintenant « je n'arrive pas à attraper mon pion » de « case trop entourée ».

**29/11/2026, apprentissage de la visée du morpion (touche A) : « il le pose à gauche et dit qu'il n'y a plus d'objet ».** Cause
supposée (non vérifiée sur place) : le rond bleu du bord gauche est à la limite de ce que voit la caméra. `apprendre_visee`
ne s'arrête plus : si le pion posé n'est pas vu, la pince retourne le prendre là où elle l'a laissé, signale l'endroit comme
« hors de vue, non appris » et continue (essayé en simulation seulement). À demander si ça persiste : capture de l'écran à ce moment.
**Suite (journal de Nicolas, 29/11/2026)** : la reprise à l'aveugle a marché sur le vrai bras. Deux défauts vus : (1) arrêt avec
« les 3 points restants ne sont pas atteignables d'ici » (pince à la verticale, points du fond à 60°) → `apprendre_visee` repasse
par un point déjà appris qui rapproche de la bonne inclinaison (« relais ») ; (2) pions posés 20 à 35 mm à GAUCHE ; le socle n'a
pas de jeu (« il bouge mais ça résiste »), et Nicolas voit : « il s'écarte, rebascule un peu à gauche et repose le pion vers la
gauche ». Cause supposée : le bras appuyé sur le pion se détend à l'ouverture ; et le décalage de 6 mm à droite était refusé en
silence après un appui (garde de table). Corrigé : appui relâché de 4 mm avant d'ouvrir (`RELACHE_APPUI`), décalage rétabli.
Essayé en simulation seulement : à confirmer sur le bras ; si ça ne suffit pas, essayer APPUI 6 puis 0 dans `mes_reglages.txt`.
**29/11/2026, ronds bleus sur les marqueurs** (capture de Nicolas) : la distance des ronds au socle est recalculée d'après la visée
apprise (`emplacements`, `bras/jouer_morpion.py`) ; après le nouvel apprentissage, les ronds extérieurs étaient tombés sur les
marqueurs du bas (c'était la vraie cause du « hors de vue »). Règles ajoutées : rond à 90 mm au moins du centre d'un marqueur,
dans la vue de la caméra, à 110 mm au moins d'un autre rond. Par le calcul : extérieurs vers X ±266, Y 257. Vérifié par le calcul seulement.

**Suivi des essais : `SUIVI_ESSAIS.md` à la racine (accepté par Nicolas le 29/11/2026, suite au contre-audit
`AUDIT_CHATGPT_2026-11-29.md`).** Tableau observation / hypothèse / correctif / essai réel / résultat. À tenir à jour à chaque
retour de Nicolas ; ne pas empiler un nouveau correctif sur une ligne encore « à essayer » du même sujet. Désaccord avec l'audit :
la hauteur de l'axe de l'épaule est bien 179 mm par le calcul (78 + 6 de pied + 95), pas 173 ; jamais mesurée en vrai.
**30/11/2026, banc du doigt : poulie déportée** (photo de dessus de Nicolas). Au dessin, les gorges sont à ±1,2 mm du plan du doigt ;
sur la photo elles sont ≈ 8 mm trop loin du servo (lecture de photo, pas une mesure) et l'axe doré se voit entre servo et palonnier,
alors que le dessin suppose le moyeu du palonnier côté servo, disque au ras du bout de l'axe (supposition jamais mesurée).
Demandé : cloison → face extérieure du disque blanc (7,4 au dessin), pattes plaquées ou non, sens du palonnier. Rien de redessiné.
**30/11/2026 : Nicolas a commandé un coffret de vis M2,5 inox « Okeno Select », 1020 pièces** (capture Amazon, pas reçu) : M2,5 × 4, 6,
8, 10, 12, 16, 20, 25 en deux formes de tête (cylindrique à six pans creux et bombée), écrous et rondelles M2,5. Pour le moyeu du
socle : 2,5 mm de plastique sous la tête au dessin, donc une M2,5 × 6 donnerait 3,5 mm de prise (2,8 aujourd'hui) ; au-delà, il
faut d'abord MESURER la profondeur de filet du palonnier du STS3215 (jamais mesurée : trous traversants ? épaisseur du disque ?)
pour qu'une vis ne touche pas le boîtier du servo dessous. Vérifier aussi à réception la longueur réelle sous tête et que la
tête entre dans le creux du moyeu.
Suite (Nicolas, 30/11/2026, 2e photo) : **palonnier à fond, moyeu côté servo, servo plaqué contre la cloison** : le montage est
conforme, l'écart vient d'une cote du dessin (les versions successives du générateur ont toutes la même hauteur de gorges : pas un
mélange de versions). Les photos ne permettent pas de dire si c'est le doigt ou la poulie qui est mal placé. Demandé, au pied à
coulisse, depuis la face de la cloison côté poulie : → milieu du doigt et → milieu du tambour à fils (15,3 mm au dessin pour les deux).
Suite (30/11/2026, photo avec pied à coulisse + « la poulie s'appuie sur le palonnier seulement ») : **la poulie ne coiffe pas le
disque du palonnier** (creux Ø 17,8 trop juste : +1,2 mm) et, lu sur la photo (pas une mesure), **la sortie du servo dépasse la
cloison d'environ 11 mm jusqu'au disque blanc contre 6,2 au dessin**. Cause probable : la chaîne de hauteurs du SCS0009 notée le
25/11 (dessous des pattes 17,0 ; « 20,6 dessus de la partie ronde » ; axe dépassant de 3,8 → bout de l'axe à 24,4) contient une
interprétation fausse. Demandé sur un servo de RECHANGE avec son palonnier rond monté à fond : dessous des pattes → face extérieure
du disque (7,4 au dessin) ; dessous du boîtier → face extérieure du disque (24,4 au dessin). Correction prévue ensuite : cotes du
servo dans `main/generer_banc_doigt.py`, creux de la poulie agrandi, et nouvelle console (doigt déplacé) plutôt qu'un nouveau banc.
**Mesuré par Nicolas le 30/11/2026 sur le banc monté, depuis la face de la cloison (pied à coulisse, mâchoires tenues au-dessus des
pièces : ± 1 mm) : milieu du doigt 13,6 mm ; milieu du tambour à fils 21,6 mm** (15,3 au dessin pour les deux). Déduit (pas une mesure
directe) : face extérieure du disque du palonnier à 12,5 mm du dessous des pattes (7,4 au dessin), soit le disque à 29,5 mm du
dessous du boîtier. **Corrigé dans `main/generer_banc_doigt.py`** (`PATTES_AU_DISQUE = 12.5`) : creux de la poulie Ø 18,3 (0,4 de jeu
au rayon), plan du doigt déplacé de 5,1 mm (20,4 mm de la cloison) par une NOUVELLE CONSOLE à trous oblongs (réglage ± 3 mm, pour
absorber l'incertitude des mesures) ; banc, étrier, rondelles et doigt inchangés (volumes identiques, vérifié). À réimprimer :
`banc_doigt_poulie.stl` et `banc_doigt_console.stl`. Leçon : pour un servo, demander la cote TOTALE « appui → face du palonnier
monté », pas une chaîne de petites cotes à additionner.
**Précision de Nicolas (30/11/2026) : jusqu'ici le doigt était vissé directement sur les trous du montant de la platine, SANS la
console.** Conséquences : le « 13,6 mm » (cloison → milieu du doigt) ne dit rien de la console ; le doigt était 4 mm trop bas
(épaisseur de la console) et plus près de la poulie que prévu, donc les fils partaient aussi en biais en hauteur : les essais au
moteur du 28-29/11 (course de 113° puis 200°) sont à refaire avec la console avant d'en tirer quoi que ce soit. La mesure du
tambour (21,6 mm) ne dépend pas du doigt : la correction de 5,1 mm et la nouvelle console restent valables.
**30/11/2026, essai de Nicolas (morpion, touche A)** : 1re passe complète, 13 points, écart moyen 18 mm, surtout « plus près » (15 à
26 mm) ; 2e passe, avec la visée tout juste apprise : **8, 7, 7 et 1 mm**, côté 2 à 6 mm : le lâcher (appui relâché de 4 mm +
décalage de 6 mm) ne repousse plus le pion à gauche sur ces poses. Le rond extérieur gauche (X −266, Y 257) n'a pas été vu à la
1re passe (pion sans doute posé hors champ avec l'ancienne visée : à revoir à la prochaine passe, ne rien changer avant).
Défaut trouvé : la 2e passe s'est arrêtée après 4 points (« les 10 points restants ne sont pas atteignables ») → dans
`apprendre_visee`, la pose à l'inclinaison de la prise est maintenant essayée d'abord pour tout point (simulation seulement).
**30/11/2026 au soir, 3e passe de Nicolas (13 points d'une traite, APPUI = 6)** : écart moyen 17 mm, pire 53. Analyse en angle autour
du socle : **après une rotation vers la gauche, le pion arrive 1,6 à 8° trop à gauche ; après une rotation vers la droite, +0,4 à
+1,3° seulement** (une exception sur 13). Ce n'est donc plus le lâcher : c'est du JEU EN ROTATION au socle (Nicolas, le 29/11 : « le
socle bouge gauche droite mais ça résiste » : j'avais conclu à tort « pas de jeu »). Parade logicielle : `RATTRAPAGE_SOCLE = 6`
(`bras/aller_point.py`), le socle dépasse de 6° à gauche puis revient, pour arriver toujours par le même côté (simulation
seulement). La vraie réparation est mécanique : à localiser (vis M2,5 du moyeu, trous ovalisés, jeu propre du servo) ; demander
de combien de mm la pince bouge de côté à la main, courant branché. Les écarts en distance restent de 5 à 17 mm « plus près ».
Leçon : analyser les écarts en ANGLE et selon le sens d'arrivée du socle, pas seulement en X/Y.
**30/11/2026, Nicolas : « quand le bras part en avant, le bâti bouge un petit peu, il tremble un peu vers l'avant ».** Jeu en BASCULE
(en plus du jeu en rotation) ; pas encore localisé : bâti de l'épaule sur le plateau (4 vis), plateau sur ses 2 roulements 6807,
moyeu sur le palonnier, ou socle sur la table (serre-joint). Demandé : poser un doigt à cheval sur chaque jonction pendant que le
bras avance. Ne rien redessiner avant de savoir laquelle bouge.
**Localisé par Nicolas (30/11/2026) : le socle n'est tenu sur la table que par UN serre-joint, à DROITE ; il se décolle à GAUCHE**
quand le bras s'allonge. Cause mécanique très probable des écarts à gauche (les pires poses sont du côté gauche : −8° à −46°,
−3,9° à −28°) et d'une partie des écarts de distance. À faire avant tout autre réglage : tenir aussi le côté gauche (2e serre-joint,
ou socle vissé sur une planche elle-même serrée), puis refaire A. `RATTRAPAGE_SOCLE` reste en place mais n'est peut-être plus
utile : à juger sur la passe suivante (le mettre à 0 si les écarts gauche / droite sont devenus égaux sans lui).
**30/11/2026 : il MANQUAIT des vis au moyeu du socle** (il en manquait 2 sur 4 ; Nicolas les a remises).
Deuxième incident en trois jours sur ces vis M2,5 de 5,3 mm (2,8 mm de prise). Avec le socle tenu d'un seul côté sur la table, cela
fait DEUX causes mécaniques pour les écarts de la soirée : les journaux du 29 et du 30/11 ont été pris avec un socle défectueux,
ne plus rien en déduire sur le lâcher ni sur la visée. Prochaine passe = référence, une fois les 4 vis en place et le socle tenu
des deux côtés. Chercher les vis tombées (dans la base, près du servo n° 1) avant de remettre sous tension.
**30/11/2026, après la remise des 2 vis du moyeu : « ça ne vise plus du tout ».** Capture : la pince descend ≈ 5-6 cm à gauche du pion
(≈ 10°), et Nicolas confirme : **socle droit sur la table, mais bras au repos qui part à gauche** → le plateau s'est replacé de
≈ 10° sur le servo. Remède existant, pas de code nouveau : `bras\tester_socle.bat`, commande `e` (force coupée, plateau aligné à la
main parallèle à la base, le servo prend cette position comme milieu 2048), puis F et A. À refaire après tout démontage du moyeu.
**30/11/2026, socle recentré (`tester_socle`, commande `e`) : la visée de côté est revenue** (3 points appris à 10 mm). Reste : « elle
prend le pion avec le haut des mâchoires, donc au bout d'un moment ça sort » (capture : pion au bout des mâchoires). Limite de
principe de l'apprentissage « poser puis regarder » : il ne voit PAS la profondeur de prise (un pion tenu au bout est posé depuis
le bout, il arrive pile). Ajouté : réglage **`AVANCE`** dans `mes_reglages.txt` (`correction.AVANCE`, mm plus loin à la prise ET à la
pose ; retranché dans `apprendre` pour ne pas être appris deux fois). Calcul vérifié, pas essayé sur le bras. Piste pour plus
tard : une butée au fond de la pince, ou mesurer la profondeur de prise à la caméra, pour ne plus dépendre d'un réglage à la main.
**30/11/2026 : AVANCE = 10 n'a rien arrangé** ; Nicolas : « je pense que la mâchoire touche la table, donc il ne peut plus avancer ».
Hypothèse (à vérifier par la feuille de papier sous les mâchoires) : socle maintenant à plat → bout des mâchoires plus bas, il
frotte. Ajouté : réglage **`LEVER`** (mm, 0 à 15) dans `mes_reglages.txt` = garde de table `MARGE_TABLE` portée à 20 + LEVER pour la
session (prise, pose, contrôles ; l'appui reste relatif à cette garde). Par le calcul, le plateau reste atteignable avec 5 et 8.
Pas essayé sur le bras. Ne changer qu'UN réglage à la fois : remettre AVANCE à 0 avant d'essayer LEVER.
**30/11/2026, passe avec AVANCE = 10 ET LEVER = 10 (deux réglages changés à la fois)** : poses à 60° très bonnes (2, 5, 10 et 1 mm,
gauche et centre) ; les 3 poses du côté droit, prise et pose à 45°, arrivent 20 à 31 mm à gauche et ≈ 20 mm trop près, pion « pris
de plus en plus en bout, puis il tombe ». Lecture (calcul, pas vérifié) : `hauteur_prise` garde le point le plus BAS de la pince à
22 mm + LEVER de la table quelle que soit l'inclinaison ; sur un pion de 40 mm il ne reste que le haut du pion pour les mâchoires,
et LEVER fait aussi choisir plus souvent 45° (la pince « à plat » devient possible plus près). **LEVER au-delà de 3 est donc à
éviter avec les pions de 40 mm.** Le 45° reste indispensable : sans lui les cases 1, 2, 3 sont hors de portée (calcul). Le « ça
touche la table » n'a pas été vérifié à la feuille de papier. À reprendre : LEVER = 0, AVANCE = 10, un seul réglage à la fois.
**30/11/2026, Nicolas : « LEVER 20, AVANCE 30, ça paraît pas mal »** (essai de son initiative). Attention : le programme plafonne LEVER
à 15, donc l'essai tournait en réalité avec LEVER = 15 et AVANCE = 30. Cela CONTREDIT ma lecture précédente (« pas plus de 3 ») :
ne plus l'affirmer ; c'est le bras qui a raison. Pas encore de chiffres (ligne « Visée apprise… » demandée). Si ces valeurs se
confirment, elles disent que le modèle de la pince dans le programme (hauteur du bout des mâchoires, profondeur de prise) est faux
d'environ 15 mm en hauteur et 30 mm en distance : à remesurer sur la pince V4 plutôt que de garder deux gros réglages.
**30/11/2026, passe de référence (socle réparé et recentré, LEVER = 15 effectif, AVANCE = 30)** : 12 points appris, aucun pion tombé,
écart moyen 14 mm. Les écarts restants sont de CÔTÉ et réguliers : −2,6 à −4° (12 à 24 mm à gauche) sur les points de droite,
−1 à −2° au centre, 0 à +1° à gauche ; en distance, 2 à 13 mm « plus loin » (23 au rond extérieur droit). Ajouté : réglage
**`VISEE_COTE`** (0 / 1) dans `mes_reglages.txt` → `trier.VISEE_COTE` : la touche A apprend aussi l'écart de côté, borné à 6° par
point (`COTE_MAX`) ; en simulation (bras qui dévie de 2°), la 2e passe tombe à 2 mm. Connu : avec AVANCE = 30 un pion posé sur la
rangée du fond ne peut plus être REPRIS (« hors de portée ») : sans effet en partie, il suffit de le remettre au milieu pour A.
**30/11/2026, première partie depuis la réparation du socle** : les 4 pions de Câlin sont reconnus sur leurs ronds bleus (à côté des
marqueurs), Nicolas joue en 5, Câlin choisit la case 7 et s'arrête : « Erreur (HorsDePortee : coude à −91° … 286 mm du socle) ».
Défaut de `plan_du_coup` (`bras/jouer_morpion.py`) : `G.angles_pour(*q, None, h, iq)` recalculait le socle de la pose SANS la levée
de 13 mm ; reproduit par le calcul sur les cases 7, 8, 9 (pince à 45° ou 60°, pose surélevée). Corrigé (socle repris de la pose
calculée) ; en plus `lancer_coup` transforme toute `HorsDePortee` en demande d'aide. Calcul seulement, pas rejoué sur le bras.
**30/11/2026 au soir : PREMIÈRE PARTIE COMPLÈTE de morpion, match nul** (objectif de la soirée atteint ; réglages de Nicolas :
AVANCE 30, LEVER 15 effectif ; Câlin a posé en 2, 6, 7 et 9). Deux remarques de Nicolas, deux défauts du programme corrigés
(simulation seulement) : (1) « il ouvre trop grand sa mâchoire, il déplace les pièces voisines » : `marge_de_lacher` donnait UNE
position à `OB.geste_libre`, qui parcourt des segments → aucun contrôle, marge toujours 50 ; réparé, avec la mâchoire fixe
(`deport` dans `obstacles.points_du_bras` / `geste_libre`), marges 50 → 12 ; (2) « il ne prend pas en compte que mes pièces sont plus
hautes » : `Joueur.obstacles` donne aux pièces de Nicolas la hauteur `HAUTEUR_ADVERSE` (réglage, 60 mm par défaut : hauteur réelle
à faire mesurer). Idée de Nicolas : espacer les cases ; pas fait : la rangée du fond est en limite de portée, seul un élargissement
de côté est envisageable, à calculer avec son `correction_point.json` (mon essai de calcul sans ce fichier n'était pas fiable).
**Mesuré par Nicolas (30/11/2026) : ses pièces de morpion font 60 mm de haut** (les pions de Câlin : 40) → `HAUTEUR_ADVERSE = 60`,
la valeur par défaut est la bonne. Impression des phalanges corrigées (capture PrusaSlicer) : couchées sur le flanc, avec un
support sous la languette (elle est à 4,5 mm du plateau) ; `main/LISEZ-MOI.md` disait à tort « sans support », corrigé. La fente
entre les oreilles s'imprime en pont, sans support avec le réglage « sur le plateau uniquement » : à contrôler à la main.
**30/11/2026, deuxième partie : blocage sur « Quelque chose de grand couvre le plateau »** (capture : cases 4 et 5 jouées, grosse
pièce sombre en 5 marquée « trop gros : pas un pion », coup de Nicolas en 3 jamais lu). `surveiller` attendait que tout « trop
gros » disparaisse du plateau. Corrigé (`Joueur.taches_genantes`) : un « trop gros » qui ne couvre que des cases déjà jouées ne
bloque plus, ces cases gardent leurs pions dans la grille vue ; et `Joueur.obstacles` ajoute comme obstacle toute case jouée dont
la pièce n'est plus vue seule. Cas de la capture rejoué par le calcul (coup en 3 reconnu), pas sur le bras. Reste vrai : une pièce
plus large que `TAILLE_MAX` posée comme NOUVEAU coup n'est pas reconnue (le message le dit) : faire jouer Nicolas avec ses pièces
habituelles (31 à 51 mm vus).
**30/11/2026, journal de deux parties (réglages AVANCE 30, LEVER 15)** : la 2e est COMPLÈTE (match nul), 4 poses de Câlin sur 4,
dont une « Raté ! Mon pion devrait être en case 4 » rattrapée par Nicolas. Ouvertures au lâcher : 79-81 mm sans voisin, 69, 45 et
42 mm près d'une pièce → le contrôle des voisins fonctionne. Défaut trouvé : en case 4 (rien à gauche) l'ouverture tombait au
minimum à cause de la pièce de la case 5, côté mâchoire FIXE ; `marge_de_lacher` écarte maintenant les voisins déjà touchés pince
fermée (calcul : marge 40 au lieu de 12). Non expliqué (ligne M23 du suivi) : dans la 1re partie, des pièces voisines « disparues »
après les poses en 7 et en 6 ; ne rien changer avant de savoir à quel moment du geste elles bougent. Poses à 45° sur les rangées
du milieu et du fond, 60° sur la rangée proche ; la rangée du fond se pose même à 30° (case 3).
**30/11/2026 : Nicolas va jouer avec des pions CARRÉS de 36 × 36 × 40 mm** (son idée ; fichier `objets/sortie/pion_carre_36x40.stl`,
`objets/generer_pions.py`, 5 à imprimer). Avec eux : `HAUTEUR_ADVERSE=40` dans `mes_reglages.txt`. Pas encore imprimés ni essayés :
vérifier à l'écran qu'un pion posé en partie est marqué « toi ».
**30/11/2026, poulie du doigt réimprimée (photo)** : le creux agrandi fonctionne, **la poulie coiffe maintenant le palonnier** (disque
blanc caché) ; la nouvelle console est imprimée et montée. Mais gorges sales : leurs plafonds à plat (1,5 mm au-dessus du vide)
s'effondraient. **Poulie redessinée : gorges à toit en pente de 45°**, chapeau évasé partant du fond de la 2e gorge
(`main/generer_banc_doigt.py`) ; plan médian des fils inchangé, console et banc inchangés ; contrôle sur le STL : les seuls
plafonds restants sont dans le creux du palonnier (support « sur le plateau uniquement »). Hauteur 19,1 mm. À réimprimer.
Leçon : dans une pièce imprimée, pas de gorge à flancs droits perpendiculaire au sens d'impression ; toit à 45°.
**30/11/2026, prémontage du banc du doigt (photo de dessus)** : console et poulie neuves en place, base du doigt tenue par une
seule vis. Le fil part encore en biais (≈ 10°) : le doigt reste ≈ 5 mm trop près du servo (lecture de photo). Ma déduction de
20,4 mm (cloison → tambour) était donc trop courte de quelques mm (la mesure de 21,6 était prise à l'œil, mâchoire au-dessus de
la poulie). Demandé : pousser la console à fond à l'opposé du servo (trous oblongs, 3 mm) et dire l'écart restant en mm ; si ça
ne suffit pas, nouvelle console décalée de la valeur MESURÉE, avec des trous oblongs plus longs.
**30/11/2026 au soir : la console du prémontage était l'ANCIENNE** (photo de Nicolas : 4 trous ronds, « pas du tout oblongs »). Le
fichier du dépôt était bon (42 × 41,1 mm, 2 trous oblongs, vérifié sur le STL), mais il portait le même nom que l'ancien (42 × 36,
trous ronds). Le biais de ≈ 5 mm vu au prémontage est donc le déplacement prévu de 5,1 mm, pas une erreur de la déduction : ne
rien redessiner. Fichier renommé **`banc_doigt_console_reglable.stl`**. Leçon : une pièce corrigée change de NOM de fichier, et
on dit à Nicolas à quoi la reconnaître (une cote, un détail visible).
**01/12/2026, reçu par Nicolas (photos, rien de mesuré ni branché)** : bloc **LEICKE 12,0 V 10,0 A 120 W** (modèle FJ-SW202712010000,
PN NT03015 ; le pictogramme de l'étiquette annonce le + au centre : à confirmer au multimètre) ; webcam **UGREEN « USB Ultra HD
Webcam » 4K 30 i/s, mise au point automatique, 2 micros** (ce n'est donc pas la FineCam Lite ni une 2e C270) ; anneaux **WS2812B
12 LED, livrés SANS fils** (pastilles à souder : Nicolas a-t-il un fer à souder ? pas demandé jusque-là) ; un adaptateur jack →
bornier à vis **MÂLE** (repères + et − moulés). Problème signalé : le bloc sort lui aussi par une fiche mâle, il faut l'adaptateur
FEMELLE (demandé à Nicolas s'il était dans le sachet). Pas encore vus : micro-servos MF90, ESP32, carte à borniers.
Suite du colis (photos du 01/12/2026) : **cartes ESP32 à 38 broches, USB-C** (module ESP-32 WROOM, boutons RST et BOOT) ; **carte à
borniers « FOR ESP32 / V4 Goouuu TERMINAL ADAPTER », 19 bornes par côté** (c'est bien le modèle 38 broches ; écartement des deux
rangées à vérifier en présentant la carte, sans forcer) ; **coffret Okeno M2,5 reçu** (M2,5 × 4 à 25, écrous, rondelles).
**Pas reçu : la carte de servos** (et rien dit des 4 STS3215 ni des micro-servos MF90). Demandé pour le moyeu du socle, sur un
servo STS3215 de RECHANGE : visser à la main une M2,5 × 8 dans un trou du palonnier jusqu'à l'arrêt et mesurer ce qui dépasse
sous la tête → profondeur de filet disponible, avant de choisir la longueur des nouvelles vis.
Dit par Nicolas (01/12/2026) : **il a un fer à souder ; les 4 STS3215 sont arrivés** (à numéroter un par un, 11 à 16 pour le bras 2) ;
**pas d'adaptateur jack femelle**. Il propose de couper la fiche du bloc LEICKE : conseillé d'aller alors DIRECTEMENT sur le
bornier DC+ / DC− de la carte Waveshare (pas par l'adaptateur mâle : une fiche jack n'est pas faite pour 10 A), bloc débranché du
secteur pour couper, couleurs des fils intérieurs inconnues → polarité repérée au multimètre avant tout branchement.
**01/12/2026, morpion : les pions carrés imprimés en ROSE ne sont pas reconnus** (capture : pion en case 5, sans étiquette). Lu sur
la capture : le rose pâle a la même clarté que le bois et un écart de teinte de ≈ 15 pour un seuil de 18. Ajouté dans
`camera/objets.py` une règle « rose » (`SEUIL_ROSE = 5` : plus rouge ET moins jaune que le fond) ; essayée sur la capture
seulement (pion entier pris, rien de pris sous une ombre ou une lumière changée simulées). Si un pion rose reste mal vu sur la
table réelle : demander une capture, ou imprimer les pions dans une couleur franche (bleu, vert, rouge, blanc).
**02/12/2026, doigt : « les phalanges avec le fil réagissent bien »** (Nicolas, phalanges corrigées du 29/11 réimprimées). Pas encore
précisé : essai à la main ou au servo, fermeture complète ou non, console réglable montée ou non. Question de Nicolas sur la
poulie : le fil du bas remonte par sa fente à travers la gorge du haut ; réponse donnée : pas de coincement en marche (les deux
fils sont fixes par rapport à la poulie à cet endroit), mais monter et tendre le fil du BAS en premier.
**02/12/2026, poulie du doigt : supports impossibles à retirer du creux du palonnier** (Nicolas ; sans support, PrusaSlicer annonce
« points d'ancrage de pont en l'air » : capture). Son imprimante : **Prusa Core One, PETG, buse 0,4, couches 0,2** (lu sur la capture).
Poulie redessinée (`main/generer_banc_doigt.py`) : plafond du creux en ponts droits sur 3 couches (bande de 6 mm dans l'axe des
3 trous, refermée en travers à la couche suivante, logement carré 6 × 6 pour la tête de la vis centrale), plafond à 0,6 mm
au-dessus du disque. Fichier renommé **`banc_doigt_poulie_sans_support.stl`**, à imprimer SANS support. Contrôle couche par couche
par le calcul ; pas encore imprimée. Leçon : un plafond percé de trous ne se ponte pas ; ouvrir une bande droite puis la refermer.
**02/12/2026, morpion, « on y est presque » (Nicolas)** : (1) la pince a gardé un pion en remontant, « pas assez ouvert » ; (2) en
posant sur la rangée du FOND (cases 1 à 3) elle renverse « systématiquement » les pions du milieu. Rien corrigé : la cause n'est
pas établie et le geste ne se rejoue pas par le calcul sans son `correction_point.json` (avec AVANCE 30 et une visée vide, la
rangée du fond sort de portée). Constaté dans le code : `plan_du_coup` contrôle l'ALLER avec le pion tenu, mais pas le RETOUR
pince grande ouverte ; `monter_droit` abandonne sans rien dire quand la montée sort de portée (par le calcul, elle reste possible
à 2-10 mm près de la limite de pose). Demandé : le moment où les pions tombent, ce qui les touche, et le journal d'un coup au fond.
**02/12/2026, journal d'une partie complète (match nul ; réglages AVANCE 30, LEVER 15, VISEE_COTE 1, HAUTEUR_ADVERSE 40 ; pions
carrés bleus de Nicolas bien reconnus « toi »).** (1) Pion gardé en case 9 : pince ouverte à 43 mm seulement (pièce en case 8) ; à
51 mm et plus le pion est toujours lâché → un pion de 31 × 40 reste coincé en travers sous sa diagonale. Corrigé dans
`trier.lacher_doucement` : ouverture en deux temps (décalage vers la mâchoire fixe jusqu'à `DECALE_MAX` = 12 mm, puis réouverture
d'autant), vérifié sur un faux bras seulement. (2) Pose en case 2 qui heurte la pièce de la case 5 : rejoué par le calcul avec les
angles du journal (il faut `B.regler_longueurs([1..6])` pour retrouver ses angles : sans cela le bras est compté 49 mm trop
court) : 28 mm de marge sous les mâchoires au-dessus d'une pièce de 40 mm, à 45° ; le bras fléchit, donc contact réel plausible.
Rien corrigé : choix à faire avec Nicolas (demander de l'aide, lâcher de plus haut, pièces plus basses). Au démarrage le
programme annonce « la case 3 est hors de portée » : à surveiller.
**Deuxième bras (Nicolas, 02/12/2026) : il commence le montage ; « les trous du socle n'étaient pas bien alignés avec ceux du
servo ».** Pas encore précisé lesquels (moyeu ↔ palonnier, ou base ↔ boîtier du servo) ni de combien : demandé, avec photo, avant
toute réimpression.
**02/12/2026, suite : c'est le DESSOUS DES MÂCHOIRES qui heurte la pièce du milieu** (Nicolas). Corrigé dans `bras/jouer_morpion.py`
(`plan_du_coup`) : `FLECHE = 25` mm de marge en plus au-dessus de chaque pièce pour le contrôle de la pose (le bras allongé
fléchit), et nouvelle variante de pose `LEVE_HAUT = 15` mm (pion lâché plus haut, sans appui) quand la pose normale est refusée.
Calcul seulement. Si le pion lâché de plus haut se couche : baisser LEVE_HAUT ou revenir à « Câlin demande de l'aide ».
**Deuxième bras, précisé par Nicolas : ce sont les 4 trous du MOYEU (vis M2,5 sur le disque du servo) qui tombent mal.** Au dessin :
cercle de Ø 13,45 (`CERCLE_TROUS`, `socle/generer_socle.py`), déduit le 08/11 de « bords intérieurs 10,3, extérieurs 16,6 », ce
qui donnerait des trous de Ø 3,15 : incohérent avec du M2,5 taraudé, donc cote douteuse. Piste : des vis forcées de travers
expliqueraient aussi les desserrages répétés du socle du bras 1. Demandé : entraxe de deux trous OPPOSÉS du disque (bord à bord
+ diamètre d'un trou) sur un servo de rechange, et la même mesure sur le moyeu imprimé. Rien redessiné avant.
**Mesuré par Nicolas (02/12/2026), disque du palonnier STS3215 : 16,1 mm d'un bord extérieur à l'autre de deux trous opposés,
trous de Ø 2,5** → cercle des 4 trous **Ø 13,6** (13,45 au dessin : 0,075 mm d'écart au rayon, absorbé par les trous de passage de
2,9). Le diamètre du cercle n'est donc PAS la cause du mauvais alignement du moyeu : ma piste était fausse. Restent : trous du
moyeu imprimés trop petits ou déformés, ou moyeu (centré par les roulements) pas dans l'axe du servo (logement du servo dans
la base). Demandé : les mêmes mesures sur le moyeu imprimé, et si les 4 trous sont décalés du MÊME côté. Rien redessiné.
Nicolas (02/12/2026) ne redémonte PAS le socle du bras 2 pour mesurer le moyeu. Répondu : par le calcul le cercle des trous est bon
(13,45 dessiné, 13,6 mesuré) ; la cause du mauvais alignement reste inconnue. Ne pas redemander le démontage ; à reprendre
seulement si les vis du moyeu du bras 2 se desserrent ou si le plateau prend du jeu.
**02/12/2026 : le Hobbywing UBEC 10A 2-6S est arrivé** (photo, encore dans sa boîte, rien branché). Étiquette : tableau à 3 plots,
**6,0 V = AUCUN cavalier** (3 points nus), 7,4 V = cavalier sur deux plots d'un côté, 8,4 V = sur les deux de l'autre côté (lecture
du dessin : à confirmer sur la notice) ; entrée marquée « SW + − », fils rouge et noir des deux côtés. Avant tout servo : regarder
s'il y a un cavalier monté d'origine, mesurer la sortie à vide au multimètre (6,0 V attendu), repérer ce qu'il y a au bout des fils.
Il remplacera le convertisseur 5 V (GRELUMA) sur la carte de la main ; le doigt d'essai tourne aujourd'hui en 5,1 V.
**Programme annoncé par Nicolas pour le 03/12/2026** : essai du doigt (poulie sans support, console réglable), fin de l'impression
des pièces du socle du bras 2, montage socle + épaule STS3095, contrôle AVANT de monter le coude et le reste. UBEC remis à plus
tard. À lui rappeler à ce moment : bride de l'épaule, contrôle au niveau à chaque étape (sa décision du 24/11), servos neufs à
numéroter un par un, pas de carte de servos pour le bras 2 tant que la 3e n'est pas livrée, butées et limite de couple du STS3095
avant tout mouvement au moteur.
**Tête : Nicolas veut la modéliser EN PARALLÈLE du bras 2 (02/12/2026).** Ordre déjà décidé le 27/11 : cou sur pied de table, puis
crâne, puis yeux et oreilles, puis tissu. Compte des STS3215 : 13 en tout, 6 au bras 1, 5 au bras 2 (son épaule est un STS3095) →
il en reste 2 pour le cou ; 2 roulements 6807 réservés à sa rotation. Proposé : étage « tourner » = le socle du bras tel quel (à
imprimer une 3e fois), étage « hocher » à dessiner. Mesures demandées AVANT tout dessin : webcam UGREEN (corps, pied, câble,
poids), anneaux de LED (Ø extérieur, Ø du trou, épaisseur), poids visé de la tête ; micro-servos MF90 : pas encore reçus.
**Webcam UGREEN de la tête, mesurée par Nicolas (03/12/2026, photos au pied à coulisse)** : corps **81,5 mm de long, 25,8 mm de
haut** (façade à bouts arrondis, objectif au centre, un micro à chaque bout) ; pince de fixation **42,4 mm de large**, reliée au
corps par une petite rotule, avec un **insert en laiton au milieu de la pince** (pas de vis de pied photo 1/4" probablement : à
confirmer). 4e photo illisible (reflet sur l'afficheur, « 1?,5 » : épaisseur de la pince repliée ?). Manquent : épaisseur du corps
d'avant en arrière (bosse arrière comprise), la valeur de la 4e photo, poids, longueur du câble, si la pince se démonte.
Webcam UGREEN, 4e mesure précisée par Nicolas : **14,5 mm** (sur la photo, les mâchoires serrent la pince de fixation repliée :
c'est son épaisseur, à faire confirmer). Manquent toujours : épaisseur du corps d'avant en arrière, poids, câble, pince démontable ou non.
Webcam UGREEN : **câble de 2 m** (Nicolas, 03/12/2026) ; il sort à l'arrière du corps (photo). Manquent : épaisseur du corps, poids, pince démontable ou non.
Webcam UGREEN, suite (Nicolas, 03/12/2026, 2 photos) : **la pince ne se démonte PAS** (rotule fixe sous le corps) ; **épaisseur du
corps 23,6 mm** ; l'**insert en laiton fileté est sous la pince, au milieu d'un patin carré antidérapant** (pas de pied photo 1/4"
très probable, pas vérifié avec une vis) ; la pince a un volet articulé, le câble sort à l'arrière. Conséquence pour le dessin :
la webcam se monte AVEC sa pince, tenue par une vis dans l'insert ; la rotule servira à régler la visée. Reste : poids, et
hauteur totale corps + rotule + pince repliée (du dessus du corps au dessous du patin).
Webcam UGREEN, fin des mesures (Nicolas, 03/12/2026) : **45,8 mm de hauteur totale**, du dessus du corps au dessous de la pince
repliée (photo au pied à coulisse) ; **insert en laiton : Ø ≈ 6,2 à l'entrée** (« a priori ») → pas de pied photo 1/4"-20 (6,35) très
probable plutôt que M6 (6,0), NON vérifié avec une vis : ne pas dessiner la fixation sur une vis M6 sans essai. Reste : le poids.
Encombrement à loger derrière le front : 81,5 × 45,8 de haut × ≈ 42 de profondeur (pince de 42,4), câble à l'arrière.
**Anneaux de LED mesurés par Nicolas (03/12/2026) : Ø extérieur 49,6, Ø du trou 35,9** (couronne de 6,85 mm). Photo du dos : marqué
« CQMCU WS2812-12 », **4 grosses pastilles oblongues DI · 5V · GND · DO** côte à côte, **3 petits trous de fixation** dans la couronne
(diamètre et position non mesurés). Manquent : épaisseur avec les LED, Ø des 3 trous. Nicolas : « je suis nul en soudure » →
prévoir le câblage le plus simple : 3 fils par anneau (DI, 5V, GND), un anneau par broche de l'ESP32 (pas de chaînage DO → DI),
le 3e anneau sert de pièce d'entraînement / de rechange. Lui proposer la méthode pas à pas avant qu'il soude.
Anneaux de LED, fin des mesures (Nicolas, 03/12/2026) : **épaisseur 2,8 mm LED comprises ; 3 trous de fixation de Ø 2,2** (position
sur la couronne non mesurée). Les vis M2,5 du coffret n'y passent pas ; les petites vis Ø 2,1 × 4,3 fournies avec les STS3095
(6 par servo) y passeraient, mais leur prise dans le plastique serait courte : au dessin, tenir plutôt l'anneau par un logement et
une bague clipsée, sans compter sur ces trous. Récapitulatif anneau : Ø 49,6 / 35,9 × 2,8, pastilles DI · 5V · GND · DO au dos.
Nicolas a des **vis M2** (dit le 03/12/2026 ; longueurs et forme de tête pas encore dites) : les 3 trous Ø 2,2 des anneaux de LED
peuvent donc servir à les fixer. À demander avant de dessiner : longueurs sous tête disponibles, diamètre de tête, et la position
des 3 trous sur l'anneau (distance bord à bord de deux trous, ou du centre d'un trou au bord extérieur).
**03/12/2026, banc du doigt monté avec les bonnes pièces (photo de dessus)** : console réglable, poulie sans support, base du doigt
à 2 vis, fils posés (1 tour et demi par fil, convenu avec Nicolas : la gorge de 1,5 mm admet plusieurs tours de tresse de 0,28).
Les fils partent presque droit. La console est en BOUT de fente, à l'opposé du servo : si une console est redessinée un jour,
décaler le doigt de 2 à 3 mm de plus (≈ 23 mm de la cloison au lieu de 20,4) pour retrouver du réglage des deux côtés.
**03/12/2026, 1er essai au moteur du doigt remonté** : `c` → butée à 1001 (+90° depuis le départ), puis « plus de 200° sans butée »
dans l'autre sens. Lecture : départ vers la position 694, pas au milieu (511) ; la butée à 1001 est collée au bout de course du
servo (1023) ; de l'autre côté un fil est détendu ou glisse. Leçon pour mes consignes : après `m`, ne plus demander de tourner la
poulie à la main (le servo relâché perd son milieu) ; refaire `m` juste avant `c`. Piste d'amélioration du programme, pas faite :
refuser `c` si le départ est à plus de 30° du milieu, et ne pas compter comme butée du doigt un arrêt à moins de 10° du bout de course.
Doigt, 2e essai du 03/12/2026 (servo bien parti du milieu) : butées à **978 et 22**, « course de 280° : trop ». Ce sont les bouts de
course du servo, pas ceux du doigt : les fils ne retiennent pas la poulie. Hypothèse à vérifier (repère au feutre sur les fils) :
la tresse de 0,28 glisse sous les têtes de vis M2,5 du chapeau. Si confirmé : nœud d'arrêt, ou rondelle M2,5 du coffret sous la
tête ; ne pas modifier le programme pour ça.
Doigt, 3e essai du 03/12/2026, fils retendus : **côté tendu trouvé à 899 (+114°, conforme au calcul)** ; côté plié arrêté à 31, au
bout de course du servo (pas le doigt) ; course apprise 889 → 41 (248° pour 221 prévus) ; à 0 % le doigt est tendu. Il reste donc
≈ 30° de mou sur le fil du bas (≈ 2,5 mm). Les fils tiennent sous leurs vis de ce côté-là : l'hypothèse « ça glisse » n'est pas
confirmée, c'était surtout un manque de tension. Avec le plié appris à 41, la commande `p` envoie le servo presque en butée interne :
à refaire après avoir retendu le fil du bas.
Doigt, 4e essai du 03/12/2026 (fil du bas retendu) : butées à 1002 (+143°, bout de course du servo) et 435 (−23°), « le doigt ne se
tend pas du tout ». Le fil du HAUT ne tire plus : la tresse de 0,28 a filé sous sa vis. Le glissement sous les têtes de vis du
chapeau est donc RÉEL (je l'avais écarté trop vite au 3e essai). Remède demandé : nœud d'arrêt + rondelle M2,5 sous chaque tête,
vis M2,5 × 6 du coffret à la place des 5,3 mm. Si ça glisse encore : redessiner l'ancrage (fil pris en chicane entre deux plots,
ou vis qui écrase le fil dans une rainure), au lieu d'un simple serrage sous tête.
Doigt, 5e essai du 03/12/2026, fils remontés pas à pas (nœud + rondelle M2,5, fentes en diagonale servo au milieu, ≥ 1 tour par
fil) : **butées à 854 et 202, loin des bouts de course : les fils tiennent.** Course 191° (221 prévus). Photo à la position « tendu » :
doigt encore plié (≈ 30°, 35°, 45° aux trois charnières). Vérifié par le calcul (`generer_doigt`) : fil du haut et fil du bas
bougent d'autant à 0,3 mm près par charnière sur toute la course, donc pas de tension antagoniste par construction. À départager
avec Nicolas : sens p / t inversé depuis le remontage, ou frottement pris pour la butée (`c 50`).
**03/12/2026, doigt : Nicolas abandonne pour aujourd'hui** (« je n'y arrive pas, et je ne parviens pas non plus à faire passer les
fils dans les gorges »). Cinq essais au moteur dans la matinée, chacun avec un remontage des fils. Conclusion à retenir : la poulie
actuelle est TROP DIFFICILE À CÂBLER (gorges de 1,5 mm, sens d'enroulement à respecter, tresse qui file sous les vis) ; ce n'est
pas un manque d'adresse. Ne plus lui faire refaire ce montage tel quel. Prochaine poulie : gorges larges et ouvertes, un fil =
une demi-poulie bien séparée et repérée, ancrage par la forme (nœud dans un logement), réglage de tension sans tout démonter.
À demander avant de dessiner : de quelles gorges il parle (poulie ou dos des phalanges) et ce qui bloque exactement.
**Précisé par Nicolas (03/12/2026) : c'est la fente de la POULIE qui est trop fine** ; le fil du bas ne descend pas jusqu'à sa gorge,
il reste en haut de la fente. Donc pendant les 5 essais du matin le fil du bas ne travaillait sans doute pas au bon diamètre : ne
rien conclure de ces essais sur le doigt lui-même. **Poulie refaite : fentes 2,4 mm, logements des fils 2,0 mm**, plan médian
inchangé, fichier `banc_doigt_poulie_fentes_larges.stl` (sans support). Leçon : une fente où un fil doit passer à la main fait
2,5 mm au moins une fois imprimée ; 1,4 mm dessiné se referme en partie en PETG.
**03/12/2026, socle du bras 2, photo prise dans le creux du moyeu (plateau posé, sans vis)** : le fond du moyeu est couvert de fils
de plastique (peau du pont) et ses 4 trous sont de petites ouvertures irrégulières, bien plus petites que les 2,9 mm dessinés ; on
voit le métal du palonnier au travers, et la vis centrale par un 5e trou. C'est très probablement LA cause des « trous mal alignés »
du 02/12 : des trous mal formés à l'impression, pas une erreur de cote (le cercle de 13,45 est bon). Remède : repercer les 4 trous
au foret de 3 mm À LA MAIN, plateau sorti, par le bout du moyeu (le plan de montage le prévoyait déjà), ébavurer, reposer, tourner
le plateau jusqu'à voir les 4 trous filetés bien au centre, puis M2,5 × 6. Leçon pour le dessin : ces 4 trous débouchent sur un
pont ; les faire en trou de 3,2 avec un chanfrein, ou prévoir une couche sacrificielle à percer, annoncée dans le plan.
Nicolas (03/12/2026) maintient : « non, les trous ne sont pas en face ». Relecture de sa photo : on voit du métal BRILLANT (le plat
du disque) dans les 4 trous, pas les trous filetés → décalage en ROTATION probable : servo à 2048, les 4 trous du disque ne sont
pas forcément à 45° des côtés de la base, alors que le plateau, lui, les veut là quand il est parallèle à la base. Rien dans le
dessin ne garantit l'angle du palonnier sur sa cannelure. Remède proposé : servo NON alimenté, tourner le disque à la main jusqu'à
ce que ses trous tombent sous ceux du plateau tenu parallèle à la base, visser, puis déclarer cette position comme milieu
(`tester_socle`, commande `e`, comme sur le bras 1). À confirmer par Nicolas : en tournant le plateau, les 4 trous finissent-ils
par tomber en face tous ensemble (rotation) ou jamais (cote fausse) ?
**03/12/2026 : socle du bras 2 MONTÉ, bâti de l'épaule STS3095 vissé dessus** (Nicolas). Pour le moyeu : « en forçant et en
agrandissant les trous, j'ai réussi, mais il faudra solutionner ce truc-là un de ces quatre ». **À faire au prochain redessin du
plateau (demande de Nicolas)** : 4 trous du moyeu nets et plus larges (3,4 mm) ou en haricot de ± 15° pour rattraper l'angle du
disque, fond du moyeu sans pont raté, et une étape du plan de montage qui dit de tourner le disque du servo pour amener ses trous
en face. Non dit : quelles vis il a mises (M2,5 × 6 ?), si le servo a reçu son n° 11 et ses butées avant le montage, si le plateau
est parallèle à la base. Vis forcées dans des trous agrandis à la main : à surveiller (desserrage), comme sur le bras 1.
**Bras 2, contrôles du socle (Nicolas, 03/12/2026)** : vis du moyeu = celles « du coffret » (M2,5 du coffret Okeno, longueur 6 à
confirmer) ; **servo du socle : n° 11, butées réglées** ; **niveau : plateau 0°, épaule (bâti) 0°** (référence pour la suite du
contrôle au niveau, étape par étape). Suite : épaule STS3095, plan `epaule/sortie/plan_montage_epaule_3095.pdf` ; numéro prévu
pour ce servo : **12** (le plan, écrit pour le bras 1, dit « n° 9 » : ne pas le suivre sur ce point).
**03/12/2026, épaule STS3095 du bras 2 : « les trous ne sont pas ouverts »** (photo de la face extérieure de la moitié haute) : les
4 puits Ø 6,4 des vis M3 × 30 et le trou de l'insert du ressort sont bouchés par un disque ; les trous Ø 3,4 de la platine sont
ouverts. Dans le STL les puits débouchent bien (vérifié). Cause très probable (pas confirmée par Nicolas) : pièce imprimée face
extérieure sur le plateau AVEC supports → le trancheur a rempli chaque puits d'une colonne de support (le fond du puits, à
12,9 mm, est un plafond). Remède donné : chasser les colonnes en poussant par le trou Ø 3,4 côté entretoise (clé Allen de 2,5 ou
3), ou les vriller à la pince ; ne PAS percer plus profond que 12,9 mm (appui de la tête de vis). Leçon pour le dessin : un puits
de tête de vis tourné vers le plateau reçoit des supports ; dire dans le plan « sans support » pour cette pièce, ou faire le
fond du puits en cône à 45°.
**Nouveaux inserts M3 de Nicolas (03/12/2026) : « 5,7 × 4,6 »** (compris : 5,7 de long, Ø 4,6 ; à confirmer), plus longs que les
anciens (Ø 4,7 × 3,8). Épaule STS3095 : logements Ø 4,0 × 6,0 de profondeur → ils entrent (0,3 mm de reste au fond), et la vis
M3 × 30 prend 5 mm de filet au lieu de 3,8. Socle du berceau : trou traversant, voir son épaisseur avant d'y mettre un insert
long. Pour tout NOUVEAU dessin : demander lequel des deux types il utilise, et prévoir 6,5 mm de profondeur.
**03/12/2026 au soir : épaule STS3095 du bras 2 MONTÉE** (photo : socle, bâti, berceau, servo, haut du bras à l'horizontale, les
4 M3 × 30 en place, vis des disques posées). Première fois que ce prototype est assemblé : les pièces s'emboîtent. Vu sur la
photo : le socle n'est PAS serré sur la table. Pas encore dit : bride posée ou non, inserts longs ou courts au socle du berceau,
course à la main, niveau du bras. Servo jamais alimenté : n° 12, butées et limite de couple à faire AVANT tout mouvement au moteur.
Épaule du bras 2, contrôles de Nicolas (03/12/2026, servo débranché) : **aucun jeu senti ; niveau du haut du bras 0,6°** (plateau 0°,
bâti 0° ; l'épaule du bras 1 faisait 1,8° avec l'ancien berceau). **Bride : en cours d'impression**, donc pas encore posée. Pas
encore dit : course à la main (butées, frottements), câble, socle serré sur la table.
Épaule du bras 2, course à la main (Nicolas, 03/12/2026) : le STS3095 est **plus dur à tourner à la main** que les STS3215 (normal :
réducteur plus gros) ; le bras va **jusqu'au bas du bâti et jusqu'en haut du bâti**, sans autre point dur : ce sont les pièces qui
arrêtent le bras, pas le servo → butées logicielles à régler quelques degrés AVANT ces deux contacts (angles pas encore relevés).
**03/12/2026 au soir, journal d'une partie complète de morpion (match nul ; mêmes réglages : AVANCE 30, LEVER 15, VISEE_COTE 1)** :
4 poses sur 4 (cases 3, 2, 9, 4), aucune demande d'aide, aucun « Raté ». Premier essai réel des correctifs du 02/12 : case 9 à
côté d'une pièce → ouverture 45 mm, décalage de 9 mm, ouverture 54 mm, pion lâché (M26) ; case 2 avec une pièce en 5 → pose sans
appui (variante levée), pièce du milieu encore vue à sa place (M25 : Nicolas n'a pas dit si elle a été touchée). La case 3 est
annoncée « hors de portée » au démarrage alors qu'elle a été jouée (pince à 30°) : message faux à corriger, pas fait. Nicolas n'a
fait aucun commentaire avec ce journal.
**Précisé par Nicolas (03/12/2026) sur cette partie** : en posant en case 2, la pince **a encore touché la pièce du milieu, qui a
juste bougé un peu** (elle n'est plus renversée) ; **le pion lâché de 15 mm plus haut est resté debout**. Ajouté : réglage
**`POSE_HAUTE`** dans `mes_reglages.txt` (= `LEVE_HAUT` de `jouer_morpion.py`, 15 par défaut, 30 au plus) ; Nicolas doit essayer 25.
Lecture du réglage vérifiée, geste PAS rejoué par le calcul (il faudrait son `correction_point.json`). Si 25 ne suffit pas : la
flèche réelle du bras allongé dépasse ce que le calcul suppose → piste suivante : pièces de Nicolas plus basses, ou demander
QUAND ça touche (à la descente, au lâcher ou à la remontée) avant d'aller plus loin.
**Planche commune aux deux bras (idée de Nicolas, 04/12/2026) : il a une planche de 90,5 × 19,5 × 2 cm.** Conseillé : oui, bras 2
d'abord (il n'est pas tenu), bras 1 déplacé plus tard (visée à refaire). Proposé, provisoire, à confirmer par lui : **500 mm entre
les axes des deux socles**, socles dans le même sens, 4 vis à bois Ø 4 × 20 par socle (semelle de 5 mm, trous Ø 4,6 espacés de
94 × 88), planche serrée sur la table aux deux bouts. Deux bras à 500 mm PEUVENT se toucher (portée ≈ 450 chacun) et aucun
programme ne l'empêche : un seul bras sous tension à la fois tant que ce n'est pas codé. La planche rehausse les bras de 20 mm :
le plan de travail (78 mm au-dessus de la table) devra monter d'autant quand le bras 1 y passera. Non dit : vis à bois qu'il a,
table et serre-joints utilisés.
**Réglage `REHAUSSE` (04/12/2026, demande de Nicolas : garder le plateau du morpion sur la table quand le bras sera sur la planche)** :
dans `mes_reglages.txt`, mm dont le socle est plus haut que la table des pions (0 par défaut, 40 au plus) ; ajouté à
`p.c.hauteur` (179) dans `trier.py` et `jouer_morpion.py`. Par le calcul, avec 20 : les 9 cases restent atteignables (LEVER 0 et 15,
AVANCE 0 et 30, visée vide) et la portée ne change presque pas (470 mm au lieu de 474). Jamais essayé sur le bras ; la visée (touche A)
est à refaire après. Ne vaut que pour le tri et le morpion (`piloter_bras` et `aller_point` gardent leur option `--hauteur`).
**04/12/2026 : socle du bras 2 vissé sur la planche ; Nicolas veut étalonner socle et épaule du bras 2.** Programmes adaptés
(servos simulés seulement) : `test_socle.py --id 11` et `test_epaule.py --id 12 --force 40` gardent leurs propres fichiers
(`socle_etalonne_11.json`, `sens_epaule_12.json`) : ceux du bras 1 ne sont pas touchés. `--force` = limite de force du servo
(40 % pour le STS3095). Lanceurs : `bras\tester_socle_bras2.bat`, `bras\tester_epaule_bras2.bat`. Le reste des programmes
(`controle_bras`, tri, morpion) ne connaît toujours qu'UN bras (n° 1 à 6). Pas encore dit : sur quelle carte et quel bloc 12 V
il branche le bras 2, si le STS3095 a reçu son n° 12, si la bride de l'épaule est posée.
**04/12/2026 : socle (n° 11) et épaule STS3095 (n° 12) du bras 2 étalonnés, « ça marche nickel »** (Nicolas), avec l'ANCIEN bloc 12 V
de 5 A et la force de l'épaule limitée à 40 % : premier essai réel de `tester_socle_bras2.bat` et `tester_epaule_bras2.bat`.
Pas de chiffres donnés (charge, tension). Il passe au coude : servo n° 13, lanceur `bras\tester_coude_bras2.bat` (`test_coude.py --id 13`).
**04/12/2026 : plan de montage illustré du coude du bras 2** (`epaule/sortie/plan_montage_coude_bras2.pdf`, `epaule/plan_montage_coude_bras2.py`,
7 étapes + page des pièces). **Ordre corrigé** (mon premier message disait l'inverse, à tort) : la fourche se monte sur le servo
SUR LA TABLE (moitié basse sur le disque libre, moitié haute sur le palonnier, 4 M3 × 30), PUIS le servo avec sa fourche descend
dans le berceau ; servo en place, les 4 vis M2,5 de la moitié basse sont contre le socle (2 mm), inaccessibles. Câbles branchés
avant de coucher le servo. Pas encore monté par Nicolas : niveau de l'avant-bras et premier essai au moteur à recueillir.
**04/12/2026, poulie du doigt (Nicolas) : « le fil n'arrive pas à être bloqué dans la gorge, il ressort systématiquement en diagonale ».**
Lecture (dessin relu, pas vérifié sur sa pièce) : défaut de PRINCIPE des poulies à fente : le fil est ancré EN HAUT du chapeau et
descend par une fente verticale ouverte vers l'extérieur ; sous tension il prend le plus court et sort de la fente en biais, rien ne
le force à descendre à sa gorge (élargir la fente à 2,4 mm l'a facilité). Remède prévu, pas dessiné : ancrer chaque fil À LA HAUTEUR
de sa gorge (nœud dans un logement, fil qui part à plat dans la gorge), plus de trajet vertical. Demandé avant de dessiner : quelle
poulie est montée (fentes larges ?), une photo du fil qui ressort, et la grosseur de son nœud d'arrêt.
Confirmé par Nicolas (04/12/2026) : la poulie montée est bien `banc_doigt_poulie_fentes_larges.stl` (donc imprimée et essayée : le fil ressort en biais). Photo et grosseur du nœud toujours attendues avant de dessiner.
**04/12/2026, photo de Nicolas : le fil part de la vis du chapeau et file en biais sur le cône jusqu'au tambour** (confirme la lecture).
**Poulie redessinée : un trou rond traversant de 2,4 mm à la hauteur de chaque gorge** (`main/generer_banc_doigt.py`, `ANCRES`) ; le fil
fait un demi-tour dans sa gorge, traverse le tambour, ressort dans sa fente et monte à sa vis (nœud + rondelle + M2,5 × 6, inchangé).
Fichier `banc_doigt_poulie_trous_traversants.stl` (sans support ; on la reconnaît aux deux trous ronds dans le tambour), l'ancien
STL est retiré ; étape « Les deux fils » de `plan_montage_doigt.pdf` réécrite. Calcul seulement, pas imprimée. Leçon : un fil ne
s'ancre pas plus haut que sa gorge ; il doit ENTRER dans la poulie à la hauteur où il travaille.
**04/12/2026, demande de Nicolas : « quelque chose de simple pour retendre ou desserrer le fil ».** Dessiné : **console à tendeur**
(`banc_doigt_console_tendeur.stl`, `console_tendeur()` dans `main/generer_banc_doigt.py`) : elle coulisse de 8 mm dans le sens du doigt,
une vis M2,5 × 20 dans un écrou prisonnier (talon sous la console) pousse sur le montant ; visser = les deux fils se tendent ensemble.
Doigt figé 3 mm plus loin du servo (position où il avait poussé la console réglable), plus de réglage de côté. Écrou M2,5 du coffret
NON mesuré (logement 5,4 × 2,6). Calcul seulement, pas imprimée. Pour la future MAIN (pas de console) : prévoir un tendeur par doigt.
**04/12/2026 au soir : coude du bras 2 MONTÉ** (photo : servo n° 13 dans son berceau, fourche vissée, carte Waveshare branchée). **À 2048
l'avant-bras est plié d'environ 50° vers le bas** (lecture de photo) et « plus bas ça bloque » : le milieu du servo n'est pas l'avant-bras
dans l'axe (palonnier monté par crans, comme au socle). Ajouté : commande **`e`** dans `bras/test_coude.py` (force coupée, avant-bras
aligné à la main dans l'axe du haut du bras, `etalonner_milieu`, butées 908–3188 remises) ; servo simulé seulement. Pas encore dit :
niveau de l'avant-bras, bride du coude posée ou non. Leçon : tout plan de montage d'une articulation finit par « aligner à la main puis `e` ».
**04/12/2026 : coude du bras 2 étalonné avec `e`, « les 90° passent des deux côtés »** (Nicolas) ; rien d'autre à faire sur le bras 2 en
attendant le poignet. Niveau de l'avant-bras et bride du coude : pas dits.
**Cou dessiné à sa demande (`cou/`, prototype jamais imprimé)** : « tourner » = socle du bras tel quel (servo n° 7) ; « hocher » = STS3215
n° 8 dans le berceau à inserts du coude, vissé sur le mur d'un bâti (`cou_bati.stl`, mêmes 4 trous que le bâti de l'épaule), corps du
servo vers le bas, fourche courte vers le haut (`cou_fourche_bas/haut.stl`) et plateau de tête 60 × 70 × 6 (`cou_plateau_tete.stl`, 4 inserts
M3 sur 48 × 58 pour le crâne). Calcul : libre de −40 à +40° avec un crâne de 160 × 120 × 150, butées prévues ± 35°, plateau à 226 mm de la
table, 14 % du couple pour une tête de 500 g (poids NON mesuré). `test_coude.py` a gagné `--course` et `--aligne` ; lanceurs
`tester_cou_tourner.bat` et `tester_cou_hocher.bat` (servo simulé seulement). Pas demandé avant de dessiner : poids réel de la tête.
Reste à dire à Nicolas le moment venu : les 2 derniers roulements 6807 vont au socle du cou ; une carte de servos pour le cou.
**04/12/2026 au soir, Nicolas : « ça a vraiment l'air compliqué ce doigt à régler »** (après avoir demandé si la poulie marcherait
« pour 5 fois »). Répondu : oui, deux fils antagonistes par doigt = 10 fils à équilibrer, c'est le montage le plus délicat. Proposé,
rien de dessiné ni de décidé : **un seul fil par doigt (il plie) + un élastique au dos (il rouvre)** : plus d'équilibre entre deux
fils, tension peu critique ; contrepartie : le servo force contre l'élastique (prise un peu moins forte), à calculer pour le
SCS0009. À vérifier au dessin : l'élastique peut-il passer dans le canal du fil du haut des phalanges déjà imprimées. Autre voie
dite : laisser la main de côté (la pince fait le travail) et avancer bras 2, cou, tête. Attendre son choix avant de dessiner.
**04/12/2026, Nicolas propose des BIELLETTES pour le doigt** (comme la main HACKberry), au lieu des fils. Répondu : bonne piste pour
lui, car rien à tendre ni à régler une fois monté, et le servo pousse ET tire (pas d'élastique). Contreparties dites : plus de
petites pièces et d'axes, un peu de jeu qui s'additionne, les phalanges déjà imprimées (faites pour des fils) ne servent plus,
le servo doit être près du doigt (dans la paume). Rien de dessiné. À demander AVANT de dessiner : vis M2 qu'il a (longueurs sous
tête, Ø de tête), axes acier Ø 2 ou tige de 2 mm, écrous M2 ; couple du SCS0009 à lire sur sa fiche (jamais vérifié).
**Décision de Nicolas (04/12/2026) : il essaie d'abord la poulie à trous traversants** (`banc_doigt_poulie_trous_traversants.stl`,
avec la console à tendeur si imprimée). Biellettes : prix du modélisme donnés (10 à 20 € le lot de rotules M2), conseil de ne RIEN
acheter avant le dessin ; piste gardée seulement si la poulie échoue. Ne pas redessiner avant son retour d'essai (lignes D9, D10).
**04/12/2026, question de Nicolas : que pourrait manipuler de petits objets fins, type figurine ?** Pistes données, rien de décidé :
mâchoires fines ou souples (« fin ray », en TPU s'il en a) sur la pince V4 ; électroaimant + rondelle collée sous chaque pièce (le
plus tolérant aux 5-15 mm d'erreur de visée actuels) ; ventouse + mini-pompe (pièces à dessus plat, cartes à jouer). Point dur dit :
la précision du bras (≈ 1 cm) compte plus que la pince pour un objet de 1-2 cm. À demander : jeu visé, taille et matière des pièces.
**Décision de Nicolas (04/12/2026) : la main sera une main d'ALLURE (gestes), pas de travail** : coucou, montrer du doigt, doigt
d'honneur (et autres gestes possibles : pouce levé, V, compter). Proposé, rien de dessiné : 5 doigts indépendants (ses 5 SCS0009),
UN fil par doigt pour plier + élastique de rappel (gestes tout ou rien : la tension n'a plus besoin d'être précise), main légère.
Rappel fait avec tact : robot dans un club avec des enfants → doigt d'honneur derrière une commande à part. À demander avant de
dessiner : taille (main adulte ?), droite ou gauche, quel bras, élastiques qu'il a (Ø, longueur), servos dans la paume ou l'avant-bras.
**Décision de Nicolas (04/12/2026, remplace la précédente) : une main à PINCE et une main à DOIGTS, pour les gestes ET la
manipulation ; on continue les essais avec DEUX fils par doigt** (poulie à trous traversants + console à tendeur). Supposé, à
confirmer : pince sur le bras 1 (morpion), main à doigts sur le bras 2. Le principe « un fil + élastique » est mis de côté.
**05/12/2026, Nicolas : cou au MILIEU des deux bras sur la planche ?** Répondu oui (calcul sur les STL) : base du socle 110 × 104,
plateau 129 × 110, planche de 195 de large → ça tient ; à 250 mm de chaque bras, 140 mm de place libre de chaque côté entre les
bases. Mêmes 4 vis à bois que les socles des bras (trous espacés de 94 × 88). Point dur dit : chaque bras (portée ≈ 450) ATTEINT
la tête ; aucun programme ne l'empêche → un seul bras sous tension à la fois, mouvements des bras gardés de leur côté, zone
interdite autour de la tête à coder plus tard. Tête basse sur la planche : plateau à ≈ 246 mm de la table, épaules à ≈ 199.
Conseil : reculer le cou de 3-4 cm vers l'arrière de la planche si la place le permet (moins dans la trajectoire des bras).
**05/12/2026 : `main/plan_montage_doigt.pdf` mis à jour** (Nicolas : « on a encore l'ancien plan ») : 8 étapes, console À TENDEUR
partout (inserts, écrou + vis M2,5 × 20, M3 laissées desserrées), poulie à trous traversants nommée, trajet réel des deux fils
dessiné (doigt → demi-tour dans la gorge → trou → fente → vis ; rouge = ferme, bleu = ouvre), nouvelle étape 7 « Tendre avec le
tendeur ». Calcul ajouté : la vis M2,5 × 20 entière (tête comprise) ne touche pas le doigt plié, sur toute la course du tendeur.
**05/12/2026, premier essai réussi de la poulie à trous traversants** (`c` dans `tester_doigt`) : butées à **921 (+120°) et 136 (−110°)**,
toutes deux loin des bouts de course du servo (0 et 1023) → ce sont enfin les butées du DOIGT ; doigt vu tendu à 921 ; course apprise
**tendu 911, plié 146, 224° (221 prévus)**. Pas encore dit : `p` plie-t-il à fond, `t` tend-il à fond, fils restés dans leurs gorges,
console à tendeur montée ou non. Ne rien redessiner avant ce retour.
Doigt, 2e `c` du 05/12/2026 : butées **977 et 213**, tendu 967, plié 223, **218°** : course stable (224 puis 218), mais les deux butées
se sont décalées d'environ 20° dans le même sens → fils retendus entre les deux essais, ou un fil qui glisse (demandé). Le tendu est
à ≈ 16° du bout de course (1023) : si ça continue de dériver, remonter les fils servo au milieu (`m`).
**05/12/2026, DÉCISION de Nicolas : abandon des deux fils pour le doigt** (« laisse tomber avec 2 fils » ; en remontant, le trou du bas
de la poulie était tourné vers la platine, inaccessible). **Un seul fil (celui du bas, qui plie) + un ÉLASTIQUE de mercerie de 1 mm**
(10 m achetés) dans le canal du HAUT des phalanges actuelles (Ø 1,6 dessiné), ancré au bout du doigt et à un point FIXE du banc, qui
rouvre le doigt. Calcul : le fil du haut bougeait de ≈ 19 mm sur la course → l'élastique doit avoir ≥ 80-90 mm de longueur libre
(≈ 20-25 % d'allongement) et être un peu tendu doigt droit. Programme : avec l'élastique il n'y a plus de butée côté « tendu » →
`c` de `tester_doigt.py` est à adapter (une seule butée cherchée, côté plié) ; pas fait. À demander : élastique rond ou plat, passe-t-il
dans le canal du haut (essai à la main), raideur (10 cm d'élastique + un objet de poids connu → longueur). Ne rien redessiner avant.
**05/12/2026 : élastique COMMANDÉ (pas encore reçu) ; en attendant, montage du poignet du bras 2.** Numéros proposés (bras 1 + 10) :
**flexion n° 16, rotation n° 15**. Ajouté : `--id` dans `test_flexion.py` et `test_poignet.py` (fichiers à part `sens_flexion_16.json`,
`poignet_etalonne_15.json`), lanceurs `tester_flexion_bras2.bat` et `tester_poignet_bras2.bat` ; essayés sur servo simulé seulement.
Pièces : celles du bras 1 (`poignet/sortie/flexion_*`, bride du coude, puis `poignet_support` + `poignet_barre`) ; la base de pince n'a de
sens que si le bras 2 porte une pince (main à doigts supposée : à confirmer avant d'imprimer `poignet_base_pince`).
Question de Nicolas le même jour : « à quoi servirait un STS3095 au coude ? » → trois fois le couple : canettes et main plus lourde sans
forcer (le coude STS3215 est à ≈ 80 % avec une canette, par le calcul) ; contreparties : deux servos à acheter, +140 g portés par
l'épaule, berceau et fourche du coude à redessiner, plus de courant. Rien de décidé.
**05/12/2026, Nicolas : « pour l'instant 2 pinces » (le bras 2 porte aussi une pince, `poignet_base_pince` utile), et demande si des
mâchoires plus petites ont un sens.** Répondu : oui pour une pince SPÉCIALISÉE petits objets (pions, figurines) : la V4 est faite pour
des objets de 72 à 90 mm (`W_PARALLELE`, `W_MAX`), milieu des mâchoires à 117 mm du fond du manchon ; plus courte = moins de levier
(moins de flèche, coude moins chargé), moins de largeur balayée au lâcher (pièces voisines du morpion), plus de précision. Proposé :
bras 1 garde la V4 (gobelets), bras 2 reçoit la petite. Rien de dessiné ; demandé : objets visés et leur taille maxi.
**05/12/2026, décision de Nicolas : petite pince À ENGRENAGES pour le bras 2, pour des PIÈCES D'ÉCHECS.** Rien de dessiné. Leçons de la
V3 (`pince/LISEZ-MOI.md`) à appliquer : engrenages qui se décalaient en hauteur et sautaient des dents, engrenage B qui basculait sur
son petit roulement, bras libres qui sortaient → les deux engrenages pris ENTRE DEUX PLAQUES (axes tenus des deux côtés), dents plus
grosses, pas de bras libres. Prise conseillée : par le dessus, pince verticale (flexion du poignet), au niveau du col des pièces.
Demandé avant tout dessin : jeu d'échecs (hauteur et Ø de base du roi et du pion, Ø du col le plus fin et le plus gros, matière/poids),
taille d'une case. Précision du bras (≈ 1 cm) à comparer à la case : à vérifier dès qu'on a la mesure.
Échecs de Nicolas, mesuré le 05/12/2026 : **roi 95 mm de haut, pied Ø 38 ; case de 50 mm**. Conséquence (calcul) : deux rois voisins
laissent 12 mm entre leurs pieds ; la pince descend par le dessus et doit tenir, mâchoires OUVERTES comprises, à moins d'environ
25-30 mm de l'axe de la pièce visée (têtes voisines à ≈ 35 mm) ; une pièce transportée passe au-dessus des rois (≥ 95 + marge).
Manquent : pion (hauteur, Ø du pied), col le plus fin / le plus gros, matière et poids, photo.
Échecs, suite (05/12/2026) : **pion 52 mm de haut, pied Ø 28, col Ø 12**. Pince prise par le dessus : la TÊTE (partie la plus large
au-dessus du col) doit passer entre les mâchoires ouvertes → demandé pour chaque sorte de pièce : Ø de la tête, hauteur du col
au-dessus de la table, Ø du col (le plus gros : roi/dame ?) ; le CAVALIER (tête large et pas ronde) est le cas le plus dur.
Nicolas (05/12/2026) : **il n'a pas de jeu d'échecs sous la main pour essayer** (les mesures roi / pion / case viennent d'ailleurs, à
confirmer). Proposé : imprimer un jeu d'échecs « pour robot » dessiné ici (mêmes tailles que les siennes, MÊME col et têtes de
largeur limitée pour toutes les pièces, cavalier compris), comme les pions carrés du morpion ; la pince se dessine alors sur des cotes
connues. Choix attendu avant tout dessin.
**05/12/2026 : Nicolas choisit le jeu d'échecs imprimé « spécial Câlin », en PETG BLANC et GRIS.** Dessiné : `objets/generer_echecs.py`
(6 STL `echecs_*`, aperçu, prototype jamais imprimé) : col Ø 14 × 8 pour toutes les pièces, têtes ≤ Ø 22, pentes ≤ 45° (sans
support), hauteurs et pieds ci-dessus ; milieux des cols : pion 35, tour 37, cavalier 37, fou 45,5, dame 63, roi 67 (dictionnaire
`PIECES`, à réutiliser par le programme). Exigences pour la pince qui en découlent : serrer Ø 14, s'ouvrir à ≥ 26 (tête 22 + jeu),
doigts de ≥ 32 mm sous les engrenages (la tête du roi monte à 28 mm au-dessus du milieu du col). Gris sur l'échiquier : reconnaissance
par la caméra à vérifier. Même jour, Nicolas : « je peux imprimer la rotation ? » → oui `poignet_support` + `poignet_barre` (versions
corrigées des 21-25/11), PAS `poignet_base_pince` (faite pour la V4, la petite pince aura la sienne).
**05/12/2026, Nicolas : « Tu modélises la pince ? Tout doit être fixé, rien ne doit sortir, ni les bras ni les engrenages ; il me
reste des roulements. »** Principe proposé (rien de dessiné) : boîtier FERMÉ à deux flasques vissés par entretoises, les deux
engrenages entre les flasques sur axes M3 tenus des DEUX côtés (un roulement 623 dans chaque flasque, axe = vis M3 + écrou
nylstop), mâchoires d'une seule pièce avec leur engrenage (plus de bras libres), dents grosses (module ≥ 1,5), servo STS3215 qui
entraîne un engrenage par son palonnier, l'autre suit ; prise par le dessus au col Ø 14. Mesures demandées AVANT de dessiner :
nombre de 623 restants et leurs cotes au pied à coulisse (jamais mesurés), vis M3 disponibles (longueurs), écrous M3 / nylstop,
type d'inserts utilisé (Ø 4,7 × 3,8 ou 5,7 × 4,6), servo de la pince (STS3215 n° 14 supposé).
Réponses de Nicolas (05/12/2026) : **nouveaux inserts (5,7 × Ø 4,6), toutes les longueurs de M3, des écrous frein ; le servo de la
pince du bras 2 sera un STS3215** (n° 14, pas encore monté). Roulements : il « lui en reste », nombre et cotes NON dits.
**Petite pince « échecs » dessinée le 05/12/2026** (`pince/generer_pince_echecs.py`, 4 STL `pince_echecs_*`, prototype jamais
imprimé) : base sur le palonnier du servo de rotation (comme `poignet_base_pince`), servo de la pince couché dans un berceau,
engrenages module 1,5 × 16 dents × 10 mm entre deux plaques, A tenu par le servo + un 623 au-dessus, B par deux 623 et une
M3 × 25 + écrou frein, doigts d'une pièce avec leur engrenage, mâchoires à rainure en V au col. Calcul : course −7 / +14° par
engrenage, ouverture 36 mm (11 mm de marge de visée), 6 pièces tenues, 148 g, mâchoires à 94,7 mm du palonnier de rotation.
Limite connue : le berceau du servo descend à 41 mm de l'axe → peut toucher une dame ou un roi voisin quand on saisit une
pièce basse ; le programme devra orienter le poignet (berceau vers une case libre). AVANT D'IMPRIMER : 3 roulements 623
disponibles, mesurés (Ø ext × Ø int × épaisseur) ; sinon logements à refaire.
**Roulements 623 vérifiés par Nicolas (05/12/2026) : les cotes du catalogue sont justes (Ø 10 × 3 × 4).** Les logements de la
pince « échecs » (Ø 10,1, serrés de 0,1) sont donc bons : elle peut être imprimée. Nombre de 623 restants : **au moins 10** (dit par Nicolas le 05/12/2026 ; il en faut 3).
**Plan de montage illustré de la pince « échecs » (05/12/2026, à la demande de Nicolas)** : `pince/sortie/plan_montage_pince_echecs.pdf`
(`pince/plan_montage_echecs.py`, page des pièces + 8 étapes, la dernière = contrôle à la main 12 V coupé, pas d'essai au moteur). Côté de
la prise du servo n° 14 par rapport à la fente du câble : pas vérifié sur un vrai STS3215 dans ce berceau, Nicolas doit le dire.
**06/12/2026, photos de Nicolas** : bras 2 monté jusqu'au coude (socle, épaule STS3095, coude, avant-bras orange). Imprimé pour son poignet,
d'après les photos (à confirmer) : support de flexion, fourche de flexion basse + haute, support de rotation (`poignet_support`).
Pas vus : bride du berceau de flexion, `poignet_barre`, pièces de la pince « échecs ». Prochaine étape : flexion (servo n° 16) selon
`poignet/sortie/plan_montage_flexion.pdf`, `tester_flexion_bras2.bat`, puis rotation (n° 15).
**06/12/2026, portée du bras 2 avec la pince « échecs » (calcul, `geometrie.angles_plan`, pince VERTICALE, mâchoires à 166,6 mm de l'axe
de flexion, épaule à 199 mm de l'échiquier avec la planche, butées actuelles)** : milieu des mâchoires à la hauteur des cols (35 à 67 mm),
atteignable seulement de **≈ 200 à 280 mm devant l'épaule** (bande de 8 cm ; maxi = haut du bras + avant-bras = 281 mm) ; pour passer
une pièce au-dessus des rois (mâchoires à 140-175 mm), presque rien : 182-214 mm à 140, rien au-dessus de 150. Sans la rotation du
poignet : pareil en distance. **Conclusion : un échiquier de 40 × 40 (et même de 32) est hors de portée** d'un bras, et de deux bras à
500 mm. Pistes dites à Nicolas, rien de décidé : Câlin annonce ses coups et Nicolas déplace (caméra + moteur d'échecs), bras plus longs
(gros redessin, coude STS3215 déjà juste), ou un jeu plus petit. Conseil : ne pas imprimer la pince « échecs » avant ce choix.
**06/12/2026, Nicolas : « je voulais qu'il puisse JOUER » (aux échecs, en déplaçant les pièces).** Calculs suivants (`geometrie.angles_pour`,
bras 2 avec la pince « échecs », socle ±90°, épaule ≤ 80°, coude ≤ 90°) : la zone atteignable pince verticale est un ANNEAU étroit (≈ 8 cm
de profondeur) ; c'est le coude limité à 90° qui l'empêche de s'approcher. Aucun échiquier 8 × 8 n'y entre, même avec des bras 80 mm plus
longs. Ce qui passe par le calcul : pince inclinée (−90 à −45°) et DEUX bras à 500 mm qui se partagent l'échiquier → cases de 35 mm
(plateau de 28 cm) aux hauteurs des cols, ou cases de 30 mm (24 cm) avec des jetons bas ; mais précision du bras (≈ 1 cm) juste pour
des cases de 30-35 mm, pince inclinée qui frôle les pièces voisines, deux bras qui travaillent au même endroit (risque de choc).
Proposé à Nicolas, choix attendu : (A) échiquier à aimant (chariot X-Y sous le plateau, aimant dans chaque pièce) : Câlin voit,
réfléchit, parle et montre, l'échiquier déplace les pièces ; fiable ; (B) mini-échiquier de 24-28 cm entre les deux bras, jetons bas,
défi de précision ; (C) Câlin annonce, Nicolas déplace. Rien de dessiné.
**06/12/2026, Nicolas : « on laisse tomber la pince échecs » ; à la place, une GRANDE PINCE À ENGRENAGES pour le bras 2, « dans le même
esprit de conception » que la pince échecs, pour la comparer à la V4 (« ce sera mieux qu'une pince à mâchoire fixe »).** Dessinée :
**V5** (`pince/generer_pince_v5.py`, 5 STL `pince_v5_*`, prototype jamais imprimé) sur `poignet_base_pince` + bride + servo n° 14 debout
(repère V3) : engrenages module 2 × 15 dents × 10 mm entre le servo / le poteau de B et une plaque du dessus vissée sur les poteaux
des anciens bras libres ; A tenu par le palonnier + un 623 dans la plaque ; B par deux 623 dans l'engrenage, sur une vis M3 × 20
fixe (poteau → plaque) avec une entretoise imprimée ; doigts d'une pièce avec leur engrenage, mâchoires V3/V4 vissées dessous
(4 × M3 × 16), milieu au même endroit que la V4. Calcul : 33° de course au servo, 22 à 110 mm au creux, objets de 28 à 90 mm tenus
par les deux mâchoires seulement (inclinaison −12° à +10°), rotation du poignet libre, ≈ 250 g. Pour le programme : bras 2 =
`--machoire-fixe 0`, butées et étalonnage de la pince à refaire. La pince « échecs » reste dans le dépôt, non retenue.
**06/12/2026 : plan de montage illustré de la pince V5** (`pince/sortie/plan_montage_pince_v5.pdf`, `pince/plan_montage_v5.py`, pièces + 8 étapes).
Corrigé à cette occasion : la base `poignet_base_pince` se visse sur le palonnier de rotation avec les M2,5 de **5,3 mm** des servos
(2,8 mm de plastique sous la tête), PAS des × 8. Nicolas croyait que `poignet_base_pince.stl` était la base de la pince « échecs » :
non, la pince échecs avait sa propre base (`pince_echecs_base.stl`, servo couché, 4 poteaux) qui ne sert pas pour la V5 ; demander
ce qu'il a imprimé. **Tous les plans sont copiés, numérotés dans l'ordre du montage, dans `PLANS/`** (demande de Nicolas) :
après la mise à jour d'un plan, relancer `python PLANS/rassembler_plans.py`.
**06/12/2026, bras taille adulte (question de Nicolas, rien d'acheté) : calculs et références notés dans `PISTES_BRAS_ADULTE.md`.**
Épaule ≈ 8 N·m (500 g) à 11 N·m (1 kg) bras tendu → au-delà des STS3095 ; repéré **RobStride 03** (20 / 60 N·m, 880 g, 48 V, bus CAN ;
annonce vue par Nicolas à 173-177 €) pour l'épaule, RobStride 02 (6 / 17 N·m) pour un coude. Avant tout achat : version exacte,
alimentation 48 V, adaptateur USB-CAN, programme à écrire, arrêt d'urgence.
**07/12/2026 : élastique de mercerie reçu par Nicolas** (rond ou plat, diamètre réel, passage dans le canal du haut Ø 1,6, raideur : à
demander avant tout dessin de l'ancrage). `main/tester_doigt.py` adapté (servo simulé seulement) : **`b`** = servo au bout de sa course
(position 70) + 30° aller-retour pour montrer le sens qui enroule (≈ 220° d'un seul côté : depuis `m` il n'en reste que 150°), **`e`** =
apprentissage à UNE butée (côté plié ; départ = doigt droit, fil juste tendu ; côté mou écarté à 30° sur réponse de Nicolas), réglage
`elastique: true` dans `doigts.json`. Ligne D12 du suivi.
Élastique de Nicolas (07/12/2026) : il en a **deux grosseurs, 1,5 mm et 1 mm** (rond supposé, pas confirmé). Canal du haut des phalanges
dessiné à Ø 1,6 (il sort plus petit à l'impression en PETG) → **essayer d'abord le 1 mm** ; le 1,5 ne passera sans doute pas sans
repercer. Toujours à mesurer : passage réel dans le canal, raideur (10 cm + poids connu → longueur).
**07/12/2026, premier essai de l'élastique de 1 mm (Nicolas)** : le doigt se redresse quand on tire l'élastique, mais **la dernière phalange
ne se redresse pas** même élastique tendu à fond, et **l'élastique s'effiloche** (trop tendu). Lecture : frottement cumulé dans le canal du
haut (Ø 1,6 dessiné, plus étroit imprimé) et sur les arêtes des bouches et du puits → la tension diminue vers le bout, la dernière
articulation en reçoit le moins. Idée de Nicolas retenue : vérifier les frottements et passer au 1,5 mm. Conseillé : repercer le canal
du haut à 2 mm à la main, casser les arêtes, essai fil du bas décroché, 1,5 mm moins tendu. Plan B si ça ne suffit pas : phalanges
redessinées avec un élastique par articulation sur le dos (ergots), sans canal. Ligne D13 du suivi.
**07/12/2026 : Nicolas n'a pas de foret de 2 mm → doigt redessiné pour l'élastique de 1,5 mm** (`main/generer_doigt.py`, fichiers
`doigt_base_elastique15.stl`, `doigt_phalange_{1,2,3}_elastique15.stl`, prototype jamais imprimé) : canal du HAUT 2,6 dessiné (bas
inchangé à 1,6), ouvert en gouttière sur le dessus de la languette (sinon 0,1 mm de peau), gorge de la languette 2,6, bouches évasées
en cône (`evase`), puits du bout Ø 3,4 au bord adouci. Charnières et butées inchangées (calcul). Reconnaissable : trou du haut bien plus
gros que celui du bas. `plan_montage_phalanges.pdf` parle encore de deux fils : à refaire si Nicolas le demande.
Même jour, demande de Nicolas « casse les arêtes » : chanfreins à 45° de 0,6 mm sur les bords de la gouttière et de la gorge du dos
(`chanfreins_languette`, mêmes fichiers `*_elastique15.stl`, butée tendu −3° au lieu de −2°). **Accroche de l'élastique : à l'ARRIÈRE de la
base du doigt**, pas sur le banc (derrière la base l'élastique frôlerait le haut de la poulie, à 25 mm) : nœud autour d'un bout de
filament de 15 mm posé en travers de la bouche du canal du haut ; ≈ 93 mm d'élastique jusqu'au bout du doigt, ≈ 19 mm d'allongement
(≈ 20 %) ; pré-tension 3 à 5 mm, doigt droit.
**07/12/2026, Nicolas : « les pas de vis des servos, c'est du 3 »** (en montant la pince V5 : les M2,5 × 8 ne prennent pas dans le
palonnier du STS3215 n° 14). Engrenage A de la V5 redessiné pour **4 × M3 × 8** (trous 3,4, logements de tête Ø 6,4, 2,5 mm dans le
palonnier comme avant) : **`pince_v5_engrenage_a_m3.stl`**, l'ancien `pince_v5_engrenage_a.stl` retiré ; plan V5 refait, copie dans `PLANS/`.
CONTRADICTION à lever avec Nicolas : jusqu'ici tout le dépôt parle de « vis M2,5 de 5,3 mm fournies avec les servos » et de trous de
passage de 2,9 (moyeu du socle, `poignet_base_pince`). Si les trous du palonnier sont filetés M3, alors (1) les vis fournies sont sans
doute des M3 (à mesurer : diamètre du filet), (2) le socle du bras 2, vissé avec des M2,5 du coffret Okeno, ne tient presque pas :
à vérifier en priorité (cause possible aussi des desserrages du moyeu du bras 1), (3) tous les trous de passage « M2,5 » (2,9) des
pièces vissées sur un palonnier sont à passer à 3,4 au prochain redessin. Question posée : diamètre des vis fournies, et quelles vis
tiennent le socle du bras 2.
**Confirmé par Nicolas (07/12/2026) : les vis FOURNIES avec les servos STS3215 sont des M3 (5,3 mm sous tête), pas des M2,5** ; les trous
des palonniers sont filetés M3. Partout où le dépôt dit « vis M2,5 de 5,3 mm (fournies) », lire **M3 de 5,3 mm**. Les M2,5 du coffret
Okeno ne prennent PAS dans un palonnier. Socle du bras 2 : « pour l'instant bien tenu » (Nicolas) ; vis réellement utilisées non dites.
Fait le même jour : `poignet_base_pince_m3.stl` (trous de passage 3,4 au lieu de 2,9 ; l'ancien fichier retiré), plan V5 et `PLANS/`
mis à jour. Reste à faire au prochain redessin : moyeu du plateau du socle (trous 2,9 → 3,4 ou haricots, déjà demandé le 03/12),
textes des anciens plans (`plan_montage_poignet`, socle) qui parlent de M2,5.
**07/12/2026 au soir : poignet et pince V5 du bras 2 MONTÉS** (Nicolas : « j'ai tout monté, il reste à tester la rotation et la pince »).
En route, deux soucis dont l'issue n'a pas été dite : le servo de rotation « ne rentrait plus » dans `poignet_support` (version à
lèvres basses, 0,2 mm de jeu entre rails et lèvres : trop serré en PETG, à passer à 0,5 au prochain redessin, avec un nouveau nom
de fichier) ; une vis de l'engrenage A « tournait dans le vide » (M2,5 restée en place, ou filet M3 du palonnier arraché : à demander).
**Essai de la pince V5 : `bras\tester_pince_bras2.bat`** (`bras/test_pince_v5.py`, servo n° 14, simulé seulement) : butées 1866–2230,
étalonnage à 68 mm au creux, sens gardé dans `sens_pince_v5_14.json`. `tester_pince.bat` (butées 1663–2433) ne convient PAS à la V5.
Les autres programmes (`controle_bras`, tri, morpion) ne connaissent toujours que la pince du bras 1.
**07/12/2026, 22 h 45 : rotation (n° 15) et pince V5 (n° 14) du bras 2 essayées au moteur, « tout fonctionne »** (Nicolas ; pince SANS
ses mâchoires, étalonnée entre les trous de vis des doigts : 72 mm entre bords intérieurs au bout, 73,5 derrière ; serrage d'un objet
pas encore essayé). Premier essai réel de `tester_pince_bras2.bat`. Issue de la vis folle de l'engrenage A et du support de rotation
trop serré : toujours pas dite.
**Pilotage du bras 2 entier : `bras/bras2.py`** (demande de Nicolas ; servos simulés seulement). Les programmes du bras 1 tournent tels
quels : chaque numéro de servo est TRADUIT (+10) juste avant le câble, donc à l'écran le bras 2 s'affiche avec les numéros 1 à 6.
En plus : épaule STS3095 plafonnée à 40 %, pince V5, fichiers d'étalonnage du bras 2, épaule à 199 mm de la table (planche), pince
tournée comptée à 70 mm sous son axe. Lanceurs : `piloter_bras2.bat` (à lancer EN PREMIER : il apprend le sens du coude,
`sens_coude_13.json`), `controle_bras2.bat` (la fenêtre), `protocole_bras2.bat` (le diagnostic des mouvements, rapport dans
`rapports/`), `verifier_butees_bras2.bat`. Le tri et le morpion ne sont PAS adaptés (visée, `DECALAGE_BRAS`, mâchoire fixe).
Toujours vrai : un seul bras sous tension à la fois, aucun programme n'empêche les deux bras de se toucher.
**07/12/2026, 23 h 12 : `verifier_butees_bras2.bat` sur le vrai bras 2 : les 6 servos répondent, 6 « BON »** (butées : socle 1024–3072,
épaule 1024–2389 → son sens est inversé par rapport au bras 1, coude 908–3188, pince V5 1866–2230, rotation et flexion 1024–3072).
Premier essai réel de la traduction des numéros (`bras2.py`). Nicolas a trouvé mes consignes de `piloter_bras2` « pas claires » :
pour lui, expliquer chaque question que le programme pose, et donner les commandes dans un tableau « tu tapes / ce qui bouge ».
**Décision de Nicolas (07/12/2026) : le bras 2 prend la place du bras 1 devant le plateau actuel** (on déplace le plateau ou les
marqueurs devant lui ; une caméra, un plateau). **Tri, morpion et visée étendus au bras 2 dans `bras2.py`** (simulation seulement) :
fichiers à part (`correction_point_bras2.json`, `largeur_pince_bras2.json`, `mes_reglages_bras2.txt`, `bacs_bras2.json`,
`camera/table_bras2.json`, `camera/fond_table_bras2.png`), plan du bras à −61,5 mm (par le dessin, jamais mesuré), pince symétrique
(MACHOIRE_FIXE et DECALE à 0 par défaut), ouverture bornée à 105 mm. Lanceurs, dans l'ordre : `regler_table_bras2.bat`,
`etalonner_largeur_bras2.bat`, `viser_camera_bras2.bat`, `morpion_bras2.bat` (touche A pour la visée), `trier_bras2.bat`.
Par le calcul (visée vide, bras complet) : les 9 cases du morpion restent à portée, plateau sur la table (épaule à 199 mm) comme
rehaussé de 20 mm. Les réglages du bras 1 (AVANCE 30, LEVER 15…) ne sont PAS repris : la V5 repart de zéro, un réglage à la fois.
**07/12/2026, 23 h 28, INCIDENT sur le bras 2 (Nicolas) : « l'épaule descendait jusqu'à la table, la pince forçait sur la table »**, à son
premier essai de pilotage (programme et commande tapée : pas encore dits). Cause NON établie. Suspects : zéro ou sens de l'épaule
n° 12 (j'avais affirmé sans vérifier que « −82° » au contrôle des butées voulait dire bras levé), sens du coude appris à l'envers,
force de l'épaule plafonnée à 40 %. Demandé pour le 08/12, SANS moteur : `verifier_butees_bras2.bat` haut du bras tenu à
l'horizontale puis levé à 45° (ligne de l'épaule), ce qu'il avait tapé, le texte de la fenêtre. Ne rien faire bouger au moteur
sur le bras 2 (pilotage, visée, morpion) avant d'avoir ces lectures ; si l'épaule est fausse : `tester_epaule_bras2.bat`, commande `e`.
Le même soir : Nicolas a imprimé des pièces en PC Blend (lesquelles : pas dit ; odeur forte) et **revient au PETG**.
**Doigt, précision de Nicolas (07/12/2026 au soir) : la phalange qui ne se redresse pas est celle COLLÉE AU SOCLE** (j'avais compris
celle du bout : la lecture « frottement cumulé dans le canal » de D13 tient donc mal). Même symptôme avec l'élastique noué à
l'entrée du socle. Hypothèse : l'élastique de 1 mm est trop faible pour le poids du doigt entier à cette articulation, ou elle
frotte. Tests demandés, rien redessiné : doigt SANS élastique, banc penché (la phalange du socle bascule-t-elle librement ?),
puis banc couché sur le côté avec l'élastique. SCS0009 (fiches des revendeurs, lues le 07/12) : 2,3 kg·cm au blocage, 0,7 nominal
à 6 V → ≈ 1,4 kg de traction en continu sur le fil (poulie Ø 9,5) ; un ressort de rappel de 300-400 g doigt plié resterait possible.
**08/12/2026, Nicolas : « pas de trou dans les mâchoires V5 ».** Erreur de dessin du 06/12 confirmée sur le fichier : la mâchoire
était dessinée À L'ENVERS (cylindre du mauvais côté : face plate vers l'objet, creux dans le dos) et ses 2 trous d'insert
tombaient dans le vide (3 mm³ retirés au lieu de 163) ; aucun contrôle ne regardait les trous. Corrigé : **`pince_v5_machoire_inserts.stl`**
(l'ancien `pince_v5_machoire.stl` retiré) : creux côté objet comme la V3 / V4, dos plat 2 mm plus loin (12,7 mm d'épaisseur aux
bouts, ≈ 26 g), 2 trous Ø 4 × 6,5 AUX MÊMES ENDROITS que les trous des doigts déjà imprimés, contrôle des trous et de leur paroi
(1,8 mm) ajouté. Engrenages + doigts, course (−18 / +15°), butées et `test_pince_v5.py` inchangés ; l'écart « au creux » du
programme devient juste. Limite vue par le calcul, à dire et à faire confirmer : la barre des doigts avance de 5-6 mm au-delà du
creux → la V5 ne serre que ce qui passe SOUS les doigts (mâchoires de 54 mm de haut) ; un gobelet plus haut pris par le côté
touche les doigts avant les tapis. Y remédier = redessiner et réimprimer les deux engrenages : pas fait, à décider avec lui.
**08/12/2026, doigt, essais de Nicolas** : sans fil ni élastique, la phalange du socle tombe librement à 90° (ma lecture d'une photo,
« elle tient à 45°, les axes courbes coincent », était FAUSSE : ne pas juger un angle sur une photo en perspective) ; **avec deux
brins de 1 mm bien tendus, le doigt se tend** ; le nœud se relâche pendant qu'il le fait. Choix « C » de Nicolas, dessiné
(`main/generer_doigt.py`, calcul seulement, jamais imprimé) : **`doigt_base_serre_elastique.stl`** (talon de 9 mm derrière la base,
insert M3 long + vis M3 × 8 + rondelle qui pince l'élastique, rainure sur le dessus ; imprimée debout) et
**`doigt_phalange_1_tranchee.stl`** (dos ouvert sur 6 mm). L'élastique passe PAR-DESSUS le pont de la base : 8,5 mm de levier à la
première articulation doigt tendu (3,6 avant), 4,2 plié ; 10,3 mm d'allongement à cette articulation (23 en tout). Phalanges 2 et 3 :
`*_elastique15` inchangées. Le talon ne touche rien sur le banc (2 mm des vis de la console, 16 mm de la poulie). Les anciens
`doigt_base_elastique15.stl` et `doigt_phalange_1_elastique15.stl` sont retirés. Il garde la poulie à trous traversants (une seule
gorge sert, pour le fil du bas). À surveiller à l'essai : la charge du servo (levier du fil du bas 3,1 à 4,7 mm contre 8,5 pour
l'élastique au départ : commencer peu tendu), et la tranchée, imprimée en pont (à nettoyer à la lame si elle s'est refermée).
Ligne D14 du suivi.
**08/12/2026, 14 h 44, ANCIEN doigt avec deux brins de 1 mm très tendus, commande `e`** : seuil 50 % → arrêt à +84° (course 81°) ;
seuil 80 % → arrêt à +137° (course apprise tendu 68, plié 526, 134° pour 221 prévus). L'élastique arrête le servo (en 5,1 V) avant
la butée du doigt : courses fausses, ne pas s'en servir. Dit à Nicolas : ne pas rester à 80 % (le servo chauffe), ne plus régler
l'ancien doigt, attendre la base à serre-élastique et la phalange 1 à tranchée. Ligne D15 du suivi.
Précisé par Nicolas : à l'arrêt à 80 %, **les trois phalanges étaient pliées un peu** → aucune articulation bloquée, le fil du bas tire bien sur les trois ; il manque seulement de la force face à l'élastique.
**08/12/2026, 14 h 58, bras 2, lectures SANS moteur (Nicolas)** : haut du bras tenu à l'horizontale → épaule n° 12 à **2004 (−4°)** ;
levé à ≈ 45° → **1609 (−39°)**. Donc zéro juste, et la position DIMINUE quand le bras monte : cohérent avec ses butées 1024–2389
(`E.butees(haut)` avec `haut = −1`, que `piloter_bras` contrôle au démarrage). **L'épaule est bien étalonnée : elle n'est plus suspecte**
pour l'incident du 07/12 (le « −82° » de la veille était bien un bras presque levé). Suspect restant : le sens du COUDE appris par
`piloter_bras2` (`sens_coude_13.json`) ; avant-bras pendant, le coude lisait 874 (−103°) → la position baisse quand l'avant-bras
descend, le fichier devrait donc contenir `{"haut": 1}`. Demandé à Nicolas : contenu de ce fichier. S'il dit −1 : le supprimer et
refaire l'apprentissage. Toujours rien au moteur avant. À noter : `verifier_butees.bat` (bras 1) affiche « inconnu » pour 11 à 16, sans gravité.
**08/12/2026, 15 h 02, CAUSE de l'incident du bras 2 trouvée par la mesure** : `sens_coude_13.json` contenait `{"haut": -1}` alors que,
sans moteur, haut du bras à plat et avant-bras relevé vers le plafond, le coude n° 13 lit **3002 (+84°)** (avant-bras pendant : 874) :
la position AUGMENTE quand l'avant-bras remonte, le bon sens est **+1**. Sens appris à l'envers le 07/12 (consignes pas claires) :
`piloter_bras` pliait le coude du mauvais côté et son contrôle de hauteur calculait avec un angle faux, d'où la pince sur la table.
Remède donné : mettre `{"haut": 1}` dans le fichier, puis premier essai prudent (`i`, puis `c20` : l'avant-bras doit MONTER).
À faire dans le programme, pas fait : rendre `apprendre_sens_coude` plus sûr (relire le sens par un petit mouvement contrôlé, ou
refuser de piloter tant que l'angle affiché n'a pas été confirmé par Nicolas).
**08/12/2026, 15 h 06 : sens du coude du bras 2 corrigé à la main (`{"haut": 1}`), premier pilotage au moteur RÉUSSI** (Nicolas,
`piloter_bras2`) : `c20` l'avant-bras monte, `c0` revient ; puis `e45`, `plat`, `e60`, `n30`, `repos`, `i` : « tout est bon » (pas de
chiffres donnés). L'interdiction de bouger le bras 2 au moteur est levée. `poser` pas encore essayé. Suite : `controle_bras2.bat`,
`protocole_bras2.bat` (rapport dans `rapports/`), puis table, largeur (avec les mâchoires à inserts), visée.
**08/12/2026, 15 h 08-15 h 13 : PREMIER protocole d'essai complet sur le vrai bras 2 (`protocole_bras2.bat`) : « Tout est BON »**
(rapport de Nicolas ; pince V5 SANS ses mâchoires, à vide). Chiffres : écarts ≤ 0,8° partout, répétabilité 0,0 à 0,2° (coude,
épaule, socle, flexion, rotation) ; **épaule STS3095 : 6 % d'effort en tenue bras tendu à l'horizontale (30 s), 21 % au plus en
montant, 15 → 16 °C** (plafond à 40 % : large marge) ; coude : 31 % au plus (retour de −90°), 5-6 % en tenue, 20-21 °C ; socle
17 % au plus, revenu en face du repère (« oui ») ; flexion et rotation ≤ 16 % ; tension 12,1 V au plus bas (bloc utilisé : pas dit).
La pince ouvre et ferme en 1,4-1,5 s. À refaire avec les mâchoires et un objet pour connaître les efforts en charge.
Suite : plateau devant le bras 2, `regler_table_bras2`, `viser_camera_bras2`, puis largeur (mâchoires à inserts) et visée (touche A).
Bloc du bras 2 pendant ce protocole : **le 5 A, « je pense »** (Nicolas, 08/12/2026 ; étiquette à faire confirmer). Le LEICKE 10 A
n'est toujours pas câblé (fiche à couper, polarité à repérer au multimètre) : à faire avant les objets lourds.
**Décision de Nicolas (08/12/2026) pour les DEUX bras : (B) les deux bras jouent ENSEMBLE contre lui au morpion, chacun sur sa
moitié du plateau, et (C) d'autres tâches à deux (tri, passer un objet d'une pince à l'autre). PAS de partie bras contre bras.**
D'abord le morpion au bras 2 SEUL (visée, pince V5 jamais essayée sur un objet). Rien de programmé pour deux bras : à écrire avant
tout essai à deux → un seul bras en mouvement à la fois pour commencer, l'autre rangé au repos ; position de chaque socle par
rapport à la table (une caméra, deux bras) ; partage des cases selon la portée ; zone interdite autour de l'autre bras. Préalable
matériel : le bras 1 sur la planche (visée à refaire), une alimentation qui tient les deux bras.
**08/12/2026, 17 h 04 : Nicolas a reçu 2 nouvelles cartes de servos** (modèle pas encore vu : demandé une photo ; attendu « Waveshare
Bus Servo Adapter (A) », comme ses deux premières). Rien branché. Répartition proposée, à confirmer : une pour le bras 2, une pour
le cou (les deux anciennes : bras 1 et main en 5-6 V). À vérifier à la réception : marquage de tension, cavalier jaune sur B
(USB – SERVO), bornier DC+ / DC−, puis le port COM que Windows donne à chacune (étiqueter les cartes). Pas dit : sur quelle carte
tournait le bras 2 jusqu'ici.
**08/12/2026, 17 h 29, idée de Nicolas : alimenter les différentes cartes avec le seul bloc LEICKE 12 V 10 A** (« on n'a qu'un seul
embout »). Répondu : oui pour les cartes 12 V (bras 1, bras 2, cou), branchées en ÉTOILE depuis le bloc (un Wago à leviers pour
le +, un pour le −, un fil par carte jusqu'à son bornier DC+ / DC−, 1 mm² au moins) ; **jamais la carte de la main en direct**
(elle reste derrière son convertisseur 5 V, plus tard l'UBEC 6 V). Rappels faits : fiche à couper bloc DÉBRANCHÉ du secteur,
polarité repérée au multimètre, 12 V contrôlé sur chaque bornier AVANT d'y brancher un servo ; 10 A suffit tant qu'un seul bras
bouge à la fois ; un fusible par branche serait un plus (valeurs à choisir). Rien de câblé. Demandé : modèle de ses Wago, section
du fil qu'il a.
Même échange, question « et pour la tête ? » : répondu, rien de câblé ni de décidé → le COU (2 STS3215) est une carte 12 V comme
les bras ; l'INTÉRIEUR de la tête (anneaux de LED, micro-servos MF90, ESP32) est en 5 V, derrière un convertisseur 12 V → 5 V pris
sur le 12 V commun, jamais en direct ; webcam en USB sur le PC. Piste : réutiliser le GRELUMA 5 V 3 A quand l'UBEC 6 V aura pris
la main (3 A : juste, luminosité des LED à limiter dans le programme ; courants des MF90 jamais lus sur leur fiche). Point à ne pas
oublier au câblage : masse commune entre l'ESP32 et le 5 V des LED / servos.
**08/12/2026, question de Nicolas : « pour le son, tu me conseilles quoi ? »** Conseillé, rien d'acheté ni de décidé : la voix de
Câlin est fabriquée par le PC, donc (A, conseillé) une petite enceinte USB filaire branchée sur le PC et logée dans le buste ou la
tête, micro = les 2 micros de la webcam UGREEN pour commencer ; (B) enceinte Bluetooth : déconseillée (retard, appairage, batterie) ;
(C) ampli + haut-parleur sur l'ESP32 (ou DFPlayer pour des sons enregistrés) : soudure en plus, utile seulement si la tête doit
parler sans PC. Pour le club-house bruyant, plus tard : micro-enceinte de conférence USB (annulation d'écho). À faire avant tout
logement : mesurer l'enceinte choisie. Aucun modèle précis donné.
Suite (captures Amazon de Nicolas, 17 h 39, rien d'acheté) : il regarde les **enceintes Amazon Basics stéréo 2.0** (paire, entrée
jack 3,5 mm, alimentation USB ; annonce : 6,6 × 10 × 7,3 cm chacune, 649 g, cotes d'annonce et pas des mesures) et demande si
c'est gros. Répondu : oui pour la TÊTE (le cou est calculé pour ≈ 500 g de tête en tout), acceptable posées dans le buste ou sur
la planche, où le cou ne les porte pas ; le son passe par la prise casque du PC (ce n'est pas une enceinte USB audio).
Autre capture (17 h 41) : **Creative Pebble V3** (paire 2.0, Bluetooth 5.0, USB-C). Fiches lues le 08/12/2026, PAS des mesures :
123 × 120 × 118 mm et ≈ 360 g par enceinte (≈ 720 g la paire), son ET alimentation par un seul câble USB-C (reconnue par le PC
sans pilote), entrée jack en plus. Dit à Nicolas : encore plus grosses que les Amazon Basics, donc buste ou planche seulement ;
avantage : un seul câble et un traitement des voix. Rien d'acheté.
17 h 43, « tu peux m'en trouver » : cherché des petites enceintes USB (fiches lues le 08/12/2026, PAS des mesures, prix non
relevés). Proposé pour la TÊTE : **mini haut-parleur stéréo USB 2 × 2 W (Odseven / SparkFun, vendu par RobotShop, Kiwi
Electronics, Opencircuit) : 84 × 43 × 32 mm, ≈ 74 g, son et courant par le seul câble USB (1,17 m), sans prise jack**.
Pour le buste : mini barre de son USB (DEEPOW, Amazon, cotes non trouvées) ou les Pebble V3. Rien d'acheté ; à mesurer à
réception avant tout logement ; câble de 1,17 m : prévoir une rallonge USB jusqu'au PC.
17 h 45, « les Pebble, on les intègre comment discrètement ? » : conseillé dans le buste derrière le tissu, une de chaque côté du
cou (140 mm libres entre les bases, 123 de large d'après la fiche : juste), aimants à quelques cm des servos (capteur magnétique),
passage des bras à calculer avant de dessiner. 17 h 49, captures Amazon : **mini barre de son USB ADELGO** (pince pour écran,
« plug and play ») ; annonce, PAS une mesure : **4 (profondeur) × 21 (largeur) × 5 (hauteur) cm, 280 g**. Répondu : bon compromis
pour le BUSTE (une seule pièce, en travers du poitrail derrière le tissu), pas pour la tête (21 cm pour un crâne de 16, et plus de
la moitié des 500 g prévus). À vérifier sur l'annonce avant d'acheter : le son passe-t-il par le câble USB seul (pas de jack),
longueur du câble, pince démontable ou non. Rien d'acheté.
**08/12/2026, 21 h, doigt remonté (photo : élastique noir sur le dessus, axes en filament blanc) : « avec cette configuration et
l'élastique de 1 mm, ça a l'air de fonctionner »** (Nicolas ; pièces montées à faire confirmer : base à serre-élastique et
phalange 1 à tranchée ?). Reste : **il faut tirer fort sur le fil du dessous pour plier la dernière phalange** (à la main, supposé).
Cause non établie : ordre normal de pliage avec un seul fil + frottement du fil aux bouches, ou élastique trop pré-tendu. Demandé,
un essai à la fois : fil du bas tiré élastique décroché, puis élastique à 3 mm de pré-tension, puis `e` au servo (pas à 80 %).
Rien redessiné. Ligne D16 du suivi.
**Confirmé par Nicolas (09/12/2026) : le doigt de la photo du 08/12 est bien monté avec `doigt_base_serre_elastique.stl` et
`doigt_phalange_1_tranchee.stl`.** Ces deux prototypes sont donc imprimés et montés, et un seul brin de 1 mm redresse le doigt.
Toujours attendus : les trois essais de D16 (fil du bas élastique décroché, pré-tension de 3 mm, `e` au servo).
**10/12/2026, 12 h, nouveau doigt, `e 70` (Nicolas) : départ 506, « butée plié » à 1001 (+145°), course apprise 506 → 991, 142°
pour 221.** Ce n'est PAS la butée du doigt : 1001 est à 6° du bout de course du servo, et parti du milieu il n'a que 150° d'un côté.
**Erreur de ma consigne : j'avais écrit « `m` puis `e` » ; pour le doigt à élastique c'est « `b` puis `e` »** (`b` met le servo à
la position 70, il reste ≈ 280°). L'essai ne dit donc rien de la force du servo face à l'élastique. Corrigé dans
`main/tester_doigt.py` (faux servo seulement) : `e` refuse une butée à moins de 12° d'un bout de course (`MARGE_BOUT`), n'enregistre
rien et dit de faire `b`. À refaire par Nicolas : vis du fil desserrée, `b`, fil retendu doigt droit, `e` puis `e 50` si besoin
(il était à 70 % : demander ce que donnaient les seuils plus bas). Ligne D17 du suivi.
**10/12/2026, 12 h 06, Nicolas sur le même doigt : « c'est quand même mieux »** ; restent : la DERNIÈRE phalange ne se redresse pas
complètement, « comme si quelque chose frottait », et l'élastique de 1 mm continue de s'effilocher (il le pense « un peu léger »).
Cause non établie. Demandé, un essai à la fois : l'endroit où l'élastique est usé (il désigne l'arête qui frotte), fil du bas
détendu (le bout se redresse-t-il à fond ?), puis un brin de 1,5 mm peu tendu (les phalanges 2 et 3 `*_elastique15` sont faites
pour lui). Rien redessiné avant ces réponses. Ligne D18 du suivi.
**10/12/2026, 12 h 09, Nicolas : l'élastique s'use « avant la vis, sur la phalange de base ».** Relu au dessin
(`doigt_base_serre_elastique`) : la rainure du dessus a son fond à z = 6, dans l'axe ; la vis du serre-élastique est à y = 5 (de
côté) sur le talon à z = 2 → l'élastique sort de la rainure EN BIAIS et descend de 4 mm, plaqué contre le coin vertical de la
paroi de la rainure à sa sortie, qui n'est PAS adouci (seule la rampe du fond et les arêtes du dessus le sont). Défaut de dessin
probable, endroit exact à faire confirmer par Nicolas avant de redessiner. Proposé : (A) casser ce coin à la lame tout de suite ;
(B) nouvelle base, élastique en ligne droite jusqu'à la vis, sortie arrondie (à calculer : insert au-dessus du canal du bas).
Cela n'explique pas à lui seul la dernière phalange qui ne se redresse pas : essais « fil du bas détendu » et « 1,5 mm » toujours attendus.
Leçon : un fil ou un élastique ne change jamais de direction sur une arête vive ; vérifier TOUT le trajet, ancrage compris.
**10/12/2026, 12 h 12 : premier apprentissage VALABLE du doigt à élastique** (Nicolas, `b` puis `e` au seuil normal de 35 %) : départ
70, butée « plié » à **732 (+194°)**, course apprise **70 → 722, 191°** pour 221 prévus. L'arrêt est loin du bout de course du servo
(85°) : c'est le doigt qui résiste. En 5,1 V et à 35 %, le SCS0009 fait donc 86 % de la course contre l'élastique. Il manque ≈ 30°
(≈ 2,5 mm de fil) : pliage pas tout à fait fini (dernière phalange ?) ou course réelle plus courte, à départager par `e 50` puis
`p` / `t` en regardant le bout du doigt. Pas dit : élastique de 1 ou 1,5 mm, coin de la base repris ou non, programme mis à jour ou
non (le refus du bout de course n'a pas eu à jouer). Ligne D19 du suivi.
**10/12/2026, 12 h 15, photos « plié » et « tendu » du doigt à élastique (course de 191°).** Plié : les trois phalanges s'enroulent,
le doigt passe SOUS la console du banc (à vérifier : touche-t-il le banc ? ce serait alors la « butée » à 191°). Tendu : le doigt
ne revient PAS droit, il pend vers le bout (doigt à l'horizontale, dans le vide). Le fil du bas ne peut pas le retenir (un doigt
qui pend le détend) : c'est l'élastique de 1 mm qui ne porte pas le poids, ou un frottement. Demandé : relever le bout à la main
et lâcher (reste = frottement, retombe = élastique faible), puis retendre l'élastique par pas de 2 mm à la vis ou passer au
1,5 mm, avec un `e` après chaque réglage pour vérifier que le servo plie encore. Rien redessiné. Ligne D20 du suivi.
À garder pour la main : un doigt à l'horizontale doit porter son propre poids ; à calculer (masse des phalanges) avant de choisir l'élastique.
**10/12/2026, 12 h 18, Nicolas : « je le débloque à la main, il se remet droit »** (et il y reste). Le retour incomplet du doigt
n'est donc PAS un élastique de 1 mm trop faible : c'est un point de BLOCAGE, qu'il situe à la dernière phalange. Ne pas retendre
l'élastique ni passer au 1,5 mm pour cela. Pistes à faire regarder, aucune établie : charnière du bout qui serre (axe en filament,
languette dans sa fente, bavure), nœud de l'élastique qui sort du puits du bout et s'accroche au bord, fil du bas détendu qui se
coince dans une bouche au retour. Demandé : plier la dernière phalange seule à la main et lâcher (revient-elle, où s'arrête-t-elle),
et ce qu'il fait exactement pour « débloquer ». Rien redessiné avant. Ligne D20 du suivi.
**10/12/2026, 12 h 19-12 h 20, Nicolas : la dernière phalange pliée à fond à la main « reste pliée » ; « je pousse un peu vers le
haut et elle se débloque ».** Cause très probable, trouvée PAR LE CALCUL (`generer_doigt.py`), pas encore vue sur la pièce : aux
charnières 2 et 3, au-delà de ≈ 30-45° de pliage, l'élastique enroulé dans la gorge du dos de la languette (`R_GORGE` = 4,2) passe
sous le pont de butée de la fourche (dessous à `R_L` + 0,15 = 5,15) : **0,95 mm de passage**, pour un élastique de 1 mm (et 0,52 mm
de trop pour le 1,5 mm, pour lequel j'avais pourtant dessiné ces pièces le 07/12 : gorge élargie, pas approfondie). Il s'y coince
plié et s'y use. Corrections possibles, rien de dessiné, choix demandé : (A) gorge plus profonde (`R_GORGE` ≈ 3,0 → phalanges 2 et 3
à réimprimer, bras de levier du rappel un peu plus petit, à recalculer) ; (B) pont fendu au milieu sur 3 mm (phalanges 1 et 2 à
réimprimer, butée gardée sur 1 mm de chaque côté). Leçon : vérifier le passage d'un fil ou d'un élastique en SECTION sur toute la
course (place entre les pièces mobiles), pas seulement son bras de levier et sa longueur.
**Même moment, demande de Nicolas : « un protocole de test sur 100 plié / déplié ».** Ajouté : commande **`x 100`** de
`main/tester_doigt.py` (1 à 500 cycles sur la course apprise ; à chaque cycle : cible atteinte ou non, force de tenue doigt plié,
tension, température ; arrêt après 3 pliages bloqués de suite, si le servo chauffe ou par Ctrl+C ; compte rendu dans
`main/rapports/endurance_doigt_….txt`, hors dépôt). Limite dite à Nicolas : le servo ne VOIT pas si le doigt revient droit (fil
détendu) → le programme lui demande à la fin combien de retours ont raté. Essayé sur le faux servo seulement. Ligne D21 du suivi.
**10/12/2026, 12 h 51, choix de Nicolas : correction A.** Dessiné (`main/generer_doigt.py`, prototype jamais imprimé) :
**`doigt_phalange_2_gorge_profonde.stl` et `doigt_phalange_3_gorge_profonde.stl`** (les `_elastique15` de ces deux phalanges sont
retirés) : gorge du dos de la languette creusée à `R_GORGE_PROFONDE` = 3,0 mm de l'axe, 1,75 mm de matière jusqu'au trou d'axe.
Nouveau contrôle EN COUPE dans le plan des fils, sur tout le pliage : **2,19 mm sous le pont au plus juste** (à 66°), soit 1,19 mm
au-dessus d'un élastique de 1 mm et 0,69 au-dessus du 1,5 mm ; le même contrôle retrouve le défaut de l'ancienne gorge (0,98 mm).
Base à serre-élastique et phalange 1 à tranchée : fichiers identiques (vérifié), rien d'autre à réimprimer. Courses inchangées
(−3 / 90°). Contrepartie par le calcul : bras de levier du rappel, charnière pliée, 4,7 → 3,5 mm aux charnières 2 et 3 (≈ 25 % de
couple de rappel en moins) : à juger à l'essai, le bout doit revenir seul depuis le pliage complet. Coupe avant / après :
`main/sortie/apercu_gorge_profonde.png` (`apercu_gorge_profonde.py`). Toujours à faire : coin de la sortie de rainure de la base
(usure de l'élastique), repris à la lame ou base redessinée.
**10/12/2026, 13 h 07, Nicolas : « élastique 1 ou 1,5 ? »** → conseillé le **1 mm d'abord** avec les phalanges à gorge profonde (il
redresse déjà le doigt, le servo plie contre lui à 35 %, 1,2 mm de marge sous le pont contre 0,7 pour le 1,5), pré-tension 3 mm ;
le 1,5 seulement si le bout ne revient pas seul, puis `b` et `e` à refaire.
**10/12/2026, 13 h 10, DÉCISION de Nicolas : « on sait que ça marche, ce sont juste les derniers réglages, on peut passer à la
confection de la main ».** Dit en retour : les phalanges 2 et 3 à gorge profonde ne sont PAS encore imprimées ni essayées, et la
base use encore l'élastique (coin de sortie de la rainure) → dessiner la paume maintenant, mais n'imprimer les 5 doigts qu'après
un essai réussi du doigt corrigé (`x 20`). Rien de dessiné pour la main. Choix demandés avant tout dessin : taille, côté (droite /
gauche) et bras, place des 5 SCS0009 (paume ou avant-bras), pouce (fixe en opposition ou mobile), fixation sur le poignet.
**Choix de Nicolas pour la main (10/12/2026, 13 h 15)** : **servos dans la PAUME** ; **doigts = le doigt d'essai tel quel** (4 doigts
identiques) ; **main DROITE sur le bras 2**, à la place de la pince V5 (fixation sur le palonnier de rotation, comme
`poignet_base_pince_m3`) ; pour le pouce il a répondu **« j'ai 10 petits servos »** → compris, à confirmer : pouce qui plie ET
s'écarte (6 servos). À vérifier : ces 10 servos sont-ils 10 SCS0009 (le dépôt n'en connaît que 5, plus 4 micro-servos MF90
commandés pour la tête, qui ne vont PAS sur le bus). Mesures demandées AVANT de dessiner la paume : longueur du câble fixe du
SCS0009, entraxe des trous des pattes (≈ 28 lu sur photo), poids d'un servo, vis M2 (longueurs sous tête, Ø de tête), carte de
dérivation SCS-Y4-2012 (L × l × épaisseur). Contrainte vue d'avance : l'axe de chaque servo est en travers de son doigt (servo +
poulie ≈ 49 mm de large pour des doigts espacés de ≈ 17,5) → servos décalés en profondeur dans la paume, à calculer.
**Mesures de Nicolas pour la paume (10/12/2026, 14 h 21)** : **câble fixe du SCS0009 : 15 cm** ; **carte de dérivation SCS-Y4-2012 :
20,2 × 16,8 × 8,2 mm** ; **trous des pattes du SCS0009 : 29,8 mm** (demandé « d'un bord extérieur à l'autre » → entraxe 27,7 si
c'est bien ça, cohérent avec ≈ 28 lu sur photo ; à confirmer, prévoir des trous oblongs ou tenir le servo par la forme) ; **poids :
6 g** (servo avec son câble ? à confirmer). Vis M2 : il demande « quelles M2 ? » → celles qu'il a dit avoir le 03/12 ; longueurs
toujours inconnues, donc ne PAS compter dessus : servos tenus par la forme et un couvercle, comme l'étrier du banc.
**Étude d'implantation de la paume (`main/apercu_paume.py`, `main/sortie/apercu_paume_servos_debout.png`, MAQUETTE, aucune pièce)** :
servo couché en travers (comme sur le banc) écarté par le calcul : servo + poulie = 47 mm de large pour des doigts à 17,5, et le
fil d'un doigt voisin traverserait le boîtier (à 0,85 mm près). Retenu pour la maquette : **un servo DEBOUT derrière chaque
doigt**, axe perpendiculaire à la paume, corps du côté du DOS de la main, poulie à trous traversants telle quelle ; le fil du bas
va tout droit du doigt à sa gorge (aucun renvoi) ; poulies sur deux rangées décalées de 13,5 mm (leur base de Ø 20,9 dépasse
l'entraxe). Encombrement sans parois : **78 mm derrière l'axe des doigts × 75 de large × 48 d'épais** (dos à +32 mm de l'axe des
doigts, poulies à −16 côté paume) ; doigt plié à fond : il revient à x = −29,6, les poulies commencent à −42,5 (13 mm de marge).
Pas encore placés : les 2 servos du pouce, la carte de dérivation, la fixation au poignet. Contrepartie dite à Nicolas : main
épaisse (≈ 5 cm avec les parois), bosse sur le dos. Choix attendu avant de dessiner les pièces.
**10/12/2026, 14 h 41, réponses de Nicolas : le pouce plie ET s'écarte ; 29,8 mm = d'un bord extérieur à l'autre des trous des pattes
du SCS0009 (entraxe 27,7) ; 6 g = servo avec son câble ; « paume large » acceptée.** Toujours pas dit : ses 10 petits servos sont-ils
tous des SCS0009. Pendant le dessin il fait la visée du bras 2 (ordre donné : `regler_table_bras2`, `etalonner_largeur_bras2`,
`viser_camera_bras2`, `morpion_bras2` + touche A ; bras 1 hors tension, réglages de la V5 repartis de zéro).
**Paume, étape 1, dessinée (`main/generer_paume.py`, PROTOTYPE jamais imprimé ; aperçu `main/sortie/apercu_paume_pieces.png`)** : 4 servos
debout derrière les doigts, corps côté dos, axes en x = −55,5 (index, annulaire) et −69 (majeur, auriculaire), poulie du banc
inchangée, fil tout droit jusqu'à la gorge « ferme ». 4 pièces : `main_cadre.stl` (dalle de 10 mm où les servos descendent par le dos,
pattes posées au fond d'un logement ; flancs ; cloison fendue derrière les talons ; joues du poignet ; s'imprime le dos sur le
plateau, sans support), `main_bloc_doigts.stl` (les 4 bases à serre-élastique d'un bloc, tenu par 2 M3 × 8 de chaque côté),
`main_capot.stl` (plaque sur 4 colonnes, un patin par servo, 4 M3 × 25), `main_adaptateur_poignet.stl` (4 M3 de 5,3 sur le palonnier
de rotation, cercle de 13,6 mesuré, puis 4 M3 × 8 par les joues). **Jeu d'essai à UN doigt, à imprimer d'abord : `essai_cadre.stl`,
`essai_bloc_doigt.stl`, `essai_capot.stl`** (mêmes fonctions, donc mêmes cotes). Contrôlé par le calcul : servos, poulies sur un tour,
vis des fils, fils, doigts pliés de −3 à 85°, tournevis vers les vis des élastiques, descente des servos et montée des poulies,
rotation du poignet sur ± 180° ; les contrôles refusent bien une rangée déplacée ou un capot trop bas. Encombrement : 85 de large ×
54 d'épais (dos +37, paume −17, vis des fils à −20) ; 108 mm du palonnier du poignet à l'axe des doigts ; ≈ 126 g sans le pouce
ni la visserie (estimation : plastique compté à 45 % du plein). NON mesuré, contourné : dessus du boîtier du SCS0009 (fenêtre large),
sortie exacte du câble (patin du capot sur la moitié « axe » du dessous, comme l'étrier du banc), trous des pattes (non utilisés).
Reste à dessiner : pouce (2 servos, sur une plaque de paume vissée aux 4 inserts du dessous), rangement des câbles de 15 cm et des
cartes de dérivation (5 cartes pour 6 servos sur une prise, 4 sur deux), plan de montage, poulie à une gorge (4 mm d'épaisseur à gagner).
**10/12/2026, 14 h 53-14 h 58, bras 2, `etalonner_largeur` (Nicolas)** : d'abord lancé le lanceur du BRAS 1 par erreur (« limite de force :
pas de réponse », servo n° 4 hors tension). Puis avec `etalonner_largeur_bras2.bat` (premier essai réel) : **gros rond de 40 mm tenu à la
position 2211 (16 % sur 20 %), alors que le dessin y annonce 28 mm ; petit rond de 28 mm : « fermée jusqu'au bout », les mâchoires ne
le touchent pas.** La butée « fermée » (2230) arrive donc vers 38 mm réels : le milieu de la pince V5 est décalé d'environ 12 mm
d'écart. Cause très probable : le milieu a été étalonné le 07/12 SANS les mâchoires (72 mm pris entre les doigts, pas 68 mm au creux
des mâchoires). Remède donné, aucun code changé : `tester_pince_bras2.bat`, commande `e`, mâchoires réglées à 68 mm au creux (64 avec
les tapis de 2 mm), puis refaire `etalonner_largeur_bras2.bat`. Leçon : après le montage des mâchoires, refaire l'étalonnage du milieu.
**10/12/2026, 15 h 08, `viser_camera_bras2` (capture de Nicolas)** : clic sur un objet posé en X −3, Y +322 → « impossible », avec
« Objet tenu : je le pose avec la pince inclinée comme à la prise (15°) » puis « coude à −113° : hors de ±90 (trop près) ». Ce n'est
pas la portée du bras 2 : le programme croyait TENIR un objet (touche S pressée pince descendue, jamais suivie de O), il imposait
donc l'inclinaison de 15° de cette prise, impossible si près. Remède donné : touche O, puis recliquer. Message du programme complété
(« si la pince est vide, appuie sur O ») ; texte seulement, compilé, pas essayé sur le bras. Pas dit : la pince V5 a-t-elle été
réétalonnée avec ses mâchoires (`e` à 68 mm) avant cet essai.
**10/12/2026, 15 h 19 : PREMIÈRE visée apprise sur le bras 2 (Nicolas, `morpion_bras2`, touche A)** : « 10 points appris et
enregistrés, écart moyen 22 mm avec les corrections d'avant (pire : 41 mm) ». C'est l'écart du bras 2 SANS correction (première
passe) : la précision réelle se lira à la deuxième passe A, demandée. La pince V5 a donc pris et posé 10 fois un pion : premier
essai réel de la V5 sur un objet (réétalonnage du milieu avec les mâchoires : supposé fait, pas confirmé). Réglages du bras 2
(`mes_reglages_bras2.txt`) : pas dits, supposés à zéro. Ne rien régler avant les chiffres de la 2e passe (sens des écarts, côté).
**10/12/2026, 15 h 25, journal de la 2e passe de visée du bras 2 (8 points, arrêt « objet hors de portée » après une pose en
X −18, Y 434)** : écart moyen 20 mm (22 à la 1re passe) : l'apprentissage n'a PAS resserré la visée. Analyse en angle autour du
socle : **les deux poses faites après une longue rotation directe vers la DROITE (socle +9 → +38° et −35 → +56°) arrivent 26 mm
trop à droite (+4,4° et +3,9°)** ; les 5 poses où le socle finit par un petit retour de 6° (« pour revenir par la gauche ») sont à
−2,4 … +1,4° ; la prise suivante à droite (socle à +60°) a raté et poussé le pion de 5 cm. En distance : +12 à +24 mm « plus loin »
sur 6 poses (pince à 45°), ce que A apprend. Hypothèse (PAS vérifiée) : jeu en rotation au socle du bras 2, dont le moyeu est tenu
par des M2,5 du coffret dans des trous filetés M3 (signalé le 07/12, « pour l'instant bien tenu »). Demandé AVANT toute autre
passe et tout réglage : bras tenu sous tension, pousser la pince de côté à la main et mesurer le jeu en mm ; dire quelles vis
tiennent le moyeu. Autres constats du journal, sans suite pour l'instant : à chaque pose « pas de contact senti » (pion lâché
pince à 10 mm de la table par le calcul) ; à 3 prises « la pince est plus bas que prévu, le bras fléchit » ; la pince V5 serre le
pion (largeur lue 40-41 mm, 20 % de force). Ligne B1 du suivi.
**10/12/2026, 16 h 01 : PREMIÈRE ENDURANCE RÉUSSIE du doigt à élastique (`x 100`, compte rendu de Nicolas)** : course apprise
**70 → 880, 237°** (221 prévus ; 191 à midi), **100 cycles sur 100 en 752 s, 0 retour raté compté par Nicolas**, tenue doigt plié
6 à 9 %, 20 → 24 °C, 4,9 V. Les 2 « pliages bloqués » (cycles 2 et 3) sont des arrêts à 1-2° de la cible, juste hors de la
tolérance de 4 pas de `doigt_servo.aller` : pas de vrais blocages, rien changé au programme. Non expliqué : 16° de course de plus
que le calcul (≈ 1,3 mm de fil). Pas dit : phalanges à gorge profonde montées ou non, élastique de 1 ou 1,5 mm, coin de la base
repris ou non, usure de l'élastique après l'essai. Ligne D22 du suivi. Le jeu d'essai de la paume (P1) peut être imprimé.
**Précisé par Nicolas (10/12/2026, 16 h 06) : cette endurance a été faite avec les phalanges 2 et 3 À GORGE PROFONDE, un élastique
de 1 mm, et l'élastique n'est PAS effiloché après les 100 cycles.** La correction A (D21) est donc validée sur la pièce, et le
doigt de référence pour la main est : `doigt_base_serre_elastique` + `doigt_phalange_1_tranchee` + `doigt_phalange_{2,3}_gorge_profonde`,
un fil (bas) + un brin de 1 mm, poulie à trous traversants. Le coin de sortie de la rainure de la base n'use pas l'élastique sur
100 cycles (repris à la lame ou non : pas dit) : à revoir seulement si l'usure revient. Condition posée à 13 h 10 remplie : le jeu
d'essai de la paume (P1) peut être imprimé, puis les doigts de la main.
**10/12/2026, 16 h 15, choix de Nicolas : A (plan de montage du jeu d'essai de la paume) pendant qu'il fait C (jeu du socle du
bras 2).** Fait : `main/sortie/plan_montage_essai_paume.pdf` (`main/plan_montage_essai_paume.py`, pièces + 8 étapes, copie
`PLANS/07c_main_paume_essai_un_doigt.pdf`). Conseil donné : garder le banc monté comme référence (imprimer une 2e poulie et 3 phalanges,
servo neuf numéroté 23), ou démonter le banc. **Deux points NON vérifiés, dits dans le plan** : (1) la sortie du câble du SCS0009
n'est pas mesurée, le patin du capot peut tomber dessus ; (2) dans la paume le fil ne peut arriver que d'UN côté de la poulie
(tangent, dans le plan du doigt) : il faut que le sens d'enroulement montré par `b` (positions croissantes depuis 70) soit le bon.
Si ce n'est pas le cas, corriger le PROGRAMME (partir de l'autre bout de course, positions décroissantes), pas la pièce, et ne pas
faire croiser le fil. Demandé à Nicolas : sur le banc, son fil arrive-t-il tout droit SOUS la poulie (côté platine) ou en biais
par-dessus ? Tout droit dessous = même montage que la paume.
Trouvé en écrivant ce plan : **`du_servo` de `generer_banc_doigt.py` est un MIROIR** (matrice de déterminant −1 : y du servo → +Z
du banc). Les dessins du banc (`plan_montage_doigt.pdf`, trajet des fils) montrent donc la poulie en miroir de la pièce réelle : le
sens du demi-tour par rapport au trou rond y est inversé (cause possible du « trou du bas tourné vers la platine » du 05/12).
Sans effet sur les pièces imprimées (servo et poulie presque symétriques) ; `generer_paume.py` (`vers_main`) utilise une vraie
rotation et le plan de la paume dessine le vrai sens. À corriger si le plan du banc est refait.
**Choix de Nicolas (10/12/2026, 16 h 29) : A, le banc du doigt reste monté comme référence.** Pour le jeu d'essai de la paume il
imprime donc en plus une 2e poulie à trous traversants et 3 phalanges (n° 1 tranchée, n° 2 et 3 gorge profonde), et prend un
SCS0009 neuf, à numéroter 23 seul sur la carte de la main. Toujours sans réponse : sur le banc, le fil arrive-t-il tout droit sous
la poulie ou en biais par-dessus ; jeu du socle du bras 2 (ligne B1).
**10/12/2026, 16 h 39, bras 2 : « socle resserré » (Nicolas).** Les vis du moyeu avaient donc du jeu : l'hypothèse de B1 est
confirmée par le geste (jeu en mm et type de vis toujours pas dits ; si ce sont encore des M2,5 dans des trous M3, ça se
redesserrera : à remplacer par des M3). Passe A suivante : 3 points, **écart moyen 13 mm** (pire 23), arrêtée parce que la caméra
voyait 2 objets. Puis : **« la pince prend de plus en plus loin et le bas des mâchoires racle la table en partant »** ; journal :
prise à 45° ratée (« fermée jusqu'au bout »), « plus bas que prévu : 19 mm de la table par le calcul, le bras fléchit ». Aucun code
changé. Dit à Nicolas : les corrections apprises socle desserré sont fausses → effacer `bras/correction_point_bras2.json` ; vérifier
que le bras au repos est droit après le resserrage (sinon `tester_socle_bras2`, `e`) ; UN réglage : `LEVER=8` dans
`mes_reglages_bras2.txt` ; puis A. Demandé : ce que « plus loin » veut dire (pince qui dépasse le pion, ou pion tenu du bout des
mâchoires), et les vis du moyeu. Ligne B2 du suivi. Ne pas toucher à AVANCE avant cette réponse.
**10/12/2026, 17 h 14, bras 2, journal après remise à zéro de la visée (LEVER = 8, APPUI = 12, AVANCE = 0)** : les 4 premières
prises tiennent le pion (largeur ≈ 40), plus de raclage signalé. 4 points appris, écart moyen 18 mm (première passe, sans
correction) : 1 mm au centre ; +1,2° et +1,0° après un petit retour de 6° (et 13 / 20 mm « plus loin », pince à 45°) ;
**+4,9° (36 mm à droite) après une rotation DIRECTE de 55° vers la droite** (socle −17 → +38° en 2,3 s) ; ensuite 3 prises ratées
à droite (socle +43 à +50° en direct), pion poussé de 6 cm, arrêt. **Le resserrage n'a donc PAS supprimé le défaut de B1.** Lecture
(pas vérifiée à la main) : le plateau a ≈ 4-5° de jeu libre en rotation sur le disque du servo ; après une grande rotation rapide
l'élan le porte au bout du jeu, après un petit mouvement lent il reste en retrait. Les deux cas finissent pourtant par un
mouvement vers la droite : ce n'est donc pas un simple jeu « de sens », et `RATTRAPAGE_SOCLE` tel quel ne peut pas le rattraper.
Demandé pour la 3e fois, en 10 secondes : bras sous tension, pince poussée de côté à la main, mm de jeu libre (≈ 3 cm attendus) ;
vis du moyeu. Réparation attendue : 4 vis M3 dans le disque (les M3 de 5,3 des sachets de servos si leurs têtes entrent dans le
creux du moyeu : à vérifier), puis `tester_socle_bras2`, `e`. Parade logicielle possible APRÈS ce contrôle, pas écrite : finir toute
rotation du socle par un petit mouvement lent dans le même sens. Ligne B3 du suivi.
**10/12/2026, 17 h 21, bras 2 (capture) : la touche A refuse, « j'en vois 2 » ; le 2e objet (« Calin 19 ») est un FANTÔME vu sur
la planche des bras**, en bas à droite de l'image, sous le marqueur « près, à droite ». La caméra regarde 100 mm autour du
rectangle des marqueurs (`objets.MARGE`) : la planche blanche y entre. Corrigé pour l'apprentissage de la visée seulement :
`Trieur.sur_la_table` (`bras/trier.py`, `DEVANT_MARQUEURS = 30`) écarte ce qui est vu à plus de 30 mm devant les deux marqueurs
du bas. Fonction essayée seule (4 points), pas sur le bras ; partie de morpion et tri inchangés (à étendre si un faux pion y gêne).
Ligne B4 du suivi. Toujours sans réponse : jeu du socle à la main (B3), vis du moyeu.

**10/12/2026, 17 h 25, bras 2, touche A : « les 10 points restants ne sont pas atteignables d'ici », alors que 3 points venaient
d'être appris à 7 mm d'écart moyen** (rangée proche, prises à 60° puis 75° ; l'ancienne visée n'avait pas été effacée : 7 points
chargés). Cause lue dans le code et le journal : pion pris à 75° près du robot, points restants à 45°, 15° d'écart admis pion en
main, et le « relais » ne choisissait que des points déjà appris, tous sur la même rangée. Ajouté : **`Trieur.point_de_transit`**
(`bras/trier.py`) : à défaut de relais, le pion est posé plus loin (ou plus près) sur la ligne socle → pion, là où la pince le
reprendra avec une inclinaison plus proche de celle des points restants ; 3 transits au plus, non gardés dans `visee_reste`.
Fonction essayée seule par le calcul ; la boucle entière n'a PAS été rejouée (pas de simulation de `apprendre_visee`) ni essayée
sur le bras. Ligne B5 du suivi. Observation, non établie : l'écart de distance dépend de l'inclinaison (≈ +13 à +20 mm « plus
loin » à 45°, ≈ 0 à 60°) → modèle de la pince V5 peut-être faux en longueur ; ne rien régler avant une passe complète.
Toujours sans réponse : jeu du socle du bras 2 à la main et vis du moyeu (B3).
**10/12/2026, 17 h 31, bras 2, Nicolas : avant les corrections « ça marche pas mal », mais « ça doit s'écarter un petit peu moins,
la pince ».** Ajouté : réglage **`ECART`** (`bras/reglages.py`, `trier.regler_ecart`) : mm d'ouverture en plus de l'objet, à la
prise ET au lâcher, 20 à 55 (55 = comme avant ; au lâcher 50 au plus, comme avant). Conseillé : 40. Lecture du réglage vérifiée
(pion de 40 : ouverture 95 → 80 à la prise), pas essayé sur le bras. Pas dit : si c'est la prise ou le lâcher qui gênait, et ce
que la pince touchait. Rappel du 02/12 (bras 1, V4) : un pion lâché avec moins de ≈ 10 mm de marge restait coincé. Ligne B6.
**10/12/2026, 17 h 39, bras 2, journal de visée (5 points, 15 mm d'écart moyen) + Nicolas : « ça n'arrive pas à prendre les objets
sur la droite ».** Centre 3 et 8 mm, gauche +0,9° et +0,4° ; **à droite +4,0° (26 mm) après une rotation directe de 56°**, puis
prise ratée à +41° (rotation directe de 41°). Quatrième journal avec le même chiffre (+4,4, +3,9, +4,9, +4,0°) : seules les grandes
rotations directes vers la droite dépassent ; une directe de 18° donne +0,4°. Ajouté dans `Pointeur.aller` (`bras/aller_point.py`) :
**toute rotation vers la droite de plus de 18° s'arrête 6° avant, puis finit doucement** (faux socle seulement). Ce correctif sert
aussi de TEST : si les poses à droite tombent à ≈ 1°, c'est l'élan + du jeu au moyeu (réparation : vis M3) ; si elles restent à
+4°, l'erreur est propre au côté droit (marqueurs, géométrie) et il faudra refaire `regler_table_bras2`. Le contrôle du jeu à la
main n'a toujours pas été fait (demandé 5 fois : ne plus le redemander tel quel, passer par ce test). Autre constat du journal :
distance +16 / +17 mm « plus loin » à gauche pince à 45°, −7 à droite ; « pas de contact senti » à chaque pose (bas de pince à 18 mm).
Son programme n'avait pas encore le réglage ECART (ouvertures de 87 à 92 mm). Ligne B7.
**10/12/2026, 17 h 50, bras 2 : « toujours raté à droite » avec la fin de rotation lente (journal, ECART = 40).** Pose à droite :
**+5,2° (30 mm), à la même distance du socle** ; centre +0,7°, gauche +0,8° et +0,6° (et 10 mm « plus loin » à 45°) ; 2 prises
ratées ensuite à +43 / +44°. Le correctif B7 est SANS EFFET, et **mon test était mal conçu** : avec du jeu au moyeu, c'est l'arrêt
du grand mouvement qui jette le plateau au bout de son jeu, les 6° lents ne changent rien ; je ne peux donc PAS conclure « c'est
la caméra » comme je l'avais annoncé. Calcul qui renforce la piste du jeu : vis M2,5 dans des trous filetés M3, sur un cercle de
Ø 13,6 → ± 2° de liberté, soit les 4-5° observés. Rien de codé. **Test demandé, au crayon, sans mesure** : `piloter_bras2`,
`repos`, `t-30`, `t40`, trait à cheval plateau / base, puis `t80`, `t40` : trait décalé de 3-4 mm → jeu du plateau (mettre 4 vis
M3, puis `tester_socle_bras2`, `e`) ; trait aligné → bras innocent, refaire les marqueurs (`regler_table_bras2`). Ne plus toucher
au programme pour ce défaut avant ce résultat. La fin lente de `Pointeur.aller` reste en place (sans danger), à retirer si inutile.
ECART = 40 : ouvertures de 70 à 80 mm, 4 prises tenues et 4 lâchers bons. Ligne B8.
**10/12/2026, 17 h 54, Nicolas refait `regler_table_bras2` et ne comprend pas « de combien est-il EN AVANT de l'axe du socle » :**
expliqué (distance tout droit devant le bras, du centre du plateau tournant jusqu'à la hauteur du marqueur 0) et question du
programme complétée de deux lignes d'explication (`camera/regler_table.py`, texte seulement). Résultat du test au crayon (B8) : pas dit.
**10/12/2026, 18 h 04, bras 2, journal de 21 poses + « j'ai repris les mesures mais ça ne change rien ».** (1) Le journal est une
seule session, ouverte AVANT les nouvelles mesures de `regler_table_bras2` : le morpion lit les marqueurs au lancement, il faut le
fermer et le relancer. (2) **L'écart de côté grandit régulièrement avec l'angle du socle vers la droite et se répète à 0,2° près**
(+21° → +1,8° ; +26° → +2,7 / +2,9° ; +38° → +5,2 / +5,3° ; +56° → +7,6° ; centre 0 ; gauche +0,7 à +1,0°), que le socle arrive par
un grand ou un petit mouvement. **Ma piste du plateau qui flotte sur le servo (B3, B7, B8) était fausse** : c'est un biais de
géométrie, de cause inconnue (rectangle des marqueurs / caméra, ou géométrie du bras), donc apprenable. Les prises ratent à droite
parce que `VISEE_COTE = 0`. Conseillé, sans code : **`VISEE_COTE=1`** dans `mes_reglages_bras2.txt`, relancer, A (borne de 6° par
point). Le test au crayon n'est plus demandé. Leçon : avant d'accuser un jeu, vérifier que l'écart n'est pas RÉPÉTABLE (même
chiffre deux fois au même endroit = biais, pas jeu) et le tracer en fonction de l'angle. Validé sur le bras dans ce journal : le
point de transit (B5), ECART = 40 (17 prises tenues, lâchers bons). « J'en vois 2 » est revenu deux fois (après une prise ratée
et après une pose au fond à gauche) : cause pas vue, capture à demander si ça se reproduit. Ligne B9.
**10/12/2026, 18 h 07, Nicolas : « ça ne me demande pas les mesures avec les autres marqueurs ».** Il a raison : `regler_table`
supposait un RECTANGLE PARFAIT (seuls 0-1, 0-3 et la place du marqueur 0 étaient mesurés) ; les marqueurs 1 et 2, ceux de droite,
n'étaient jamais contrôlés. Cause possible du biais de côté à droite (B9), PAS vérifiée. Ajouté : 4 mesures de contrôle (côté
droit 1-2, fond 3-2, diagonales 0-2 et 1-3) → `table.coins_mesures` place les marqueurs 2 et 3 où ils sont vraiment, `coins_table`
s'en sert (clé `coins` de `table*.json`, absente = rectangle comme avant). Essayé par le calcul seulement. Reste supposé, jamais
mesuré : la ligne des marqueurs 0-1 parallèle à la planche (un biais uniforme, que la visée apprend). Ordre conseillé : refaire
`regler_table_bras2`, fermer et relancer le morpion, effacer `correction_point_bras2.json`, A ; `VISEE_COTE=1` seulement si la
droite reste fausse après cela. Ligne B10.
**10/12/2026, 18 h 37, Nicolas : « le bras n'était pas centré, il était plus à gauche, ça peut jouer ? »** Sens à confirmer : (a) le
socle n'est pas en face du milieu des marqueurs, ou (b) le bras au repos pointe à gauche. Répondu : (a) ne gêne pas en soi, le
programme n'attend pas un bras centré, MAIS la réponse « marqueur 0 à gauche de l'axe du socle » doit être la vraie distance (pas
la moitié de la largeur) ; une erreur là décale tout de côté du même nombre de mm, centre compris, or le centre tombe à 4 mm : ça
n'explique donc pas seul l'écart de la droite. (b) se règle par `tester_socle_bras2`, commande `e`. Demandé : lequel des deux, et
la valeur tapée pour « à gauche de l'axe ».
**10/12/2026, 18 h 43, `regler_table_bras2` de Nicolas** : marqueur 0 (−205, +145), 1 (+195, +145), 2 (+195, +435), 3 (−205, +435) :
rectangle PARFAIT de 400 × 290, donc les 4 mesures de contrôle n'ont sans doute pas été saisies (ligne « à N mm d'un rectangle
parfait » pas collée ; dossier à jour ?). Avec 205 à gauche et 195 à droite, le programme croit le socle à 5 mm À DROITE du milieu,
alors que Nicolas dit le bras « plus à gauche » : valeur « à gauche de l'axe » à faire remesurer à la règle. Rien de codé.
**10/12/2026, 18 h 49, `regler_table_bras2` refait AVEC les 4 contrôles (premier essai réel de B10)** : marqueur 0 (−200, +150),
1 (+200, +150), 2 (**+188, +450**), 3 (−201, +440). Le marqueur du fond à droite est donc ≈ 12 mm plus à gauche et 10 mm plus loin
qu'un rectangle parfait ; celui du fond à gauche est bon à 1 mm. Défaut réel du côté droit, dans le sens d'expliquer une partie
du biais de B9 (pas tout, par l'ordre de grandeur : 12 mm au coin pour 26-40 mm d'écart observés). « 200 à gauche » = pile la
moitié de 400, alors que Nicolas disait le bras « plus à gauche » : mesuré ou supposé, pas dit. Suite demandée : fermer et
relancer le morpion, effacer `correction_point_bras2.json`, A, journal ; `VISEE_COTE=1` seulement si la droite reste fausse.
**10/12/2026, 18 h 54, bras 2, après la table mesurée aux 4 marqueurs : « c'est mieux, mais ce n'est pas encore ça à droite »**
(Nicolas, sans journal ni chiffres). B10 améliore donc sans tout expliquer. Étape suivante déjà prévue, donnée : `VISEE_COTE=1`
dans `mes_reglages_bras2.txt`, relancer, A deux fois (borne de 6° par point), puis le journal. Pas confirmé : visée effacée et
morpion relancé avant cet essai. Rien de codé.
**10/12/2026, 18 h 55, journal du bras 2 avec la table mesurée aux 4 marqueurs (7 poses, `VISEE_COTE = 0`, visée repartie de zéro)** :
l'écart de côté à droite est **divisé par deux** : socle +56° → +3,7° (7,6 avant), +38° → +3,3° (5,2), +21° → +1,2° (1,8) ; gauche
+1,0 / +1,2°, centre −0,4 / −1,0°. Il reste régulier (≈ +3,5° à droite), de cause inconnue ; à 36 cm cela fait ≈ 20 mm, plus que
les 15 mm de marge de chaque côté du pion (ouverture 70 pour 40) : d'où les 2 prises ratées à droite (socle +60° et +41°).
Suite donnée : `VISEE_COTE=1` (la borne de 6° suffit maintenant), A deux fois, journal. Gêne répétée dans ce journal : « j'en
vois 2 / 3 » (5 refus, 3 photos du fond refaites, dont une après une pose au fond à gauche) : cause pas vue, capture d'écran
demandée au prochain refus. Distance : +8 à +17 mm « plus loin » au centre gauche pince à 45° ; à droite l'écart « plus près »
vient de l'angle (rayon juste à 3 mm).
**10/12/2026, 23 h 01, bras 2, Nicolas : « il faut qu'on refasse un peu de tout : il ne les pose pas droit, il racle le sol, il y a
plein d'erreurs »** (fin de journal : une pose à 9 mm, puis « les 3 points restants ne sont pas atteignables d'ici » malgré le
transit ; réglages de cet essai pas vus, `VISEE_COTE` 0 ou 1 : pas dit). Répondu : arrêter d'empiler des réglages ; le modèle du
bras 2 n'a JAMAIS été mesuré (épaule à 199 mm, plan du bras à −61,5 mm, bas de la pince V5, angle réel du socle). Proposé, rien
de codé : (A, conseillé) contrôle à la règle SANS caméra : `piloter_bras2`, `n30`, puis `t0`, `t45`, `t-45`, marquer la table sous
le milieu des mâchoires et mesurer côté / avant depuis l'axe du socle + hauteur du bas des mâchoires → dit si l'écart à droite
vient du bras ou de la caméra, et de combien la hauteur est fausse ; (B) continuer avec `VISEE_COTE=1`. Demandé : à quel moment
ça racle (prise, pose, départ), ce que « pas droit » veut dire (pion penché, tourné, ou à côté), et le haut du journal.
**11/12/2026, Nicolas : les pions du morpion du bras 2 sont posés DIRECTEMENT sur la table** (pas de plateau dessous). La hauteur de
l'épaule du bras 2 dans `bras2.py` (199 = 179 + planche de 20) est donc comptée depuis la bonne surface ; `REHAUSSE` doit rester à 0
dans `mes_reglages_bras2.txt` (sinon la planche compte deux fois). Le raclage du 10/12 ne vient donc pas d'un plateau oublié ; les
179 mm restent jamais mesurés (contrôle à la règle proposé le 10/12).
**11/12/2026, 16 h 16, bras 2, journal de 11 poses (`VISEE_COTE = 1`, APPUI 12, LEVER 8, visée effacée avant) + Nicolas : « ça racle
avec les mâchoires du bas et ça repousse les pions trop loin, donc ça ne parvient pas à les récupérer ».** Lu dans le journal :
l'écart « plus loin » dépend de l'inclinaison de la pince : **75° → −3 à +7 mm ; 60° → +11 / +13 ; 45° → +24, +30, +38 mm** ; et à
CHAQUE pose « pas de contact senti » : le bras 2 ne sent jamais la table (épaule plafonnée à 40 % ?), donc il descend toujours
les 10 mm d'appui (bas de pince à 18 mm par le calcul, 28 à la prise) → pion écrasé et chassé vers l'avant, mâchoires qui raclent.
Hypothèse tirée du journal, PAS vérifiée sur le bras. Donné, sans code : `APPUI=0` (un seul réglage), effacer la visée (apprise
avec des pions chassés), A deux fois. Côté droit dans ce journal : +24 mm à socle +36° alors que 13 mm étaient déjà corrigés
(≈ +4,8° brut), puis une prise ratée : à rejuger APRÈS l'essai sans appui, le pion chassé fausse aussi le côté. « J'en vois 2 / 4 »
encore au lancement (3 photos du fond). Si APPUI = 0 ne suffit pas : LEVER 15, puis mesurer la vraie hauteur des mâchoires. Ligne B11.
**11/12/2026, 16 h 22, bras 2, Nicolas ajoute : « il prend les pions un peu en bout de pince ».** Lecture (pas vérifiée) : lié à B11 :
les pions chassés à la pose sont vus « plus loin », la touche A apprend donc à viser PLUS PRÈS, à la prise comme à la pose → prise
de plus en plus en bout (même mécanisme que le 30/11 sur le bras 1 : l'apprentissage ne voit pas la profondeur de prise). Dit :
ne pas toucher à AVANCE maintenant ; d'abord `APPUI=0` + visée effacée ; regarder les 2-3 PREMIÈRES prises (visée vide) : si le
pion est encore en bout, dire de combien de mm il manque jusqu'au fond des mâchoires → `AVANCE` de cette valeur, à l'essai suivant.
**11/12/2026, 16 h 25, bras 2, retour de Nicolas après B11 (`APPUI = 0` supposé fait, pas de journal) : « ça racle encore un peu
quand ça repart après avoir lâché, et c'est toujours en bout de pince ».** Mieux à la pose, donc, mais deux restes. Donné, un
réglage à la fois et dans cet ordre : **`AVANCE=15`** (valeur de départ ESTIMÉE, pas calculée ; le bras 1 avait fini à 30 avec la
V4), essai de 3-4 prises, puis **`LEVER=15`** seulement si ça racle encore. Raison de l'ordre : pince inclinée à 45°, relever la
pince de 7 mm fait glisser le pion d'environ 5 mm vers le BOUT des mâchoires (calcul simple, pas vérifié) → LEVER d'abord
aggraverait la prise en bout. Si ces deux réglages finissent gros (comme 30 / 15 au bras 1), c'est le modèle de la pince V5
(longueur, hauteur du bas des mâchoires) qui est faux : à mesurer plutôt que de garder des réglages. Demandé : la ligne « Réglages ».
**CORRECTION du paragraphe précédent (journal reçu à 16 h 25)** : la ligne « Réglages » dit **APPUI = 12** : l'essai sans appui n'a
PAS encore été fait, la remarque de Nicolas portait sur l'essai lancé avant mon conseil. Ne PAS lui faire régler AVANCE ni LEVER
maintenant (conseil écrit ci-dessus, jamais envoyé). Ce journal est la **2e passe A avec `VISEE_COTE = 1`** : 9 points,
**écart moyen 8 mm** (20 la veille), pire 19 mm au rond extérieur droit, +174 → 11 mm : la visée apprise corrige bien la pose,
côté droit compris. Il montre aussi la cause de la prise en bout : **à chaque prise la pince vise 17 à 22 mm PLUS PRÈS que le
pion vu** (vu Y 353 → saisi Y 336 ; 358 → 337 ; 324 → 305 ; 427 → 407) : c'est la correction de distance apprise sur des pions
chassés à la pose, appliquée aussi à la prise. 3 prises ratées (socle +36°, +34° à 45°, et X −79, Y 405). Suite inchangée :
`APPUI=0`, visée effacée, vérifier que la ligne « Réglages » affiche bien APPUI = 0, A deux fois. Leçon : lire la ligne
« Réglages » du journal AVANT de conclure qu'un réglage a été essayé.
**11/12/2026, 16 h 30, bras 2, Nicolas : « appui 0, mais les prises se font toujours en bout de pince et pas au milieu de la
mâchoire »** (pas de journal ; visée effacée ou non, raclage, pions chassés : pas dits). Si la visée était effacée, la prise en
bout ne vient pas de l'apprentissage mais du modèle (longueur de la pince V5 ou position de la table), jamais mesurés. Donné, un
seul réglage : `AVANCE` = les mm qui manquent entre le pion et le milieu des mâchoires, mesurés par lui sur une prise (15 à
défaut), LEVER inchangé ; A seulement après 3-4 prises bonnes. Ligne B12 du suivi.
**11/12/2026, 16 h 35, bras 2 : « avec 5 en avance, on est mieux »** (Nicolas ; APPUI 0, AVANCE 5 ; pas de journal ; pion au milieu
des mâchoires ou non, raclage, visée effacée : pas dits). Suite donnée : si le pion n'est pas encore au milieu, monter par pas
de 5 (10, puis 15), sinon garder 5 ; ensuite A deux fois et le journal. Ligne B12.
**11/12/2026, 16 h 36, bras 2 : « le pion est tombé une fois vers le fond du plateau »** (APPUI 0, AVANCE 5 ; moment de la chute pas
dit : au lâcher, au départ de la pince, ou en vol). Une seule fois : rien changé, demandé à quel moment il tombe et si ça se
répète au fond. Si c'est au lâcher au fond : piste `APPUI` petit (4) plutôt que 0. Ligne B13.
**11/12/2026, 16 h 37, bras 2, journal de la 1re passe A (visée vide, APPUI 0, AVANCE 5, LEVER 8, VISEE_COTE 1)** : **12 prises tenues
sur 12**, 11 points, écart moyen 11 mm (pire 26). Distance à 45° : +1 à +10 mm « plus loin » à gauche et au centre (24 à 38 avec
APPUI 12) → l'appui chassait bien les pions (B11 confirmé). Reste le biais de côté à droite, brut : +3,8° (X +174 et +259), +2,0 /
+2,4° (X +70), avec 4 à 12 mm « plus près » ; gauche +1,3°, fond centre −1,6° : la 2e passe doit le corriger. Défaut trouvé dans le
code : avec APPUI = 0, `lacher_doucement` remontait quand même de 4 mm (« Appui relâché de 4 mm ») avant d'ouvrir → pion lâché
en l'air ; corrigé (pas de remontée si APPUI < 0,5), compilé seulement, pas essayé. La pose au fond (X 0, Y 420 : épaule +11°,
coude −11°, bras allongé) est sans doute celle où le pion est tombé : à confirmer. Message « cases 1, 3 hors de portée » au
lancement et « 2 points restants pas atteignables » : la rangée du fond est en limite avec AVANCE. Lignes B12, B13.
**11/12/2026, 16 h 42, bras 2, journal complet (APPUI 0, AVANCE 5, LEVER 8, VISEE_COTE 1, ECART 40) : 2e passe A = 12 points,
écart moyen 4 mm, pire 7 mm** (2, 3, 4, 4, 2, 3, 2, 7, 4, 3, 5, 6), côté droit compris (X +259 → 7 mm, +174 → 5 mm) ; **24 prises
tenues sur 24** sur les deux passes. C'est la référence du bras 2 : NE PLUS TOUCHER à ces réglages sans raison. Ce journal tournait
encore avec l'ancien programme (« Appui relâché de 4 mm » à chaque pose) : le correctif B13 reste à essayer. Reste : la rangée du
fond est en limite de portée (pion posé en X −5, Y 424 puis « hors de portée » à la reprise ; 2 points non appris ; message « cases
1, 3 hors de portée » au lancement, calculé visée vide : à relire au prochain lancement). Suite proposée : une partie (N).
**11/12/2026, 16 h 45 : PREMIÈRE PARTIE COMPLÈTE de morpion au bras 2 (pince V5), match nul** (même session que la visée à 4 mm :
ancien programme, APPUI 0, AVANCE 5, LEVER 8, VISEE_COTE 1, ECART 40). 3 poses de Câlin sur 4 coups : case 3 (fond droit, pince à
30°, variante sans appui), case 9 (75°), case 4 (45°, ouverture réduite à 53 mm à cause des voisins) ; 4 prises tenues, aucun
« Raté ». Case 2 refusée (« trop serré pour moi », son pion en 3 et la pièce de Nicolas en 5) : Nicolas a posé le pion. Après la
pose en 4 : « le pion de la case 1 a disparu : remets-le » (pièce de Nicolas, juste derrière la case 4) : touchée par le bout
des mâchoires ? pas établi, demandé. Réserve : 2 pions seulement au départ (« ma réserve est vide »). Ligne B14.
**11/12/2026, 16 h 49, Nicolas : les vis du moyeu du socle du bras 2 sont remplacées par des M3 (« c'est fait » ; AVANT ou APRÈS la
visée à 4 mm : pas dit → si après, `tester_socle_bras2`, commande `e`, puis A) ; la main (jeu d'essai de la paume) est EN COURS
D'IMPRESSION ; « il manque le plan de montage du cou » ; « il va falloir faire les 2 bras ».** Fait : **plan de montage illustré du
cou**, `cou/sortie/plan_montage_cou.pdf` (`cou/plan_montage_cou.py`, pièces + 8 étapes, copie `PLANS/08_cou.pdf`) : servos n° 7 et 8,
socle de bras, 16 inserts, berceau sur le mur (bout court en haut), fourche sur le servo sur la table, servo glissé vers le mur +
bride, plateau de tête puis bâti sur le socle, essais. Contrôlé par le calcul : chaque repère de vis tombe dans les trous des
pièces, le servo avec sa fourche glisse dans le berceau déjà vissé, les 4 vis du pied restent accessibles tête montée. PROTOTYPE
jamais monté. Corrigé dans `cou/LISEZ-MOI.md` : la fourche se visse sur les disques avec les petites vis M3 des sachets, pas des
M2,5. Non vérifié, dit dans le plan : côté de sortie des câbles du servo dans la rainure. Pas dit par Nicolas : le cou est-il
imprimé, quelle carte pour le cou. À faire ensuite (son accord donné) : programme à deux bras ; préalables de son côté : bras 1
sur la planche, bloc 12 V 10 A câblé.
**11/12/2026, choix de Nicolas pour la main : « simple à monter et à régler, qui ressemble à une main »** (après la question « est-ce
le plus fin possible ? » ; paume dessinée : 85 × 54 mm, une main d'adulte ≈ 85 × 30). Servos dans l'avant-bras avec gaines ÉCARTÉS
(frottements, fils qui varient avec le poignet). Pistes proposées, rien de dessiné, à reprendre APRÈS l'essai du jeu à un doigt :
(1) poulie à une gorge (≈ −4 mm) ; (2) servos reculés vers le talon de la main / le poignet (`X_RANGS` de `generer_paume.py`, fil plus
long mais toujours droit, sans traverser d'articulation) → bout de paume et doigts fins, épaisseur reportée là où l'avant-bras est
épais de toute façon : gain à calculer ; (3) gant ou peluche (style poney peluche) pour l'allure, la mécanique restant dessous.
**11/12/2026, Nicolas : « j'ai imprimé aussi tous les éléments de la main pour gagner du temps »** (en plus du jeu d'essai à un
doigt). Supposé, à confirmer : `main_cadre`, `main_bloc_doigts`, `main_capot`, `main_adaptateur_poignet` ; doigts complets et
poulies : pas dit. Conséquence : les pistes « allure » de la note précédente (poulie à une gorge, servos reculés) deviennent une
éventuelle version 2, seulement si la main imprimée ne convient pas ; on monte et essaie celle-ci d'abord. Conseillé : un seul doigt
dans `main_cadre` d'abord (mêmes cotes que le jeu d'essai), puis les trois autres. Pouce pas dessiné ; plan de montage de la main
complète pas fait (seulement `plan_montage_essai_paume.pdf`).
**11/12/2026 : plan de montage de la main complète** (demande de Nicolas : il a imprimé cadre, bloc des 4 doigts, capot, adaptateur
du poignet, et a **4 SCS0009 libres**) : `main/sortie/plan_montage_main.pdf` (`main/plan_montage_main.py`, pièces + 9 étapes, copie
`PLANS/07d_main_complete_4_doigts.pdf`). Numéros : servo du banc passé de 22 à **26**, puis **22 index, 23 majeur, 24 annulaire,
25 auriculaire** (convention de `tester_doigt.py`, pouce 21 ; le « 23 » du plan d'essai à un doigt ne sert plus si on monte la main
directement). Encore à imprimer : 12 phalanges (4 de chaque) et 4 poulies à trous traversants. Main sur le poignet du bras 2 à la place
de la V5 : tant qu'elle y est, ni morpion ni tri sur le bras 2. PROTOTYPE jamais monté ; câbles de 15 cm (rallonges), pouce et
sortie du câble du SCS0009 : toujours pas traités.
**12/12/2026, réponses de Nicolas pour le jeu à deux bras : le bras 1 sera À DROITE du bras 2 (vu de derrière les bras) ; on garde
la pince V4 à mâchoire fixe sur le bras 1 « pour l'instant ».** Étude par le calcul (`bras/etude_deux_bras.py`, rien d'essayé) :
avec le plateau actuel (centre à Y = 350 devant le socle) posé au milieu des deux bras, la rangée du fond est hors de portée des
DEUX bras. À 500 mm entre les axes, les 9 cases sont atteignables (avec 15 mm de marge) si le centre du plateau est à
**Y = 200 à 250 mm de la ligne des socles** (au lieu de 350) : colonne de gauche = bras 2, colonne de droite = bras 1, colonne
du milieu et rangée proche = les deux. Retenu pour proposer : **500 mm entre les axes, centre du plateau à Y = 230** (rangées à
300, 230, 160). 450 mm marche aussi (Y = 200 à 270). À demander avant de coder : distance de l'axe des socles au bord AVANT de
la planche (la rangée proche à Y = 160 et les marqueurs doivent tenir devant). Architecture prévue du programme (PAS écrite) :
les programmes actuels gardent tout dans des variables de module (bus traduit, `G.DECALAGE_BRAS`, `C.AVANCE`, réglages de
`trier`) → deux bras dans UN programme = tout réécrire ; à la place, un programme MAÎTRE (caméra, partie, bras 2) et un programme
du bras 1 SANS caméra, lancé à côté, qui reçoit « prends le pion en (x, y), pose-le en (x, y), voici les pièces » et répond ;
un seul bras bouge à la fois, l'autre au repos ; chaque carte de servos désignée par son port COM (aujourd'hui `trouver_port`
prend la première carte trouvée). `M.CENTRE` du morpion (0, 350) devra devenir réglable. Visée du bras 1 : apprise seul, comme
aujourd'hui.
**12/12/2026, audit `AUDIT_CHATGPT_2026-12-12.md` (déposé par Nicolas), confronté à mes calculs.** D'accord, et corrigé :
(1) `morpion.centre_case` et `lire_plateau` figeaient `CENTRE` au chargement → ils le lisent maintenant à chaque appel (essayé
par le calcul aux centres (0, 350), (225, 230), (250, 230)) ; (2) ma phrase « colonne du milieu = les deux bras » était fausse à
500 mm : la case du fond au milieu n'y est atteinte que par le bras 2 ; (3) **entraxe : 450 mm plutôt que 500** : recalculé avec
des marges de 25 et 35 mm au lieu de 15, 450 garde les 9 cases de Y = 210 à 250, alors que 500 perd une case à Y = 250 dès 25 mm
de marge ; 7 cases communes au lieu de 5 à Y = 230. Crainte de l'audit « le rapprochement gêne les coudes » vérifiée par le
calcul pour le cas prévu (un bras joue, l'autre AU REPOS, épaule 80°) : au plus juste 111 mm entre les deux bras à 450 (case
proche à droite jouée par le bras 2), 127 à 500 → pas un obstacle. NON calculé : deux bras en mouvement ensemble, trajets
complets, réserves (chaque bras atteint par le calcul une bande de son côté extérieur, Y 150-300), champ de la caméra
(≈ 95 cm de large si les réserves sont dehors : à vérifier avec la C270). **Proposé à Nicolas, pas décidé : 450 mm, centre du
plateau à (225, 230).** (4) Garder une copie des réglages qui marchent : `bras\garder_reference_bras2.bat`
(`garder_reference.py`, copie datée dans `bras/references/`, hors dépôt ; essayé sur Linux, le .bat pas essayé). (5) B13 à
essayer SEUL, réglages inchangés, avant tout autre changement. (6) Ports COM explicites par bras, refus si identiques, arbitre
unique qui attend le retour au repos : à faire dans le programme à deux bras (pas écrit). Nuance sur la validation demandée
(50 manipulations, 10 parties sans intervention) : bon objectif avant de montrer Câlin au public, trop lourd comme préalable
pour continuer ; le journal du programme note déjà case, angle et écart. Bras 1 : le diagnostic du socle (M8, jeu, dérive à
gauche) n'est pas clos, d'accord ; à reprendre quand il sera revissé sur la planche (vis M3, `tester_socle`, `e`).
**12/12/2026, photo de Nicolas : les DEUX bras sont vissés sur la planche, 450 mm entre les axes des socles** (pas 500 ; mesuré par
Nicolas). Bras 1 (blanc / bleu, pince V4) à gauche vu de face, bras 2 (orange / gris, STS3095, pince V5) à droite. Marqueurs du
plateau sur la table devant la planche ; lu sur la photo (à confirmer) : marqueur 0 devant le bras 1, marqueur 1 vers le bras 2.
**Bras 1 maintenant rehaussé de 20 mm comme le bras 2** → `REHAUSSE=20` dans `mes_reglages.txt` (bras 1 seulement ; le bras 2 a ses
199 mm dans `bras2.py`), table et visée du bras 1 à refaire. Portée ≈ 450 chacun à 450 d'écart : les bras SE TOUCHENT au milieu.
Alimentation choisie par Nicolas pour commencer : **deux blocs, un par bras** (conseillé : LEICKE 10 A sur le bras 2 / STS3095,
bloc 5 A sur le bras 1 ; jamais relier les + des deux blocs ; masses communes par l'USB du PC : normal).
**12/12/2026, plateau commun aux deux bras (mesuré par Nicolas)** : centre du marqueur 0 à **420 mm « à droite » de l'axe du bras 1**
(compris : vu de DEVANT les bras, donc vers le bras 2 ; vu de derrière, comme le demande `regler_table`, c'est 420 « à gauche » : à
confirmer) et **50 mm devant le bord de la planche**. Avec 450 mm entre les axes, le plateau de 400 serait presque centré entre les
deux bras (marqueur 0 à ≈ 30 mm du bras 2, marqueur 1 à ≈ 20 mm du bras 1). **Nicolas a ensuite DÉCALÉ le bras 2** (de combien : pas dit) →
la table et la visée du bras 2 (référence à 4 mm du 11/12) sont à refaire. Décision de méthode : le programme à deux bras ne
demandera pas de mesure entre les bras ; il déduira la place de chaque bras de SON `regler_table` (les mêmes 4 marqueurs vus de
chaque socle). Distance axe des socles → bord avant de la planche : pas encore dite (sert à juger si la rangée du fond est à portée).
**12/12/2026 : 450 mm entre les axes (bras 2 décalé puis remis à 450), 95 mm de l'axe des socles au bord avant de la planche** →
marqueurs du bas à Y ≈ 145, plateau de marqueurs de 145 à 435. Par le calcul (`etude_deux_bras.py 450`) : grille de morpion centrée à
Y = 210-240 (9 cases, toutes atteintes par au moins un bras) ; centrée au milieu des marqueurs (Y ≈ 290) la rangée du fond sort de
portée. Retenu : **grille à Y = 230**, donc PAS au milieu des marqueurs (rangée proche à Y 160, juste derrière les marqueurs du bas).
Ajouté : réglages **`PLATEAU_X` / `PLATEAU_Y`** (`reglages.py`, défaut 0 / 350 = comme avant) lus par `jouer_morpion.py` (`M.CENTRE`) :
**bras 2 : 225 / 230 ; bras 1 : −225 / 230**. Ronds de réserve (`emplacements`) : jamais à moins de 75 mm d'une case, jamais devant les
marqueurs du bas (planche), direction tournée de 4° en 4° si besoin, miroir pour le bras 1, un rond abandonné plutôt que mal placé
(le bras 1 n'en garde que 3 : peu de place côté extérieur dans la vue). Plateau par défaut : mêmes ronds qu'avant (vérifié par le
calcul). Rien essayé sur le bras ; seul, chaque bras n'atteint qu'une partie des cases (message « hors de portée » attendu).
**12/12/2026, 11 h 23, capture du morpion (plateau commun)** : la grille est dessinée à l'ancienne place (droit devant le socle, à
≈ 350 mm : lu sur l'image d'après les marqueurs), à cheval sur un marqueur du fond, avec « 4 ronds bleus » et « cases 1, 3 hors de
portée » → **`PLATEAU_X` / `PLATEAU_Y` ne sont PAS pris en compte** dans cette session. D'après l'image (grille du côté gauche des
marqueurs vu de derrière) c'est le bras 2, à confirmer. Causes possibles, à départager par la ligne « Réglages » de la fenêtre noire :
dossier pas à jour, lignes pas encore mises à 225 / 230 dans `mes_reglages_bras2.txt`, ou lanceur sans réglages. **Erreur de ma
consigne de 11 h 10 : pour le bras 1 j'ai nommé `jouer_morpion.bat`, qui ne lit PAS `mes_reglages.txt` ; le bon lanceur est
`morpion_pions.bat`** (seuls `morpion_pions`, `morpion_bras2`, `trier_pions`, `trier_bras2` passent `--reglages`). Vu aussi : un gros
objet rond noir dans le champ (à droite de l'image) marqué « trop gros », et des faux objets (« Calin 15 », « Calin 9 », « Calin 1 »,
« toi 33 ») sur une table sans pion → photo du fond à refaire (F) une fois le champ dégagé. Rien de codé.
**12/12/2026, 11 h 36, bras 2, PREMIÈRE visée sur le plateau commun (journal ; PLATEAU_X 225, PLATEAU_Y 230, APPUI 0, AVANCE 5,
LEVER 8, VISEE_COTE 1, ECART 40 ; programme à jour : plus de « Appui relâché de 4 mm »)** : 11 points sur 13, **11 prises tenues
sur 11, aucun pion tombé, écart moyen 8 mm (pire 16)** avec les corrections D'AVANT (ancienne visée pas effacée, apprise à l'ancienne
place : le journal le dit) ; 8 cases sur 9 apprises (toutes sauf la 3, fond à droite, hors de portée du bras 2 seul : prévu) et
3 ronds de réserve (−13, 360), (87, 266), (−32, 228). Écarts surtout « plus près » de 5 à 8 mm, côté ± 2 à 8 mm : la 2e passe
doit les resserrer. B13 (pas de remontée avant d'ouvrir avec APPUI 0) a donc tourné sur le bras sans chute : à confirmer sur une
partie. À surveiller : « la pince est plus bas que prévu (27 mm) » à 5 prises à 45-60° (le bras fléchit) ; « j'en vois 2 / 3 »
encore au lancement (5 photos du fond). **Anomalie au lancement : « depuis mes 4 ronds bleus, j'atteins au moins 0 cases sur 9 »**
→ un rond inutilisable ; pas reproduit ici sans ses fichiers (avec une visée vide, tous les ronds servent 3 cases au moins) :
sans doute l'ancienne visée. Par précaution, `emplacements` (plateau commun seulement) ne garde plus qu'un rond d'où le bras sert
au moins 3 cases, et jamais un rond sur la planche (à plus de 20 mm derrière les marqueurs du bas) ; plateau par défaut : ronds
identiques (vérifié). Calcul seulement. À relire au prochain lancement : la ligne « depuis mes N ronds bleus ».
**12/12/2026, 12 h 11, demande de Nicolas (« le plateau pourrait être plus grand ») : réglage `CASE` ajouté** (`reglages.py`,
`jouer_morpion.regler_case` ; taille d'une case, 60 à 100 mm, 70 par défaut = rien ne change). En dépendent : `M.RAYON_CASE`
(demi-case − 6, 30 au moins) et `LOIN_CASE_RESERVE` (demi-case + 40). Par le calcul, deux bras à 450 mm
(`etude_deux_bras.py 450 --case 90`) : **cases de 90 mm (plateau de 27 cm) → 9 cases atteintes pour un centre à Y = 200 à 250 ;
conseillé `CASE=90` et `PLATEAU_Y=240`** (rangée proche de 105 à 195 mm, la planche finit à 95) ; 100 mm passe mais colle à la
planche, 110 non. Avec 90 il ne reste que 3 ronds de réserve par bras (visée vide, marqueur 0 à 20-60 mm de l'axe du bras 2).
Calcul seulement, rien essayé sur le bras ; la visée (A) est à refaire après le changement, pour chaque bras.
**12/12/2026 : programme du morpion à DEUX bras écrit (demande de Nicolas ; PROTOTYPE, essayé avec de faux bras et une fausse caméra
seulement, `bras/test_deux_bras.py`).** Deux programmes qui se parlent sur le PC (127.0.0.1:50707, une ligne JSON par message) :
`bras1_assistant.bat` (bras 1, SANS caméra, lancé en premier ; ses réglages `mes_reglages.txt` et sa visée) et `morpion_deux_bras.bat`
(`bras2.py morpion2` : caméra, partie, choix du bras ; il prête ses yeux au bras 1 en traduisant les objets dans son repère). Repère du
bras 1 vu du bras 2 DÉDUIT des deux `regler_table` (mêmes 4 marqueurs, `deux_bras.depuis_tables`, alerte au-delà de 15 mm d'écart) :
rien à mesurer entre les bras. Chaque carte est trouvée par le numéro de son socle (1 ou 11, simple « ping », rien ne bouge) ;
`--port` reste possible. Centre du plateau : celui du bras 2 (PLATEAU_X/Y), envoyé au bras 1. Chaque bras a ses ronds (bleus bras 2,
verts bras 1, tenus à 110 mm les uns des autres, `emplacements(autres=…)`). Choix du bras : le socle le plus proche de la case
d'abord, l'autre s'il ne peut pas, sinon demande d'aide. Sécurité : un seul bras bouge, l'autre au repos = obstacle de 120 mm de
rayon autour de son socle (`obstacle_au_repos`) ; ESPACE arrête les deux ; bras 1 en erreur pion en main → bras 2 bloqué jusqu'à R
(les deux au repos). `jouer_morpion.main` découpé en `options` / `appliquer_reglages` / `creer_joueur` (même comportement seul,
`--port` ajouté). Pas fait : visée à deux, mouvements simultanés, tri à deux, passage d'objet.
**12/12/2026, 14 h 45, Nicolas a dû TOURNER la caméra** (capture du morpion du bras 2) : la planche est maintenant à gauche de l'image,
debout, et occupe avec les bras ≈ 40 % de la vue ; les 4 marqueurs sont vus (grille dessinée, centrée entre les marqueurs du bas),
mais deux d'entre eux sont au bord bas de l'image (l'un coupé par le bord ou par le texte). Lu sur l'image : cases encore de
≈ 70 mm (réglage `CASE=90` pas encore mis, ou dossier pas à jour) ; 4 ronds de réserve côté bras 2 (haut de l'image). Dit à
Nicolas : tourner la caméra ne gêne pas le programme (tout est repéré par les marqueurs), mais il faut les 4 marqueurs ENTIERS
avec de la marge, la photo du fond refaite (F), et une passe A de contrôle (pions de 40 mm vus sous un autre angle). Pour deux
bras : la vue doit montrer aussi la table de chaque côté des marqueurs (réserves du bras 1 en bas de l'image). Rien de codé.
**12/12/2026, 15 h 07, bras 2, après la caméra tournée : « il vise n'importe où »** (bout de journal : pion vu en X +24, Y 314, saisi en
X +44, Y 313, pince à 60°, 3 fois de suite « fermée jusqu'au bout : rien entre les doigts »). Cause NON établie. Suspect n° 1 : la
caméra (c'est la seule chose changée depuis la visée à 8 mm de 11 h 36) : `camera/objets.py` calcule la place de la caméra d'après
les 4 marqueurs pour ramener un pion de 40 mm à son pied ; vue plus en biais et marqueurs au bord de l'image → pied mal placé.
Le décalage de 20 mm à droite à la prise est la correction de côté apprise (VISEE_COTE), valable avant. Demandé : de quel côté et
de combien de mm la pince se ferme à côté du pion, une capture, la ligne « Réglages ». Conseillé : caméra remise le plus à l'aplomb
possible du plateau, 4 marqueurs entiers, F, puis un essai ; ne rien régler ni effacer avant. Rien de codé.
**12/12/2026, 15 h 10, capture + « elle va chercher complètement à droite ».** Lecture (à confirmer par Nicolas) : c'est le BRAS 1
qui joue (ouverture 92 mm, visée décalée de 20 mm = mâchoire fixe ; bras du bas de l'image en mouvement), avec **`PLATEAU_X = 0`
et l'ancienne table du bras 1** : le journal pose la case 9 en X +70, Y 280 (centre 0 / 350, cases de 70), les 4 ronds bleus sont
ceux du plateau par défaut, et la grille tombe au milieu des marqueurs parce que `camera/table.json` date d'avant la planche
(marqueur 0 à ≈ 200 à gauche de l'axe, alors qu'il est maintenant à ≈ 420). Le programme croit donc le bras 1 en face de la grille ;
il est 225 mm plus à droite → la pince descend ≈ 22 cm à droite du pion. Ce n'est PAS la caméra (mon suspect de 15 h 07 était
faux pour ce cas). Remède donné, sans code : `regler_table.bat` (bras 1), puis dans `mes_reglages.txt` REHAUSSE=20, PLATEAU_X=-225,
PLATEAU_Y et CASE comme le bras 2, effacer `bras/correction_point.json`, `morpion_pions.bat`, F, A. Bras 2 hors tension pendant ce temps.
**12/12/2026, 15 h 20, bras 1 sur le plateau commun (journal ; REHAUSSE 20, PLATEAU_X −225, PLATEAU_Y 230, AVANCE 30, LEVER 15,
APPUI 6, ECART 55, MACHOIRE_FIXE 32) : c'était bien le bras 1 ; « il prend toujours trop à droite, mais c'est mieux ».** 3 prises
ratées de suite sur un pion vu en X −182 à −198, Y 330-343 (saisi 24-27 mm plus à droite : centrage normal de la mâchoire fixe,
ouverture 101-108), pince à 45°, socle −17 / −19°. Écart restant en mm : pas dit (plus de 30 mm, puisque la pince ouverte ne
l'attrape pas). Non dit : `correction_point.json` effacé ou non, valeurs tapées dans `regler_table`. Deux suspects, à départager
à la règle : (1) la table du bras 1 (marqueur 0 « à 420 à gauche ») ; (2) le socle du bras 1 pas recentré depuis son montage sur la
planche (`tester_socle.bat`, `e`). Test demandé : mesurer à la règle où est le pion par rapport à l'axe du bras 1 et comparer au
« je prends l'objet en X …, Y … » du journal. Rien de codé.
**12/12/2026, 15 h 25, bras 1, plateau commun, visée EFFACÉE (lu dans le journal : la prise vise maintenant 31-34 mm plus loin que
le pion vu = AVANCE 30 brut, et ≈ 22 mm à droite en travers = centrage de la mâchoire fixe ; au journal de 15 h 20 une ancienne
correction « plus près » d'environ 43 mm était encore appliquée) : « c'est mieux, mais encore 1 cm trop à droite ».** 3 prises
ratées (« fermée jusqu'au bout »), pince à 45° et 60°, ouverture 85-98 mm, socle −14 à −24°. Par le calcul, 1 cm de côté ne suffit
PAS à faire rater une pince ouverte à 95 mm (le pion reste entre les mâchoires) : il y a sans doute aussi un écart en profondeur ou
en hauteur (AVANCE 30 / LEVER 15 réglés avant la planche, bras maintenant rehaussé de 20 mm). Non établi. Donné : UN réglage,
`DECALE_PRISE=-10` (existe déjà : retouche de la prise, mm vers la droite, négatif = gauche), et demandé ce que fait le pion quand
la pince se ferme (pas touché, poussé, renversé ; au fond, au milieu ou au bout des mâchoires ; mâchoires au-dessus du pion ?).
`viser_camera.bat` (bras 1) ne lit pas `mes_reglages.txt` (pas de REHAUSSE) : ne pas l'utiliser pour le point à la main sur la planche.
Au lancement : « depuis mes 4 ronds bleus, j'atteins au moins 0 cases sur 9 » et « case 1 hors de portée » (bras 1 seul : attendu
pour la case 1 ; le « 0 cases » reste à comprendre, mon filtre des ronds du 12/12 ne l'a pas supprimé pour le bras 1). Rien de codé.
**12/12/2026, 15 h 33, bras 1, plateau commun : « à −60 il a attrapé une fois » (Nicolas a mis `DECALE_PRISE = -60`, pas −10).**
Journal : 1re prise tenue (pion vu X −214, Y 310, saisi X −267 ; largeur lue 27 mm = pion rond de 28), puis pose visée en
(−225, 300) → **arrivée en (−194, 316) : 31 mm à droite, 16 mm plus loin**. Par le calcul, c'est exactement une ROTATION de ≈ +5°
vers la droite autour du socle (5,3° × (300, 225) mm = +28, +21) et pas un décalage de la table (qui donnerait 31 mm de côté et
0 en distance). Lecture, à confirmer sur le bras : **le socle du bras 1 pointe ≈ 5° à droite de ce que le programme croit**
(plateau jamais recentré depuis le montage sur la planche et le changement de vis ; M8 pas clos). Cela explique aussi les prises
ratées sans retouche (pion à ≈ 53 mm à gauche de l'axe réel, sur la mâchoire mobile ouverte à 97) et le « 1 cm » vu à l'œil.
Les 3 prises suivantes ont raté parce que la correction de côté tout juste apprise (≈ −30 mm, VISEE_COTE = 1) s'est AJOUTÉE aux
−60 (saisie 86 mm à gauche du pion vu). Remède donné, sans code : `bras\tester_socle.bat`, commande `e` (plateau aligné à la main,
bras perpendiculaire à la planche), puis `DECALE_PRISE=0`, effacer `correction_point.json` (1 point faux appris), F, A.
Leçon : `DECALE_PRISE` ne retouche que la prise ; un écart qui touche aussi la pose est un défaut d'angle ou de table, à corriger
à la source. Et une pose ratée de (côté, distance) proportionnels à (Y, −X) = rotation du socle.
**12/12/2026, 15 h 38, bras 1 : « beaucoup [mieux] avec socle recentré »** (Nicolas, sans journal ; compris « beaucoup mieux », à
confirmer). Le diagnostic « socle ≈ 5° à droite » de 15 h 33 est donc confirmé par le geste (`tester_socle.bat`, `e`). Pas dit :
`DECALE_PRISE` remis à 0, `correction_point.json` effacé, prises tenues ou non. Demandé : le journal d'une passe A (deux passes),
avec la ligne « Réglages ». Ensuite seulement : `garder_reference`, puis l'essai à deux bras (`bras1_assistant.bat` puis
`morpion_deux_bras.bat`).
**12/12/2026, 15 h 41, bras 1, PREMIÈRE passe A sur le plateau commun après recentrage du socle (journal ; DECALE_PRISE 0, REHAUSSE 20,
PLATEAU_X −225, PLATEAU_Y 230, AVANCE 30, LEVER 15, APPUI 6, ECART 55, visée vide)** : **8 prises tenues sur 8** (largeur lue
25-28 mm), 7 points appris, écart moyen 18 mm (3, 8, 19, 16, 24, 19, 37). Écarts surtout « à droite » : 0 à +3,9° selon le point
(≈ +2,4° à X +66 / Y 374 et X −155 / Y 300, +3,9° à X −225 / Y 230 et X −155 / Y 230), et 4 à 9 mm « plus près » ; une pose à 60°
(X +74, Y 260) arrive 37 mm plus près. C'est la passe SANS correction : la 2e passe (VISEE_COTE = 1, borne de 6°) doit l'absorber ;
s'il reste ≈ +3° partout après elle, refaire `tester_socle`, `e` plus soigneusement. Arrêt après une pose en (−155, 160), près de la
planche : « j'en vois 2 » (fantôme probable côté planche / marqueurs du bas, capture pas vue). « Pas de contact senti » à chaque
pose (bas de pince à 31 mm par le calcul) : rien changé. Dit à Nicolas : ne toucher à aucun réglage, pion seul (F si besoin), A
pour finir les 6 points, puis A une 2e fois et le journal.
**12/12/2026, 15 h 43, bras 1, 2e passe A sur le plateau commun : « moins bien, il les prend trop en bas de pince et les lâche »**
(Nicolas, pas de journal). Ma prévision (« la 2e passe absorbe l'écart ») était fausse pour la PRISE : la 1re passe tenait 8 pions
sur 8 visée vide, la visée apprise dégrade donc la prise. Cause NON établie : la correction de distance apprise à la pose
s'applique aussi à la prise (limite connue depuis le 30/11 : l'apprentissage ne voit pas la profondeur de prise), mais le sens
attendu ne colle pas d'emblée (poses arrivées « plus près » → visée plus loin → pion plutôt au fond) ; « en bas de pince » = bout
des mâchoires ou bas des mâchoires : à faire préciser. Demandé : le journal de cette 2e passe (pion vu / « pour saisir en ») et ce
que « bas » désigne. Donné pour revenir à l'état qui marchait : effacer `bras/correction_point.json`. Ne rien régler ni coder avant
le journal. Piste si confirmé : ne pas appliquer à la prise la correction de distance apprise à la pose (ou l'apprendre à part).
Précisé par Nicolas (12/12/2026, 15 h 45) : à la 2e passe du bras 1, le pion est tenu **« par le bas des pinces »** (bord inférieur
des mâchoires, côté table), puis lâché. Pince inclinée à 45-60°, le bas des mâchoires est aussi leur bout : pion trop peu engagé,
ou pince trop haute ; les deux restent possibles. Journal de la 2e passe toujours attendu avant tout réglage ou code.
**12/12/2026, 15 h 49, journal de la 2e passe du bras 1 (mêmes réglages).** Lu, en distance au socle : les prises qui TIENNENT visent
30 mm plus loin que le pion vu (= AVANCE, 10 prises sur 10 dans les deux journaux) ; dès qu'un point est appris (pose arrivée
11 mm à droite, ≈ 8 mm plus près), la prise suivante vise **38 mm plus loin** et 11 mm plus à gauche → 2 prises ratées de suite
(pince à 45° puis 60°), et le pion est TRAÎNÉ de 44 mm vers le robot (vu en Y 297, revu en Y 253) : il est accroché par le bord
bas des mâchoires, comme le dit Nicolas. Lecture (cohérente, pas prouvée : distance et côté changent en même temps) : pince
inclinée, 8 mm plus loin = le pion se retrouve là où le bord bas des mâchoires est plus haut. Ajouté : réglage
**`PRISE_DISTANCE`** (`correction.DISTANCE_A_LA_PRISE`, `corriger_prise`) : 1 = comme avant (défaut, bras 2 inchangé) ; **0 = la prise
n'utilise plus la distance apprise** (elle garde AVANCE et le côté appris), la pose est inchangée. Calcul seulement, pas essayé
sur le bras. Conseillé au bras 1 : `PRISE_DISTANCE=0`, rien d'autre. Si les prises ratent encore avec 0 : c'est le côté appris
(VISEE_COTE) qui gêne la prise, à séparer de la même façon. Vu aussi dans ce journal : « je ne vois plus les 4 marqueurs » bras au
repos (une fois), « j'en vois 4 / 2 / 1 » (9 photos du fond), « depuis mes 4 ronds bleus, 0 cases sur 9 » : toujours ouverts.
**12/12/2026, 16 h 04, bras 1, journal « encore trop bas sur la fin » : la ligne « Réglages » dit `PRISE_DISTANCE = 1`** → le réglage
n'a PAS été mis à 0, l'essai ne dit rien sur lui (programme à jour, valeur par défaut). Ce journal confirme pourtant la lecture, en
distance au socle : prises à +30, +29, +33 mm (tenues), puis +42, +42 (tenues, largeur lue 25-26), puis **+53 mm : 4 ratées sur 5**
(P6, P8, P9, P10 ; une tenue à 60°). Les poses arrivent de plus en plus « plus près » (0, 15, 9, 24, 14 mm) : **boucle qui
s'emballe** : pion pris plus au fond → posé plus près → A apprend à viser plus loin → prise encore plus au fond. `PRISE_DISTANCE=0`
coupe cette boucle (prise figée à AVANCE). Redit à Nicolas : mettre 0, EFFACER `correction_point.json` (points appris pendant
l'emballement), A deux fois. Au lancement : « depuis mes 4 ronds bleus, 3 cases sur 9 » (0 avant), « case 1 hors de portée ».
**12/12/2026, 16 h 25, bras 1, PREMIER essai réel de `PRISE_DISTANCE = 0` (journal, visée effacée, autres réglages inchangés) : la
boucle est coupée.** Une fois le 1er point appris : **12 prises tenues sur 12**, toutes visées à +30 mm du pion vu (AVANCE seule,
vérifié en distance au socle), 11 points appris, écarts 6, 9, 1, 4, 6, 8, 21, 8, 9, 3, 13, 11 mm (**moyenne 8 mm**, pire 21 à
X −155 / Y 230, pose à 60° après une prise à 45°), sans dérive d'un point au suivant. Avant tout apprentissage, 2 prises ratées
sur 3 (visée vide, socle −24° et −19°, pion poussé ≈ 35 mm à droite et 15 plus loin à chaque fois) : le côté BRUT du bras 1 est
limite (pose brute ≈ 10 mm à droite) ; dès que le côté est appris la prise vise ≈ 13 mm plus à gauche et tient. Donc au bras 1 :
garder `PRISE_DISTANCE=0` ET `VISEE_COTE=1`, ne pas effacer la visée sans raison. Reste : 1 point non atteignable, « case 1 hors
de portée » (attendu, bras 1 seul), « j'en vois 7 / 3 / 2 / 1 » (11 photos du fond), « je ne vois plus les 4 marqueurs » une fois
bras au repos après une pose en (−295, 160) (pion ou bras devant un marqueur ? pas vu). Suite : A une 2e fois (mesure avec la
visée apprise), `garder_reference`, puis l'essai à deux bras.
**12/12/2026, 16 h 38, bras 1, 2e passe A avec `PRISE_DISTANCE = 0` (journal en deux morceaux, visée de 16 h 25 gardée)** : 12 poses,
écarts 5, 7, 4, 7, 9, 20, 2, 5, 4, 11, 5, 7 mm → **moyenne 7 mm** (pire 20 mm, « à gauche », en X −225 / Y 300) ; **12 prises tenues
sur 14**, toutes visées à +30 / +31 mm du pion (pas de dérive). Les 2 ratées sont au même endroit, côté gauche (pion vu en
X −299 / Y 224, socle −44°, et X −245 / Y 298, socle −30°), pince ouverte à 105 et 101 mm, visée ≈ 15 mm à droite du pion (7 mm
ailleurs), et sans le message « plus bas que prévu » qu'ont presque toutes les prises tenues : cause NON établie, ne rien régler
sur 2 cas. Le bras 1 est au niveau du bras 2 à sa première visée du plateau commun (8 mm). **Nouveau point bloquant, vu 3 fois
aujourd'hui : « je ne vois plus les 4 marqueurs, bras au repos »** puis une vingtaine de « il faut voir les 4 marqueurs pour
prendre le fond » : un marqueur est en limite (bord de l'image depuis que la caméra est tournée, ou caché par le bras 1 au repos :
le marqueur 1 est à ≈ 20 mm de son axe, 50 mm devant la planche). Pas vu sur image : capture demandée, bras 1 au repos. À régler
AVANT l'essai à deux bras. Bras 2 : pas re-contrôlé depuis que la caméra a été tournée (14 h 45).
**12/12/2026, 16 h 45, Nicolas : « j'ai branché les 2 bras sur un hub non alimenté, ça ne retrouve ni l'un ni l'autre »** (programme
lancé et message exact : pas dits). Défaut trouvé dans le code, cause possible (pas confirmée) : `servos.trouver_port` ouvrait la
PREMIÈRE carte CH34 trouvée ; avec plusieurs cartes branchées (bras 1, bras 2, peut-être la main) un programme à un bras tombait sur
la carte d'un autre et n'y trouvait pas ses servos. Corrigé : `servos.SOCLE` (1 ; `bras2.py` met 11) et `trouver_port` qui, s'il y a
plusieurs cartes, garde celle où ce socle répond (simple ping, rien ne bouge) et refuse avec un message clair si aucune ne répond.
Essayé avec de fausses cartes seulement. Limite : les essais d'une seule articulation (`tester_…_bras2`, cou) cherchent toujours
le n° 1 → y débrancher l'USB des autres cartes (dit dans le message). Autres causes possibles, à départager par le message et le
Gestionnaire de périphériques : hub qui ne fournit pas assez (les cartes Waveshare tirent leur logique de l'USB ; la webcam y
est-elle aussi ?), 12 V d'un bras éteint, ports COM renumérotés. Rappel fait : deux bras sous tension = seulement avec
`bras1_assistant` + `morpion_deux_bras`, jamais deux programmes à un bras en même temps.
**12/12/2026, 16 h 54, bras 1 par le hub non alimenté : « Aucune carte ne répond pour le bras 1 (servo n° 1) »** (message de
`deux_bras.port_du_bras`, donc `bras1_assistant.bat` ; réglages du bras 1 bien lus). Le message ne disait pas si Windows voyait
des cartes : impossible de départager hub / 12 V / port occupé. Ajouté (`deux_bras.etat_des_cartes`, `message_aucune_carte`) : le
refus liste maintenant chaque port vu et son état (ouverte mais servo muet / déjà ouverte par un autre programme), ou dit
« Windows ne voit AUCUNE carte : c'est l'USB ». Essayé par le calcul seulement (`test_deux_bras.py` passe). Demandé : relancer et
copier le message ; essai de la carte du bras 1 en direct sur le PC. Cause toujours NON établie.
**12/12/2026, 17 h 04, hub USB non alimenté : « Windows ne voit AUCUNE carte de servos »** (nouveau message, premier essai réel de
`etat_des_cartes`). Aucun port série n'apparaît par le hub : c'est l'USB (hub ou câble), pas le 12 V ni le programme. Demandé : carte
du bras 1 en direct sur le PC. Remède si confirmé : hub ALIMENTÉ, ou une prise du PC par carte. **La mise à jour du dossier de
Nicolas ne passait pas** (il avait encore l'ancien `deux_bras.py` ; fichier envoyé à la main) : méthode de mise à jour à lui
demander (GitHub Desktop, `git pull`, zip) ; il n'a donc peut-être pas non plus le `servos.py` de 16 h 45.
**12/12/2026, prises USB du PC de Nicolas : une USB-A (« classique ») et une USB-C libres.** Il regardait un hub non alimenté
Mobility Lab « Dock USB-C 100 W 8 en 1 » (3 USB-A, HDMI, réseau, SD ; rien d'acheté). Conseillé : il dépanne pour les deux bras
(hub sur l'USB-C, cartes bras 1 / bras 2 / main dessus, webcam de la table en direct sur l'USB-A, jamais de chargeur branché sur
sa prise de recharge pendant que les bras tournent : le hub se coupe une seconde) ; pour le robot complet (4 cartes, 2 webcams,
enceinte), un hub USB 3 ALIMENTÉ (son propre bloc secteur) de 7 prises.
**12/12/2026, décision de Nicolas : on attend le hub ALIMENTÉ de 7 prises pour les deux bras ensemble ; en attendant, tête et main**
(une carte à la fois sur le PC, deux prises suffisent). Rappel : un hub NON alimenté n'a montré aucune carte (17 h 04), le Mobility
Lab l'est aussi : ne pas compter dessus pour les cartes de servos.
**12/12/2026 : `main/piloter_main.py` + `piloter_main.bat`** (demande de Nicolas : « un programme pour piloter la main et tous ses
doigts ») : gestes (ouvre, poing, montre, pouce, v, compte N, coucou, honneur derrière une confirmation) et doigts un par un, tous
les doigts bougent ensemble, doigt bloqué arrêté seul. Lit les courses de `doigts.json` apprises par `tester_doigt` (une par doigt,
`b` puis `e`). Essayé sur 4 faux servos (dont un coincé à mi-course) seulement. Pouce : servo 21 « plier » seul ; servo « écarter » pas géré.
**12/12/2026, 19 h 30-19 h 45, main : Nicolas a repris le servo du banc et monté un 2e servo** (doigts concernés et numéros donnés :
pas dits ; rappelé 21 pouce, 22 index, 23 majeur, 24 annulaire, 25 auriculaire, servo neuf numéroté SEUL sur la carte, `n 23`).
Journal de `tester_doigt` : `e 50` puis `e` partis du MILIEU (≈ 506) → arrêt à 1001, refusé à juste titre (« 6° du bout de course ») ;
entre les deux il a fait `m` puis `c` (commandes du doigt à DEUX fils : course de 288°, refusée). Même erreur que le 10/12 à midi :
il faut `b` AVANT `e`. Le message de refus le dit, mais il ne suffit pas : redit en 4 étapes. Piste, pas faite : que `e` propose
lui-même d'aller au bout de course (« je fais `b` pour toi ? ») quand le départ est à plus de 30° de la position 70.
**12/12/2026, 19 h 50, demande de Nicolas : « les mains, tu fais une appli avec ».** Fait : **`main/controle_main.py` + `controle_main.bat`**
(fenêtre tkinter, comme `controle_bras`) : boutons Main ouverte / Poing / Montre du doigt / Pouce levé / V / Coucou, Compter 0 à 5,
une réglette par doigt (l'ordre part quand on la lâche), lecture de chaque doigt (% plié, force, °C), gros bouton RELÂCHER TOUT
(vide la file, interrompt un coucou entre deux mouvements), doigt d'honneur derrière un petit bouton « … » et une confirmation.
Option `--essai` : 4 faux doigts, pour voir la fenêtre sans matériel. Les gestes tournent dans un fil à part (`Pilote`).
Essayé : la logique (`Pilote`) sur 4 faux servos (gestes, réglette, file pleine, coucou interrompu en 0,4 s, doigt coincé) ;
**la fenêtre elle-même n'a PAS été ouverte** (pas de tkinter dans la session), ni rien essayé sur la vraie main.
Corrigé au passage dans `piloter_main.poser` : `tenir` avant chaque ordre (sur le faux servo, un geste après « relâcher » ne
bougeait plus ; comportement du vrai SCS0009 après relâchement : jamais vérifié).
**12/12/2026 au soir : 2 doigts de la main montés** (Nicolas : « je pense que ça va marcher » ; numéros et courses apprises : pas dits).
**Le même soir, l'IMPRIMANTE (Prusa Core One) a pris feu** (photos) : pièce noire brûlée et fondue au coin arrière du plateau,
contre le bord de la tôle, à côté du repère « 24V » : très probablement le connecteur d'alimentation du plateau chauffant et son
cache (lecture de photo, pas vérifié). Conseillé : imprimante débranchée du secteur et plus remise sous tension, photos, support
Prusa (garantie) ; ne rien réparer soi-même sur cette partie. Conséquence : plus d'impression possible (phalanges, poulies, cou)
tant qu'elle n'est pas réparée.
Dit par Nicolas (12/12/2026, après l'incendie) : **les 4 doigts de la main sont imprimés** (phalanges et poulies supposées comprises),
2 montés ; il reprend le montage et l'apprentissage des courses (`n`, `b`, `e`) le 13/12. Imprimante : éteinte et débranchée.
**12/12/2026, décision de Nicolas : pouce « A » (un doigt comme les autres + un 2e servo qui l'écarte) et « bras 2 à gauche »** →
le bras 2 est le bras GAUCHE du robot (vu de derrière, le bras 1 est à sa droite) : **la main devient une main GAUCHE**. Pièces
imprimées inchangées (4 doigts identiques) ; seuls les noms changent : **l'index est le doigt du côté ÉTROIT du cadre (−Y, où viendra
le pouce), l'auriculaire du côté large** ; numéros 22 index … 25 auriculaire gardés (programmes inchangés). `plan_montage_main.pdf`
refait en ce sens (rangées : auriculaire et majeur près des doigts, annulaire et index plus loin). Repère de `generer_paume.py`
inchangé (index du plan d'origine en +Y). Pouce : rien de dessiné ; principe proposé à Nicolas (à valider) : un 5e emplacement
le long du flanc étroit, reculé d'environ 2 cm, servo de pliage debout comme les autres (fil tout droit), et la base du pouce
pivotant autour d'un axe VERTICAL passant par la sortie de son fil (le fil ne change pas de longueur quand le pouce s'écarte),
2e SCS0009 au-dessus de la base (côté dos), pivot tenu des deux côtés. Limite dite : le pouce s'écarte dans le plan de la paume,
il ne passe pas devant les doigts (pas de pince pouce-index). Toujours sans réponse : nombre de SCS0009 libres (il en faut 2).
Imprimante en panne : rien ne presse, le pouce s'imprimera après la réparation (ou dans un FabLab).
**12/12/2026, main, serre-élastique du bloc des doigts (Nicolas) : « la rondelle tombe avant qu'on puisse mettre l'élastique en
dessous ».** Gêne de montage. Méthode donnée, aucune pièce changée : vis M3 × 8 + rondelle vissées D'ABORD de 2 tours dans l'insert
(la rondelle ne peut plus tomber), élastique passé ensuite autour de la vis sous la rondelle, tendu, puis serrage. Pas dit : ce
qu'il a fait à la place (« pas moyen de serrer autrement »). Si la gêne reste : ancrage à redessiner sans rondelle libre (fente +
nœud, ou rondelle imprimée avec la pièce). Leçon : pas de petite pièce libre à tenir pendant qu'on tend un élastique. Ligne P2 du suivi.
Suite (Nicolas, 12/12/2026 au soir) : il a serré **sans rondelle, élastique noué autour de la vis** : « pour le 3 ça marche, pour
le 4 non » (compris : 3e et 4e doigts montés ; ce qui ne marche pas au 4 : pas dit, demandé) ; il réessaiera avec les rondelles.
Dit en retour : sans rondelle la tête de vis seule pince mal et peut couper l'élastique : à surveiller sur le doigt 3 (`x 20`).
Suite (Nicolas, 12/12/2026) : **« la rondelle colle au sol et impossible de glisser l'élastique »** : ma méthode « vis + rondelle
engagées de 2 tours d'abord » était fausse (la rondelle descend le long de la vis et se plaque sur le plastique). Donné à la place :
enrouler l'élastique d'un tour autour de la vis, sous la rondelle, vis EN MAIN, puis visser le tout ; ou main tenue de côté / à
l'envers pour que la rondelle décolle. À l'essai. Si ça reste pénible : ancrage à redessiner (imprimante en panne : pas pressé).
**13/12/2026, 20 h 18, Nicolas : « un programme qui permet de régler chaque doigt, car là il faut que je débranche tout à chaque
fois ».** `tester_doigt` savait déjà choisir parmi plusieurs servos, mais seulement au lancement et par leur numéro. Ajouté
(`main/tester_doigt.py`, 3 faux servos seulement) : au lancement, la liste des doigts branchés avec « course apprise / PAS apprise »,
choix par le NOM (« majeur », « maj ») ou le numéro ; commande **`d`** (liste) et **`d majeur`** / `d 23` (passer à un autre doigt
sans quitter ni débrancher, les autres restent où ils sont) ; en quittant, TOUS les doigts sont relâchés. Reste vrai et dit à
Nicolas : un servo NEUF (n° 1) se numérote seul sur la carte, une seule fois ; ensuite plus rien à débrancher. Pas dit par lui :
pourquoi il débranchait (servos pas encore numérotés ? question du programme pas comprise ?), combien de doigts sont montés.
**13/12/2026, 23 h 04, Nicolas : « la plupart des doigts ne plient pas à fond ; un programme pour tester chaque doigt sur la même
appli ».** Cause du pliage incomplet NON établie (pistes : butée conclue à 35 % avant la fin du pli, élastique trop tendu, fil mou
au départ, servo en 5,1 V ; combien de doigts, quelles courses apprises : pas dit). Ajouté dans `main/controle_main.py` un panneau
**« Régler un doigt »** à droite de la fenêtre (c'est `tester_doigt` avec des boutons, `Pilote.regler`) : choix du doigt parmi les
servos branchés, Tendre / Plier / 10 allers-retours, **Plier 5° de PLUS / de MOINS** (`Essai.retoucher_plie` : le doigt y va d'abord,
la nouvelle position « plié » n'est gardée dans `doigts.json` que s'il y arrive sans se bloquer ; aussi `pp` / `pm` dans
`tester_doigt`), Bout de course (`b`), Apprendre (`e`), Apprendre plus fort (`e 50`). Les questions du réglage s'affichent en
boîtes de dialogue ; RELÂCHER TOUT interrompt aussi un apprentissage ; la fenêtre s'ouvre même si aucun doigt n'a de course ;
`--essai` n'écrit plus jamais dans le vrai `doigts.json` (fichier provisoire). Essayé : la logique sur 4 faux servos (retouche
gardée, retouche refusée à la butée, b + e, allers-retours interrompus en 1,4 s) et la construction de la fenêtre avec un FAUX
tkinter ; **la vraie fenêtre n'a toujours jamais été ouverte** (pas de tkinter dans la session), rien essayé sur la main.
À demander au retour : course apprise de chaque doigt (la fenêtre l'affiche ; 221° prévus, 237° sur le doigt de référence).
**13/12/2026, main à 4 doigts (Nicolas) : « la plupart des doigts, à part le 1, ne vont pas jusqu'au bout ».** Pas dit : pliage ou retour, quel doigt est « le 1 », courses apprises (une bonne course fait 190 à 240°). Cause non établie. Ordre de diagnostic redonné, un doigt à la fois : `b` puis `e` et lecture de la course ; élastique ramené à 3 mm de pré-tension ; trajet et serrage du fil du bas ; doigt plié à la main fil décroché ; `e 50` (jamais 80) ; tension affichée (4 servos sur le convertisseur 5 V 3 A). Rien de codé ni de redessiné. Ligne P3 du suivi.
Suite (Nicolas, 13/12/2026) : sur les doigts qui ne vont pas au bout, **le fil fait 3 ou 4 tours de poulie, va « par la gorge direct » à la vis, sans passer par le trou rond traversant**. Cause très probable (pas encore vérifiée par un essai) : même défaut que le 04/12, le fil monte en biais de la gorge à la vis et sort de sa gorge sous tension ; les tours empilés changent aussi le diamètre. Demandé : remonter comme le plan (demi-tour dans la gorge, trou rond, fente, vis), puis `b` et `e` ; dire comment le doigt 1 est monté. Ligne P3.
**13/12/2026, pouce : Nicolas a 6 SCS0009 neufs de reste** (en plus des 4 des doigts et de celui du banc : compris ainsi, à
confirmer s'il y a un doute). Il en faut 2 pour le pouce → 4 de rechange. Question de Nicolas : « pincer avec le pouce, ce serait
possible ? » → proposé et conseillé (il hésitait, « je ne sais pas si ce serait bien ») : **pouce qui TOURNE pour pincer** au lieu
du pivot vertical du 12/12 : même doigt, mêmes 2 servos, mais le 2e servo fait pivoter la base du pouce autour d'un axe dans la
LONGUEUR de la main, le long du trajet du fil de pliage (le fil ne change pas de longueur en tournant) ; pouce à plat contre
l'index = gestes, tourné face à l'index = pince douce, objets légers seulement (servo contre élastique). Point à vérifier par le
calcul AVANT de dessiner : les bouts du pouce et de l'index se rencontrent (longueur, recul, angle). Rien de dessiné ; ordre convenu :
montage et courses des 4 doigts d'abord, pouce ensuite (imprimante en panne). Numéro proposé pour le servo qui fait tourner : 20.
Suite (Nicolas, 14/12/2026) : fils remontés, **« ok, ça fonctionne pas mal »** (quels doigts, quelles courses : pas dits ; la cause « fil hors du trou rond » est donc probable, pas encore chiffrée). Il demande un protocole à m'envoyer : donné `tester_doigt`, pour chaque doigt `d <nom>`, `b`, `e`, puis `x 20` ; attendus : la ligne « course apprise » de chaque doigt et les comptes rendus `main/rapports/endurance_doigt_….txt`. Ligne P3.
**14/12/2026, 20 h 57, PREMIÈRE endurance d'un doigt DANS LA PAUME (index, n° 22, `x 20`)** : 20 cycles sur 20 en 151 s, 0 retour raté compté par Nicolas, 20 → 23 °C, 4,9 V ; 1 « pliage bloqué » à 1° de la cible (tolérance, comme le 10/12). Deux points à lever avant de conclure : la course est de **237°, exactement celle apprise sur le banc le 10/12** (servo du banc repris : la course n'a peut-être pas été réapprise dans la paume, `b` puis `e`), et **tenue 0 % doigt plié** (6 à 9 % sur le banc) → le doigt plie-t-il vraiment à fond, ou le fil est-il mou en fin de course ? Demandé. Autres doigts (23, 24, 25) : attendus. Ligne P3.
Suite (14/12/2026, 21 h 01), 2e `x 20` dans la paume : **course 241°, 20 cycles sur 20 en 152 s, 0 pliage bloqué, 0 retour raté, tenue 6 %, 22 → 24 °C, 4,9 V** : mêmes chiffres que le doigt de référence du banc (237°, 6-9 %). Doigt concerné pas dit (index après un nouveau `b` + `e`, ou un autre doigt) : demandé. Ligne P3.
Précisé par Nicolas (14/12/2026) : l'essai à 241° / tenue 6 % est **l'INDEX (n° 22) après un nouveau `b` + `e` dans la paume** → index validé sur 20 cycles ; le 1er essai (237°, tenue 0 %) tournait sur l'ancienne course du banc. Leçon : un servo déplacé du banc à la paume garde sa vieille course dans `doigts.json` ; toujours refaire `b` puis `e` après un remontage. Restent : majeur (23), annulaire (24), auriculaire (25). Ligne P3.
**14/12/2026, 21 h 04, ANNULAIRE (n° 24) dans la paume, `x 20`** : course 209°, 20 cycles sur 20 en 135 s, 0 pliage bloqué, 0 retour raté, tenue 8 %, 22 → 25 °C, 4,9-5,0 V → validé sur 20 cycles. Course 32° plus courte que l'index (241°) : dans la plage, mais demandé si le bout du doigt plie autant que l'index (sinon fil un peu mou au départ, ou `e 50`). `b` + `e` refaits avant : pas dit. Restent : majeur (23), auriculaire (25). Ligne P3.
**14/12/2026, 21 h 07, AURICULAIRE (n° 25) dans la paume, `x 20`** : course 195°, 20 cycles sur 20 en 127 s, 0 pliage bloqué, 0 retour raté, tenue 9 %, 21 → 24 °C, 5,1 V → validé sur 20 cycles. Les courses vont en diminuant (index 241°, annulaire 209°, auriculaire 195°) pendant que la tenue monte (6, 8, 9 %) : cohérent avec un élastique un peu plus tendu ou un fil un peu plus mou au départ sur ces doigts, PAS vérifié ; à juger à l'œil (le bout plie-t-il autant que l'index ?). Reste : majeur (23). Ligne P3.
**14/12/2026, 21 h 10, photo de la main posée au bord de la table, un doigt plié « au max »** (doigt pas dit ; convertisseur 5 V) ; Nicolas : « je n'arrive pas à plier plus ; si je tends plus le fil, je commence à plier la dernière phalange ». Vu sur la photo (perspective : pas une mesure) : les trois phalanges sont enroulées, le bout du doigt est revenu sous la paume, **tout près du chant de la table** → la table est peut-être la butée ; essai demandé main tenue en l'air ou avancée de 5 cm. Dit : un fil qui pré-plie le bout doigt droit est tendu au maximum, ne pas aller plus loin. Pistes suivantes, dans l'ordre, si le doigt libre ne plie pas plus : `e 50`, puis l'UBEC 6 V (≈ 20 % de force en plus, sortie à mesurer avant). Ligne P3.
**14/12/2026 au soir, Nicolas : « c'est déjà pas mal », il veut monter la main sur le bras 2** et demande quelle pièce il faut. Répondu : `main_adaptateur_poignet.stl` (déjà imprimé d'après lui le 11/12, à confirmer), étape 9 de `plan_montage_main.pdf` renvoyée en image ; d'abord démonter la pince V5 (4 vis de sa base sur le palonnier de rotation). Jamais monté : prototype. Majeur (23) : `x 20` pas reçu ; pliage du doigt de la photo, main en l'air : pas dit. Rappels faits : 12 V coupé, poignet tourné à la main d'abord, câbles de 15 cm à rallonger, butées du poignet à revoir, plus de morpion ni de tri sur le bras 2 tant que la main y est.
**14/12/2026, Nicolas : « je n'ai pas imprimé l'adaptateur » (`main_adaptateur_poignet.stl` : la note du 11/12 qui le disait imprimé était fausse) → la main ne peut pas aller sur le bras 2 tant que l'imprimante est en panne ; il veut avancer le COU en attendant le hub USB alimenté.** Demandé, avant toute consigne de montage : lesquelles des pièces du cou sont DÉJÀ imprimées (3e socle : base, palier, entretoise, plateau ; `cou_bati`, `cou_fourche_bas`, `cou_fourche_haut`, `cou_plateau_tete` ; un berceau à inserts et sa bride), s'il a 2 STS3215 libres et quelle carte de servos sert au cou. Faisable sans imprimante : numéroter les servos 7 et 8 un par un, régler leurs butées. Rien de codé.
**14/12/2026, Nicolas : « dans ton plan du cou il manque le support rotatif ».** Le plan du cou renvoyait au plan du socle des bras au lieu de le montrer. Corrigé : `cou/plan_montage_cou.py` reprend les dessins du plan du socle (`socle/plan_montage.py`) → **12 étapes** (2 à 6 = socle tournant avec le servo n° 7) et une 2e page de pièces (base, palier, entretoise, plateau, 2 roulements 6807) ; butées du n° 7 réglées à l'étape 1, avant montage. Au passage, plan du socle corrigé : les 4 vis du plateau sur le palonnier sont des **M3 de 5,3 mm** (plus « M2,5 »). `PLANS/` refait. Prototype jamais monté. Non vérifié : de quel côté doit pointer le plateau du socle sous le cou (le dessin B dit encore « le bras pointera de ce côté »).
Dit ensuite par Nicolas : **il a imprimé les pièces de la 1re page du plan du cou** (compris : bâti, berceau à inserts, bride, 2 moitiés de fourche, plateau de tête ; à confirmer) **mais PAS le socle tournant** (imprimante en panne : étage « tourner » bloqué ; l'étage « hocher » peut se monter et s'essayer bâti serré sur la table). **Les micro-servos de la tête (Miuzei MF90) sont reçus**, rien de mesuré. Mesures demandées : boîtier (L × l × h), pattes (longueur hors tout, épaisseur, hauteur du dessous du boîtier au dessous des pattes, trous : Ø et d'un bord extérieur à l'autre), cote TOTALE dessous des pattes → dessus du palonnier monté à fond, axe → bout le plus proche, palonniers du sachet (longueurs, épaisseur, trous), vis du sachet, longueur du câble, poids. Toujours manquants pour la tête : poids de la webcam, position des 3 trous des anneaux de LED, vis M2 (longueurs), poids visé de la tête.
**CORRECTION (Nicolas, 14/12/2026 au soir) : j'avais compris à l'envers.** Il n'a PAS imprimé `cou_bati`, `cou_fourche_bas`, `cou_fourche_haut` ni `cou_plateau_tete` (« non, ça »). Ce qu'il a, par déduction de sa réponse (à confirmer) : le 3e socle tournant (base, palier, entretoise, plateau) et un berceau à inserts avec sa bride. Donc, imprimante en panne : c'est l'étage « tourner » qui peut se monter (étapes 1 à 6 du plan du cou, servo n° 7), et l'étage « hocher » qui attend.
**DEUXIÈME CORRECTION, mot pour mot de Nicolas (14/12/2026) : « ça j'ai, et je n'ai pas tout le reste ».** Il A imprimé `cou_bati`, `cou_fourche_bas`, `cou_fourche_haut` et `cou_plateau_tete` ; il n'a PAS le 3e socle tournant (base, palier, entretoise, plateau) ni le berceau à inserts et sa bride du cou. La correction précédente est fausse. Imprimante en panne : faisable = numéroter les servos 7 et 8 et régler leurs butées, inserts de la fourche et du plateau de tête, fourche montée sur le servo n° 8 sur la table (étape 9 du plan) ; bloqué = socle tournant, servo sur le bâti (pas de berceau). Leçon : quand une réponse courte peut se lire dans les deux sens, redire ce que j'ai compris en une ligne AVANT de noter et de donner la suite.
**Micro-servos MF90 de la tête, mesures de Nicolas (14/12/2026, en cours)** : boîtier **22,4 × 11,9 × 22,1 mm** (longueur × largeur × hauteur, sans pattes ni axe ; à confirmer que 22,1 ne compte pas le bossage de l'axe). Restent : pattes (longueur hors tout, épaisseur, hauteur sous les pattes, trous), cote totale dessous des pattes → dessus du palonnier monté, axe → bout le plus proche, palonniers, vis, câble, poids.
MF90 : confirmé par Nicolas, **22,1 = hauteur du boîtier SEUL** (sans le bossage de l'axe).
MF90, suite (Nicolas, 14/12/2026) : **pattes 32 mm de bout en bout, épaisseur 2,5 mm**. Restent : hauteur sous les pattes, trous des pattes, cote totale pattes → dessus du palonnier monté, axe → bout, palonniers, vis, câble, poids.
MF90, suite (Nicolas, 14/12/2026) : **dessous des pattes à 15,4 mm du dessous du boîtier** ; « ) 2 » → compris **trous des pattes Ø 2** (à confirmer). Distance d'un bord extérieur à l'autre des deux trous : pas encore donnée.
MF90 (Nicolas, 14/12/2026) : **les trous des pattes sont FENDUS, ouverts jusqu'au bout de la patte** (pas de bord extérieur à mesurer). Demandé à la place : distance entre les bords INTÉRIEURS des deux trous (côté boîtier) ; entraxe = cette valeur + 2. Au dessin : ne pas compter sur un trou fermé, vis + rondelle ou servo tenu par la forme.
MF90 (Nicolas, 14/12/2026) : **« 25,1 »**, compris comme la distance entre les bords INTÉRIEURS des deux trous fendus des pattes (à confirmer) → **entraxe ≈ 27,1** (trous Ø 2), soit 1,35 mm entre le boîtier (22,4) et le bord de chaque trou. Restent : n° 5 (dessous des pattes → dessus du palonnier monté), axe → bout, palonniers, vis, câble, poids.
MF90 (Nicolas, 14/12/2026) : **n° 5 : 15,2 mm du dessous des pattes au dessus du palonnier monté à fond** (quel palonnier : pas dit) → dessus du palonnier à 30,6 du dessous du boîtier, 8,5 au-dessus du dessus du boîtier. **n° 6 : « 8,9 »** pour axe → bout le plus proche : DOUTEUX comme centre de l'axe (sur un servo de 11,9 de large, de ce type, l'axe est d'habitude vers 6 mm du bout) → peut-être mesuré jusqu'au bord opposé de l'axe, ou depuis le bout de la patte ; à faire préciser avant de s'en servir.
MF90 (Nicolas, 14/12/2026) : le n° 5 (15,2 mm) a été pris avec le **palonnier à BRAS DOUBLE**. Pour l'axe il répond **« 6 »** : compris « centre de l'axe à ≈ 6 mm du bout du boîtier » (cohérent avec ce type de servo ; le « 8,9 » d'avant serait alors pris jusqu'au bord opposé de l'axe), mais ce pourrait être « bout → bord le plus proche de l'axe » : à confirmer, avec le diamètre de l'axe. Au dessin : jeu autour de l'axe, ne pas centrer une pièce au dixième sur cette cote.
MF90 (Nicolas, 14/12/2026) : **axe (partie cannelée) Ø 4,3** ; **palonnier « double » : 33,1 de long × 16 × 4,4** → sens du 16 et du 4,4 à confirmer (16 = largeur : ce serait alors la croix à bras inégaux, ou la largeur au moyeu ? 4,4 = épaisseur moyeu compris ?). Avec Ø 4,3 : si le « 8,9 » allait jusqu'au bord opposé de l'axe, le centre est à ≈ 6,75 du bout ; le « 6 » reste à préciser (centre ou bord proche). Restent : trous des palonniers, vis, câble, poids.
MF90 (Nicolas, 14/12/2026) : le palonnier mesuré (33,1 × 16 × 4,4) est **la CROIX** (grands bras 33,1 de bout en bout, petits bras 16). Le n° 5 (15,2 mm pattes → dessus du palonnier) a donc été pris avec la croix, sauf avis contraire (à confirmer). 4,4 = épaisseur totale avec le moyeu : supposé, pas confirmé.
MF90, confirmé par Nicolas (14/12/2026) : **15,2 mm (dessous des pattes → dessus du palonnier) pris avec la CROIX ; 4,4 = épaisseur TOTALE de la croix, moyeu compris ; « 6 » = du bout du boîtier au BORD LE PLUS PROCHE de l'axe** → centre de l'axe à ≈ 8,15 du bout (6 + 4,3/2), à rapprocher du « 8,9 » donné d'abord : **axe entre 8,2 et 8,9 mm du bout, à ± 0,5 près**. C'est plus loin que les ≈ 6 mm habituels de ce type de servo (ma supposition, jamais mesurée) : photo de dessus avec réglet demandée pour trancher ; au dessin, prévoir du jeu autour de l'axe. Restent : trous de la croix, vis, câble, poids.
MF90, vis et câble (Nicolas, 14/12/2026) : dans le sachet, **3 vis de 8,8 mm TÊTE COMPRISE, Ø 1,6** (vis de fixation, supposé) et **2 vis de 5,2 mm tête comprise, Ø 2** (vis du palonnier sur l'axe, supposé) ; compris « 3 × » et « 2 × » comme des NOMBRES de vis, à confirmer. Longueurs sous tête non mesurées (hauteur des têtes inconnue). **Câble : 20 cm.** Poids : remis à plus tard. Manque encore : Ø des petits trous de la croix. Récapitulatif MF90 : boîtier 22,4 × 11,9 × 22,1 ; pattes 32 × 2,5, dessous à 15,4 du dessous du boîtier, trous fendus Ø 2, entraxe ≈ 27,1 ; dessus de la croix montée à 15,2 du dessous des pattes ; axe Ø 4,3, centre à 8,2-8,9 du bout ; croix 33,1 × 16 × 4,4.
MF90 (Nicolas, 14/12/2026) : petits trous de la croix : il dit **« 0,2 »** mm. Peu vraisemblable (un trou de 0,2 mm ne se voit presque pas ; d'habitude ≈ 1 mm sur ces palonniers, supposition) : trop petit pour le pied à coulisse. Ne PAS s'en servir. Contrôle proposé : la vis longue du sachet (Ø 1,6) y entre-t-elle ? Au dessin : ne pas compter sur ces trous sans cet essai.
MF90 (Nicolas, 14/12/2026) : **la vis longue du sachet (Ø 1,6) force et se visse dans les petits trous de la croix** → trous un peu sous 1,6 mm (≈ 1,2 à 1,5, estimation ; le « 0,2 » est écarté). Conséquence pour le dessin : une pièce (oreille, paupière) peut se fixer sur la croix par ces vis de 1,6, qui taraudent le plastique de la croix ; position des trous le long des bras : pas mesurée. Mesures du MF90 closes pour l'essentiel ; restent le poids et la photo de dessus (axe).
MF90, photo au pied à coulisse (Nicolas, 14/12/2026, 20 h 53) : **pattes 32,1 mm de bout en bout** (afficheur ; confirme le 32). Étiquette « Miuzei MF90 Micro Servo », boîtier translucide, axe métallique cannelé, bossage rond du côté de l'axe. Lecture de la photo (PAS une mesure, échelle prise sur les 32,1 mm) : centre de l'axe à ≈ 4,5 à 6 mm du bout du boîtier le plus proche, ce qui CONTREDIT les 8,2-8,9 déduits de ses chiffres (« 6 au bord le plus proche », « 8,9 ») → position de l'axe NON établie. Mesure de contrôle demandée, plus facile à prendre : du bout du boîtier le plus ÉLOIGNÉ de l'axe jusqu'au bord de l'axe le plus éloigné de ce bout (mâchoires de part et d'autre) ; centre = cette cote − 2,15, depuis ce bout.
**MF90, position de l'axe TRANCHÉE (Nicolas, 14/12/2026) : 20 mm du bout du boîtier le plus éloigné jusqu'au bord de l'axe le plus éloigné de ce bout** (« 20 », sans décimale : ± 0,5) → centre de l'axe à ≈ 17,85 de ce bout, soit **≈ 4,5 mm du bout le plus proche** (22,4 − 17,85), ce que montrait la photo. Les « 8,2 à 8,9 » déduits avant sont FAUX (le « 6 » et le « 8,9 » n'étaient pas ce que je croyais) : ne plus s'en servir. Leçon : pour la position d'un axe, demander la grande cote depuis le bout opposé, et la recouper avec une photo au réglet.
**Anneau de LED, photo de face (Nicolas, 14/12/2026, 21 h)** : 12 LED carrées, **3 trous de fixation placés ENTRE deux LED, à peu près au rayon du centre des LED**. Lecture de photo (perspective, PAS une mesure) : trous à ≈ 22 mm du centre (≈ 2,8 mm du bord extérieur, anneau de Ø 49,6), et **PAS répartis à 120°** : écarts lus ≈ 85°, 128°, 147° → sans doute 90° / 120° / 150° (les trous tombent entre les LED, au pas de 30°). Cordes attendues entre centres de trous si c'est bien ça : ≈ 31, 38 et 42,5 mm. Mesure demandée pour le confirmer : les 3 distances entre trous (d'un bord extérieur à l'autre, on retire 2,2). Au dessin : ne pas supposer 3 trous à 120°.
Anneau de LED (Nicolas, 14/12/2026) : aux distances attendues entre trous (≈ 33, 40 et 45 mm d'un bord extérieur à l'autre) il répond **« oui c'est ça »**, SANS donner ses chiffres → répartition 90° / 120° / 150° retenue, trous à ≈ 22 mm du centre, à ± 1 mm : au dessin, trous de passage larges ou oblongs pour les vis M2 (ou anneau tenu par un logement + bague), pas de cote au dixième.
**Poids pesés par Nicolas (14/12/2026) : webcam UGREEN 88 g** (avec sa pince, qui ne se démonte pas ; câble de 2 m posé sur la balance ou non : pas dit) ; **micro-servo MF90 : 12 g** (avec son câble, supposé). Bilan de la tête à ce stade (calcul) : webcam 88 + 4 MF90 48 = 136 g, hors anneaux de LED, ESP32, câbles, crâne imprimé et tissu, pour ≈ 500 g prévus au cou. Restent à demander avant de dessiner : vis M2 (longueurs, Ø de tête), taille voulue de la tête.
**Tête, validé par Nicolas (14/12/2026) : taille du crâne ≈ 160 de large × 120 de profondeur × 150 de haut** (celle du calcul du cou). Vis M2 : « j'ai un peu de tout », longueurs et Ø de tête pas encore donnés (il regarde) → au dessin, ne choisir une longueur de M2 qu'après sa réponse, ou prévoir la fixation des anneaux par logement + bague. Rien de dessiné pour le crâne ; imprimante toujours en panne.
**Tête, 14/12/2026 au soir (Nicolas)** : webcam **dans le front** (« non ? ») ; répartition des 4 micro-servos « comme tu le sens » → proposé : **2 oreilles, 1 mâchoire, 1 en réserve**, pas de paupières (les yeux clignent par leurs LED). **Connecteurs des MF90 : « pas les mêmes que les autres, 3 noirs »** = fiche à 3 broches en ligne des servos de modélisme (3 fils ; couleurs vues sur sa photo : marron, rouge, orange). Ce sont des servos à signal PWM : JAMAIS sur une carte Waveshare ni sur le 12 V ; signal sur une broche de l'ESP32, alimentation 5 V par un convertisseur à part, masse commune. À demander : a-t-il des fils de liaison à broches (mâle-mâle) pour aller de ces fiches aux borniers de la carte ESP32.
**Maquette d'implantation de la tête** : `tete-poney/apercu_implantation.py` → `tete-poney/sortie/apercu_implantation.png` (deux vues à l'échelle, face et profil, avec les cotes mesurées : webcam, anneaux, MF90, plateau de tête). Places, écart des yeux (92 mm), museau : PROPOSITION à valider, aucune pièce dessinée. Vu sur le schéma : la webcam avec sa pince (45,8 de haut) laisse peu de place en haut du front (yeux descendus à 64 mm), et le coin de sa pince arrive au ras de l'arrondi du front de profil : à calculer en 3D au dessin du crâne.
**14/12/2026 au soir, Nicolas : « oui ça me va, dessine le crâne ».** Dessiné : **crâne V1** (`tete-poney/generer_crane.py`, PROTOTYPE jamais imprimé) : `tete_coque.stl` (160 × 120 × 150, ouverte à l'arrière, **s'imprime la face sur le plateau, sans support**), `tete_dos.stl` (cadre arrière), `tete_oeil_coupelle.stl` × 2 et `tete_oeil_pupille.stl` × 2 ; aperçu `tete-poney/sortie/apercu_crane.png`. Fixation au cou : 4 vis M3 × 10 dans les inserts du plateau de tête, serrées par 4 trous de clé dans le toit. Oreilles : MF90 debout, descendu par le toit, pattes sur le toit (2 vis Ø 1,6), axe au-dessus du crâne. Yeux : anneau dans une coupelle glissée par l'intérieur (2 vis M3 × 10 + écrous frein), pupille vissée au centre. Contrôlé par le calcul, cou compris (−40 à +40°). **NON dessinés, mesures manquantes : support de webcam** (profondeur de la pince repliée, où sort le câble, forme de l'arrière du corps ; 4 bossages à insert l'attendent), **museau et mâchoire, support de l'ESP32 et de sa carte à borniers (jamais mesurées), oreilles, dômes des yeux.** Non vérifié : épaisseur du circuit des anneaux et place des LED (la pupille ne recouvre le bord que de 0,65 mm). **Poids : 278 g imprimés + 136 g (webcam, 4 servos) = 414 g avant museau, LED, ESP32, tissu → la tête dépassera sans doute les 500 g du calcul du cou** (à recalculer quand tout sera pesé). La webcam est prévue TÊTE EN BAS (pince au-dessus du corps) : image à retourner dans le programme, pas codé.
**Webcam UGREEN, suite (Nicolas, 14/12/2026, photo de l'arrière + « 48 de profondeur »)** : **pince repliée : 48 mm de profondeur** (42 supposés avant). Vu sur la photo (PAS mesuré) : arrière du corps en forme de pilule, à peu près plat au milieu ; **le câble sort à l'arrière, à ≈ 20 mm d'un bout du corps, à mi-hauteur**, par un passe-fil ovale ; pince centrée sous le corps. Dessiné : **`tete_bride_webcam.stl`** (`bride_webcam()` dans `tete-poney/generer_crane.py`, prototype) : cadre à 2 lisses derrière le corps (9 mm libres entre elles pour le câble, où qu'il sorte), 2 pieds vissés par M3 × 25 dans les 2 bossages du bas ; webcam tête en bas, volume avec la pince de 48 recontrôlé (rien ne touche). Les 2 bossages du haut restent libres. Poids imprimé : 286 g (422 g avec webcam et servos).
**14/12/2026 au soir, « vas y » de Nicolas : museau, mâchoire et oreilles dessinés** (`tete-poney/generer_museau_oreilles.py`, `tete_museau.stl`, `tete_machoire.stl`, `tete_oreille.stl` × 2, aperçu `sortie/apercu_museau_oreilles.png`, PROTOTYPES jamais imprimés). Museau : arche de 56 × 24 × 68 mm vissée par 3 M3 × 8 dans 3 inserts de la face du crâne (**la coque a changé : `TROUS_MUSEAU` et `CABLE_MUSEAU` de `generer_crane.py`**, coque pas encore imprimée), MF90 de mâchoire couché en travers sur une cloison. Mâchoire : joue droite sur la croix du servo, joue gauche sur une M3 × 12 + écrou frein ; libre de 0 à 22° par le calcul, butée conseillée 20°. Oreilles : disque + feuille creuse de 62 mm sur la croix. **J'avais dit à tort « rien à mesurer »** : largeur des bras de la croix, place de ses trous et tête des vis Ø 1,6 ne sont pas mesurées → fentes, 7 mm de bras supposés ; à mesurer avant d'imprimer. Forme : simple (bec court, oreilles en cône), à faire juger par Nicolas. Poids imprimé de la tête : ≈ 337 g (plein), 473 g avec webcam et 4 servos, avant LED, ESP32, câbles et tissu : les 500 g du calcul du cou seront dépassés.
**Carte ESP32 sur sa carte à borniers (Nicolas, 14/12/2026, photos au pied à coulisse) : 77,2 × 62,7 mm, 19,1 de haut** ; vu sur les photos : 4 petits trous aux coins (Ø et écartement NON mesurés), USB-C sur un petit côté, borniers le long des deux grands côtés. Demandé avant de dessiner son support : Ø des trous et distances entre eux.
**14/12/2026, Nicolas sur ce premier museau : « quelque chose qui ressemble à un cheval ».** Museau, mâchoire et oreilles REFAITS (mêmes noms de fichiers : rien n'était imprimé) : nez long de 123 mm qui se resserre (60 → 48 de large), chanfrein qui monte entre les yeux jusqu'à Z = 88 (sous la fenêtre de la webcam), bout fermé à 45° avec 2 naseaux, coque de 1,6 mm et fond contre la face ; mâchoire allongée (menton à −30 mm à 20°) ; oreilles en feuille pointue de 66 mm. Mécanique inchangée (servo sur cloison, croix, pivot M3, 3 inserts). Contrôles ajoutés : rien devant les yeux, cou de −40 à +40° bouche ouverte. Poids plein : museau 46 g, mâchoire 21 g, oreilles 2 × 9 g → tête ≈ 371 g imprimés, **≈ 507 g avec webcam et 4 servos, avant LED, ESP32, câbles, tissu** : au-dessus des 500 g du calcul du cou, à recalculer (et le nez long avance le poids). Non vérifié : champ de la webcam (le bout du nez est à ≈ 33° sous son axe : il peut entrer en bas de l'image). Limite dite à Nicolas : le crâne reste une boîte ; proposé ensuite, pas fait : redessiner la coque (pas encore imprimée) plus étroite, front incliné, yeux sur les côtés.
**14/12/2026, Nicolas : « oui redessine aussi le crâne pour que ça ressemble à un cheval ».** Fait pour l'instant : une MAQUETTE de forme en 3D, aucune pièce (`tete-poney/apercu_crane_cheval.py` → `sortie/apercu_crane_cheval.png`) : tête d'un seul volume (crâne + ganache + nez qui plonge), 217 de long × 124 de large × 168 de haut, yeux (anneaux) sur les CÔTÉS tournés de 52°, mâchoire = le dessous du nez, oreilles et leurs servos sur le dessus. Par le calcul : webcam (couchée en travers, pince dessous), servos d'oreille et anneaux tiennent dedans sans se toucher, la tête hoche de −40 à +40° sans toucher le cou ; coque de 2 mm ≈ 183 g. **Deux points durs dits à Nicolas, choix attendus avant de dessiner les pièces** : (1) la webcam de 81,5 mm de large ne tient qu'au plus large du crâne, donc à 43 mm EN RETRAIT du front (fenêtre en entonnoir, champ réduit) ; autre voie : webcam DEBOUT (corps vertical, image à tourner d'un quart de tour dans le programme), près de la surface ; (2) **la carte ESP32 + borniers (77,2 × 62,7 × 19,1) ne tient PAS dans cette tête avec la webcam** (essayée à plat et debout) → proposée au pied du cou, fils le long du cou (tête plus légère). Yeux de côté : peu visibles de face (c'est le prix de l'allure cheval). Le crâne en boîte et son museau restent dans le dépôt tant que la forme n'est pas validée.
**Même message, question de Nicolas : « comment communique l'ESP32, en Wi-Fi avec le PC ? »** Répondu : les deux sont possibles ; conseillé le CÂBLE USB (USB-C de l'ESP32 → PC ou hub alimenté) pour commencer : même principe que les cartes de servos (port COM), pas de réglage de réseau, pas de coupure ; le Wi-Fi plus tard, quand le robot roulera. L'USB ne suffit PAS à alimenter LED et micro-servos : 5 V à part (convertisseur), masse commune. Rien de codé pour l'ESP32.
**14/12/2026, choix de Nicolas pour la tête de cheval : « webcam debout, carte au pied du cou, yeux plus vers l'avant ».** Dessiné : **crâne « cheval »** (`tete-poney/generer_crane_cheval.py`, PROTOTYPE jamais imprimé ; aperçu `sortie/apercu_tete_cheval.png`) : `tete_crane_cheval.stl` (coque ARRONDIE 156 × 120 × 150, face avant plate, imprimée la face sur le plateau sans support), `tete_dos_cheval.stl`, `tete_bride_webcam_debout.stl` × 2. Ce n'est PAS le volume unique de la maquette (impossible sans support, et pas d'yeux vers l'avant) : crâne arrondi + le museau à chanfrein déjà dessiné, inchangé (mêmes `XF`, `TROUS_MUSEAU`, `CABLE_MUSEAU`), comme la mâchoire, les oreilles, les coupelles et les pupilles. Yeux sur deux pans coupés à **45°** (limite d'impression sans support), centres à 111 mm. Webcam debout derrière une fente de 22 × 47 mm au-dessus du chanfrein, pince sur le côté, tenue par 2 barrettes (4 inserts, M3 × 25). Servos d'oreille rapprochés (Y ± 18). Contrôlé par le calcul : visserie, webcam dans le creux, coupelles / webcam / barrettes / servos sans contact, rien devant les yeux, museau et mâchoire (0 à 22°), oreilles sur un tour, cou de −40 à +40° bouche ouverte, porte-à-faux (0 sur la coque ; ponts de 12,5 mm aux logements des servos). Poids plein ≈ 383 g imprimés, **≈ 507 g avec webcam et 3 servos**, avant LED, câbles et tissu (carte ESP32 hors de la tête) : toujours au-dessus des 500 g du calcul du cou. NON vérifié : champ de la webcam par sa fente (image à tourner d'un quart de tour dans le programme, pas codé), micro du bas caché derrière la face, croix du MF90. À dessiner après mesure : support de la carte ESP32 au pied du cou (Ø et écartement de ses 4 trous), dômes des yeux. Forme pas encore jugée par Nicolas.
**16/12/2026, premier lancement réel de `bras1_assistant.bat` (journal collé par Nicolas, sans commentaire)** : réglages du bras 1 lus (AVANCE 30, LEVER 15, APPUI 6, VISEE_COTE 1, PRISE_DISTANCE 0, REHAUSSE 20, ECART 55, PLATEAU_X −225, PLATEAU_Y 230, CASE 70), 6 servos, **carte du bras 1 trouvée sur COM7**, « J'attends le bras 2 : lance maintenant morpion_deux_bras.bat ». C'est le comportement prévu. Pas dit : hub alimenté reçu ou non, comment les cartes sont branchées, si `morpion_deux_bras.bat` a été lancé. Rappelé avant le premier essai à deux : CASE et PLATEAU_Y identiques dans `mes_reglages_bras2.txt` (CASE 70, PLATEAU_X 225, PLATEAU_Y 230), 4 marqueurs entiers bras au repos (point bloquant du 12/12 pas levé), visée du bras 2 pas re-contrôlée depuis la caméra tournée, main sur ESPACE. Le journal de l'assistant affiche des lignes de bacs et de photo du fond qui ne le concernent pas (sans caméra) : texte à nettoyer, sans gravité.
**16/12/2026, hub ALIMENTÉ reçu ; premier lancement de `morpion_deux_bras.bat`** : réglages du bras 2 lus (APPUI 0, AVANCE 5, LEVER 8, VISEE_COTE 1, ECART 40, PLATEAU 225 / 230, CASE 70 ; HAUTEUR_ADVERSE 60 alors que le bras 1 a 40 : à accorder selon les pièces de Nicolas), puis refus : « Aucune carte ne répond pour le bras 2 (servo n° 11). Cartes vues par Windows : COM7 (déjà ouverte par un autre programme) ». COM7 est la carte du bras 1, tenue par `bras1_assistant` : normal. **Windows ne voit donc PAS la carte du bras 2** : USB de cette carte (câble, prise du hub, bloc du hub), pas le 12 V ni le programme ; cause exacte pas établie. Le conseil du message (« ferme les autres fenêtres ») était trompeur dans ce cas : `deux_bras.message_aucune_carte` corrigé (si les seules cartes vues sont tenues par un autre programme, il dit que la carte de ce bras n'est pas vue et de ne pas fermer l'autre fenêtre). Texte seulement, `test_deux_bras.py` relancé.
**16/12/2026, suite : `bras1_assistant.bat` refuse à son tour, « ça a fonctionné 1 fois et depuis plus rien »** (Nicolas : « tout est bien branché »). Message : COM7 ET COM3 vues et ouvertes (la carte du bras 2 est donc maintenant vue par le hub), mais le servo n° 1 ne répond sur aucune. Cause NON établie : 12 V du bras 1 absent (bloc, bornier), ou réponse perdue par le hub. Ajouté dans `deux_bras.etat_des_cartes` : 3 essais du « es-tu là ? », et, si le socle reste muet, la liste des servos 1-6 / 11-16 qui répondent sur chaque carte (le message dit « AUCUN servo : 12 V absent » ou « servos n° … présents, mais pas le n° 1 »). Essayé par le calcul seulement (`test_deux_bras.py` passe). Demandé : relancer et copier le nouveau message.
**16/12/2026, PREMIÈRE partie lancée avec `morpion_deux_bras.bat` (capture)** : le 12 V du bras 1 était coupé (« pardon c'est bon », compris ainsi), les deux cartes passent par le hub alimenté. Grille au milieu des 4 marqueurs, 2 ronds bleus (bras 2) à gauche de l'image et 3 ronds verts (bras 1) à droite, pions de Nicolas en 1 et 2 reconnus « toi », un pion de Câlin en case 5 (posé par le bras 2, supposé). Puis « Le bras 1 (à droite) joue en case 3 » → **« Refusé : bras 1 : position : pas de réponse (There is no status packet!) »** ; Nicolas : « elle ne prend jamais les pions verts ». Cause NON établie : réponse d'un servo du bras 1 perdue (hub, câble de servo, 12 V) ; à chaque coup ou une fois : pas dit. Ajouté dans `servos.Bus` : toute LECTURE perdue est redemandée 2 fois avant le refus (`_relire` ; faux bus seulement ; les ordres ne sont pas répétés). Vu aussi sur la capture : un faux objet « Calin 1 » près du marqueur du bas à droite, et un pion de réserve du bras 1 (« Calin 18 ») posé entre deux ronds verts. Demandé : le texte de la fenêtre du bras 1 au moment du refus, et si le refus revient à chaque coup du bras 1.
**18/12/2026, question de Nicolas : « à terme, un circuit imprimé pour centraliser tout ça ? »** Répondu oui, en deux cartes, rien de dessiné ni de décidé : (1) une carte de DISTRIBUTION du courant (entrée 12 V, un fusible et un bornier par branche : bras 1, bras 2, cou ; arrêt d'urgence ; emplacements du 6 V de la main et du 5 V de la tête ; masse commune) ; (2) une carte « tête » qui porte l'ESP32 avec des prises pour les anneaux de LED et les MF90. Déconseillé de refaire sur le circuit les cartes de servos Waveshare et le hub USB (elles marchent, l'USB rapide est difficile à router) : les garder, vissées à côté. Condition dite : attendre que le câblage ne bouge plus (deux bras, cou, tête, main essayés) ; étape d'avant : tout fixer sur une planche avec un porte-fusibles. Courants à relever avant tout dessin (jusqu'à ≈ 30 A estimés pour le robot complet : pistes larges ou fils, pas de pistes fines).
**18/12/2026, Nicolas relance les deux bras (circuit imprimé : « on verra plus tard ») et note : « la voix répète beaucoup les mêmes phrases et n'attend pas que l'action soit terminée avant de parler ».** Répétitions, corrigé (essayé par le calcul seulement, pas avec la voix) : `morpion.phrase` ne redit plus une tournure tant que les autres de la même occasion ne sont pas passées (`DEJA_DITES`), 2 à 7 tournures par occasion (une quinzaine ajoutées), et `consigne_vocale.Parole.dire` ne redit pas à voix haute la MÊME phrase avant 20 s (`REDITE` ; elle reste écrite). « Parle avant la fin de l'action » : RIEN changé, cause pas établie ; dans le code, « je joue en case … » est dit exprès AVANT le geste, « à toi » après le retour au repos ; les phrases attendent dans une file (voix ElevenLabs : délai possible). Demandé : quelle phrase arrive trop tôt, et pendant quel geste. Piste si c'est l'annonce du coup : la dire seulement une fois le pion posé.
**18/12/2026, Nicolas a un GRAVEUR / DÉCOUPEUR LASER xTool S1** (il avait d'abord écrit « Bambu Lab S1 » : ce n'est PAS une imprimante 3D ; ma réponse sur l'impression des pièces en attente ne tient donc pas, l'imprimante reste en panne). Puissance du laser, surface de travail, matières qu'il a : pas dits. Répondu : il ne remplace pas l'imprimante (pièces en volume : berceaux, adaptateur du poignet, socle, tête), mais il sert pour les pièces PLATES : plateau de morpion gravé (grille, ronds de réserve, repères des marqueurs), planche de câblage percée pour cartes, hub et porte-fusibles, pions plats ou jetons, gabarits de perçage ; plus tard habillage du buste. Rien de dessiné. À demander avant tout dessin : matière et épaisseur (contreplaqué de 3 ? de 5 ?), surface utile de la machine, et pour une planche de câblage les entraxes des trous des cartes (jamais mesurés). Marqueurs gravés sur bois : contraste à essayer à la caméra avant d'y compter.
**18/12/2026, choix de Nicolas : plateau de morpion au laser, contreplaqué de 3 mm.** Dessiné : `objets/generer_plateau_morpion.py` → `objets/sortie/plateau_morpion_cases70.svg` (250 × 260 mm, réglages actuels CASE 70 / PLATEAU_Y 230) et `plateau_morpion_cases90.svg` (310 × 300 mm, pour CASE 90 / PLATEAU_Y 240), aperçus `.png`. Rouge = découper, bleu = graver au trait : grille, croix au centre de chaque case, numéros 1 à 9 lisibles par le joueur en face du robot, encoche en V au milieu du bord côté robot. Pose : bord à encoche CONTRE le bord avant de la planche des bras (95 mm de la ligne des socles, mesuré le 12/12), encoche en face d'un trait tracé au milieu des deux bras (225 mm de chaque axe). Contrôlé par le calcul : les 9 centres gravés sont ceux de `morpion.centre_case`. PROTOTYPE jamais découpé. NON connus : surface utile de la machine et taille de ses planches de contreplaqué (pas répondu), largeur du trait de coupe (sans effet ici). Dit à Nicolas : les ronds de réserve ne sont PAS gravés (le programme les déplace selon la visée apprise) ; les marqueurs restent où ils sont (le plateau passe entre eux : à vérifier en le posant) ; après la pose : photo du fond (F) et comparaison grille gravée / grille de l'écran, écart à rattraper par PLATEAU_X / PLATEAU_Y ; les pions joués sont 3 mm plus haut que ceux de la réserve, restée sur la table : pas pris en compte par le programme (REHAUSSE ne descend pas sous 0 au bras 2), à juger à l'essai.
**xTool S1, fiche du fabricant (lue le 18/12/2026, PAS une mesure)** : deux versions, **20 W (surface de travail 498 × 330 mm) et 40 W (498 × 319 mm)** ; version de Nicolas : pas dite. Les deux plateaux de morpion y entrent (250 × 260 ; 310 × 300, avec seulement ≈ 2 cm de marge en profondeur sur la 40 W). Épaisseur maxi en contreplaqué : pas trouvée sur la fiche (un article sponsorisé parle de 18 mm de bois massif pour la 40 W) ; 3 mm ne pose pas de question. Toute future pièce plate au laser : tenir dans 490 × 310 mm.
**Dit par Nicolas (18/12/2026) : sa xTool S1 est la version 40 W** → surface de travail 498 × 319 mm d'après la fiche (pas mesurée). Plateau de morpion de 250 × 260 : large ; celui de 310 × 300 : 19 mm de marge en profondeur, côté de 310 dans la largeur. Pièces plates futures : tenir dans 490 × 310 mm.
**18/12/2026, Nicolas a aussi une imprimante Prusa MK4S** (dit ce jour ; jamais mentionnée avant) : à l'auto-test, « le ventilateur n'est pas reconnu » (lequel des deux, message exact, tourne-t-il : pas dits). Si elle repart, elle peut imprimer les pièces en attente depuis l'incendie de la Core One (adaptateur du poignet de la main, 3e socle et berceau du cou, tête) : plateau de 250 × 210 × 220 mm d'après la fiche habituelle de la MK4 (PAS vérifié), à contrôler pour chaque pièce. Pistes données (aide Prusa et forum, lues le 18/12/2026, rien de vérifié sur sa machine) : fiche du ventilateur à renfoncer imprimante éteinte, pale bloquée par un fil de plastique, vis du ventilateur du radiateur trop serrées, micrologiciel à mettre à jour, fil de mesure de vitesse coupé.
MK4S, précisé par Nicolas (18/12/2026) : le ventilateur refusé à l'auto-test est **le ventilateur LATÉRAL** de la tête (celui du radiateur de la buse, derrière la petite porte). Tourne-t-il ou non pendant le test : pas dit. Pistes données dans l'ordre : pales libres, fiche renfoncée imprimante débranchée, vis du ventilateur desserrées d'un quart de tour, test des ventilateurs relancé seul. Ne PAS imprimer tant qu'il est refusé : sans lui la buse se bouche (chaleur qui remonte dans le filament).
**CORRECTION (photo de l'écran de la MK4S, 18/12/2026, 16 h 22)** : l'auto-test affiche « Test des RPM du vent. d'impression » avec une CROIX rouge et **0 rpm** ; le ventilateur de la hotend (radiateur) tourne à **7990 rpm**, test en cours. Le ventilateur refusé est donc celui d'IMPRESSION (la turbine qui souffle sur la pièce), PAS celui du radiateur : la note précédente (« latéral = radiateur », « la buse se bouche ») était fausse. 0 rpm = il ne tourne pas, ou il tourne et sa vitesse n'est pas lue : pas dit. Pistes données : turbine bloquée (fil ou goutte de plastique), fiche sur la carte de la tête, puis ventilateur à remplacer. Leçon : demander la photo de l'écran avant de nommer la pièce.
**18/12/2026, bras 2 SEUL sur le plateau commun, CASE = 90 (2 captures + journal ; Nicolas : « aucun pion à droite possible et malgré des cases à 90 elle me dit trop serré »).** Partie : pose en case 1 réussie (prise tenue, 41 mm), puis case 2 refusée (« trop serré ») et case 3 refusée (« trop entourée »). Lecture : les phrases d'aide étaient les mêmes pour une case entourée et pour une case trop LOIN ; la case 3 (315, 320 → 449 mm du socle) est hors de portée du bras 2, annoncé au lancement ; c'est la part du bras 1 (prévu : seul, chaque bras n'a qu'une partie des cases ; 2 ronds bleus, 5 cases servies au lancement). Case 2 : par le calcul avec une visée VIDE elle se pose (45° ou 30°) sans rien toucher, HAUTEUR_ADVERSE 60 ou 40 : le refus dépend donc de sa visée apprise ou du pion de réserve restant (rond proche) ; cause NON établie. Ajouté (`jouer_morpion.py`, calcul seulement) : `plan_du_coup` note pourquoi il refuse (`blocage = 'loin'` si la case est hors de portée plateau vide), nouvelle phrase `aide_loin` (« trop loin pour mon bras »), et une ligne « Case N refusée : pose possible pince à … ; pion prenable à … ; gêné par … » dans la fenêtre noire (`raison_du_refus`) : à me copier au prochain refus. Vu sur les captures : **entre les deux, toute l'image a glissé d'environ 40 points (marqueurs et grille déplacés) → la caméra BOUGE** pendant la partie ; la 2e capture est pleine de fantômes (« Calin 11 », « toi 39 », « Calin 1 », « Calin 9 », « trop gros » sur 3 marqueurs) et le pion de réserve y est lu « toi 35 ». Cause probable des « j'en vois 2 / 3 » répétés depuis le 10/12 (7 photos du fond dans ce journal) : à fixer solidement avant tout (pied, vibrations de la table quand le bras bouge ?). HAUTEUR_ADVERSE est à 60 alors que ses pièces carrées bleues font 40 : à remettre à 40.
Précisé par Nicolas (18/12/2026) : **la caméra de la table est sur un PIED ; « elle bouge un peu, mais surtout quand je la pousse pour mettre mes pions »** → il la heurte en jouant : cause confirmée du glissement de l'image entre les captures, et très probablement des fantômes. Conseillé : pied placé hors du passage de sa main (côté opposé au joueur ou derrière la planche), pieds scotchés à la table ou lestés, à terme une potence fixée à la planche ; après un choc : finir le coup, table vide, F. Rien de codé. Piste, pas faite : que le programme signale lui-même « la caméra a bougé » (marqueurs déplacés dans l'image depuis la photo du fond) au lieu d'afficher des faux pions.
**18/12/2026, cause des FAUX PIONS trouvée dans le code (demande de Nicolas : « 1 », que Câlin signale une caméra qui a bougé)** : `objets.trouver` redressait la photo du fond avec le repérage des marqueurs DU MOMENT, pas celui du moment où elle avait été prise → dès que la caméra glissait (pied poussé), tout bord de marqueur ou de planche devenait un faux pion ou un « trop gros ». Corrigé : le repérage est gardé avec la photo du fond (`h_fond`, fichier `camera/fond_table*.json`, hors dépôt) et sert à redresser le fond ; un ancien fond sans ce fichier marche comme avant (refaire F une fois). Câlin écrit en plus « Ma caméra a bougé depuis la photo du fond (… points). Je m'adapte… » au-delà de 8 points (`Trieur.camera_bougee`, `objets.deplacement_camera`). Essayé sur une table dessinée seulement (caméra déplacée de 40 points : 5 « trop gros » et 1 faux pion avant, 0 après, le vrai pion gardé) ; PAS sur la vraie caméra. Limite : vaut pour un glissement de la caméra, pas pour un changement de lumière. Même message, Nicolas : « peut-être une interaction vocale plus poussée » : rien de codé, précisions demandées (ce qu'il veut dire à Câlin, micro utilisé).
**18/12/2026, voix du morpion (choix de Nicolas : « A B C D et micro PC pour l'instant »).** Écrit : `bras/voix_morpion.py` (classe `Bavard` mêlée à `Joueur`) + lanceurs **`morpion_bras2_voix.bat`** et **`morpion_deux_bras_voix.bat`** (option `--voix` ; `--clavier` = phrases tapées ; `--micro N`, `--ecoute whisper`). A, commandes comprises SANS internet : « nouvelle partie », « tu commences », « j'ai joué », « niveau facile », « repos », « stop » (arrêt immédiat des bras, comme ESPACE). B, « je joue en case 5 » : la case est comptée pour le joueur SANS pion posé (`M.VIRTUELS` : la caméra n'y attend rien, le bras n'y voit pas d'obstacle ; croix dessinée à l'écran). C, toute autre phrase → Claude (modèle rapide, texte + état de la grille, pas d'image ; réponse de 25 mots au plus, peut aussi déclencher une commande). D, sans micro, dans TOUS les lanceurs du morpion : taquinerie après 25 s sans coup, « bien bloqué », « joli coup » (double menace), occasion manquée, phrase de fin quand Câlin gagne, score de la séance. Le prénom (« je m'appelle… ») reste dans le programme le temps de la séance : ni écrit, ni envoyé. Essayé : compréhension des commandes (18 phrases), coup à la voix, refus (case prise, pas ton tour), stop, réactions, sur un FAUX joueur ; **PAS essayés : le micro, la transcription, la conversation avec Claude (pas de clé dans la session), ni rien sur le bras.** Dit à Nicolas : avec l'écoute ElevenLabs le son du micro part sur internet (enfants du club : `--ecoute whisper` garde tout sur le PC) ; les ordres entendus sont exécutés par la boucle de la fenêtre, pas par le fil de l'écoute. Les cases n'ont pas de nom parlé autre que leur numéro (« en haut à gauche » n'est pas compris sans Claude).
**18/12/2026, premier essai réel du morpion à deux bras AVEC la voix (journal de Nicolas) : à chaque coup du bras 1, « Refusé : bras 1 : erreur du programme (TypeError : 'bool' object is not callable) ».** Cause trouvée et reproduite : dans `bras1_assistant.py`, la méthode `attendre` (attente de la réponse du bras 2 quand le bras 1 « regarde ») était masquée par le réglage `self.attendre = False` posé par le constructeur (`viser_camera.Poste`). Défaut présent depuis l'écriture du programme (12/12), PAS dû à la voix ; jamais vu avant parce que le bras 1 n'était jamais arrivé jusqu'à son geste (16/12 : « pas de réponse »), et `test_deux_bras.py` fabriquait ses faux joueurs sans passer par le constructeur. Corrigé : méthode renommée `attendre_reponse` ; le test pose maintenant `attendre = False` comme le vrai (il échoue avec l'ancien fichier, passe avec le nouveau). Faux bras seulement. Leçon : un faux joueur de test doit porter les mêmes attributs que le vrai constructeur.
**Voix, même journal : micro, transcription et conversation MARCHENT sur le PC de Nicolas** (réponses en 1,7 à 2,5 s ; « Vas-y, joue » compris comme J). Deux défauts : Câlin répond aux conversations de la salle (« Pauline elle soupire sur votre », « Oui, qu'elle aussi ») et parle du joueur à la 3e personne (« l'adversaire a pris le centre »). Corrigé dans les consignes de `voix_morpion.py` (texte seulement, PAS essayé avec Claude) : réponse vide si la phrase ne s'adresse pas à lui (la fenêtre écrit « ce n'était pas pour moi »), et toujours « tu ». Si ça ne suffit pas, proposé, pas fait : mot d'appel obligatoire (« Câlin, … ») pour la conversation, les commandes de jeu restant libres ; ou `--seuil` du micro plus haut.
**18/12/2026 au soir : PREMIÈRE PARTIE COMPLÈTE À DEUX BRAS, avec la voix (journal de Nicolas ; Câlin gagne).** Le bras 1 (V4) a posé en 5 et en 3, le bras 2 (V5) en 1 ; 3 prises tenues sur 3, aucun « Raté » ; la correction du TypeError est donc validée sur les bras. Case 9 refusée (« trop serré », pièces de Nicolas en 7 et 8, pion de Câlin en 5 ; pas de ligne « Case 9 refusée » dans ce journal : à deux bras le refus ne l'écrit pas, à ajouter) : Nicolas a posé le pion et dit « Voilà, c'est fait », compris comme J. Réglages du bras 2 : CASE 90, PLATEAU 225 / 230, HAUTEUR_ADVERSE 60 (toujours pas remis à 40) ; « bras 1 vu à 444 mm à droite, +5 mm devant, +0,7° » (450 mesurés : cohérent). 2 ronds bleus, 4 verts. La conversation a répondu à tout (dont une question hors sujet, ramenée au jeu) ; « Euh, moi c'est Rikiki » (le poney) a été pris pour le prénom du joueur.
**Décision de Nicolas : mot d'appel « Câlin ».** `voix_morpion.py` : la CONVERSATION ne part que si la phrase contient « Câlin » (variantes de transcription : calin, kalin, caline… `APPEL`), ou dans les 20 s qui suivent une réponse de Câlin (`SUITE`, pour pouvoir lui répondre sans redire son nom) ; sinon la fenêtre écrit « pas de « Câlin » dans la phrase : je ne réponds pas ». Les commandes de jeu (« j'ai joué », « case 5 », « stop », « nouvelle partie ») restent libres. « moi c'est … » ne donne plus le prénom (seulement « je m'appelle … », « mon prénom est … »). Essayé sur un faux joueur seulement.
**Même message, Nicolas : « les réserves de pions sont un peu proches du plateau ».** Ajouté : réglage **`RESERVE_LOIN`** (`reglages.py`, `jouer_morpion.regler_case` ; mm en plus entre un rond de réserve et les cases, 0 à 60, 0 = comme avant ; à deux bras, celui du bras 2 est envoyé au bras 1). Par le calcul (visée vide, marqueurs estimés, CASE 90) : 20 → ≈ 3 ronds par bras, à ≈ 105 mm du centre de la case la plus proche (86 avant) ; 30 et 40 → 2 ronds. Conseillé : 20. Rien essayé sur le bras ; les pions de réserve se posent aux nouveaux ronds, pas de visée à refaire pour ça (A conseillé si un rond n'a jamais été appris).
**18/12/2026 : ligne « Case N refusée » à deux bras** (demande de Nicolas). `morpion_deux_bras.py` écrit une ligne par bras qui refuse (« bras 2 · Case 9 refusée : … », « bras 1 · … » ; le bras 1 renvoie sa raison dans la réponse à « peux »), et Câlin dit « trop loin » au lieu de « trop serré » quand les DEUX bras sont hors de portée. Faux bras seulement (`test_deux_bras.py`). À sa question « et ensuite ? », proposé dans l'ordre : (1) rejouer 2-3 parties à deux bras avec le mot d'appel, RESERVE_LOIN=20 et HAUTEUR_ADVERSE=40, et me copier les lignes « refusée » ; (2) fixer la caméra (potence sur la planche) ; (3) plateau gravé au laser ; (4) MK4S (turbine) pour débloquer adaptateur de la main, socle du cou, tête. Choix attendu.
**18/12/2026, Nicolas : « tu ne peux pas fusionner les 2 programmes en 1 ? »** Fait côté manœuvre, pas côté code : `morpion_deux_bras.bat` (et `_voix`) ouvre TOUT SEUL le programme du bras 1 dans une deuxième fenêtre noire s'il ne tourne pas déjà (`deux_bras.joindre_ou_lancer`, attente de 60 s ; la fenêtre du bras 1 reste ouverte sur son message s'il échoue), et le programme du bras 1 s'arrête quand celui du bras 2 se ferme. Un seul lanceur à cliquer ; `bras1_assistant.bat` reste utilisable à la main. Vraie fusion en un seul programme PAS faite (réglages, visée et bus de chaque bras sont des variables de module : réécriture). Essayé sur Linux avec un faux programme du bras 1 (relié en 3 s ; refus si le programme meurt) ; **l'ouverture de la 2e fenêtre sous Windows n'est PAS essayée**.
**18/12/2026 au soir, premier lancement du lanceur unique chez Nicolas : `AttributeError: module 'deux_bras' has no attribute 'joindre_ou_lancer'`.** Son dossier (`C:\projet robot\git\robothumanoide-main\bras`) a le NOUVEAU `morpion_deux_bras.py` mais l'ANCIEN `deux_bras.py` ; dans `main` le fichier est bon (vérifié). C'est la 2e fois que ce même fichier ne se met pas à jour chez lui (déjà le 12/12, envoyé à la main). Fichier renvoyé à la main. Cause NON établie : sa méthode de mise à jour (zip « robothumanoide-main » recopié ? fichier resté en lecture seule ou ouvert ?) toujours pas dite : demandée. Le lanceur unique n'a donc pas encore été essayé sous Windows.
**18/12/2026 au soir, partie complète au bras 2 SEUL avec la voix (capture + journal ; match nul ; `morpion_bras2_voix`, CASE 90, RESERVE_LOIN 0, HAUTEUR_ADVERSE 60 toujours).** Le `deux_bras.py` envoyé à la main n'a pas servi ici (lanceur à un bras) : lanceur unique toujours pas essayé sous Windows, méthode de mise à jour toujours pas dite. 3 poses du bras sur 3 (cases 6, 8, 1 ; prises tenues, 40 mm), mot d'appel conforme (2 phrases sans « Câlin » ignorées). **Nicolas : « souvent il me dit de jouer alors que j'ai déjà joué »** : cause lue dans le journal (3 fois) : sa main posant le pion déclenche « Quelque chose de grand couvre le plateau », puis, main retirée, Câlin disait « C'est bon, merci ! À toi de jouer » AVANT de lire le coup. Corrigé (`Joueur.surveiller`) : après une main / ombre, plus de phrase, le coup est lu tout de suite (« Plateau dégagé : je lis ton coup » écrit seulement). **« La retranscription micro + voix est assez longue »** : rien accéléré, cause pas mesurée ; chaîne : 0,6 s de silence pour finir la phrase, transcription ElevenLabs (durée jamais affichée), Claude 1,7-2,2 s, puis fabrication de la voix. Ajouté : « (transcrit en N s) » sur la ligne « Entendu » pour savoir où part le temps ; à relire dans son prochain journal avant de toucher à quoi que ce soit. Autres retouches (faux joueur seulement) : « Calvin » accepté comme mot d'appel ; « vas-y », « tu peux jouer » SANS partie en cours = Câlin commence (pas « c'est fait » : ses mains peuvent être sur la table) ; consignes : Claude n'annonce plus lui-même la case ni qui commence (il avait dit « je prends le centre » alors que Nicolas commençait). **Case 7 refusée : « pose possible pince à 90° ; pion de réserve prenable à 45°, 60° ; les inclinaisons ne se rejoignent pas »** (premier usage réel de la ligne « refusée ») : case proche du socle du bras 2, ronds de réserve loin (Y ≈ 350) ; à deux bras c'est une case que le bras 1 peut prendre ; rien changé. Vu sur la capture : 2 ronds bleus seulement, 2 pions de Câlin posés hors des ronds à droite (« Calin 14 », « Calin 16 »), d'où « aucun de mes pions vu sur un rond bleu » en case 1.
**18/12/2026 au soir, journal de la fenêtre du BRAS 1 pendant une partie à deux bras (collé par Nicolas, sans commentaire)** : « Le bras 2 est là », puis un coup complet du bras 1 sans erreur : prise tenue (pion vu saisi en X −124, Y 399, largeur lue 25 mm, 14 % de force), pose visée en X −174, Y 316, lâcher à 55 mm, retour au repos. Fenêtre ouverte toute seule par le lanceur unique ou lancée à la main : pas dit (si c'est le lanceur, c'est son premier essai réussi sous Windows). **Nicolas a changé les réglages du bras 1 depuis la référence du 12/12 (visée à 7 mm) : AVANCE 30 → 15, LEVER 15 → 0, ECART 55 → 30** ; aussi HAUTEUR_ADVERSE 40, CASE 90, RESERVE_LOIN 20. Trois réglages changés d'un coup, visée refaite ou non : pas dit ; « la pince est plus bas que prévu (14 mm de la table) » à la prise. Rien de codé. Demandé : pourquoi ces changements, si la visée (A) a été refaite après, où le pion est arrivé par rapport à sa case, et le journal de la fenêtre du bras 2.
**Réponse de Nicolas (18/12/2026 au soir) : la visée du bras 1 est bonne, il l'a REFAITE (touche A) après avoir changé ses réglages** → nouveaux réglages du bras 1 sur le plateau commun, à ne plus toucher sans raison : AVANCE 15, LEVER 0, APPUI 6, ECART 30, VISEE_COTE 1, PRISE_DISTANCE 0, REHAUSSE 20, CASE 90, RESERVE_LOIN 20, HAUTEUR_ADVERSE 40 (« c'est jouable » ; pas de chiffres d'écart). **Décision de Nicolas : le bras 1 recevra une pince à ENGRENAGES (comme la V5 du bras 2, « c'est plus précis ») quand l'imprimante sera revenue.** À prévoir à ce moment : mêmes pièces `pince_v5_*` + `poignet_base_pince_m3`, 3 roulements 623, programmes du bras 1 à passer en pince symétrique (MACHOIRE_FIXE 0, DECALE 0, butées et étalonnage de la V5, largeur, visée à refaire). Toujours pas dit : fenêtre du bras 1 ouverte seule par le lanceur unique ou à la main.
**Confirmé par Nicolas (18/12/2026 au soir) : la fenêtre du bras 1 s'est ouverte TOUTE SEULE** au lancement de `morpion_deux_bras` → le lanceur unique (`deux_bras.joindre_ou_lancer`) est validé sous Windows, avec un coup complet du bras 1 derrière.
**18/12/2026 au soir, capture du morpion à deux bras (voix en marche : « Euh, tu commences » transcrit en 2,4 s) : « Il me faut des pions sur les ronds bleus et verts » alors que 5 pions sont posés À CÔTÉ des ronds** (3 pions « Calin 22 / 23 / 24 » à ≈ 4-5 cm des ronds verts, lecture d'image). Question de Nicolas : faut-il les poser exactement sur les ronds ? Jusque-là oui, à 35 mm près (`morpion.RAYON_RESERVE`). **Passé à 50 mm** (les ronds sont à 110 mm au moins les uns des autres : un pion ne peut pas compter pour deux ronds ; le bras va chercher le pion là où la caméra le voit, pas au centre du rond). Calcul seulement. Pas fait, exprès : prendre n'importe quel pion reconnu n'importe où (faux pions, pièces de Nicolas, pion hors de portée ou gênant un bras). Vu aussi : un pion sur un rond bleu est étiqueté « toi 29 » (sans effet : sur un rond, il compte pour Câlin quelle que soit sa largeur vue) ; 1re durée de transcription relevée : 2,4 s pour 3 mots.
**18/12/2026 au soir, journal de la fenêtre du bras 2, partie à deux bras avec la voix (lanceur unique ; bras 2 : APPUI 0, AVANCE 5, LEVER 8, ECART 40, CASE 90, RESERVE_LOIN 0, HAUTEUR_ADVERSE 60 ; bras 1 : RESERVE_LOIN 20, HAUTEUR_ADVERSE 40 → les deux fichiers ne sont pas accordés).** Le bras 2 a posé 3 pions sur 3 (cases 1, 8, 9 ; prises tenues, 40 mm) ; **le bras 1 n'a posé AUCUN pion : cases 6, 8, 9 refusées, « pose possible pince à 75° / 90° ; pion de réserve prenable à 45° »** (ses pions verts sont tous loin de son socle, les cases de son côté sont près) ; case 7 : « pion prenable à aucune ». Case 6 refusée aussi par le bras 2 (pose à 0-45°, son dernier pion prenable à 75°), case 7 : plus de pion bleu (redemandé deux fois par Câlin, pas remis). Limite de PRINCIPE, visible grâce aux lignes « refusée » : un pion se pose à l'inclinaison de sa prise (15° près), donc chaque bras a besoin d'un rond PRÈS de son socle et d'un rond LOIN. Rien corrigé : mon calcul visée vide ne retrouve pas ses ronds (2 bleus / 4 verts chez lui) ; demandé ses fichiers `bras/correction_point.json`, `correction_point_bras2.json`, `camera/table.json`, `table_bras2.json` et les deux `mes_reglages` pour rejouer le placement des ronds avant de le changer (pistes : ronds choisis pour couvrir ensemble toutes les cases ; ou reprise du pion à une autre inclinaison, comme `point_de_transit`). **Validé sur la vraie caméra : après une main sur le plateau, « Plateau dégagé : je lis ton coup » puis le coup lu, sans « à toi de jouer »** (2 fois). **Durées de transcription ElevenLabs : 1,6 à 3,9 s pour une phrase courte, 19,6 s pour une phrase de 25 mots** ; Claude 1,8-2,2 s. C'est donc la transcription qui est lente ; piste à essayer, pas faite : `--ecoute whisper` (sur le PC, RTX 5070).
**Nicolas : « dire Câlin à chaque phrase, c'est fatigant ».** `voix_morpion.py` : PENDANT une partie, plus besoin du nom (c'est la consigne de Claude qui écarte ce qui ne lui est pas adressé : une phrase de la salle part donc à Claude comme texte) ; hors partie le nom reste demandé, ou 30 s après une réponse de Câlin (20 avant). Essayé sur un faux joueur seulement. Si Câlin se remet à répondre à la salle : revenir au nom obligatoire, ou un réglage.
**18/12/2026 au soir, « vas-y » de Nicolas pour l'essai de la transcription SUR LE PC.** Rappel : Whisper sur le PROCESSEUR avait déjà été jugé trop lent le 11/11 (d'où ElevenLabs) ; le fait nouveau est la carte graphique (RTX 5070). `tete/ecouter.charger_modele` essaie maintenant la carte graphique (faster-whisper, `device='cuda'`, une phrase de silence pour faire sortir l'erreur tout de suite) et retombe seule sur le processeur en écrivant pourquoi. Lanceurs d'essai : **`bras\morpion_bras2_voix_pc.bat`** et **`bras\morpion_deux_bras_voix_pc.bat`** (`--ecoute whisper` + installation, une fois, de `nvidia-cublas-cu12` et `nvidia-cudnn-cu12`, ≈ 1 Go). **RIEN essayé** (ni faster-whisper ni carte graphique dans la session) : compilé seulement ; incertain sous Windows : que les bibliothèques installées par pip soient trouvées (`_dll_nvidia`) et que la RTX 5070 soit acceptée. À lire dans son journal : « Reconnaissance vocale sur la CARTE GRAPHIQUE » ou « sur le PROCESSEUR (… raison) », puis les « transcrit en N s » (ElevenLabs : 1,6 à 3,9 s, 19,6 s pour une longue phrase). Les lanceurs `_voix` habituels sont inchangés (ElevenLabs).
Fichiers reçus de Nicolas le même soir : `correction_point.json` (bras 1, 13 points, côté appris −1,6 à −6°, dont 2 points à la borne de 6°), `correction_point_avant.json`, `correction_point_bras2.json` (14 points, côté −0,6 à −4,4°), `mes_reglages_bras2.txt` (deux fois). **Pas reçus : `camera/table.json`, `camera/table_bras2.json`, `mes_reglages.txt`** (ce dernier connu par le journal) → placement des ronds du bras 1 pas encore rejoué.
**Tables reçues (18/12/2026 au soir)** : bras 1 `table.json` x0 −400, y0 150, 400 × 290, rectangle supposé parfait (pas de `coins`) ; bras 2 `table_bras2.json` x0 +42, y0 150, 400 × 290, coins mesurés (marqueur 2 à (393,8 ; 299,9), 3 à (−1,2 ; 290,0) du marqueur 0) → bras 1 à 442 mm du bras 2. **Placement des ronds rejoué avec ses visées (calcul)** : bras 2 → 2 ronds, (58, 274) prise à 75° et (−13, 360) prise à 45 / 60° : ce sont bien ses deux ronds bleus (prises du journal en (37, 283) et (−23, 354)). Bras 1 → (−58, 274) prise à 75°, (37, 348) à 45 / 60°, (69, 240) à 75 / 90° (3 ronds au calcul, 4 chez lui : écart non expliqué). **Les ronds du bras 1 sont donc déjà variés (près ET loin) : ma lecture « tous ses ronds verts sont loin » était FAUSSE.** Cause la plus probable du bras 1 resté sans jouer (pas vérifiée) : ses pions étaient posés à 4-5 cm des ronds verts (capture), au-delà des 35 mm d'alors → un seul comptait, celui du rond du fond (« prenable à 45° »). Le passage à 50 mm devrait suffire : ne RIEN changer au placement des ronds avant une partie avec un pion sur CHAQUE rond. Inclinaisons de pose par case (calcul, sa visée) : bras 2 : 1 → 45/60, 2 → 45, 3 → aucune, 4 → 75, 5 → 60/75, 6 → 45, 7 → 90, 8 → 75, 9 → 45/60 ; bras 1 : 1 → aucune, 2 → 45, 3 → 45/60, 4 → 45, 5 → 60, 6 → 75, 7 → 45/60, 8 → 75, 9 → 90.
**18/12/2026 au soir, 2e journal de la fenêtre du bras 1 à deux bras (collé sans commentaire ; mêmes réglages : AVANCE 15, LEVER 0, ECART 30…)** : un coup complet sans erreur. Pion pris en (−57, 315) pince à 60° (tenu, 26 mm, 19 % de force), posé en (−174, 316) à 60° (case 3 d'après la position), lâcher en deux temps (46 mm, décalage de 6 mm, 52 mm : une pièce voisine limitait l'ouverture). Le pion pris est à ≈ 41 mm du rond vert calculé en (−58, 274) : il n'aurait pas compté avec l'ancienne règle des 35 mm → **premier usage réel probable de la règle des 50 mm** (pas confirmé : je n'ai pas la fenêtre du bras 2 de cette partie). Pas dit par Nicolas : résultat de la partie, cases refusées, essai ou non du lanceur `_voix_pc`.
**18/12/2026 au soir, journal de la fenêtre du bras 2 : DEUX PARTIES COMPLÈTES À DEUX BRAS avec le lanceur unique et la voix (réglages accordés : HAUTEUR_ADVERSE 40, RESERVE_LOIN 20, CASE 90 des deux côtés ; 2 ronds bleus, 3 verts).** Partie 1, match nul : bras 2 en 1, 8, 6, bras 1 en 3. Partie 2, **Câlin gagne : bras 1 en 5 et 6, bras 2 en 4**. 7 prises tenues sur 7, aucun « Raté », aucune erreur de liaison. **Le bras 1 joue enfin ses cases** (prises à 60° en (−57, 315) et (−64, 311), à 75° en (+60, 249)) : la règle des 50 mm et un pion par rond ont suffi, placement des ronds inchangé. Les refus restants sont tous « aucun de mes pions vu sur un rond » (réserve pas regarnie : 2 ronds bleus seulement, Câlin le redemande à chaque coup) sauf, à la 1re tentative, bras 1 case 4 : pose à 0-45°, seul pion prenable à 90°. Durées de transcription ElevenLabs sur 20 phrases : 1,3 à 4,2 s (souvent 2 à 3) ; lanceur `_voix_pc` pas essayé. Photo du fond refaite 12 fois (« je vois encore 5 objets », « il faut voir les 4 marqueurs ») : toujours pénible, cause pas vue. « Alors je lui manque à cinq » (= je joue en 5, mal transcrit) n'a pas été compris comme un coup.
**Défauts vus dans ce journal, corrigés (faux joueur seulement, consignes PAS essayées avec Claude)** : (1) sans mot d'appel pendant la partie, Câlin a répondu 3 fois à la salle (dont « Pardon, je n'ai pas bien saisi, tu peux répéter ? » à une bribe, et une réponse à une conversation d'enfants une fois la partie finie) → consignes : l'état dit si son nom a été prononcé ; sans son nom il ne répond que si on lui parle clairement ou si ça parle de la partie, et ne demande jamais de répéter ; une réponse donnée en partie sans son nom n'ouvre plus les 30 s de conversation libre d'après-partie. (2) Les refus du bras 1 disaient « rond bleu » : la ligne dit maintenant « rond vert ». Rappel : des enfants parlent près du micro, et avec ElevenLabs leur voix part sur internet → raison de plus d'essayer `_voix_pc`.
**18/12/2026 au soir, choix de Nicolas : « pierre-feuille-ciseaux d'abord » (il ajoute « mais il faudrait l'imprimante » : compris, à confirmer, qu'il pense à l'adaptateur du poignet ou au pouce ; répondu que la main POSÉE SUR LA TABLE suffit, 4 doigts : poing, main ouverte, V).** Écrit : `main/chifoumi.py` + `chifoumi.bat` (PROTOTYPE) : poing, « Pierre… feuille… ciseaux ! », geste tiré au hasard AVANT de regarder, puis lecture de la main du joueur posée à plat sous la caméra de la table, sur le PC seulement (OpenCV : différence avec la photo de la table vide, touche B ; creux entre les doigts : 0 = pierre, 1 = ciseaux, 3-4 = feuille), aucune image envoyée ; si la caméra hésite, touches 1 / 2 / 3 ; score, phrases variées, geste tenu 2,5 s puis main relâchée ; `--essai` (4 faux doigts), `--sans-camera` (coup tapé), `--muet`. Essayé : la partie sur 4 faux doigts (gestes, score, coup pas vu) ; la lecture sur des mains DESSINÉES seulement : 47 sur 54 (les ratés : main petite dans l'image, ou ciseaux pris pour pierre). **Jamais essayé sur une vraie main, une vraie caméra ni la vraie main de Câlin** ; peau claire sur table en bois clair = contraste faible (comme les pions roses) : `SEUIL_DIFF` à ajuster sur ses captures. Avec plusieurs cartes sur le hub, `doigt_servo.Main` prend peut-être la mauvaise carte : `--port`.
**Même message : « peut-on accélérer le mouvement des bras ? »** Constat : tout tourne à 300 pas/s (≈ 26°/s) et accélération 20, valeurs « douces » des premiers essais ; la fiche annonce ≈ 10 fois plus pour un STS3215 (0,222 s / 60° lu sur les fiches, pas mesuré). Ajouté : réglage **`VITESSE`** (`reglages.py`, `jouer_morpion.creer_joueur` → `p.c.reglages['vitesse']`, 150 à 600, 300 par défaut = rien ne change) : morpion seulement (un et deux bras), grands mouvements seulement (ouverture de pince, lâcher, appui inchangés). Compilé et `test_deux_bras.py` relancé ; AUCUN essai de vitesse, même simulé. Conseillé : 400 puis 500, un palier à la fois, même valeur dans les deux fichiers, passe A de contrôle à chaque palier (plus vite = plus d'élan : précision, pion qui glisse, bras qui oscille à l'arrivée, courant du STS3095). Le temps d'un coup tient aussi aux pauses et aux descentes lentes : si 500 ne change pas grand-chose, chronométrer les étapes sur un journal avant d'aller plus loin.
**18/12/2026 au soir, journal d'une partie à deux bras avec `VITESSE = 500` (bras 2 ; collé sans commentaire).** Le réglage est LU (ligne « Réglages ») mais **le bras 2 ne va pas plus vite** : socle 44° en 1,9 s puis 52° en 2,2 s → 90 pas de plus en 0,3 s = 300 pas/s, la vitesse d'origine. Dans `main` le code applique bien le réglage (relu : `creer_joueur` → `p.c.reglages` → `_bouger` → `aller_ensemble`) : cause la plus probable, PAS vérifiée, son `jouer_morpion.py` n'est pas à jour (3e fois qu'un fichier ne suit pas ; méthode de mise à jour toujours pas dite). Ajouté pour trancher : au lancement, chaque bras écrit « Vitesse des grands mouvements : N (réglage VITESSE…) » ; ligne absente = ancien fichier. Partie : bras 1 en 3 (prise tenue), bras 2 en 5 ; **cases 5 (bras 1) et 7 (les deux bras, coup GAGNANT) refusées : « les inclinaisons de prise et de pose ne se rejoignent pas »** (pions restants prenables à 90° / 75° seulement) → Nicolas a dû poser le pion. Limite de principe déjà notée ; il n'y avait sans doute pas un pion sur chaque rond (à confirmer). Piste, pas codée : reprise du pion à une autre inclinaison en cours de coup (comme `point_de_transit` de la visée). « Le pion de la case 3 a disparu : remets-le » après la pose du bras 2 en 5 : cause pas vue (touché, ou caché par le bras ?), demandé. Transcription : 3,1-3,4 s ; « Câlin commence » entendu d'abord « Karen commence ».
**18/12/2026 au soir, « oui fais le remède de fond » (Nicolas) : REPRISE du pion sous un autre angle.** Quand aucun pion ne peut aller directement dans la case (inclinaisons de prise et de pose à plus de 15°), Câlin pose d'abord son pion à un point de TRANSIT (plus près ou plus loin du socle, ±24° de côté au plus ; libre à 90 mm, hors des cases, à 90 mm des marqueurs, dans la vue, pas sur la planche), revient au repos, regarde, le reprend là (pion vu à moins de 60 mm du point) et le pose dans la case. `jouer_morpion.py` : `plan_de_reprise`, `deplacer_pion`, `peut_reprendre`, boucle de `jouer_un_coup` (une seule reprise par coup). À deux bras (`morpion_deux_bras.py`, `bras1_assistant.peux` avec `reprise`) : d'abord le bras qui pose directement, sinon celui qui y arrive par reprise (« … joue en case N, en reprenant son pion »). Par le calcul avec SES fichiers (visées, tables, réglages du soir) : le refus de sa partie est retrouvé mot pour mot (bras 2, case 7 : pose 90°, pion prenable à 75°) et devient jouable (pion (58, 274) → transit (0, 260) → repris et posé à 90°) ; aussi depuis le rond du fond ; cases 2 et 6 du bras 2, case 9 du bras 1. Restent sans solution par le calcul : case 3 pour le bras 2 et case 1 pour le bras 1 (hors de leur côté : c'est l'autre bras qui les joue). **JAMAIS essayé sur les bras ni en simulation du geste complet** (`test_deux_bras.py` passe, mais ses faux joueurs n'ont pas de reprise). À surveiller au premier essai : le pion de transit bien revu par la caméra, le coup qui dure ≈ 2 fois plus longtemps, un pion laissé au transit si la 2e prise échoue (Câlin demande alors de l'aide).
**18/12/2026 au soir, Nicolas : « on ne peut pas délimiter 2 rectangles sur les côtés dans lesquels on met les pions ? ce sera moins pénible que les petits cercles ».** Fait : **rectangles de réserve** (`jouer_morpion.zones_reserve`, `Joueur.zones`, `morpion.dans_zone`, `lire_plateau(zones=…)`) : un rectangle par côté du plateau où il y a des ronds, autour de ces ronds (45 mm de côté, 70 en profondeur), rogné pour rester à 30 mm + RESERVE_LOIN / 2 du plateau, à 60 mm des marqueurs, dans la vue, et à portée de pince aux 4 coins ; tout pion posé DEDANS est à Câlin (la règle des 50 mm autour d'un rond reste vraie en plus). À l'écran : rectangle bleu (bras 2) et vert (bras 1, envoyé par `bonjour`, clé `zones`) ; les anciens ronds ne sont plus que des points (ils restent les points de la visée, touche A). Par le calcul avec SES fichiers : bras 2 → x −33 à 50, y 210 à 380 (83 × 170 mm ; limité à gauche par le bord de la vue) ; bras 1 → x −50 à 75, y 210 à 380 (125 × 170 mm) ; d'un point quelconque de chaque rectangle, 8 ou 9 cases sur 9 sont jouables, directement ou par reprise (la 9e est celle de l'autre bras). Calcul et faux bras seulement (`test_deux_bras.py` passe), RIEN essayé sur la caméra ni sur les bras. Dit à Nicolas : pions espacés de 6 cm au moins (pince ouverte entre deux pions), 2-3 pions dans le bleu, 4 dans le vert ; un pion trop serré contre un autre sera refusé (« gêné par »).
**19/12/2026, Nicolas : « pour les doigts ça fonctionne », et il demande si une modélisation PLUS ARRONDIE serait possible.** Répondu oui, sans toucher à la mécanique validée (charnières, canal du fil, gorge profonde, butées) : bout du doigt en dôme, dos bombé, arêtes des flancs adoucies, pulpe côté paume. Limites dites : les phalanges s'impriment couchées sur le flanc, donc côté plateau un arrondi vrai devient un pan à 45° ; autour des charnières la forme reste presque telle quelle ; nouvelles pièces = nouveaux noms de fichiers et 12 phalanges à réimprimer (imprimante en panne). Rien de dessiné : choix demandé entre « arêtes adoucies seulement » et « vrai doigt arrondi » (bout en dôme + dos bombé), sur un aperçu à lui montrer avant tout STL. Pas dit : quels doigts, si le majeur (23) a passé son `x 20`.
**19/12/2026, choix de Nicolas : « vrai doigt arrondi, montre-moi l'image ».** Fait : une MAQUETTE de forme, aucun STL (`main/apercu_doigt_arrondi.py` → `main/sortie/apercu_doigt_arrondi.png`, doigt actuel et arrondi côte à côte). Principe : on ne fait qu'ENLEVER de la matière aux 3 phalanges validées (recoupe par une enveloppe) : 4 arêtes longues au rayon de 4 mm, l'arc arrêté à 45° sur les flancs (pan incliné : toujours imprimable couché sur le flanc, sans support), bout en dôme (sphère de 7 mm). Charnières, canaux, gorge profonde, tranchée, puits inchangés ; par le calcul : rien d'ajouté, courses inchangées (−3 / 90° aux trois charnières), volumes 4,84 → 4,53, 3,38 → 3,17 et 2,58 → 2,18 cm³. **Pas de « pulpe » en relief**, que j'avais annoncée la veille : ce serait de la matière ajoutée sous les phalanges, là où elles se rejoignent doigt plié ; pas calculé, laissé de côté. Base et bloc des 4 bases : inchangés (leurs angles restent vifs : transition visible au pied du doigt). Attendu : son avis sur l'image, avant de générer les 3 STL (nouveaux noms `*_arrondie`), 12 phalanges à réimprimer.
**19/12/2026, Nicolas sur la maquette du doigt arrondi : « plus ronde, rayon 5 mm ».** Maquette refaite (`R_ARETE = 5.0` dans `main/apercu_doigt_arrondi.py`, même image) : toujours de la matière enlevée seulement, courses inchangées (−3 / 90°), volumes 4,84 → 4,35, 3,38 → 3,05 et 2,58 → 2,13 cm³ ; les canaux (dans l'axe, à ± 1,3 mm) ne sont pas touchés par les arrondis (plat du dos de 4 mm de large conservé). Toujours aucun STL : attendre son accord sur cette image.
**19/12/2026, « oui » de Nicolas sur le doigt arrondi au rayon de 5 mm : les 3 STL sont générés** (`main/generer_doigt_arrondi.py`, PROTOTYPES jamais imprimés) : **`doigt_phalange_1_arrondie.stl`, `doigt_phalange_2_arrondie.stl`, `doigt_phalange_3_arrondie.stl`** (4 de chaque pour la main ; mêmes pièces que tranchée / gorge profonde, matière enlevée seulement ; les anciens fichiers restent, ce sont ceux qui sont montés). Contrôles : une seule pièce, rien d'ajouté, rien d'enlevé dans la bande des canaux (± 1,9 mm), courses identiques (−3 / 90°), pas de surplomb en plus couché sur le flanc. Changement par rapport à l'image validée : le dôme du bout a un petit méplat (Ø 5,8) à 45° sur chaque flanc, sinon la sphère posée sur le plateau faisait un surplomb. Impression : comme les phalanges actuelles (sur le flanc, support sous la languette). Base et `main_bloc_doigts` inchangés. Imprimante toujours en panne.
**Même message, lien de Nicolas : annonce OpenAI « GPT-Live-1.2 avec vidéo en duplex intégral » (18/12/2026 ; lu par une recherche, articles du jour du lancement, RIEN d'essayé)** : un modèle qui écoute, parle et regarde la caméra en même temps, disponible aussi par programme ; prix lu sur un billet non confirmé (≈ 0,07 $ la minute). Avis donné : intéressant pour la CONVERSATION de Câlin (plus de délai de transcription de 2-4 s, il verrait le joueur), pas pour piloter les bras (le jeu et la visée restent chez nous) ; contre : la voix ET l'image des enfants du club partiraient sur internet (accord des parents), coût à la minute, dépendance à la connexion. Rien de codé ni de décidé.
**22/12/2026, Nicolas : « je peux imprimer le socle et le cou ? »** Oui ; avant le 3e socle (cou), plateau redessiné comme il l'avait
demandé le 03/12 : **`socle/sortie/socle_plateau_m3.stl`** (`plateau_m3()` de `socle/generer_socle.py`) : 4 trous M3 en haricot de ±15°
(3,4 mm de large, cercle mesuré Ø 13,6), creux du moyeu Ø 20 pour les têtes M3. Base, palier, entretoise inchangés. Calcul seulement
(vis et têtes Ø 5,7 libres, rien ne touche sur ±90°), jamais imprimé ; tête des vis M3 fournies jamais mesurée. Plan du cou et
`PLANS/08_cou.pdf` nomment le nouveau fichier. Imprimante utilisée (MK4S réparée ?) : pas dite.
**25/12/2026, Nicolas : son imprimante est une Prusa MK4 (PAS une MK4S, corrige les notes du 18/12), et elle REMARCHE** (cause et
réparation du ventilateur d'impression à 0 tr/min : pas dites). Plateau de 250 × 210 × 220 mm d'après la fiche (pas mesuré) : socle,
bâti du cou, crâne « cheval » (156 × 120 × 150) y entrent. Question du même jour sur une buse de 0,6 : gain estimé de 35 à 50 % sur
les grosses pièces (pas mesuré), garder la 0,4 pour phalanges et poulies ; à trancher en comparant les temps dans PrusaSlicer.
**Tête = TABLETTE ? (piste de Nicolas, 28/12/2026, pas décidée)** : une tablette 8 pouces en paysage sur le plateau de tête du cou
(tourner + hocher gardés), visage animé de Câlin affiché par Wi-Fi, webcam UGREEN posée dessus pour le suivi, oreilles MF90 plus
tard (ESP32 au pied du cou). Conseillé : Lenovo Legion Tab Gen 3 8,8" (350 g d'après les fiches, ≈ 460-530 € relevés) si la 3D
saccade sur une tablette d'entrée de gamme (Galaxy Tab A11, 335 g, ≈ 210 €) ; à tester d'abord sur `/borne/apercu-3d`. Modèle
choisi, mesures et poids : pas encore. Câblage d'ensemble proposé (hub alimenté sur la planche, un bloc par usage, un fusible par
carte, une boucle de câble par articulation) : rien de câblé. **Personnage 3D v2 demandé** (« refaire le personnage ») : le
`calin.glb` du club (19 815 triangles, 7 os, une forme clé `bouche`, 9 animations) a les yeux PEINTS (pas de regard qui suit) et
des expressions trop proches ; cahier des charges pour la session Blender du PC : `visage-tablette/CAHIER-CALIN-3D-V2.md` (globes
`oeil.G/D`, 9 formes clés, 12 animations, caméra `camera_tablette`), rendu de la v1 : `visage-tablette/sortie/calin_v1_poses.png`.
**Cahier des charges de Câlin 3D v2 VALIDÉ par Nicolas (28/12/2026)** : à transmettre tel quel à la session Blender de son PC ; fichier attendu `visage-tablette/calin_v2.glb`, planche des poses à lui montrer avant toute mise en ligne sur la borne.
**28/12/2026 : Câlin 3D v2 fabriqué dans la session cloud (PROTOTYPE, pas encore validé par Nicolas)** : `visage-tablette/calin_v2.glb`
(2,8 Mo, 22 729 triangles, sans compression), refait par programme à partir de la v1 du club (`visage-tablette/source/calin_v1.glb`) :
`fabriquer_calin_v2.py` (Blender 5.3 en module Python, `pip install bpy`), `calin_yeux.py` (œil peint découpé, globe texturé derrière
le trou, os `oeil.G` / `oeil.D` au centre du globe), `calin_visage.py` (formes clés bouche_O, bouche_M, sourire, triste, sourcils_haut /
_bas / _triste, naseaux ; sourcils foncés en relief ajoutés à la tête), 12 animations (repos, ecoute, reflexion, parle, joie, rire, etonne,
desole, clin, boude, content_de_lui, dodo ; à 24 images/s comme la v1 ; aucune n'anime `bouche`, que la borne pilote avec la voix),
caméra `camera_tablette`. Planche : `sortie/calin_v2_poses.png` (`planche_calin_v2.js`, three.js comme la tablette). Défauts vus sur la
planche, à juger par Nicolas : regard un peu « endormi » (paupière haute basse), sourire et tristesse discrets vus de face, un liseré
blanc du globe au bord du trou quand l'œil tourne fort. `public/borne/calin.glb` du club N'EST PAS remplacé. Attention si un jour il
l'est : la borne prend la première caméra du fichier (`camera_tablette`, 16/10).
**Câlin 3D v2 VALIDÉ par Nicolas tel quel (28/12/2026, « ça me va comme ça »)**, défauts connus compris (regard un peu endormi,
sourire discret de face, liseré du globe à fond de regard). Toujours pas copié dans `public/borne/calin.glb` du club : à faire
seulement sur sa demande, en vérifiant le cadrage de la borne (elle prendrait la caméra `camera_tablette`, 16/10).
**28/12/2026, Câlin v2 essayé par Nicolas sur son PC (page d'essai privée sur claude.ai, `visage-tablette/essai/index.html`, à côté
d'une copie de `calin_v2.glb`) : « fluide »** ; défaut vu : clignotement blanc sur un œil pendant « réflexion ». Cause : fermées pendant
un clignement, les paupières de la v1 (faites pour l'œil peint) laissaient voir un liseré du nouveau globe. Corrigé :
`calin_yeux.agrandir_paupieres` (×1,10 en largeur, ×1,30 en hauteur, 7 mm plus bas, 2 mm en avant), vérifié sur rendu, pas encore par
Nicolas. La page d'essai sait aussi faire parler Câlin avec un FICHIER SON (MP3 ElevenLabs ou autre) : la bouche suit le volume,
comme sur la borne. La voix ne change rien au visage : n'importe quel modèle ElevenLabs convient (le « v4 » cité par Nicolas : nom
non vérifié). Une page claude.ai ne peut pas appeler ElevenLabs elle-même (réseau bloqué, et la clé doit rester sur le PC).
**28/12/2026, Câlin 3D v2 branché sur la conversation ElevenLabs du PC (demande de Nicolas)** : `tete/lancer_calin_visage.bat`
(`parler.py --visage`, `tete/visage.py`, `visage-tablette/visage.html`). Le PC joue le son et envoie à la page l'état (écoute, réflexion,
parole), l'ouverture de bouche datée à l'heure où le son s'entend, et une mimique de fin (clin, joie, désolé). Essayé en vrai avec la
voix ElevenLabs et Claude, phrases TAPÉES, page dans un navigateur piloté ; connexion de l'écoute ElevenLabs vérifiée, **micro pas
essayé, avis de Nicolas attendu** (synchronisation bouche / son jugée sur les heures du journal seulement). Pas fait : tablette en Wi-Fi
(serveur limité au PC, son sur la tablette), `robot.py` avec le visage, borne du club (inchangée, voix OpenAI).
Deux pièges du PC de Nicolas : **Avast contrôle les connexions sécurisées** → Python refusait ElevenLabs et Claude
(CERTIFICATE_VERIFY_FAILED) ; `parler.py` utilise les certificats de Windows (`truststore`), à faire aussi dans tout nouveau programme
qui n'importe pas `parler` ; et un gros fichier envoyé d'un bloc par le petit serveur web restait coincé à 99 % → envoi par morceaux.
Le `calin_v2.glb` de ses Téléchargements (17 h 58) est l'ANCIEN, d'avant la correction des paupières : prendre celui de `visage-tablette/`.
La voix `eleven_v4` marche phrase par phrase et refuse le mode « en direct » (HTTP 400) : noté dans `calin_donnees/`, plus retenté.
**28/12/2026, Nicolas : « si je m'en sers comme robot d'accueil il me faut une voix en direct ».** Mesuré sur son PC (6 questions, sans
micro, sortie son factice), délai entre la phrase comprise et le 1er son, médiane : `eleven_v4` + Sonnet 3,5 s ; `eleven_v4_turbo` + Sonnet
2,4 s ; **`eleven_v4_turbo` + Haiku 1,7 s** (1,4 à 2,1). S'y ajoutent la fin de phrase (0,5 s de silence) et la transcription. Le mode « en direct »
d'ElevenLabs (texte mot à mot) est refusé par les deux v4, et plus LENT que l'envoi par phrases avec les voix qui l'acceptent (1er son
0,9 à 1,8 s contre ≈ 0,2 à 0,6) : ne plus chercher de ce côté. `lancer_calin_visage.bat` utilise donc `--voix-rapide --ia haiku` (option
`haiku` ajoutée). Voix turbo pas encore jugée par Nicolas. Pour un vrai accueil il manque les infos du club (planning, tarifs : la borne
les a), et la coupure de parole ; la borne du site utilise OpenAI Realtime (≈ 0,5 s d'après son code), avec une autre voix.
**28/12/2026, décision de Nicolas pour l'accueil : « une réponse presque immédiate avec une autre voix »** → on garde la voix de la borne
du site (OpenAI Realtime) et on y met le visage de Câlin v2 (`calin_v2.glb` → `public/borne/calin.glb` du site du club). Essayé en local
sur `/borne/apercu-3d` : états, expressions et cadrage bons (caméra du fichier), aucun code à changer. Mise en ligne : voir l'historique
de `public/borne/calin.glb` sur le site ; pas encore essayé avec la vraie voix sur la tablette. La conversation ElevenLabs du PC
(`lancer_calin_visage.bat`) reste disponible à part. **Même jour, Nicolas confie les fusions GitHub à Claude** (« tu peux gérer les
fusions ») : sans outil GitHub sur ce PC, branche poussée puis fusion en un seul commit et envoi sur `main` avec git.
**28/12/2026, 18 h 37 : Câlin v2 EN LIGNE sur la borne du club** (accord de Nicolas ; fichier servi vérifié). `tete/lancer_calin_accueil.bat`
ouvre la borne en plein écran sur le PC du robot (Edge, profil à part dans `calin_donnees/navigateur_accueil`) : la page s'ouvre ;
connexion, micro et conversation PAS essayés. **Demande de Nicolas : « la parole en direct sur le robot », reliée aux commandes des bras.**
Piste, rien de codé : un outil « geste » de plus dans la session vocale de la borne, seulement sur le PC du robot, transmis à un
programme local qui n'accepte qu'une liste fermée de gestes, un à la fois, avec arrêt immédiat. À décider avec lui : quels gestes, qui commande.
**28/12/2026, choix « A » de Nicolas : les gestes à la voix sont bloqués tant que le club ne les a pas autorisés.** Écrit (PROTOTYPE, 6 servos
simulés seulement, `bras/test_gestes_accueil.py`, bras 1 et bras 2 ; liaison essayée depuis le vrai site vers un bras simulé) :
`bras/gestes_accueil.py` + lanceurs `tete/lancer_calin_accueil_bras1.bat` / `_bras2.bat`. La borne ouverte avec `?robot=1` a un outil
vocal de plus (`src/lib/borne-robot.ts` du site) qui envoie le geste à ce programme, sur le même PC (127.0.0.1:8771). Liste fermée :
repos, coucou (bras en haut, poignet ±30°), montrer devant / gauche / droite DU VISITEUR (45° côté libre, 20° côté de l'autre bras), stop.
Fenêtre noire : A = autoriser 10 min, B = bloquer, ESPACE = arrêt (même borne devant), Q = quitter (bras laissé TENU). UN bras à la fois,
l'autre hors tension. Le navigateur demande UNE FOIS l'accès au réseau local : accepter. Pas essayé : vrais bras, demande dite au
micro. « Stop » à la voix passe par internet et le micro est coupé quand Câlin parle : ne jamais compter dessus seul ; bouton
d'arrêt d'urgence sur le 12 V à prévoir. Suite prévue : morpion et tri à la voix, main (gestes de `piloter_main`), cou.
**Décision de Nicolas (28/12/2026) : il n'y aura plus de borne d'accueil au club, LE ROBOT SERA LA BORNE.** Aujourd'hui
`tete/lancer_calin_visage.bat` (`parler.py`) ne connaît pas le club (consigne : « Tu ne connais ni les tarifs, ni le planning… »),
seul `lancer_calin_accueil.bat` (page `/borne` du site) les connaît. Piste proposée, rien de codé : `parler.py` reste le cerveau
du robot (bras, cou, caméra, morpion) et, pour une question sur le club, appelle la route existante du site `api/borne`
(lecture seule : `chercher_creneaux`, tarifs, sécurité, `bornePromptSysteme`) avec le compte de la borne (identifiants sur le PC,
jamais dans le dépôt) ; le savoir du club reste écrit une seule fois, sur le site. Garder la borne actuelle en service tant que
le robot n'est pas à l'accueil. À reprendre aussi de la borne : laisser un message (`laisser_message`), tableau du jour.
**28/12/2026, yeux de Câlin v2 corrigés (retour de Nicolas sur la page d'essai : « l'œil droit a toujours un clignement dans son
haut gauche, et du marron dans le blanc en bas »).** Causes trouvées sur rendu (three.js, comme la tablette) : (1) la paupière de
la v1 ne descendait pas, elle était ÉCRASÉE vers le haut (échelle de l'os) ; mi-close ou ouverte, la coque, bien plus grosse que
l'œil, ressortait du front en plaque au-dessus de l'œil (déjà là sur la v1, plus petit) ; (2) le bord du trou de l'œil était
jusqu'à 15 mm du globe en bas : on y voyait l'intérieur de la tête. Corrigé (`calin_yeux.py`, `fabriquer_calin_v2.py`) : bord du
trou ramené à 1,5 mm du globe (`JEU_BORD`, deux rangées de peau suivent) ; paupière refaite en coque collée au globe (1 mm),
élargie (`ouverture` 1,4, `BAS_EN_PLUS`), qui TOURNE autour du centre de l'œil (os `paupiere.G/D` déplacé au centre du globe,
axe gauche-droite de l'œil) : toutes les clés d'échelle des animations converties en rotation (`tourner_paupieres` : 135° ouverte,
18° de plus fermée) ; « boude » n'avait aucune clé de paupière (yeux restés fermés) : corrigé. Vérifié sur rendu, pas encore par
Nicolas. Reste vu : une fente très fine sous l'œil FERMÉ (un instant, au clignement).
**28/12/2026, « fais tout » (Nicolas) : le Câlin du robot est branché sur le club** (`tete/club.py`, PROTOTYPE, essayé avec un faux
site seulement : `tete/test_club.py`, 13 essais). Trois outils de Claude dans `parler.py` et `robot.py` : `renseignement_club` (la
question part à la route `api/borne` du site, dont la réponse est dite telle quelle : tarifs, planning, sécurité restent écrits
une seule fois, sur le site), `laisser_message` (après relecture et « oui », route `api/borne/message`), `tableau_du_jour`
(route `api/borne/tableau` ; avec un prénom : cours, moniteur, poney de cet enfant ; sans prénom : les cours seulement, jamais les
enfants ; affiché 25 s sur la page du visage, `visage-tablette/visage.html`). Connexion par le compte de la borne (Firebase,
email + mot de passe, jeton renouvelé seul) : `CALIN_BORNE_EMAIL`, `CALIN_BORNE_MOT_DE_PASSE`, `FIREBASE_WEB_KEY` (clé web publique du
site) dans le fichier des clés du PC ; sans eux, Câlin renvoie vers l'accueil comme avant. La consigne « tu ne connais pas le club »
de `parler.PERSONNALITE` est remplacée au démarrage (`personnalite_avec_club`). Rien à changer côté site. À vérifier par Nicolas :
le compte de la borne existe-t-il avec un mot de passe (et non une connexion Google), et est-il déclaré dans Paramètres → Borne.
**Dit par Nicolas (29/12/2026) : le compte de la borne se connecte par GOOGLE** → inutilisable par `club.py`. Retenu : un compte À PART
pour le robot (adresse + mot de passe, créé par « Créer un compte » du site, adresse confirmée), ajouté à la liste de Paramètres →
Borne d'accueil (elle accepte plusieurs comptes ; `src/lib/borne-acces.ts` du site). Rien à changer côté site. `brancher` dit
maintenant la cause probable d'un refus (Google / mot de passe, ou compte pas déclaré : HTTP 403). Création du compte : pas encore faite.
**29/12/2026, aide aux devoirs pour Ambre et Eliot SEULEMENT, sur la tablette du robot (demande de Nicolas)** : `tete/devoirs.py` +
`lancer_devoirs.bat` (PROTOTYPE ; essayé en tapant avec un faux cerveau, `tete/test_devoirs.py` ; jamais avec la vraie voix, la
caméra ni une tablette). Câlin guide sans donner la réponse (consignes `devoirs.consignes`), modes « comprendre » / « réciter »,
photo du cahier à la demande (`VEUT_MONTRER`), Sonnet avec réflexion « medium » (calculs justes avant la vitesse). Prénoms et
classes dans `calin_donnees/devoirs_enfants.txt` sur le PC, jamais dans le dépôt ; rien de gardé après la séance. Mode tablette de
`visage.py` (`Visage(tablette=True)`, aussi `parler.py --tablette`) : serveur ouvert au Wi-Fi (0.0.0.0), adresse affichée, page
pas ouverte sur le PC, attente de 120 s ; le son reste sur l'enceinte du PC. La tablette charge three.js depuis internet
(jsdelivr). Classes d'Ambre et d'Eliot : pas encore dites. Modèle de tablette : pas encore choisi.
**29/12/2026, Ambre et Eliot sont en CM1** (dit par Nicolas ; à écrire par lui dans `calin_donnees/devoirs_enfants.txt`, pas dans le
dépôt). **Schémas des devoirs sur la tablette** (sa demande) : `tete/schemas.py` (pur, `test_schemas.py`) + outil `montrer_schema` de
`devoirs.py` ; la page du visage (`visage.html`, message `{schema:{titre, svg}}` ou `{schema:null}`) met le schéma à gauche et Câlin
dans le coin en bas à droite. Dessinés par le programme : fraction, opération posée sans résultat, droite graduée, tableau de
numération ; sinon SVG de Claude (type `dessin`), filtré (ni script, ni lien, ni image) et affiché en `<img>`. Rendu vérifié en
capture (Playwright) ; jamais vu avec la vraie IA ni sur une tablette.
**29/12/2026, premier essai réel des devoirs (Ambre, poésie) : « beaucoup trop long à répondre »** avec Sonnet en réflexion « medium »
(et transcription en direct d'ElevenLabs indisponible ce soir-là : handshake expiré, phrase par phrase). Par défaut maintenant :
**Haiku, réflexion « low »** (≈ 1,7 s mesurés le 28/12 avec `eleven_v4_turbo`) ; `--precis` = Sonnet « medium ». La classe est demandée
une fois et notée dans `calin_donnees/devoirs_enfants.txt` (`classe_dite`) ; caméra n° 1 introuvable chez Nicolas → essai du n° 0 ensuite.
Faux cerveau seulement ; vitesse réelle à confirmer par Nicolas.
**30/12/2026, Câlin v2 : yeux « couverts de peau » sur la capture de Nicolas (« ça c'est pas encore parfait »).** Cause trouvée et
reproduite en rendu : la pose de REPOS des os `paupiere.G/D` du fichier restait celle de la v1 (paupière presque fermée) ; three.js
y revient dès que les animations ne pèsent pas 100 % (début d'un fondu, expression rejouée, avant la 1re animation), d'où la peau
marron sur le globe et un croissant blanc en bas. Corrigé sans Blender : `visage-tablette/glb_paupieres.py` recopie dans la pose de
repos la rotation « ouverte » de l'animation `repos` (appelé aussi par `fabriquer_calin_v2.py` après l'export). Vérifié sur rendu :
sans animation, à 30 % et à 50 % de fondu, les yeux restent ouverts. `public/borne/calin.glb` du site a le même défaut : à remplacer
seulement avec l'accord de Nicolas.
**30/12/2026, buste V4 de Câlin (simulation faite par Nicolas avec ChatGPT, `Salut.html`, non versée au dépôt) : avis sur le salut dans
`buste/AVIS_CLAUDE_SALUT_V4.md`.** Mesuré dans la simulation : la paume y est tournée vers le ROBOT (rotation à corriger : −54° depuis le
repos au lieu de 126°), le salut se fait vers l'avant et la flexion fait un battement avant-arrière, la main est sur le bras droit alors
que la vraie main est sur le bras GAUCHE (bras 2). Épaule et socle du bras sur un buste : rien de dessiné.
**30/12/2026, étude de portée du buste V4** (`bras/etude_buste.py`, image `buste/sortie/portee_buste.png` par `buste/apercu_portee_buste.py` ;
calcul seulement, modèle exact du bras, pince V5, pion de 40, cases de 90, buste = boîte 200 × 150). Meilleur montage trouvé : module
socle + bâti d'épaule actuel **RETOURNÉ** sous une barre (course de l'épaule −90° à +30° : bras pendant et salut possibles sans
redessiner le bâti), **épaules à 345 mm de la table, 350 mm l'une de l'autre, au ras de la face avant du buste, bras gauche EN MIROIR
du droit** → 9 cases sur 9, plateau centré à 225 mm devant les épaules, 2 192 cm² saisissables (2 232 aujourd'hui sur la planche).
Bras identiques : le gauche frotte le buste (7 à 8 cases) ; épaules au milieu de la profondeur : le buste gêne (6 cases au mieux) ;
épaules à 250 mm : presque rien. Points NON vérifiés : retourné, le bras PEND sur les 4 vis M3 du moyeu et le servo du socle (les
roulements ne le portent plus de la même façon) ; barre du haut à ≈ 525 mm (179 mm d'empilement sous l'épaule), plus haute que les
400 mm de l'ossature V4 ; trajets entre deux points, tête et stabilité pas calculés.
