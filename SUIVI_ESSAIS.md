# Suivi des essais de Câlin

Un tableau pour ne pas confondre **ce qui est vu sur le vrai robot** et **ce qui n'est qu'une idée ou un calcul**
(demandé par le contre-audit du 29/11/2026, accepté par Nicolas).

Comment le lire :

- **Observation** : ce que Nicolas a vu ou mesuré, avec sa date. C'est un fait.
- **Hypothèse** : la cause supposée. Tant qu'elle n'est pas confirmée par un essai, ce n'est PAS un fait.
- **Correctif** : ce qui a été changé (programme ou pièce).
- **Essai réel** : ce qu'il faut faire sur le vrai robot pour savoir.
- **Résultat** : `à essayer`, `confirmé`, `raté` ou `en partie`, avec la date.

Règle : une ligne reste `à essayer` tant que Nicolas n'a pas dit ce qu'il a vu. On n'empile pas un nouveau correctif sur une
ligne `à essayer` du même sujet.

## Morpion et visée

| N° | Observation | Hypothèse | Correctif | Essai réel | Résultat |
|---|---|---|---|---|---|
| M1 | 29/11 : apprentissage (A) arrêté, « plus d'objet sur la table » après une pose à gauche | Rond bleu extérieur posé sur un marqueur : la caméra n'y voit pas le pion | Reprise à l'aveugle : le bras retourne prendre le pion là où il l'a posé et continue | Refaire A | **Confirmé** le 29/11 (journal : point 5 repris, point 6 enchaîné) |
| M2 | 29/11 (capture) : les 2 ronds bleus extérieurs sont sur les marqueurs du bas | La distance des ronds est recalculée d'après la visée apprise et s'est raccourcie | Rond à 9 cm au moins d'un marqueur, dans la vue de la caméra, à 11 cm d'un autre rond | Regarder l'écran au lancement : 4 ronds à côté des marqueurs | à essayer |
| M3 | 29/11 : apprentissage arrêté, « les 3 points restants ne sont pas atteignables d'ici » | Pince à la verticale, points du fond à 60° : plus de 15° d'écart | Passage par un point déjà appris (« relais ») | Refaire A jusqu'au bout : 13 points visités | **Confirmé** le 30/11 (13 points appris, plus d'arrêt) |
| M4 | 29/11 : pions posés 20 à 35 mm à GAUCHE ; « il s'écarte, rebascule un peu à gauche et repose le pion vers la gauche ». Socle sans jeu | Le bras appuyé sur le pion se détend de côté quand la pince s'ouvre | Appui relâché de 4 mm avant d'ouvrir | 20 poses, noter « Visé → arrivé » | en partie, 30/11 : lignes « Appui relâché » et « Pince décalée » présentes. 1re passe : 18 mm en moyenne, surtout « plus près » (15 à 26 mm) ; 2e passe après apprentissage : 8, 7, 7 et 1 mm, écarts de côté de 2 à 6 mm → le pion n'est plus repoussé à gauche sur ces 4 poses. À confirmer sur les 13 points |
| M5 | 29/11 (journal) : aucune ligne « Pince décalée de 6 mm » après un appui | La garde de table refusait ce décalage sans le dire | Garde ignorée pour ce mouvement (la pince ne fait que monter) | La ligne « Pince décalée de 6 mm vers la droite » apparaît à chaque pose | à essayer |
| M6 | 29/11 : « case trop entourée » alors qu'elle était libre | Les 2 pions de réserve du même côté se gênaient (9 cm d'écart) | Ronds écartés, message séparé « je n'arrive pas à attraper mon pion » | Une partie complète | à essayer |
| M7 | 28/11 : pion de la case 7 posé 2 cm trop près | Inconnue | Aucun | À revoir après M4 | ouvert |
| M8 | 27/11 : tous les objets posés 4 à 6 cm de côté, d'un coup | Jeu du socle : 4 vis M2,5 du moyeu desserrées | Vis resserrées par Nicolas | — | **Confirmé** le 27/11 |
| M9 | 27/11 : la mâchoire de droite accroche, pions poussés | Pince V4 : mâchoire FIXE à droite, à 32 mm de l'axe | Visée de prise et de pose décalées (`MACHOIRE_FIXE = 32`) | — | **Confirmé** (photo et mesure de Nicolas, 27/11) |
| M10 | 30/11 : 2e apprentissage arrêté après 4 points, « les 10 points restants ne sont pas atteignables d'ici » | Avec 15° d'écart pile, seule la pose surélevée était essayée, et elle ne passait pas | La pose à l'inclinaison de la prise est essayée d'abord, partout | Refaire A : 13 points | **Confirmé** le 30/11 (13 points d'une traite) |
| M11 | 30/11, 13 poses : après un mouvement du socle vers la GAUCHE, le pion arrive 1,6 à 8° trop à gauche (10 à 50 mm ; 53 mm d'écart sur le rond extérieur gauche) ; après un mouvement vers la DROITE, 0,4 à 1,3° seulement (une exception). Le 29/11 : « le socle bouge gauche droite mais ça résiste » | Jeu en rotation du socle (vis du moyeu, trous ovalisés ou jeu du servo), le bras s'arrêtant d'un côté ou de l'autre du jeu selon le sens d'arrivée | Le socle dépasse de 6° à gauche puis revient : il arrive toujours par le même côté (`RATTRAPAGE_SOCLE`) | Refaire A : comparer les écarts de côté gauche / droite. Et mesurer le jeu : courant branché, combien de mm la pince bouge-t-elle de côté à la main ? | à essayer |
| M12 | 30/11, socle réparé et recentré : 3 points appris à 10 mm, puis 3 prises ratées ; capture et Nicolas : « elle prend le pion avec le haut des mâchoires, donc au bout d'un moment ça sort » | La pince s'arrête trop court. L'apprentissage ne peut pas le voir : un pion tenu au bout des mâchoires est aussi posé depuis le bout, il arrive pile | Réglage `AVANCE` dans `mes_reglages.txt` (mm plus loin, prise et pose) | AVANCE = 10 puis 15 : le pion doit être tenu au milieu des tapis | à essayer |
| M13 | 30/11 : AVANCE = 10 n'arrange rien, « je pense que la mâchoire touche la table, donc il ne peut plus avancer » | Depuis que le socle est tenu à plat, le bout des mâchoires arrive plus bas qu'avant et frotte la table : le bras ne finit pas son geste | Réglage `LEVER` dans `mes_reglages.txt` (mm plus haut, prise et pose) | D'abord vérifier : feuille de papier glissée sous les mâchoires, pince descendue. Puis LEVER = 5, puis 8, AVANCE remis à 0 | raté tel quel, 30/11 : avec LEVER = 10 ET AVANCE = 10 ensemble, 4 poses sur 7 à 10 mm ou moins (pince à 60°), mais les 3 poses du côté droit, pince à 45°, arrivent 20 à 31 mm à gauche et le pion est pris « de plus en plus en bout », puis tombe. Lecture : 10 mm de plus en hauteur ne laissent aux mâchoires que le haut du pion de 40 mm, surtout pince à 45°. Test de la feuille pas fait. À reprendre avec LEVER = 0, AVANCE = 10 |
| M14 | 30/11 : avec LEVER = 20 (plafonné à 15 par le programme) et AVANCE = 30, « ça paraît pas mal » (Nicolas) | Le modèle de la pince V4 dans le programme serait faux d'environ 15 mm en hauteur et 30 mm en distance ; ma lecture « LEVER 3 au plus » était fausse | Aucun de plus | Passe complète de A avec ces valeurs, puis une partie ; noter la ligne « Visée apprise… » | **Confirmé** le 30/11 : passe de 12 points sans chute, écart moyen 14 mm, pion tenu partout (LEVER 15, AVANCE 30) |
| M15 | 30/11, même passe : les écarts restants sont de CÔTÉ et réguliers : 12 à 24 mm à gauche sur les points de droite, 5 à 13 au centre, 0 à 10 à gauche | Écart d'angle régulier du bras (zéro du socle réglé à l'œil, géométrie), que l'apprentissage ignore depuis le 27/11 | Réglage `VISEE_COTE` dans `mes_reglages.txt` : à 1, la touche A apprend aussi le côté (6° au plus par point) | VISEE_COTE = 1, deux passes de A : la 2e doit tomber sous 10 mm partout | à essayer |
| M16 | 30/11 : arrêt « l'objet est hors de portée » quand le pion vient d'être posé sur une case du fond (Y 428) | Avec AVANCE = 30, la pince ne peut plus REPRENDRE un pion sur la rangée du fond (elle peut l'y poser) | Aucun : en partie Câlin ne reprend jamais un pion sur le plateau | Remettre le pion au milieu puis A : il reprend où il en était | connu, sans gravité |
| M17 | 30/11, première partie : arrêt sur « Erreur (HorsDePortee : coude à −91° … 286 mm du socle) », coup de Câlin en case 7 | Défaut du programme : l'angle du socle de la pose était recalculé sans la levée de 13 mm ; sur la rangée proche ce second calcul sortait de la course du coude | Angle repris de la pose déjà calculée ; et toute erreur de portée en partie devient une demande d'aide au lieu d'un arrêt | Rejouer : Câlin doit poser en 7, 8 et 9 | **Confirmé** le 30/11 : partie complète, Câlin a posé en 7 et en 9 |
| M18 | 30/11 : PREMIÈRE PARTIE COMPLÈTE (match nul). « Il ouvre un peu trop grand sa mâchoire, il déplace un peu les pièces des cases voisines » | Défaut du programme : le contrôle des voisins au lâcher ne vérifiait rien (une seule position donnée à un calcul qui parcourt des segments) → ouverture toujours maximale ; et il supposait une pince symétrique | Contrôle réparé, pince à mâchoire fixe prise en compte ; ouverture de 12 à 50 mm de plus que le pion selon les voisins | Une partie : les pièces voisines ne bougent plus au lâcher | en partie, 30/11 (2 parties) : l'ouverture s'adapte bien (79-81 mm seul, 69, 45 et 42 mm près d'une pièce) et les poses en 6 et 9 près d'une pièce réussissent ; mais en case 4, sans rien à gauche, ouverture de 42 mm et « Raté » : voir M22 |
| M19 | 30/11 : « il ne prend pas en compte que mes pièces sont plus hautes que les siennes » | Toutes les pièces du plateau étaient comptées à la hauteur des pions de Câlin (40 mm) | Réglage `HAUTEUR_ADVERSE` (60 mm par défaut ; **mesuré par Nicolas le 30/11 : ses pièces font 60 mm**) : le bras passe au-dessus des pièces de Nicolas | Mesurer la plus haute pièce de Nicolas et l'écrire dans mes_reglages.txt ; une partie | à essayer |
| M20 | 30/11, idée de Nicolas : espacer davantage les cases | — | Aucun pour l'instant : la rangée du fond est déjà en limite de portée, on ne peut élargir que de côté | Voir d'abord l'effet de M18 ; si besoin, envoyer `correction_point.json` pour calculer des colonnes plus larges | en attente |
| M21 | 30/11, 2e partie : un objet trop gros posé sur le plateau n'est pas reconnu ; une fois remplacé, la partie reste bloquée (« Quelque chose de grand couvre le plateau ») alors que Nicolas a joué en 3 | Une pièce trop grosse, ou deux pièces jouées qui se touchent, forment un « trop gros » permanent : le programme attendait qu'il disparaisse | Un « trop gros » qui ne couvre que des cases DÉJÀ jouées ne bloque plus, et ces cases gardent leurs pions ; elles restent des obstacles pour le bras | Rejouer avec deux pièces qui se touchent : le coup suivant doit être lu | à essayer (cas de la capture rejoué par le calcul ; pas sûr que la partie du journal du 30/11 l'avait déjà) |
| M22 | 30/11, 2e partie complète (match nul) : pose en case 4 avec une ouverture de 42 mm alors qu'il n'y a rien à gauche → « Raté ! Mon pion devrait être en case 4 » | Le contrôle comptait la pièce de la case 5, du côté de la mâchoire FIXE, qui ne dépend pas de l'ouverture → ouverture minimale pour rien, pion entraîné à la remontée | Les voisins déjà « touchés » pince fermée ne comptent plus pour choisir l'ouverture | Rejouer : en colonne de gauche, ouverture large (≈ 70 mm) | à essayer (calcul : marge 40 au lieu de 12) |
| M23 | 30/11, 1re partie du journal : après la pose en 7, « le pion de la case 8 a disparu », puis celui de la 7 ; après la pose en 6, ceux des cases 4 et 2 | Inconnue : pièce voisine bousculée par la mâchoire fixe à la descente, ou par le décalage de 6 mm à droite ; ou pièces déplacées à la main en les remettant | Aucun | À la prochaine partie, regarder à quel moment une pièce voisine bouge : à la descente, à l'ouverture, au décalage ou à la remontée | à observer |

Objectif proposé pour M4 : 10 mm d'écart au plus sur 20 poses, puis 3 parties sans aide.
Si M4 rate : essayer `APPUI 6`, puis `APPUI 0`, dans `mes_reglages.txt`, une valeur à la fois.

## Socle

| N° | Observation | Hypothèse | Correctif | Essai réel | Résultat |
|---|---|---|---|---|---|
| S1 | 27/11 : les vis du moyeu (5,3 mm sous tête) se desserrent. **30/11 : il en MANQUAIT, Nicolas en a remis pour revenir à 4** (il en manquait 2 sur 4) | Vis trop courtes (2,8 mm de prise), vibrations : elles finissent par tomber. Avec des vis en moins, le plateau a du jeu en rotation sur le servo → cause probable de M11 | Vis remises par Nicolas | Contrôler les 4 vis avant CHAQUE séance ; à réception du coffret, mesurer la profondeur de filet du palonnier puis passer à des M2,5 plus longues, avec frein-filet sur le métal | provisoire |
| S2 | 24/11 : au niveau, 1,8° d'écart à l'épaule, 1,2° à la rotation du poignet | Ancien berceau à parois basses ; manchon désaxé sur la fourche | Aucun | Remesurer au niveau, deux fois, pour voir si la mesure se répète | ouvert |
| S3 | Jamais mesuré : hauteur réelle de l'axe de l'épaule au-dessus de la table (179 mm par le calcul) | — | — | Mesurer au réglet, bras monté | à mesurer |
| S4 | 30/11 : « quand le bras part en avant, le bâti bouge un petit peu ». Localisé par Nicolas : le socle n'est tenu sur la table que par UN serre-joint, à droite ; **il se décolle à gauche** | Le socle bascule autour du serre-joint quand le bras s'allonge ou va à gauche : cause probable des écarts à gauche (M11) et d'une partie des écarts de distance | Aucun dans le programme | Tenir aussi le côté gauche (2e serre-joint ou vis dans une planche), puis refaire A et comparer gauche / droite | à essayer |
| S5 | 30/11, après la remise des 2 vis : la pince descend 5 à 6 cm à gauche du pion ; socle droit sur la table, bras au repos qui part à gauche | Le plateau s'est replacé d'environ 10° sur le servo | Aucun dans le programme : réétalonner le « en face » (`tester_socle.bat`, commande `e`) | Après l'étalonnage : au repos, le bras est parallèle aux traits bleus ; puis F et A | à essayer |

## Doigt

| N° | Observation | Hypothèse | Correctif | Essai réel | Résultat |
|---|---|---|---|---|---|
| D1 | 29/11 : fils détachés, le doigt plie à 90° à la main mais à 45° en tirant le fil du bas | Le tunnel du fil du bas inversait le bras de levier au-delà de 20° | 3 phalanges et poulie redessinées (18,9 mm de fil, levier 3,1 à 4,7 mm) | Réimprimer ; fils détachés, tirer le fil du bas : le doigt doit se fermer à fond | à essayer |
| D2 | 29/11 : au moteur, 200° de course au lieu de 221 ; « pas assez enroulé ». Appris le 30/11 : le doigt était vissé sur le montant, SANS la console (4 mm trop bas, fils en biais) | Frottement en 5 V, conséquence de D1 ; et montage sans console | Commande `c 50` (seuil réglable) | Après D1 : commande `c` sans réglage | à essayer |
| D3 | — | Usure du fil tressé sur les axes en plastique | — | Après D1 et D2 : 100 allers-retours à faible effort, regarder le fil | à essayer |
| D4 | 30/11 : poulie décalée par rapport au doigt. Mesuré par Nicolas depuis la face de la cloison : milieu du doigt 13,6 mm, milieu du tambour à fils 21,6 mm (15,3 au dessin pour les deux) ; montage conforme ; la poulie ne coiffe pas le disque du palonnier | La sortie du servo dépasse de 5,1 mm de plus que dans le dessin (chaîne de mesures du 25/11 mal interprétée) + creux de la poulie trop juste (1,2 mm) | Poulie : creux agrandi (Ø 18,3). Console : doigt déplacé de 5,1 mm, trous oblongs, réglage ± 3 mm. Banc inchangé | Réimprimer poulie et console ; la poulie doit avaler le disque blanc ; régler la console pour que les fils partent droit ; remesurer cloison → tambour (20,4 attendu) | à essayer |
| D5 | 30/11 : nouvelle poulie imprimée (supports sur le plateau) : elle coiffe bien le palonnier, mais « pas imprimée très proprement » : paquets de plastique sous les rebords des gorges | Défaut de dessin : les gorges à flancs droits avaient un plafond à plat au-dessus du vide | Gorges à toit en pente de 45° ; le chapeau part du fond de la 2e gorge. Plus aucun plafond hors du creux du palonnier (vérifié sur le fichier) | Réimprimer la poulie, mêmes réglages ; gorges propres, fil qui glisse | à essayer |

Un seul doigt validé (D1, D2, D3) avant d'imprimer les quatre autres.

## Épaule STS3095 (deuxième bras)

| N° | Observation | Hypothèse | Correctif | Essai réel | Résultat |
|---|---|---|---|---|---|
| E1 | 28-29/11 : berceau, deux moitiés du bras et bâti imprimés ; bride pas dite | — | — | Montage à blanc, à la main, contrôle au niveau à chaque étape ; photo après l'étape 7 du plan | à essayer |
| E2 | Par le calcul : pointe des vis de 9 mm à 1,2 mm sous le disque, 3 mm de vide | — | — | Vérifier des DEUX côtés, à la main, avant toute rotation | à essayer |
| E3 | Fiches : 9,8 A au blocage par servo | Le bloc de 10 A ne couvre pas un blocage | Limite de couple dans le programme (pas encore écrite) | Mesurer courant et tension en mouvement lent, à vide | à faire avant tout moteur |

## Alimentation et sécurité

| N° | Observation | Hypothèse | Correctif | Essai réel | Résultat |
|---|---|---|---|---|---|
| A1 | 21/11 : creux à 11,4 V avec 5 servos sur le bloc de 5 A | Bloc trop juste | Bloc 12 V 10 A commandé | À réception : 12 V et polarité au multimètre avant de câbler | en attente du colis |
| A2 | 28/11 : 5,10 V mesurés sur la carte de la main | — | — | — | **Confirmé** |
| A3 | Pas d'arrêt d'urgence physique | — | — | À prévoir avant de faire travailler deux bras ensemble | ouvert |
