# Câlin V4 — avis sur le salut (30/12/2026)

Avis demandé par Nicolas sur `Calin_pour_Claude.zip` (Salut.png, Angle.png, Cou.png, Salut.html, Avis_Claude.txt), préparé avec ChatGPT.
Méthode : j'ai ouvert `Salut.html` dans un navigateur sans écran, figé la pose du salut (épaule 59°, coude 88°, flexion 18 à 34°, main
ouverte) et relevé les positions dans la scène 3D elle-même (repère de la simulation : x vers la personne, y sur le côté, z vers le haut,
mm). Les chiffres « réels » viennent des mesures et réglages du robot notés dans `CLAUDE.md` et `bras/piloter_bras.py`.

## 1. Ce que les vues et la simulation permettent de conclure

**a) La paume est tournée vers le ROBOT, pas vers la personne.** Dans la simulation, quand on replie les doigts, leurs bouts reculent de
≈ 55 mm vers le buste (x 234 → 180 mm). Les doigts se plient vers la paume : la paume regarde donc le buste, et la personne voit le dos
de la main. Correction simple : au salut, la rotation de la paume doit valoir 180° de plus que maintenant. Partant de la pose de repos
de la simulation (126°), cela donne **54° dans l'autre sens**, au lieu de 126°. Sur le vrai poignet (rotation réglée à ±90°), 54° passe
sans toucher aux butées ; 126° ne passerait pas.

**b) Le geste n'est pas dans le plan supposé.** Dans la simulation, l'épaule, le coude et la flexion du poignet tournent tous autour de
l'axe gauche-droite (comme sur le vrai bras, où ces trois axes sont parallèles). Le bras se lève donc VERS L'AVANT, pas sur le côté :
haut du bras 31° sous l'horizontale vers l'avant, avant-bras penché de 33° vers l'avant, poignet à ≈ 190 mm devant l'axe de l'épaule et
73 mm plus haut. Conséquence : faire varier la flexion de 18 à 34° fait basculer la main **vers la personne et en arrière** (petit
battement d'avant en arrière), pas de gauche à droite comme un « coucou ». Un vrai coucou de côté demande soit le servo du socle monté
pour écarter le bras (axe horizontal vers l'avant), soit un petit va-et-vient de la rotation du poignet (± 15 à 20°).

**c) Le bras qui porte la main.** Sur le vrai robot, la seule main à doigts est sur le **bras 2, qui est le bras GAUCHE** du robot
(décision du 12/12/2026) ; le bras droit (bras 1) porte une pince. La simulation fait saluer le bras DROIT. Il faut soit faire saluer le
bras gauche (geste en miroir), soit une deuxième main.

**d) Collisions visibles dans la pose du salut : aucune.** Doigts à 200-253 mm de l'axe du cou sur le côté, tablette à 105 mm : ≈ 95 mm
de marge, même tête tournée (−12°) ou hochée. Le haut du bras ne touche pas le buste.

**e) Coude à 88°.** Les calculs du projet limitent le coude à 90° : le salut est au bord. Garder 80° donnerait de la marge.

## 2. Ce qui demande des cotes, des masses et les limites des servos

- **L'épaule.** Le vrai bras a ≈ 120° de course à l'épaule, arrêtée par les pièces (bâti) : aujourd'hui de 30° sous l'horizontale à la
  verticale vers le haut. Sur le buste, il faut orienter l'ensemble pour que « bras pendant » (0°) ET salut (59°) tiennent dans ces 120°.
  À dessiner, pas encore fait.
- **Le socle tournant du bras.** La simulation n'en a pas. Sur le buste, son axe devient horizontal : il pourra porter du poids (ce
  qu'il ne fait pas sur la table). Couple à recalculer avec les vraies masses.
- **Longueurs.** Épaule → coude 120 mm et coude → flexion 161 mm : conformes au vrai bras. Mais du poignet à la base des doigts, le vrai
  bras met ≈ 199 mm (fourche 42 + rotation 48,7 + adaptateur et paume 108), contre ≈ 150 mm dans la simulation. La vraie main est aussi
  bien plus épaisse : 54 mm (bosse des servos au dos, poulies et vis des fils côté paume), à habiller.
- **Couples (estimations, masses jamais pesées sur le bras entier).** Salut : coude presque sans effort (avant-bras presque vertical),
  épaule ≈ 5 % du STS3095. « Tendre les bras » : épaule ≈ 15 %, coude ≈ 14 %. À vérifier en lisant la charge pendant l'essai.
- **Câbles.** La main a son propre bus 6 V (carte séparée) : ses fils descendent par la rotation, la flexion, le coude et l'épaule.
  Prévoir une boucle de câble à chaque articulation ; à la rotation, 54° demandent ≈ 25 mm de mou.

## 3. Contrôles avant un essai réel, dans l'ordre

1. Corriger la simulation : salut avec le bras gauche, rotation de la paume de −54° depuis le repos, coude à 80°, puis revoir les vues.
2. Décider l'orientation de l'épaule et du socle sur le buste (dessin), et vérifier par le calcul les collisions sur toute la course.
3. Peser le bras complet avec la main ; recalculer les couples.
4. Servos simulés d'abord (comme pour tous les programmes du projet).
5. Puis sur le vrai bras : butées réglées, force limitée (épaule 40 %), vitesse lente, bras tenu à la main au premier essai, une
   articulation à la fois, ESPACE pour l'arrêt.
6. Dans la pose du salut, l'avant-bras est presque vertical : **ne jamais relâcher les servos dans cette pose** (le bras tomberait vers
   l'avant). Pas d'enfant à portée de main pendant les essais : la main passe à ≈ 25 cm devant le buste.
