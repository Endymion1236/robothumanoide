"""Plan de montage illustré du COU de Câlin : une page par étape (PDF + PNG), même présentation que les plans des bras.
Demandé par Nicolas le 11/12/2026. Étage « tourner » = le socle tournant du bras (servo n° 7) ; étage « hocher » = STS3215 n° 8
dans le berceau à inserts du coude, sur le mur du bâti du cou. PROTOTYPE : pièces jamais montées, ordre vérifié par le calcul.
Lancer après generer_cou.py :  python plan_montage_cou.py"""
import sys, os
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); sys.path.insert(0, os.path.join(ICI, '..', 'epaule'))
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import plan_montage_epaule_outils as PM
import generer_cou as C
sys.path.insert(0, os.path.join(ICI, '..', 'socle'))
import plan_montage as PS                     # le plan du socle tournant : ses dessins sont repris ici pour l'étage « tourner »
E, F, S = C.E, C.F, C.S
COUL_SOCLE = {'base': '#c9a35a', 'palier': '#8d6e63', 'entretoise': '#d77fb0', 'roulement': '#8f9ba6', 'plateau': '#7fb069', 'servo': '#3a3a3a'}
PS.C.update(COUL_SOCLE)                        # mêmes dessins que le plan du socle, avec des couleurs qui ne servent à aucune pièce du cou
COUL = {'bati': '#2f9fae', 'berceau': '#5b8bd6', 'bride': '#9b6fd0', 'servo': '#3a3a3a', 'fbas': '#f0a030', 'fhaut': '#e0602a', 'plateau': '#e8c020', 'socle': '#7fb069'}
GRIS, GRIS_SERVO, LAITON, NOIR = PM.GRIS, PM.GRIS_SERVO, PM.LAITON, PM.NOIR
T = lambda m, d: m.translate(d)

# ---------------- Repères (repère du cou : X vers l'avant, Y le long de l'axe « hocher », Z vers le haut) ----------------
YM = -C.Y_MILIEU                                   # face du mur où se pose le berceau : −31,15
Y_DOS = YM - C.EP_MUR                              # dos du mur (là où entrent les 4 vis du berceau)
MUR = [(-bz, bx) for bx, bz in E.TROUS_MUR]        # (X, Z) des 4 vis du berceau
Y_FB = E.Y_FOURCHE - C.Y_MILIEU                    # face extérieure de la moitié basse (côté mur) : −24,15
Y_FH = E.Y_FACE - C.Y_MILIEU                       # face extérieure de la moitié haute (côté palonnier) : +24,15
Y_JOINT = E.Y_FOURCHE + F.plaque_T + F.demi_H - C.Y_MILIEU   # dessus du bloc de la moitié basse (ses 2 inserts)
DISQUE = [(sx * F.trou_d, sz * F.trou_d) for sx in (1, -1) for sz in (1, -1)]     # (X, Z) des 4 vis de chaque disque
ENT = [(-s * C.VIS_ENT_Z, C.X_VIS_ENT) for s in (1, -1)]                           # (X, Z) des 2 vis M3 × 30
BOUT = [(s * C.Z_INSERT_BOUT, y) for y in C.y_inserts_bout() for s in (1, -1)]     # (X, Y) des 4 vis du plateau de tête
Z_BOUT, Z_TETE = C.X_BLOC1, C.X_BLOC1 + C.EP_PLATEAU
Z_PIED = -C.H_AXE                                  # dessus du pied du bâti
_b = C.mesh(C.BRIDE).bounds; Y_COL = float(_b[0][1]); Y_BRIDE = float(_b[1][1])     # dessus des colonnes du berceau / dessus de la bride
COLONNES = [(s * 19.4, -24.9) for s in (1, -1)]    # (X, Z) des 2 vis de la bride (cotes du berceau à inserts, comme au coude)
DZ_SOCLE = -(S.Z_PLATEAU + S.EP_PLATEAU) - C.EP_PIED - C.H_AXE
SOCLE = [(S.BASE.translate((0, 0, DZ_SOCLE)), '#9a9a9a'), (S.PALIER.translate((0, 0, DZ_SOCLE)), '#b0b0b0'), (S.PLATEAU.translate((0, 0, DZ_SOCLE)), COUL['socle'])]

