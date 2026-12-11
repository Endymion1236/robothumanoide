# Cou de Câlin (04/12/2026) — PROTOTYPE, jamais imprimé

Aperçu : `sortie/apercu_cou.png`. **Plan de montage illustré : `sortie/plan_montage_cou.pdf`** (`python plan_montage_cou.py`, copie `PLANS/08_cou.pdf`). Tout est vérifié par le calcul seulement (`python generer_cou.py` → `sortie/verification_cou.json`).

## Le principe : deux étages
1. **Tourner** (« non » de la tête) : le **socle tournant du bras, tel quel** (dossier `socle/`, mêmes fichiers, à imprimer une fois
   de plus : base, palier, entretoise, plateau), avec 2 roulements 6807 et un servo STS3215.
2. **Hocher** (« oui » de la tête) : un servo STS3215 couché dans le **berceau à inserts du coude** (avec sa bride), vissé sur le mur
   d'un petit **bâti** posé sur le plateau du socle. Le corps du servo pend sous l'axe ; une **fourche** courte part vers le haut
   et porte le **plateau de tête**, où se vissera le crâne.

## À imprimer pour l'étage « hocher »
| Fichier | Pièce | Comment | Environ |
|---|---|---|---|
| `sortie/cou_bati.stl` | pied + mur + 4 nervures | posé sur son pied, sans support | 100 g |
| `sortie/cou_fourche_bas.stl` | moitié de fourche côté mur (plaque de 4 mm) | à plat, sans support | 13 g |
| `sortie/cou_fourche_haut.stl` | moitié de fourche côté palonnier (plaque de 7 mm, 2 puits de têtes de vis) | à plat, sans support | 17 g |
| `sortie/cou_plateau_tete.stl` | plaque de 60 × 70 × 6, 2 encoches pour les câbles | à plat, sans support | 18 g |
| `../epaule/sortie/berceau_a_inserts.stl` | le berceau du coude (déjà imprimé plusieurs fois) | comme d'habitude | |
| `../epaule/sortie/bride_berceau.stl` | sa bride | comme d'habitude | |

## Visserie
- Bâti sur le plateau du socle : 4 vis M3 × 12 (dans les 4 inserts du plateau).
- Berceau sur le mur : 4 vis M3 × 10 par-derrière le mur, 4 inserts M3 dans le berceau.
- Fourche sur les deux disques du servo : 8 petites vis M3 de 5,3 mm (celles des sachets des servos, 4 par disque). Les M2,5 du coffret ne prennent PAS dans les disques.
- Les deux moitiés de la fourche entre elles : 2 vis M3 × 30, 2 inserts M3 dans la moitié basse.
- Plateau de tête sur le bout de la fourche : 4 vis M3 × 10 à tête noyée, 4 inserts M3 en bout de fourche (2 par moitié).
- Crâne sur le plateau : 4 inserts M3 dans le plateau, aux coins d'un rectangle de 48 × 58 mm.
- Tous les logements d'insert font Ø 4,0 × 6,5 mm au moins : ils acceptent les deux types d'inserts de Nicolas.

## Ordre de montage (comme le coude du bras 2)
1. Servos numérotés seuls sur la carte : **n° 7 = tourner, n° 8 = hocher**. Butées réglées avant tout montage.
2. Socle tournant monté comme celui d'un bras (`socle/sortie/plan_montage_socle.pdf`), servo n° 7.
3. Inserts posés (berceau, moitié basse, bouts des deux moitiés, plateau de tête).
4. Berceau vissé sur le mur du bâti, par-derrière : **le bout court du socle du berceau en HAUT** (le servo pendra vers le bas).
5. Sur la table : fourche montée sur le servo n° 8 (moitié basse sur le disque libre, moitié haute sur le palonnier, 2 vis M3 × 30).
6. Câble branché, puis servo + fourche glissés dans le berceau, bride posée.
7. Plateau de tête vissé sur le bout de la fourche. Bâti vissé sur le plateau du socle.
8. `bras\tester_cou_tourner.bat` (commande `e` : plateau aligné à la main) puis `bras\tester_cou_hocher.bat`
   (commande `e` : plateau de tête mis bien à plat à la main ; butées à ± 35°).

## Ce que dit le calcul
- De −40 à +40°, la fourche, le plateau et un crâne de 160 × 120 × 150 mm ne touchent ni le bâti, ni le berceau, ni le servo ;
  le plateau incliné passe à 4,3 mm du haut du mur. Butées prévues : ± 35°.
- Dessus du plateau de tête : 72 mm au-dessus de l'axe « hocher », 226 mm au-dessus de la table.
- Tête de 500 g (hypothèse, NON mesurée) penchée de 35° : 4,3 kg·cm, soit 14 % du couple de blocage du STS3215.
- Le milieu de la fourche est sur l'axe de rotation du socle : la tête tourne sur elle-même.

## Pas encore fait
- Aucun programme ne pilote encore le cou (seulement les deux programmes d'essai).
- Le crâne, les yeux, les oreilles : après l'essai du cou (ordre décidé le 27/11/2026).
