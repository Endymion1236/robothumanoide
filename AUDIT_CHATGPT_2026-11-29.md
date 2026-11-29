# Contre-audit ChatGPT — Câlin — 29 novembre 2026

## Objet et périmètre
Synthèse destinée à Claude pour poursuivre le projet avec Nicolas. Revue des commits récents (jusqu'à 1701c64), README, CLAUDE.md, générateurs et rapports géométriques. Calculs indépendants ponctuels ci-dessous. Aucun STL inspecté directement, aucun générateur exécuté, aucune simulation éléments finis ni validation physique indépendante. Les recommandations sont des propositions, pas des décisions de Nicolas. Ne pas modifier les pièces ou les sécurités sans validation. Respecter les règles de mesure de CLAUDE.md.

## P0 — Sécurité électrique et mécanique
- Deux STS3095-C002 (12 V), un par épaule à terme selon la décision du 25/11 ; coudes STS3215. Le nouveau bâti est destiné au deuxième bras selon les notes du 29/11 ; ne pas supposer le premier converti.
- STS3095 : 95 kg·cm au blocage (9,32 N·m), nominal annoncé 22,5 kg·cm, masse mesurée 199 g, courant de blocage annoncé 9,8 A. Deux moteurs seuls pourraient demander 19,6 A au blocage. Bloc 12 V/10 A commandé : insuffisant pour ce scénario. Ne pas tester volontairement au blocage.
- Mesurer courant et tension en mouvement, dimensionner alimentation, distribution, connecteurs et protections par branche. Une alimentation 30 A est une piste, pas une prescription validée. Vérifier les limites des cartes et câbles ; ne pas faire passer tout le courant par une carte non dimensionnée.
- SCS0009 sur alimentation séparée en tension adaptée (6 V cible, 5 V mesuré sur banc), jamais sur le bus 12 V. Vérifier UBEC, polarité et tension avant branchement.
- Arrêt d'urgence physique et retenue mécanique contre la chute des bras ; zone d'essai sans enfants ni public. Limiter couple, vitesse et course ; ne pas relever les seuils pour masquer un coincement.

## P1 — Socle, inclinaison et précision
Mesures du 24/11 : socle -1,4°, épaule +0,4°, coude +0,8°, flexion +1,2°, pince +2,4°. Écarts successifs 1,8°, 0,4°, 0,4°, 1,2°. Priorité épaule et rotation du poignet ; vérifier niveau de référence et répétabilité. Le 27/11, quatre vis M2,5 du moyeu desserrées : erreurs latérales de 4 à 6 cm. Contrôler fixation avant recalibrage. Étudier frein-filet compatible métal/plastique et longueur de vis réelle ; ne pas appliquer de produit incompatible au PETG.
- Socle déjà équipé de deux 6807 espacés axialement ; ne pas ajouter des roulements sans localiser le jeu. Vérifier ajustements et maintien axial.
- Fourches épaule/coude/flexion déjà à double appui sur disques des servos. Rotation du poignet en porte-à-faux : étudier un palier externe seulement après mesure du jeu et bilan de masse.
- Décalage du plan du bras : -53,5 mm ancien, -61,5 mm prévu pour nouvelle épaule non miroir ; +15 % de levier latéral à masse identique. Pour le bras miroir, mesurer et définir le signe dans son propre repère. Ne pas changer globalement la calibration du bras 1.
- Contrôle au niveau à chaque montage du bras 2 ; mesurer flèche à vide et sous charge, distinguer jeu, défaut fixe et déformation élastique.

## P1 — Épaule STS3095 et couple
Sources : epaule/generer_epaule_3095.py, epaule/sortie/verification_epaule_3095.json.
- 61,4 mm entre disques ; plaques 6/7 mm, 4 mm sous tête ; 8 vis par disque. Calcul : vis 9 mm - plastique 4 mm - disque 3,8 mm = dépassement 1,2 mm, marge nominale 1,8 mm sur vide de 3 mm. Vérifier physiquement des deux côtés avant rotation.
- Masse estimée des cinq pièces : 495 g (dont bâti fixe, ne pas tout compter comme masse mobile). Bâti imprimé selon notes du 29/11 ; montage et résistance non validés.
- Rapport annonce jeux >= 1,5 mm sur les contrôles concernés. Vérifier collisions avec câbles, poignet complet, ressort éventuel, vis et table ; ne pas assimiler absence de collision locale à validation globale.
- Couple nominal et blocage ne sont pas interchangeables. Ancienne estimation poignet complet : 18 kg·cm à vide, 32 avec 300 g bras tendu, sans ressort. Recalculer pour les masses et centres de gravité réellement montés. Un objet de 200 g à 45 cm ajoute 9 kg·cm. Le coude STS3215 peut rester limitant. Garder possibilité de compensation par ressort, sans présumer son utilité ni sa raideur.
- Vérifier hauteur réelle de l'axe : nouveau rapport 95 mm au-dessus du pied, ancien modèle logiciel 179 mm au-dessus de la table ; avec plateau 78 mm, 173 mm théoriques si mêmes références. Mesurer avant calibration.
- Coude V1.2 : ±109° localement selon rapport, ±90° logiciel. Ne pas passer à 135° ; toute extension de course nécessite validation mécanique complète et butées réelles.

## P1 — Doigt anthropomorphe
Sources : main/generer_doigt.py, main/sortie/verification_doigt.json, main/sortie/verification_banc_doigt.json, commit 316b0fe.
- Défaut réel : 90° à la main mais environ 45° en tirant le tendon. Nouveau passage du fil bas à 3 mm devant axe, gorge dorsale R4,2, poulie fond Ø9,5. Trois phalanges et poulie à réimprimer.
- Course 18,9 mm, rayon effectif 4,9 mm : angle calculé 221°, cohérent avec 222° annoncé. Couple blocage 2,3 kg·cm : tension idéale 46 N, environ 15 N à un tiers (hypothèse, hors frottement/prétension).
- Incohérence : verification_doigt.json indique encore 16 mm et ancien levier 3,6 mm, rapport du banc 18,9 mm. Régénérer les rapports depuis la version actuelle, vérifier les deux tendons et les configurations de flexion non uniformes.
- Fil tressé 0,28 mm, axes filament 1,75 mm : surveiller abrasion, glissement, fatigue et jeu. Axes métalliques lisses à étudier après essais, pas de changement automatique.
- Valider un seul doigt avant duplication : flexion/extension sans coincement, puis 100 cycles à faible effort, vérifier tension et usure. Ne pas compenser un défaut géométrique en augmentant simplement le seuil de charge.

## P1 — Morpion et boucle visuelle
Tri réel réussi le 26/11 ; morpion encore en fiabilisation. Correctifs du 29/11 simulés seulement : remontée de 4 mm avant ouverture, décalage de 6 mm à droite, reprise d'apprentissage via point connu, gestion des pions hors champ et réserves éloignées des marqueurs (commits ed63d82, f136c45, 1701c64).
- Vérifier physiquement ces correctifs avant d'en ajouter. La pince V4 a une mâchoire fixe à droite, pas d'engrenages ; mesurer la cote effective et vérifier les tapis.
- Mesurer erreur de prise et de dépose séparément. Ne pas multiplier les offsets fixes pour masquer flexion ou jeu. Préférer correction visuelle après dépose, vérification de prise avant transport, nombre de tentatives borné, demande d'aide si échec.
- Pour deux bras : repères et calibrations indépendants, zones interdites, coordination et prévention des collisions ; commencer par mouvements séquentiels.

## Plan d'essais proposé (séances de 1 à 2 h)
1. Sécuriser le socle, vérifier niveau et jeu ; 100 rotations progressives si aucun défaut.
2. Tester les derniers correctifs du morpion : 20 dépôts, noter erreur X/Y et interventions ; objectif proposé <= 5 mm puis trois parties sans assistance mécanique.
3. Réimprimer et tester le doigt, puis endurance 100 cycles.
4. Monter épaule du bras 2 par étapes, contrôler vis, alignement, butées, câbles ; 20 mouvements lents à vide.
5. Si essais précédents satisfaisants, charges progressives 50/100/200 g avec bras retenu et mesures courant/tension/température/flèche. Arrêter en cas de coincement, bruit, déformation ou échauffement anormal.
6. Dimensionner alimentation commune avant coordination des deux bras. Valider arrêt d'urgence et retenue avant autonomie.

## Livrables souhaités pour Claude
Tenir un tableau observation confirmée / hypothèse / correctif / test réel / résultat. Mettre à jour les rapports périmés et la documentation après essais, conserver les calibrations propres à chaque bras. Prioriser la fiabilité du morpion, le doigt unique et l'épaule du bras 2 avant la tête, le buste et la navigation. Aucun changement de code ou de CAO n'est demandé automatiquement par ce document.