def vis_z(x, y, z_tete, longueur, d=3.0):
    """Vis verticale, tête en haut (en z_tete), tige vers le bas."""
    return C.cyl_z(x, y, z_tete, z_tete + d, d * 1.8, 20) + C.cyl_z(x, y, z_tete - longueur, z_tete, d, 12)
def insert_z(x, y, z, sens=-1):
    z0, z1 = sorted((z, z + sens * 5.7)); return C.cyl_z(x, y, z0, z1, 4.8, 20) - C.cyl_z(x, y, z0 - 0.1, z1 + 0.1, 2.6, 12)
def controle():
    """Les repères du plan tombent bien dans les trous des pièces (sinon le dessin mentirait)."""
    v = lambda a, b: (a ^ b).volume()
    for x, z in MUR: assert v(PM.cy(x, z, Y_DOS - 1, YM + 4, 2.8), C.BATI) < 0.01 and v(PM.cy(x, z, Y_DOS - 1, YM + 4, 2.8), C.BERCEAU) < 0.01, 'vis du berceau'
    for x, z in DISQUE:
        assert v(PM.cy(x, z, Y_FB - 1, Y_FB + 3.9, 2.6), C.F_BAS) < 0.01, 'vis du disque libre'
        assert v(PM.cy(x, z, Y_FH - 6.9, Y_FH + 1, 2.6), C.F_HAUT) < 0.01, 'vis du palonnier'
    for x, z in ENT: assert v(PM.cy(x, z, Y_JOINT - 5, Y_FH + 1, 2.8), C.F_BAS) < 0.01 and v(PM.cy(x, z, Y_JOINT + 1, Y_FH + 1, 2.8), C.F_HAUT) < 0.01, 'vis M3 x 30'
    for x, y in BOUT: assert v(C.cyl_z(x, y, Z_BOUT - 6, Z_TETE + 1, 2.8), C.F_BAS + C.F_HAUT + C.PLATEAU) < 0.01, 'vis du plateau de tête'
    for x, y in C.TROUS_PIED: assert v(C.cyl_z(x, y, Z_PIED - 7, Z_PIED + 1, 2.8), C.BATI) < 0.01, 'vis du pied'
    for x, z in COLONNES: assert v(PM.cy(x, z, Y_COL - 0.5, Y_BRIDE + 1, 2.6), C.BRIDE) < 0.01, 'vis de la bride'
    # le servo avec sa fourche glisse vers le mur (le long de Y) sans rien toucher, berceau déjà vissé
    for dy in (10, 25, 40):
        for m in (C.SERVO, C.F_BAS, C.F_HAUT): assert v(T(m, (0, dy, 0)), C.BATI) < 0.05, 'le servo ne glisse pas dans le berceau'
    # les 4 vis du pied restent accessibles par le dessus, tête montée
    for x, y in C.TROUS_PIED:
        tournevis = C.cyl_z(x, y, Z_PIED + 3, Z_TETE + 40, 6.0)
        for m in (C.BERCEAU, C.BRIDE, C.SERVO, C.F_BAS, C.F_HAUT, C.PLATEAU): assert v(tournevis, m) < 0.05, 'une vis du pied est cachée'
    return 'repères du plan contrôlés sur les pièces'

ETAPES = []
def etape(titre, il_faut, faire, attention=None, leg=()):
    def deco(f): ETAPES.append((titre, il_faut, faire, attention, leg, f)); return f
    return deco

@etape('Les deux servos, un par un', ['2 servos STS3215 (version 12 V)', 'une carte de servos + le 12 V', 'le logiciel FD', 'tester_cou_tourner.bat et tester_cou_hocher.bat'],
       ['12 V coupé : débranche les bras de la carte. Branche UN servo neuf, seul (neuf, il porte le n° 1).',
        'Remets le 12 V. Dans FD : donne-lui le n° 7 (il fera « tourner »). Ferme FD. Coupe le 12 V, colle une étiquette « 7 ».',
        'Même chose avec le deuxième : n° 8 (il fera « hocher »), étiquette « 8 ».',
        'Servo n° 8 seul sur la carte : lance bras\\tester_cou_hocher.bat. Il propose de régler les butées : réponds o. Tape c (centre), puis q.',
        'Coupe le 12 V. Servo n° 7 seul sur la carte : bras\\tester_cou_tourner.bat, butées (o), c (centre), q. Coupe le 12 V.',
        'Ne tourne plus les palonniers à la main jusqu\'à la fin du montage.'],
       'Jamais brancher ni débrancher un servo sous tension. Le cou est en 12 V, comme les bras : pas sur la carte de la main.',
       [(COUL['servo'], 'servo STS3215')])
