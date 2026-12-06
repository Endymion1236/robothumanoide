# Bras taille adulte : calculs et références de moteurs (pour plus tard)

Rien d'acheté, rien de dessiné. Noté le 06/12/2026 à la demande de Nicolas.

## Couple nécessaire (calcul du 06/12/2026, poids ESTIMÉS)

Bras retenu : haut du bras 30 cm, avant-bras 27 cm, poignet → milieu de la pince 12 cm ; haut du bras imprimé 300 g,
avant-bras 250 g, coude STS3095 (200 g), poignet en STS3215, pince 250 g ; bras tendu à l'horizontale.

| Articulation | À vide | Objet de 500 g | Objet de 1 kg |
|---|---|---|---|
| Épaule (lever le bras) | 44 kg·cm (4,3 N·m) | 78 kg·cm (7,7 N·m) | 113 kg·cm (11 N·m) |
| Coude | 15 kg·cm | 34 kg·cm (3,3 N·m) | 54 kg·cm (5,3 N·m) |
| Flexion du poignet | 2 kg·cm | 8 kg·cm | 14 kg·cm |

Règle : un servo ne force pas en continu à plus de la moitié de son couple maximal → choisir 2 fois ces chiffres.
Conclusion : poignet et pince en STS3215, coude en STS3095 (jusqu'à 500 g) ; l'épaule dépasse tout ce que Nicolas a :
STS3095 + réducteur 3:1, ressort de compensation, ou moteur brushless ci-dessous. Une vraie épaule d'humanoïde a DEUX
mouvements porteurs (devant et sur le côté) : deux gros moteurs.

## Moteurs brushless intégrés repérés

| Référence | Couple continu / pointe | Poids | Prix vu | Pour |
|---|---|---|---|---|
| **RobStride 03** (RS03, « ROBSTRIDE03 QDD ») | 20 N·m / 60 N·m, réducteur 9:1 | 880 g | 225-270 $ (Seeed, revendeurs) ; 246 € (OpenELAB) ; **172,86-176,60 € sur une annonce de place de marché vue par Nicolas le 06/12/2026** (17 vendus, boutique notée 4,8) | épaule |
| **RobStride 02** (RS02) | 6 N·m / 17 N·m, réducteur 7,75:1 | 405 g | 145-195 $ | coude |
| MyActuator RMD-X8 V3 (1:6) | 6 N·m nominal | 660 g | ≈ 570 $ avec sa carte | plus cher, même usage que le RS02 |

Fiches : Seeed Studio (RobStride 02 et 03, fiche PDF du 03 : `files.seeedstudio.com/Bazaar/product_pdf/100081690.pdf`),
OpenELAB, RobotShop (MyActuator). Chiffres des revendeurs, NON vérifiés sur un moteur réel.

## À vérifier AVANT d'acheter

- Quelle version donne la fourchette de prix de l'annonce (avec ou sans carte de réglage « debug board », version IP67…),
  frais de port, délai, et que c'est bien un RobStride d'origine.
- **48 V** (24-60 V admis) : alimentation à part, puissante (380 W par RS03) ; jamais sur le 12 V des servos.
- **Bus CAN** (1 Mbit/s) : adaptateur USB-CAN côté PC ; nos programmes (`bras/servos.py`) ne les pilotent pas, pilote ROS 2
  existant (`robstride_ros2`) à adapter.
- Sécurité : 60 N·m en pointe → arrêt d'urgence qui coupe le 48 V, limite de couple et butées dans le programme AVANT tout essai.
- À réception : mesurer le moteur (diamètre, épaisseur, cercle et filetage des trous de la face tournante et du boîtier) avant
  de dessiner l'épaule.
