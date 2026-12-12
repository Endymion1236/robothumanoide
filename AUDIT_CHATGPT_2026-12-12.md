# Câlin — synthèse pour Claude du 12 décembre 2026

Révision examinée [9a7ccf0](https://github.com/Endymion1236/robothumanoide/commit/9a7ccf0e1c96bd0cbedb992b3612465e74a0cb8b) · [Consignes et journal](CLAUDE.md) · [Suivi des essais](SUIVI_ESSAIS.md)

**Priorité proposée** — Conserver les réglages du bras 2, isoler l'effet du correctif B13, puis comparer deux implantations provisoires avant de fixer les socles. Le choix de l'entraxe reste ouvert.

## 1. Ce que Nicolas a obtenu le 11 décembre

- Bras 2, pince V5, deuxième passe de visée sur 12 points. Écart moyen arrondi de 4 mm, maximum de 7 mm. Sur les deux passes, 24 prises tenues sur 24. Deux points du fond restent à apprendre.
- Réglages de référence à conserver dans une copie avec la visée apprise et la version du programme.

```text
APPUI = 0
AVANCE = 5
LEVER = 8
VISEE_COTE = 1
ECART = 40
```

- Première partie terminée par un match nul. Câlin a posé 3 pions sur 4. Nicolas a effectué la pose en case 2 après un refus pour manque de place. Après la pose en 4, la caméra ne retrouvait plus le pion en 1. Un contact des mâchoires reste à confirmer.
- **Ces résultats précèdent B13.** L'ancien programme remontait encore la pince de 4 mm avant l'ouverture. Vérifier séparément la suppression de cette remontée dans [trier.py](bras/trier.py), à réglages inchangés.

Le desserrage des quatre vis du moyeu est documenté en M8. Le lien entre le sens d'arrivée, le jeu et la dérive à gauche reste à mesurer sur le bras concerné. La précision du bras 2 ne clôt pas ce diagnostic.

## 2. Implantation des deux bras

Calcul reproduit avec [etude_deux_bras.py](bras/etude_deux_bras.py). Depuis le dossier `bras`, lancer `python etude_deux_bras.py 450 500` et lire les lignes Y = 230 mm. Le bras 2 est à gauche, le bras 1 à droite, vus de derrière. X est mesuré depuis le bras 2.

| Entraxe | Centre (X, Y) en mm | Fond | Milieu | Proche | Cases communes |
|---|---|---|---|---|---|
| 450 mm | (225, 230) | 2B1 | BBB | BBB | 7/9 |
| 500 mm | (250, 230) | 221 | 2BB | BBB | 5/9 |

Chaque groupe se lit de gauche à droite. **2** et **1** désignent le seul bras qui atteint la case, **B** indique que les deux l'atteignent.

À 500 mm, la case centrale du fond est accessible au seul bras 2. La description de la colonne centrale dans CLAUDE.md est donc à nuancer. Les deux configurations couvrent les neuf cases collectivement. À Y = 350 mm, toute la rangée du fond est inaccessible dans les deux configurations.

**Essayer 450 mm en premier** pour disposer de deux cases communes supplémentaires. Le calcul vérifie le centre de chaque case et quatre points à 15 mm sur les axes. Il ne garantit ni la trajectoire complète, ni le dégagement des coudes, ni l'accès aux réserves. Si le rapprochement des bras gêne les mouvements, conserver 500 mm comme option.

Avant fixation, demander à Nicolas la distance entre la ligne des axes et le bord avant de la planche. Vérifier la place de la rangée proche à Y = 160 mm, des marqueurs et des réserves. Contrôler aussi le champ de la caméra.

## 3. Points à traiter dans le code

1. **Centre du plateau.** Dans [morpion.py](bras/morpion.py), les paramètres par défaut de `centre_case` et `lire_plateau` capturent `CENTRE` à la définition. Réaffecter ensuite `M.CENTRE` laisse les anciennes valeurs par défaut. Passer explicitement le centre depuis [jouer_morpion.py](bras/jouer_morpion.py) ou le résoudre à chaque appel via `None`. Tester que la case 5 et la lecture du plateau concordent aux trois centres (0, 350), (225, 230) et (250, 230).
2. **Repères et ports.** Convertir les coordonnées communes en coordonnées locales de chaque bras. Dans [servos.py](bras/servos.py), `trouver_port` choisit la première carte compatible. Affecter un port explicite à chaque bras et refuser le démarrage si les ports sont identiques ou ambigus.
3. **Coordination.** La proposition de deux processus permet d'isoler les réglages globaux des pinces V4 et V5. Garder une seule caméra et un seul arbitre. Attendre la confirmation du retour au repos avant d'autoriser l'autre bras. Suspendre la séquence si une réponse manque.
4. **Voisinage.** Rejouer B14 avec les pions en 3 et 5 pour le refus en 2, puis avec un pion en 1 pour la pose en 4. Comparer les images avant et après le retrait de la pince. Distinguer déplacement réel, occultation et défaut de détection avant de modifier les marges.

## 4. Validation proposée

- Refaire la passe de visée avec B13, puis 50 manipulations réparties sur deux sessions avec redémarrage. Consigner version, case, sens d'arrivée, angle, erreur latérale et longitudinale, chute et intervention. Comparer aux 4 mm moyens et 7 mm maximum sur les mêmes points.
- Tester chaque bras seul sur le plateau partagé, puis en alternance. Vérifier les trajets avec l'autre bras au repos et les réserves garnies.
- Viser ensuite dix parties consécutives sans intervention sur les coups du robot, sans déplacement de pion voisin et sans collision. Reporter les résultats dans le suivi avant de déclarer les essais validés.

## Portée de l'audit

Compilation Python du dossier bras réussie. Les 12 contrôles de [test_securites.py](bras/test_securites.py) ont réussi avec le servo simulé et les imports série simulés en l'absence de PySerial. Aucun essai matériel indépendant, contrôle exhaustif des STL ou calcul complet des collisions. Les résultats physiques proviennent du journal de Nicolas.