def e1(fig):
    ax, = PM.panneaux(fig, 1); PM.dessiner(ax, [(C.SERVO, COUL['servo'])], vue=(20, -50), marge=0.9)
    PM.etiquette(ax, (0, 16, 0), 'palonnier : sur la face\nd\'en face, cachée ici\n(côté de la moitié HAUTE)', (170, 60)); PM.etiquette(ax, (0, -19, 0), 'petit cylindre du dessous :\ndisque libre (moitié BASSE)', (-150, 70))

LEG_SOCLE = {k: (COUL_SOCLE[k], n) for k, n in [('base', 'base du socle'), ('palier', 'palier'), ('entretoise', 'entretoise'), ('roulement', 'roulement 6807'), ('plateau', 'plateau du socle'), ('servo', 'servo n° 7')]}

@etape('Socle tournant : ses 8 inserts', ['la base du socle', 'le plateau du socle', '8 inserts M3, fer à 230 °C'],
       ['Base : 4 inserts en haut des 4 poteaux.',
        'Plateau : 4 inserts dans les 4 trous des coins, par la face PLATE (celle sans moyeu), au ras.',
        'Insert bien droit, sans dépasser.'],
       'Les 4 inserts du plateau recevront les vis du pied du bâti du cou (étape 11).', [LEG_SOCLE['base'], LEG_SOCLE['plateau']])
def s1(fig): PS.e2(fig)

@etape('Socle tournant : le servo n° 7 dans la base', ['la base du socle', 'le servo n° 7 (butées réglées, au centre)'],
       ['Le servo se pose DEBOUT dans son logement, palonnier en haut.',
        'Le palonnier va du côté où le mur de la base est plus bas (il déborde un peu du servo).',
        'Le câble sort par la fenêtre carrée, sur le côté. Branche-le AVANT de poser le servo si la prise est dure à atteindre.',
        'Le servo doit être bien à plat au fond.'],
       'Ne tourne pas le palonnier : il doit rester au centre.', [LEG_SOCLE['base'], LEG_SOCLE['servo']])
def s2(fig): PS.e3(fig)

@etape('Socle tournant : les 2 roulements dans le palier', ['le palier', 'tes 2 derniers roulements 6807', 'l\'entretoise'],
       ['Dans le tube du palier, dans cet ordre : un roulement poussé jusqu\'au fond, l\'entretoise, le 2e roulement.',
        'Ils entrent en appuyant à la main, bien à plat.', 'Le 2e roulement arrive au ras du haut du tube.'],
       'Trop serré : un peu de papier de verre dans le tube. Trop lâche : dis-le-moi avant d\'aller plus loin.',
       [LEG_SOCLE['palier'], LEG_SOCLE['roulement'], LEG_SOCLE['entretoise']])
def s3(fig): PS.e4(fig)

@etape('Socle tournant : le palier sur la base', ['la base avec son servo', 'le palier garni', '4 vis M3 × 10'],
       ['Pose le palier sur les 4 poteaux : son tube vient au-dessus du palonnier.', '4 vis M3 × 10 dans les inserts des poteaux, serrées en croix.',
        'Le palier appuie sur le dessus du servo : c\'est lui qui le tient (0,5 mm de serrage).'],
       'Normal qu\'il reste un petit jour sur les poteaux avant de serrer.', [LEG_SOCLE['palier'], LEG_SOCLE['roulement']])
def s4(fig): PS.e5(fig)

@etape('Socle tournant : le plateau', ['le plateau du socle (avec ses 4 inserts)', '4 petites vis M3 du sachet du servo (5,3 mm)', 'un tournevis long, un foret de 3 mm', 'bras\\tester_cou_tourner.bat'],
       ['Regarde le fond du creux du moyeu : les 4 petits trous doivent être nets. Sinon repasse-les au foret de 3 mm, À LA MAIN, plateau hors du socle.',
        'Le palonnier RESTE sur le servo. Descends le moyeu dans les 2 roulements, jusqu\'à ce qu\'il se pose sur le palonnier.',
        'Oriente le plateau : côtés parallèles à ceux de la base (dessin B).',
        '4 vis M3 par le CREUX du moyeu : elles traversent le fond et se vissent dans le palonnier. Serre à tour de rôle.',
        'Tourne le plateau à la main, 12 V coupé : pas de point dur, il ne penche pas. Puis tester_cou_tourner.bat, commande e (plateau aligné à la main, parallèle à la base).'],
       'Si les trous du moyeu ne tombent pas en face de ceux du palonnier : 12 V coupé, tourne le palonnier à la main pour les amener en face, visse, puis fais la commande e. Jamais de vis M2,5 ici : elles ne prennent pas.',
       [LEG_SOCLE['plateau']])
def s5(fig): PS.e6(fig)

@etape('Les 16 inserts', ['le berceau à inserts', 'les 2 moitiés de la fourche', 'le plateau de tête', '16 inserts M3, fer à 230 °C'],
       ['Berceau : 4 inserts dans son socle, par la face PLATE (celle qui ira contre le mur), et 2 en haut des deux colonnes (pour la bride).',
        'Moitié basse de la fourche : 2 inserts sur le dessus de son bloc, et 2 dans le BOUT du bloc.',
        'Moitié haute : 2 inserts dans le BOUT de son bloc.',
        'Plateau de tête : 4 inserts aux 4 coins (ils serviront au crâne). Par le dessus, au ras.',
        'Chaque insert bien droit, au ras de la face.'],
       'Les 4 trous du MILIEU du plateau de tête sont pour des vis (têtes noyées) : pas d\'insert dedans.',
       [(COUL['berceau'], 'berceau'), (COUL['fbas'], 'moitié basse'), (COUL['fhaut'], 'moitié haute'), (COUL['plateau'], 'plateau de tête')])
def e3(fig):
    a1, a2, a3, a4 = PM.panneaux(fig, 4, ['A. Berceau : 4 + 2', 'B. Moitié basse : 2 + 2', 'C. Moitié haute : 2', 'D. Plateau de tête : 4'])
    PM.dessiner(a1, [(C.BERCEAU, COUL['berceau'])] + [(PM.insert(x, z, YM - 14, 1), LAITON) for x, z in MUR] + [(PM.insert(x, z, Y_COL + 14, -1), LAITON) for x, z in COLONNES], vue=(18, -120), marge=0.85)
    for x, z in MUR: PM.guide(a1, (x, YM - 14, z), (x, YM, z))
    for x, z in COLONNES: PM.guide(a1, (x, Y_COL + 14, z), (x, Y_COL, z))
    PM.dessiner(a2, [(C.F_BAS, COUL['fbas'])] + [(PM.insert(x, z, Y_JOINT + 14, -1), LAITON) for x, z in ENT] + [(insert_z(x, y, Z_BOUT + 16), LAITON) for x, y in BOUT[:2]], vue=(22, 40), marge=0.85)
    for x, z in ENT: PM.guide(a2, (x, Y_JOINT + 14, z), (x, Y_JOINT, z))
    for x, y in BOUT[:2]: PM.guide(a2, (x, y, Z_BOUT + 16), (x, y, Z_BOUT))
    PM.dessiner(a3, [(C.F_HAUT, COUL['fhaut'])] + [(insert_z(x, y, Z_BOUT + 16), LAITON) for x, y in BOUT[2:]], vue=(22, -40), marge=0.85)
    for x, y in BOUT[2:]: PM.guide(a3, (x, y, Z_BOUT + 16), (x, y, Z_BOUT))
    PM.dessiner(a4, [(C.PLATEAU, COUL['plateau'])] + [(insert_z(x, y, Z_TETE + 16), LAITON) for x, y in C.TROUS_TETE], vue=(35, -55), marge=0.85)
    for x, y in C.TROUS_TETE: PM.guide(a4, (x, y, Z_TETE + 16), (x, y, Z_TETE))

@etape('Le berceau sur le mur du bâti', ['le bâti du cou', 'le berceau (avec ses inserts)', '4 vis M3 × 10'],
       ['Travaille sur la table, bâti posé sur son pied.',
        'Présente le berceau contre le mur, du côté des nervures courtes : l\'ouverture du berceau vers TOI, le BOUT COURT de son socle en HAUT.',
        'Les 4 vis M3 × 10 entrent PAR-DERRIÈRE le mur et se vissent dans les inserts du berceau.',
        'Serre en croix. Le berceau doit plaquer sur le mur, sans jour.'],
       'Bout court en haut : la partie ronde du berceau (autour de l\'axe) est en haut, le long logement du corps du servo descend vers le pied.',
       [(COUL['bati'], 'bâti du cou'), (COUL['berceau'], 'berceau')])
def e4(fig):
    a1, a2 = PM.panneaux(fig, 2, ['A. De face : le berceau', 'B. De derrière : les 4 vis'])
    PM.dessiner(a1, [(C.BATI, COUL['bati']), (T(C.BERCEAU, (0, 30, 0)), COUL['berceau'])], vue=(22, 35), marge=0.72)
    for x, z in MUR: PM.guide(a1, (x, YM, z), (x, YM + 30, z))
    PM.etiquette(a1, (0, YM + 30, 25), 'bout court\nen HAUT', (110, 50)); PM.etiquette(a1, (20, YM - 3, 20), 'mur', (-120, 40))
    PM.dessiner(a2, [(C.BATI, COUL['bati']), (C.BERCEAU, GRIS)] + [(PM.vis(x, z, Y_DOS - 20, 10, 1), NOIR) for x, z in MUR], vue=(22, -145), marge=0.72)
    for x, z in MUR: PM.guide(a2, (x, Y_DOS - 20, z), (x, Y_DOS, z))
    PM.etiquette(a2, (MUR[0][0], Y_DOS - 22, MUR[0][1]), '4 vis M3 × 10', (90, 60))

@etape('La fourche sur le servo n° 8 (sur la table)', ['le servo n° 8 (au centre)', 'le disque libre de son sachet', 'les 2 moitiés de la fourche', '8 petites vis du sachet du servo (M3 courtes)', '2 vis M3 × 30'],
       ['Enfonce le disque libre sur le petit cylindre du DESSOUS du servo.',
        'Moitié BASSE (plaque mince) sur le disque libre, son bloc tourné vers le servo, le bloc partant du côté OPPOSÉ au grand bout du boîtier. 4 petites vis, en croix.',
        'Moitié HAUTE (plaque épaisse, petit patin rond) sur le palonnier, bien alignée sur la basse. 4 petites vis, en croix.',
        '2 vis M3 × 30 à travers le bloc de la moitié haute : elles se vissent dans les inserts de la moitié basse. Doucement, un peu chacune.'],
       'Il reste 0,4 mm de jour entre les deux blocs avant serrage : il se ferme en serrant. Arrête-toi dès que ça plaque. Les vis du coffret M2,5 ne prennent PAS dans les disques du servo.',
       [(COUL['fbas'], 'moitié basse'), (COUL['fhaut'], 'moitié haute'), (COUL['servo'], 'servo n° 8')])
def e5(fig):
    a1, a2 = PM.panneaux(fig, 2, ['A. Moitié basse, sur le disque libre', 'B. Moitié haute, puis les 2 vis M3 × 30'])
    PM.dessiner(a1, [(C.SERVO, COUL['servo']), (T(C.F_BAS, (0, -18, 0)), COUL['fbas'])] + [(PM.vis(x, z, Y_FB - 36, 5.3, 1), NOIR) for x, z in DISQUE], vue=(20, -125), marge=0.75)
    for x, z in DISQUE: PM.guide(a1, (x, Y_FB - 36, z), (x, Y_FB, z))
    PM.etiquette(a1, (0, Y_FB - 18, 58), 'bloc', (90, 40)); PM.etiquette(a1, (0, 0, -37), 'grand bout\ndu servo', (-110, -30))
    d = 22
    PM.dessiner(a2, [(C.SERVO, GRIS_SERVO), (C.F_BAS, GRIS), (T(C.F_HAUT, (0, d, 0)), COUL['fhaut'])]
                + [(PM.vis(x, z, Y_FH + d + 24, 5.3, -1), NOIR) for x, z in DISQUE] + [(PM.vis(x, z, Y_FH + d + 40, 30, -1), NOIR) for x, z in ENT], vue=(20, 55), marge=0.75)
    for x, z in DISQUE: PM.guide(a2, (x, Y_FH + d + 24, z), (x, Y_FH, z))
    for x, z in ENT: PM.guide(a2, (x, Y_FH + d + 40, z), (x, Y_JOINT, z))
    PM.etiquette(a2, (0, Y_FH + d + 40, C.X_VIS_ENT + 6), '2 vis M3 × 30', (110, 40)); PM.etiquette(a2, (0, Y_FH + d + 24, -8), '4 petites vis', (120, -40))

@etape('Les câbles, le servo dans le berceau, la bride', ['le servo avec sa fourche', '2 câbles de servo', 'la bride du berceau', '2 vis M3 × 10'],
       ['CÂBLES D\'ABORD : branche 2 câbles sur les 2 prises du servo (un vers le servo n° 7, un vers la carte). Après, on ne les atteint plus.',
        'Glisse le servo dans le berceau, vers le mur : le corps du servo en BAS, la fourche vers le HAUT. La moitié basse passe entre le mur et le servo.',
        'Câbles couchés dans la rainure du berceau, sans les pincer. Le servo doit se poser à fond, sans forcer.',
        'Pose la bride sur les deux colonnes : 2 vis M3 × 10. Le servo ne doit plus bouger.'],
       'Côté de la sortie des câbles par rapport à la rainure : pas vérifié sur ce montage. Si un câble force, dis-le-moi avant de serrer la bride.',
       [(COUL['servo'], 'servo n° 8'), (COUL['fbas'], 'fourche'), (COUL['bride'], 'bride')])
def e6(fig):
    a1, a2 = PM.panneaux(fig, 2, ['A. Le servo glisse vers le mur', 'B. La bride'])
    h = (0, 42, 0)
    PM.dessiner(a1, [(C.BATI, GRIS), (C.BERCEAU, GRIS), (T(C.SERVO, h), COUL['servo']), (T(C.F_BAS, h), COUL['fbas']), (T(C.F_HAUT, h), COUL['fhaut'])], vue=(22, 35), marge=0.68)
    for z in (-25, 40): PM.guide(a1, (0, 42, z), (0, 0, z))
    PM.dessiner(a2, [(C.BATI, GRIS), (C.BERCEAU, GRIS), (C.SERVO, GRIS_SERVO), (C.F_BAS, GRIS), (C.F_HAUT, GRIS), (T(C.BRIDE, (0, 22, 0)), COUL['bride'])]
                + [(PM.vis(x, z, Y_BRIDE + 40, 10, -1), NOIR) for x, z in COLONNES], vue=(22, 35), marge=0.68)
    for x, z in COLONNES: PM.guide(a2, (x, Y_BRIDE + 40, z), (x, Y_COL, z))
    PM.etiquette(a2, (0, Y_BRIDE + 22, -25), 'bride', (120, -40))

@etape('Le plateau de tête, puis le cou sur son socle', ['le plateau de tête', '4 vis M3 × 10 (têtes noyées)', 'le socle tournant (étapes 2 à 6)', '4 vis M3 × 12'],
       ['Pose le plateau de tête sur le bout de la fourche, les 2 encoches de part et d\'autre de la fourche. Si les 4 trous du milieu ne tombent pas pile sur les inserts, tourne le plateau d\'un demi-tour.',
        '4 vis M3 × 10 dans les 4 trous du milieu : elles se vissent dans les inserts du bout des deux moitiés. Têtes au ras ou en dessous du plateau.',
        'Pose le bâti sur le plateau du socle : ses 4 trous ne tombent en face des 4 inserts que dans UN seul sens.',
        '4 vis M3 × 12 par le dessus du pied, dans les 4 inserts du plateau du socle. Serre en croix.'],
       'Les 4 inserts des coins du plateau de tête restent libres : ils recevront le crâne.',
       [(COUL['plateau'], 'plateau de tête'), (COUL['bati'], 'bâti du cou'), (COUL['socle'], 'plateau du socle')])
def e7(fig):
    a1, a2 = PM.panneaux(fig, 2, ['A. Le plateau de tête', 'B. Le bâti sur le socle'])
    monte = [(C.BATI, GRIS), (C.BERCEAU, GRIS), (C.BRIDE, GRIS), (C.SERVO, GRIS_SERVO), (C.F_BAS, GRIS), (C.F_HAUT, GRIS)]
    PM.dessiner(a1, monte + [(T(C.PLATEAU, (0, 0, 22)), COUL['plateau'])] + [(vis_z(x, y, Z_TETE + 48, 10), NOIR) for x, y in BOUT], vue=(26, 40), marge=0.62)
    for x, y in BOUT: PM.guide(a1, (x, y, Z_TETE + 48), (x, y, Z_BOUT))
    PM.etiquette(a1, (0, 20, Z_TETE + 50), '4 vis M3 × 10', (120, 20))
    h = 30
    haut = [(T(m, (0, 0, h)), c) for m, c in [(C.BATI, COUL['bati']), (C.BERCEAU, GRIS), (C.BRIDE, GRIS), (C.SERVO, GRIS_SERVO), (C.F_BAS, GRIS), (C.F_HAUT, GRIS), (C.PLATEAU, GRIS)]]
    PM.dessiner(a2, SOCLE + haut + [(vis_z(x, y, Z_PIED + h + 30, 12), NOIR) for x, y in C.TROUS_PIED], vue=(24, 40), marge=0.6)
    for x, y in C.TROUS_PIED: PM.guide(a2, (x, y, Z_PIED + h + 30), (x, y, Z_PIED - C.EP_PIED))
    PM.etiquette(a2, (C.TROUS_PIED[3][0], C.TROUS_PIED[3][1], Z_PIED + h + 34), '4 vis M3 × 12', (110, 40))

@etape('Contrôle à la main, puis les deux essais', ['le cou monté, servos DÉBRANCHÉS', 'ton téléphone (niveau)', 'tester_cou_tourner.bat', 'tester_cou_hocher.bat'],
       ['À la main : penche le plateau de tête vers l\'avant et vers l\'arrière. Aucun point dur, aucun frottement, aucun câble tendu.',
        'Fais tourner le cou à la main sur son socle : les câbles suivent sans tirer.',
        '12 V coupé : branche le n° 8 sur le n° 7, et le n° 7 sur la carte. Les bras restent débranchés.',
        'bras\\tester_cou_tourner.bat : commande e (cou aligné à la main, face à toi), puis g et d.',
        'bras\\tester_cou_hocher.bat : commande e (plateau de tête mis bien à PLAT à la main, au niveau), puis g et d. Butées à ± 35°.'],
       'Rien n\'empêche encore un bras de toucher le cou : pendant ces essais, les deux bras restent HORS TENSION.',
       [(COUL['plateau'], 'plateau de tête'), (COUL['fbas'], 'fourche'), (COUL['bati'], 'bâti du cou')])
def e8(fig):
    a1, a2 = PM.panneaux(fig, 2, ['Tête penchée de 35° vers l\'avant', '35° vers l\'arrière'])
    for ax, a in ((a1, 35), (a2, -35)):
        t = C.tete(a, charge=False)
        PM.dessiner(ax, SOCLE + [(C.BATI, COUL['bati']), (C.BERCEAU, COUL['berceau']), (C.BRIDE, COUL['bride']), (C.SERVO, COUL['servo']),
                                 (t['fourche basse'], COUL['fbas']), (t['fourche haute'], COUL['fhaut']), (t['plateau de tête'], COUL['plateau'])], vue=(10, 88), marge=0.62)

def page_pieces(pdf):
    fig = plt.figure(figsize=(16.5, 11.7)); fig.patch.set_facecolor('white')
    fig.suptitle('Cou de Câlin : les pièces. Chaque pièce garde SA couleur dans tout le plan', fontsize=19, weight='bold', y=0.985)
    for k, (nom, m, c, vue) in enumerate([('Bâti du cou  (cou_bati.stl)', C.BATI, COUL['bati'], (24, 35)),
                                          ('Berceau à inserts  (epaule/sortie/berceau_a_inserts.stl)', C.BERCEAU, COUL['berceau'], (20, 35)),
                                          ('Bride  (epaule/sortie/bride_berceau.stl)', C.BRIDE, COUL['bride'], (24, 35)),
                                          ('Fourche, moitié BASSE  (cou_fourche_bas.stl)', C.F_BAS, COUL['fbas'], (22, 40)),
                                          ('Fourche, moitié HAUTE  (cou_fourche_haut.stl)', C.F_HAUT, COUL['fhaut'], (22, 40)),
                                          ('Plateau de tête  (cou_plateau_tete.stl)', C.PLATEAU, COUL['plateau'], (35, -55))]):
        ax = fig.add_subplot(2, 3, k + 1, projection='3d'); PM.dessiner(ax, [(m, c)], vue=vue, marge=0.78); ax.set_title(f'{nom}  × 1', fontsize=11.5, weight='bold', color=c)
    fig.text(0.03, 0.025, 'En plus : le SOCLE TOURNANT (page suivante) · 2 servos STS3215 12 V (n° 7 tourner, n° 8 hocher) · une carte de servos.\n'
             'Visserie du haut du cou : 16 inserts M3 · 10 vis M3 × 10 (4 berceau, 2 bride, 4 plateau de tête) · 4 vis M3 × 12 (bâti sur le socle) · 2 vis M3 × 30 (fourche) ·\n'
             '8 petites vis M3 des sachets des servos (4 par disque) · le disque libre du sachet.  Impression : tout à plat ou sur le pied, SANS support.\n'
             'PROTOTYPE : ces pièces n\'ont jamais été montées. Dans les étapes : EN COULEUR = ce que tu poses · GRIS = déjà monté · pointillés rouges = où va la vis.', fontsize=12.5)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.92, bottom=0.14, hspace=0.15, wspace=0.02)
    fig.savefig(C.OUT / 'plan_montage_cou_00.png', dpi=90); pdf.savefig(fig); plt.close(fig)

def page_pieces_socle(pdf):
    fig = plt.figure(figsize=(16.5, 11.7)); fig.patch.set_facecolor('white')
    fig.suptitle('Cou de Câlin : les pièces du SOCLE TOURNANT (l\'étage « tourner »), les mêmes que sous un bras', fontsize=19, weight='bold', y=0.985)
    for k, (nom, m, c, q, vue) in enumerate([('Base  (socle/sortie/socle_base.stl)', S.BASE, 'base', '× 1', (28, -60)), ('Palier  (socle_palier.stl)', S.PALIER, 'palier', '× 1', (28, -60)),
                                             ('Plateau, moyeu dessous  (socle_plateau_m3.stl)', S.PLATEAU_M3, 'plateau', '× 1', (-25, -60)), ('Entretoise  (socle_entretoise.stl)', S.ENTRETOISE, 'entretoise', '× 1', (30, -60)),
                                             ('Roulement 6807  (47 × 35 × 6,8)', PS.R1, 'roulement', '× 2', (30, -60)), ('Servo STS3215 n° 7', S.SERVO, 'servo', '× 1', (25, -60))]):
        ax = fig.add_subplot(2, 3, k + 1, projection='3d'); PM.dessiner(ax, [(m, COUL_SOCLE[c])], vue=vue, marge=0.72); ax.set_title(f'{nom}  {q}', fontsize=12.5, weight='bold', color=COUL_SOCLE[c])
    fig.text(0.03, 0.03, 'Visserie du socle : 8 inserts M3 (4 dans la base, 4 dans le plateau) · 4 vis M3 × 10 (palier) · 4 petites vis M3 de 5,3 mm du sachet du servo (plateau sur le palonnier).\n'
             'Ce sont les 4 mêmes pièces que le socle d\'un bras : à imprimer une 3e fois. Les 2 roulements 6807 sont tes 2 derniers.\n'
             'Montage : étapes 2 à 6. Le socle se visse ensuite sur la planche (4 vis à bois, comme ceux des bras) ou se serre sur la table.', fontsize=13)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.92, bottom=0.12, hspace=0.15, wspace=0.02)
    fig.savefig(C.OUT / 'plan_montage_cou_00b.png', dpi=90); pdf.savefig(fig); plt.close(fig)

if __name__ == '__main__':
    print(controle())
    with PdfPages(C.OUT / 'plan_montage_cou.pdf') as pdf:
        page_pieces(pdf); page_pieces_socle(pdf)
        for n, (titre, il_faut, faire, attention, leg, f) in enumerate(ETAPES, 1):
            fig = plt.figure(figsize=(16.5, 11.7)); fig.patch.set_facecolor('white'); f(fig)
            PM.mise_en_page(fig, n, len(ETAPES), titre, il_faut, faire, attention, leg)
            fig.savefig(C.OUT / f'plan_montage_cou_{n:02d}.png', dpi=90); pdf.savefig(fig); plt.close(fig)
    print('ok', len(ETAPES), 'étapes')
