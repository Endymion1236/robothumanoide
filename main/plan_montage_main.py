"""Plan de montage illustré de la MAIN COMPLÈTE (4 doigts, 4 servos SCS0009 debout dans la paume) : une page par étape.
Lancer : python plan_montage_main.py → sortie/plan_montage_main.pdf (+ une image par page)
Pièces : main_cadre, main_bloc_doigts, main_capot, main_adaptateur_poignet (generer_paume.py).
PROTOTYPE : les pièces sont vérifiées par le calcul, imprimées par Nicolas le 11/12/2026, jamais montées."""
import sys, os, math
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
sys.path.insert(0, os.path.join(ICI, '..', 'epaule')); sys.path.insert(0, os.path.join(ICI, '..', 'poignet'))
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import generer_banc_doigt as B, generer_doigt as D, generer_paume as G, plan_montage_epaule_outils as PM
import generer_poignet as P

C = {'cadre': '#7fb069', 'bloc': '#c9a35a', 'capot': '#9b6fd0', 'adapt': '#4a90c2', 'servo': '#3a3a3a', 'pal': '#f2f2f2', 'poulie': '#e0602a',
     'ph': ['#5b8bd6', '#3aa6a6', '#d6a62e'], 'fil': '#d0302a', 'elastique': '#111111', 'insert': PM.LAITON, 'poignet': '#e8a33c'}
GRIS, GS, NOIR = PM.GRIS, PM.GRIS_SERVO, PM.NOIR
T = lambda m, d: m.translate(d)
M = G.Main(G.Y_MAIN, [0, 1, 0, 1], poignet=True)
# MAIN GAUCHE (bras 2 = bras gauche du robot, Nicolas 12/12/2026) : les 4 doigts sont identiques, seuls les noms changent :
# l'index est du côté ÉTROIT du cadre (où viendra le pouce), l'auriculaire du côté large.
NOMS = ['auriculaire', 'annulaire', 'majeur', 'index']
NUMS = [25, 24, 23, 22]                                  # numérotation déjà prévue dans tester_doigt.py (pouce 21)
N = len(M.ys)
CADRE, BLOC, CAPOT, ADAPT = M.cadre(), M.bloc_doigts(), M.capot(), M.adaptateur()
SERVOS = M.servos()
A_POULIE = 180.0                                         # comme le plan d'essai : trou rond du bas à l'opposé de l'arrivée du fil
PALS = [M.vers_main(B.palonnier(), k) for k in range(N)]
POULIES = [M.vers_main(B.POULIE.rotate((0, 0, A_POULIE)), k) for k in range(N)]
ZD0, ZD1 = G.Z_DALLE
DOS, PAUME, PROFIL = (30, 130), (-35, -125), (4, -90)

def doigts(angles=(0, 0, 0), gris=False, seuls=None):
    out = []
    for k, ph in enumerate(M.doigts(list(angles))):
        if seuls is not None and k not in seuls: continue
        out += [(p, GRIS if gris else c) for p, c in zip(ph, C['ph'])]
    return out
def vis_z(x, y, z, L, d=3.0): return D.cyl_z(x, y, z - L, z, d, 12) + D.cyl_z(x, y, z, z + d, d * 1.8, 20)       # tête au-dessus de z
def insert_z(x, y, z): return D.cyl_z(x, y, z, z + 5.7, 4.6, 20)
def pt(k, r, a, h):
    XA, YA = M.axes[k]; t = math.radians(a); return np.array([XA + r * math.cos(t), YA - r * math.sin(t), G.z_h(h)])
def trajet_fil(k):
    a_fente, g, sortie, a_vis = B.ANCRES[0]; h = sum(B.GORGES[g]) / 2; r = B.R_FOND + 0.3; haut = B.H_P3 + 0.4
    arc = [pt(k, r, 90 + 180 * i / 24, h) for i in range(25)]
    af = a_fente + A_POULIE
    return [np.array([G.X_AR, M.ys[k], -D.Z_FIL])] + arc + [pt(k, B.R_FOND - 0.3, af, h), pt(k, B.R_FOND + 0.6, af, h), pt(k, B.R_FOND + 0.6, af, haut), pt(k, B.R_VIS_FIL, a_vis + A_POULIE, haut)]
def fil(k, d=0.9, complet=True):
    yf = M.ys[k]
    q = trajet_fil(k) if complet else [np.array([G.X_AR - 22, yf, -D.Z_FIL]), np.array([G.X_AR, yf, -D.Z_FIL])]
    return [(B.tige(a, b, d), C['fil']) for a, b in zip(q[:-1], q[1:]) if np.linalg.norm(b - a) > 1e-3]
def fils(**kw): return sum((fil(k, **kw) for k in range(N)), [])
X_BOUT = max(float(np.asarray(p.to_mesh().vert_properties)[:, 0].max()) for p in M.doigts([0, 0, 0])[0])
def elastique(k, d=1.0):
    yf = M.ys[k]
    q = [(X_BOUT - 4, yf, D.Z_FIL), (6, yf, D.Z_FIL), (-4, yf, D.R + 0.6), (-D.L_BASE + 1, yf, D.R - 0.6), (D.X_VIS, yf + D.Y_VIS, D.Z_BLOC + 0.6)]
    q = [np.array(p, float) for p in q]
    return [(B.tige(a, b, d), C['elastique']) for a, b in zip(q[:-1], q[1:])]
def elastiques(): return sum((elastique(k) for k in range(N)), [])
VIS_EL = [(D.X_VIS, y + D.Y_VIS, D.Z_BLOC) for y in M.ys]
YP, YM = M.YP - 0.15, M.YM + 0.15
# poignet du bras 2 ramené dans le repère de la main (même calcul que verifier_poignet)
XP = G.X_MUR - G.EP - G.EP_ADAPT - G.COL_L               # face du palonnier de rotation
VERS_MAIN = lambda m: m.translate((XP - P.X_PAL, M.y_axe, G.Z_AXE_POIGNET))
SUPPORT, BARRE, SERVO_ROT = VERS_MAIN(P.SUPPORT), VERS_MAIN(P.BARRE), VERS_MAIN(P.SERVO)
ZA, YA_P = G.Z_AXE_POIGNET, M.y_axe
XJ = XP + G.COL_L + G.EP_ADAPT / 2                       # x des vis des joues dans l'adaptateur
def vis_pal():
    out = []
    for k in range(4):
        a = math.radians(45 + 90 * k); y, z = YA_P + G.CERCLE_PAL / 2 * math.cos(a), ZA + G.CERCLE_PAL / 2 * math.sin(a)
        out.append((y, z))
    return out

ETAPES = []
def etape(titre, il_faut, faire, attention=None, leg=()):
    def deco(f): ETAPES.append((titre, il_faut, faire, attention, leg, f)); return f
    return deco

@etape('Seize inserts', ['le cadre, le bloc des 4 doigts, l\'adaptateur du poignet', '16 inserts M3 LONGS (Ø 4,6 × 5,7)', 'le fer à souder'],
       ['Cadre, le DOS vers toi (la face où s\'ouvrent les 4 logements des servos) : 1 insert dans chacun des 4 trous des coins.',
        'Bloc des doigts : 2 inserts dans chaque FLANC (4 en tout).',
        'Bloc des doigts : 1 insert dans le dessus de CHAQUE talon, à l\'arrière (4 en tout). Ce sont ceux des vis qui pincent les élastiques.',
        'Adaptateur du poignet : 2 inserts dans chacun de ses deux côtés (4 en tout).',
        'Chaque insert bien droit, à fleur. Laisse refroidir sans toucher.'],
       'Les 4 trous du DESSOUS du cadre (côté paume) restent VIDES : ils serviront à la plaque du pouce, plus tard.',
       [(C['cadre'], 'cadre'), (C['bloc'], 'bloc des doigts'), (C['adapt'], 'adaptateur du poignet')])
def e1(fig):
    a1, a2, a3 = PM.panneaux(fig, 3, ['A. Cadre, vu du dos : 4 inserts', 'B. Bloc : 4 sur les flancs, 4 sur les talons', 'C. Adaptateur : 2 de chaque côté'])
    pcs = [(CADRE, C['cadre'])] + [(insert_z(x, y, ZD1 + 9), C['insert']) for x, y in M.coins]
    PM.dessiner(a1, pcs, vue=DOS, marge=0.72)
    for x, y in M.coins: PM.guide(a1, (x, y, ZD1 + 9), (x, y, ZD1))
    pcs = [(BLOC, C['bloc'])] + [(insert_z(x, y, z + 9), C['insert']) for x, y, z in VIS_EL]
    for x, z in G.VIS_BLOC: pcs += [(PM.cy(x, z, YP + 8, YP + 13.7, 4.6, 20), C['insert']), (PM.cy(x, z, YM - 13.7, YM - 8, 4.6, 20), C['insert'])]
    PM.dessiner(a2, pcs, vue=(32, 118), marge=0.78)
    for x, y, z in VIS_EL: PM.guide(a2, (x, y, z + 9), (x, y, z))
    for x, z in G.VIS_BLOC: PM.guide(a2, (x, YP + 8, z), (x, YP, z)); PM.guide(a2, (x, YM - 8, z), (x, YM, z))
    dy = G.ADAPT_DEMI[0]
    pcs = [(ADAPT, C['adapt'])]
    for z in (ZA - 6, ZA + 6): pcs += [(PM.cy(XJ, z, YA_P + dy + 8, YA_P + dy + 13.7, 4.6, 20), C['insert']), (PM.cy(XJ, z, YA_P - dy - 13.7, YA_P - dy - 8, 4.6, 20), C['insert'])]
    PM.dessiner(a3, pcs, vue=(25, 60), marge=0.75)
    for z in (ZA - 6, ZA + 6): PM.guide(a3, (XJ, YA_P + dy + 8, z), (XJ, YA_P + dy, z)); PM.guide(a3, (XJ, YA_P - dy - 8, z), (XJ, YA_P - dy, z))

@etape('Les 4 doigts sur le bloc, leur fil et leur élastique', ['12 phalanges : 4 n° 1 « tranchée », 4 n° 2 et 4 n° 3 « gorge profonde »', '12 axes en filament, comme sur le banc',
        '4 fils (tresse de pêche) de 30 cm', '4 élastiques de 1 mm de 15 cm', '4 vis M3 × 8 et 4 rondelles M3'],
       ['Un doigt à la fois, exactement comme le doigt d\'essai qui a fait ses 100 cycles.',
        'Monte les 3 phalanges sur leur base du bloc avec leurs axes. Le doigt doit plier librement.',
        'Fil : nœud au bout du doigt, par les trous du BAS des 3 phalanges et de la base. Il ressort derrière le talon. Laisse 15 cm.',
        'Élastique : nœud au bout du doigt, par le dessus des phalanges, PAR-DESSUS le pont, dans la rainure, jusqu\'au talon.',
        'Doigt bien droit : tends l\'élastique de 3 mm seulement, sous la rondelle, serre la vis M3 × 8. Plie à fond, lâche : il revient seul.'],
       'Repère chaque fil avec un bout de ruban : I, M, A, O (index, majeur, annulaire, auriculaire). Ils se ressemblent tous une fois sous la paume.',
       [(C['bloc'], 'bloc des doigts'), (C['ph'][0], 'phalanges'), (C['fil'], 'fil (il plie)'), (C['elastique'], 'élastique (il rouvre)')])
def e2(fig):
    a1, a2 = PM.panneaux(fig, 2, ['A. Un doigt à la fois (ici l\'auriculaire)', 'B. Les 4 doigts : fil dessous, élastique dessus'])
    pcs = [(BLOC, C['bloc'])] + [(T(p, (14 * (j + 1), 0, 0)), c) for j, (p, c) in enumerate(doigts(seuls=[0]))] + doigts(gris=True, seuls=[1, 2, 3])
    PM.dessiner(a1, pcs, vue=(28, 118), marge=0.62)
    pcs = [(BLOC, C['bloc'])] + doigts() + elastiques() + fils(complet=False) + [(vis_z(x, y, z + 1.0, 4), NOIR) for x, y, z in VIS_EL]
    PM.dessiner(a2, pcs, vue=(28, 118), marge=0.62)
    PM.etiquette(a2, VIS_EL[0], 'vis M3 × 8 + rondelle (× 4)', (70, 80), taille=11)
    PM.etiquette(a2, (G.X_AR - 14, M.ys[-1], -D.Z_FIL), 'les 4 fils ressortent ici', (-40, -70), taille=11)
    for k in range(N): PM.etiquette(a2, (X_BOUT, M.ys[k], 0), NOMS[k], (40, 10 - 22 * k), taille=10)

@etape('Le bloc entre les deux joues du cadre', ['le cadre, le bloc avec ses 4 doigts', '4 vis M3 × 8'],
       ['Tiens le cadre le dos vers le haut. Glisse le bloc entre les deux joues, les talons contre la cloison, les doigts vers l\'extérieur.',
        'Chaque fil passe dans SA fente de la cloison (elles sont ouvertes du côté paume) et arrive sous la dalle.',
        'MAIN GAUCHE : l\'index est du côté où le cadre est le plus ÉTROIT (c\'est là que viendra le pouce). L\'auriculaire est du côté large.',
        'Aligne les trous : 2 vis M3 × 8 par côté, à travers les joues, dans les inserts du bloc.',
        'Vérifie : les 4 doigts plient vers la PAUME (côté opposé aux logements des servos), sans rien toucher.'],
       'Si le bloc force entre les joues, ne tape pas dessus : dis-moi de combien il manque (0,15 mm de jeu par côté au dessin).',
       [(C['cadre'], 'cadre'), (C['bloc'], 'bloc des doigts'), (C['fil'], 'fils')])
def e3(fig):
    a1, a2 = PM.panneaux(fig, 2, ['A. Le bloc glisse entre les joues (vu du dos)', 'B. Côté paume : un fil par fente'])
    d = (26, 0, 0)
    pcs = [(CADRE, C['cadre']), (T(BLOC, d), C['bloc'])] + [(T(p, d), c) for p, c in doigts()]
    for x, z in G.VIS_BLOC: pcs += [(PM.vis(x, z, M.YP + G.EP + 9, 8, -1), NOIR), (PM.vis(x, z, M.YM - G.EP - 9, 8, 1), NOIR)]
    PM.dessiner(a1, pcs, vue=DOS, marge=0.58)
    for x, z in G.VIS_BLOC: PM.guide(a1, (x, M.YP + G.EP + 9, z), (x, M.YP + G.EP, z))
    PM.etiquette(a1, (G.VIS_BLOC[0][0], M.YP + G.EP + 12, G.VIS_BLOC[0][1]), '2 vis M3 × 8 par côté', (70, 50), taille=11)
    pcs = [(CADRE, C['cadre']), (BLOC, C['bloc'])] + doigts()
    for y in M.ys: pcs.append((B.tige(np.array([G.X_AR, y, -D.Z_FIL]), np.array([G.X_AR - 30, y, -D.Z_FIL]), 1.2), C['fil']))
    PM.dessiner(a2, pcs, vue=PAUME, marge=0.5)
    PM.etiquette(a2, (G.X_CLOISON[0], M.ys[0], -D.R), 'fentes de la cloison', (-90, -50), taille=11)

@etape('Numéroter les 4 servos, UN PAR UN', ['tes 4 servos SCS0009 libres', 'la carte de la MAIN (5 V), jamais celle d\'un bras', 'tester_doigt.bat (dossier main)', '4 étiquettes'],
       ['D\'abord le servo du BANC (il porte déjà le 22) : seul sur la carte, tape  n 26 . Sa course apprise le suit. Note « 26 » dessus.',
        'Puis chaque servo neuf, SEUL sur la carte (courant coupé pour brancher et débrancher) : lance tester_doigt.bat.',
        'Tape  n 22  pour l\'index,  n 23  pour le majeur,  n 24  pour l\'annulaire,  n 25  pour l\'auriculaire (le 21 est gardé pour le pouce).',
        'Après chaque numéro : étiquette sur le câble, puis  v  (± 20° et retour), puis  q .',
        'À la fin, tu dois avoir 4 servos étiquetés 22, 23, 24, 25.'],
       'Un servo neuf porte le n° 1 : s\'il y en a deux sur la carte en même temps, ils répondent ensemble et on ne peut plus les séparer. JAMAIS de 12 V sur ces servos (4 à 7,4 V).',
       [(C['servo'], 'servo SCS0009')])
def e4(fig):
    ax, = PM.panneaux(fig, 1); PM.dessiner(ax, [(SERVOS[0], C['servo'])], vue=PAUME, marge=0.8)
    XA, YA = M.axes[0]
    PM.etiquette(ax, (XA, YA, G.z_h(B.H_AXE)), 'axe doré', (80, -60)); PM.etiquette(ax, (XA - 20, YA, G.z_h(B.H_PATTE0)), 'pattes', (-110, -30))

@etape('Les 4 servos descendent par le dos, le capot les tient', ['les 4 servos numérotés', 'le capot', '4 vis M3 × 25'],
       ['Cadre le dos vers le haut. Chaque servo va derrière SON doigt : 22 derrière l\'index (côté ÉTROIT), 23 le majeur, 24 l\'annulaire, 25 l\'auriculaire (côté large).',
        'Les logements sont sur 2 rangées : auriculaire et majeur près des doigts, annulaire et index plus loin (les poulies sont trop larges pour 4 de front).',
        'Axe doré vers le BAS, le bout où est l\'axe du côté des DOIGTS. Les 2 pattes se posent au fond du logement.',
        'Couche les 4 câbles vers le mur arrière, entre les colonnes, sans les croiser sous les patins.',
        'Pose le capot (4 patins sur les 4 servos), 4 vis M3 × 25, serrées en croix sans forcer : plus aucun servo ne bouge.'],
       'Endroit exact de la sortie du câble du SCS0009 : jamais mesuré. Si un patin du capot tombe SUR un câble, ne serre pas : dis-moi lequel, je décale les patins.',
       [(C['servo'], 'servos'), (C['capot'], 'capot')])
def e5(fig):
    a1, a2 = PM.panneaux(fig, 2, ['A. Chaque servo derrière son doigt', 'B. Le capot et ses 4 vis'])
    base = [(CADRE, GRIS), (BLOC, GRIS)] + doigts(gris=True)
    PM.dessiner(a1, base + [(T(s, (0, 0, 30)), C['servo']) for s in SERVOS], vue=DOS, marge=0.6)
    for k, (XA, YA) in enumerate(M.axes):
        PM.guide(a1, (XA, YA, G.z_h(B.H_AXE) + 30), (XA, YA, G.z_h(B.H_AXE)))
        PM.etiquette(a1, (XA, YA, G.Z0 + 32), f'{NUMS[k]} {NOMS[k]}', [(-160, -30), (-110, 80), (70, 95), (140, 20)][k], taille=10)
    zc = G.Z_CAPOT + G.EP_CAPOT
    pcs = base + [(s, GS) for s in SERVOS] + [(T(CAPOT, (0, 0, 22)), C['capot'])] + [(vis_z(x, y, zc + 44, G.VIS_CAPOT), NOIR) for x, y in M.coins]
    PM.dessiner(a2, pcs, vue=DOS, marge=0.58)
    for x, y in M.coins: PM.guide(a2, (x, y, zc + 44 - G.VIS_CAPOT), (x, y, ZD1))
    PM.etiquette(a2, (M.coins[0][0], M.coins[0][1], zc + 48), '4 vis M3 × 25', (70, 40), taille=11)

@etape('Les 4 palonniers ronds et les 4 poulies, côté paume', ['4 palonniers RONDS des sachets et leurs vis centrales', '4 poulies à TROUS TRAVERSANTS', '4 petites vis des sachets (Ø 1,3 × 6,1)'],
       ['Retourne la main : la paume vers toi. Les 4 axes dorés dépassent de la dalle.',
        'Sur chaque axe : palonnier rond, face plate vers toi, vis centrale serrée sans forcer.',
        'Poulie par-dessus : le disque du palonnier entre dans son creux.',
        'Tourne la poulie pour qu\'un de ses 2 petits trous tombe sur un des 2 trous les PLUS ÉCARTÉS du palonnier ; petite vis à la main.',
        'Fais tourner chaque poulie à la main : elle ne touche ni sa voisine, ni la dalle, ni la cloison, ni le flanc.'],
       'Les poulies des deux rangées se chevauchent presque (13,5 mm de décalage) : c\'est voulu, elles sont à des hauteurs où elles ne se touchent pas. Si deux poulies frottent l\'une sur l\'autre, dis-moi lesquelles.',
       [(C['pal'], 'palonniers ronds'), (C['poulie'], 'poulies')])
def e6(fig):
    ax, = PM.panneaux(fig, 1)
    pcs = [(CADRE, GRIS), (BLOC, GRIS), (CAPOT, GRIS)] + [(s, GS) for s in SERVOS] + doigts(gris=True)
    pcs += [(T(p, (0, 0, -12)), C['pal']) for p in PALS] + [(T(p, (0, 0, -30)), C['poulie']) for p in POULIES]
    PM.dessiner(ax, pcs, vue=PAUME, marge=0.6)
    for XA, YA in M.axes: PM.guide(ax, (XA, YA, G.z_h(B.H_P0) - 30), (XA, YA, G.z_h(B.H_AXE)))
    XA, YA = M.axes[0]
    PM.etiquette(ax, (XA, YA, G.z_h(B.H_AXE) - 12), 'palonnier rond (× 4)', (-130, -30), taille=11)
    PM.etiquette(ax, (XA, YA, G.z_h(B.H_P3) - 30), 'poulie (× 4)', (70, -50), taille=11)

@etape('Les fils sur les poulies, un doigt à la fois', ['4 vis M2,5 × 6 du coffret et 4 rondelles M2,5', 'une aiguille ou une pince à épiler', 'la carte de la main, tester_doigt.bat'],
       ['Branche UN seul servo (courant coupé pour brancher). Lance tester_doigt.bat, tape  b  : il va au bout de sa course, puis montre le sens qui ENROULERA le fil.',
        'q , coupe le courant. Doigt bien DROIT : le fil va tout droit à la gorge du BAS de SA poulie (celle contre la base).',
        'Demi-tour dans la gorge, entre dans le trou rond, traverse, ressort dans la fente, monte au chapeau.',
        'Nœud d\'arrêt sous la rondelle, enlève le mou sans plier le doigt, serre la vis M2,5 × 6.',
        'Recommence pour les 3 autres doigts. Le fil du majeur passe à 2 mm de la poulie de l\'annulaire : il ne doit pas la toucher ni s\'y enrouler.'],
       'Comme pour l\'essai : le sens montré par  b  doit TIRER le fil posé comme sur le dessin. Sinon, ne croise pas le fil : dis-le-moi, c\'est le programme qui changera, pas la pièce.',
       [(C['fil'], 'fils'), (C['poulie'], 'poulies')])
def e7(fig):
    a1, a2 = PM.panneaux(fig, 2, ['A. Côté paume : chaque fil va tout droit à sa poulie', 'B. De près : demi-tour, trou rond, fente, vis'])
    base = [(CADRE, GRIS), (BLOC, GRIS), (CAPOT, GRIS)] + [(s, GS) for s in SERVOS] + [(p, C['pal']) for p in PALS] + [(p, C['poulie']) for p in POULIES]
    PM.dessiner(a1, base + doigts(gris=True) + fils(), vue=PAUME, marge=0.6)
    q = trajet_fil(1)
    PM.etiquette(a1, tuple((q[0] + q[1]) / 2), 'fil du majeur : à 2 mm de la poulie de l\'annulaire', (-120, -70), taille=10)
    XA, YA = M.axes[0]
    v = B.ANCRES[0][3] + A_POULIE; pv = pt(0, B.R_VIS_FIL, v, B.H_P3)
    tete = D.cyl_z(pv[0], pv[1], G.z_h(B.H_P3 + 1.5), G.z_h(B.H_P3), 4.5)
    q0 = trajet_fil(0)
    PM.dessiner(a2, [(POULIES[0], C['poulie']), (tete, NOIR)] + fil(0, 0.7), vue=(-38, -110), marge=0.95,
                cadre=(XA - 14, XA + 16, YA - 14, YA + 14, G.z_h(B.H_P3) - 3, G.z_h(B.H_P0) + 2))
    PM.etiquette(a2, tuple(q0[1]), 'il arrive ici', (90, 30), taille=11)
    PM.etiquette(a2, tuple(q0[25]), 'trou rond du bas', (-100, 40), taille=11)
    PM.etiquette(a2, tuple(pv), 'vis M2,5 × 6 + rondelle', (-40, -70), taille=11)

@etape('Sur la table : chaque doigt apprend sa course', ['un serre-joint', 'les 4 servos et la carte de la main', 'tester_doigt.bat'],
       ['Serre la main au bord de la table par son mur arrière, les doigts dans le vide.',
        'Courant coupé, branche les 4 servos (cartes de dérivation des sachets). Remets le courant, lance tester_doigt.bat : il demande lequel essayer.',
        'Pour chaque doigt :  b  , fil juste tendu doigt droit, puis  e  (il plie jusqu\'à la butée et apprend la course), puis  p  /  t .',
        'Puis  x 20  par doigt. Compte les retours ratés.',
        'Regarde aussi les VOISINS : un doigt qui plie ne doit pas en entraîner un autre.'],
       'À me dire, doigt par doigt : la course trouvée (banc : 237°), les 20 cycles, et ce qui frotte. Les 4 servos ensemble sur le convertisseur 5 V : c\'est la première fois, surveille la tension (commande  i ).',
       [(C['cadre'], 'cadre'), (C['capot'], 'capot'), (C['ph'][0], 'doigts')])
def e8(fig):
    a1, a2 = PM.panneaux(fig, 2, ['Tendus ( t )', 'Index plié ( p ), les autres tendus'])
    base = [(CADRE, C['cadre']), (BLOC, C['bloc']), (CAPOT, C['capot'])] + [(s, C['servo']) for s in SERVOS] + [(p, C['pal']) for p in PALS]
    PM.dessiner(a1, base + [(p, C['poulie']) for p in POULIES] + doigts() + fils(), vue=(20, 60), marge=0.6)
    plie = [M.vers_main(B.POULIE.rotate((0, 0, A_POULIE + (237 if k == 0 else 0))), k) for k in range(N)]
    pcs = base + [(p, C['poulie']) for p in plie] + doigts((85, 85, 85), seuls=[0]) + doigts(seuls=[1, 2, 3])
    PM.dessiner(a2, pcs, vue=(20, 60), marge=0.6)

@etape('La main sur le poignet du bras 2', ['le bras 2, 12 V COUPÉ', 'l\'adaptateur du poignet', '4 vis M3 de 5,3 mm (celles fournies avec les STS3215)', '4 vis M3 × 8'],
       ['Retire la pince V5 et sa base du palonnier de rotation (servo n° 15). Garde-les : on pourra changer de main.',
        'Visse l\'adaptateur sur le palonnier de rotation : 4 vis M3 de 5,3 mm, têtes dans les creux, côté opposé au servo.',
        'Présente la main : ses deux joues (derrière le mur arrière) viennent de chaque côté de l\'adaptateur. 2 vis M3 × 8 par joue, dans les inserts.',
        'Câbles : les 4 câbles de 15 cm ne vont pas jusqu\'à la carte de la main. Laisse-les pendre, ne tire pas dessus (rallonges à prévoir).',
        'Tourne le poignet À LA MAIN, doucement, d\'un bout à l\'autre : rien ne doit toucher ni coincer de câble.'],
       'Main montée = PAS de morpion ni de tri sur le bras 2 (les programmes ne connaissent que la pince V5). Butées du poignet à revoir avec la main avant de mettre le bras sous tension.',
       [(C['adapt'], 'adaptateur'), (C['poignet'], 'poignet du bras 2'), (C['cadre'], 'main')])
def e9(fig):
    a1, a2 = PM.panneaux(fig, 2, ['A. L\'adaptateur sur le palonnier de rotation', 'B. La main entre les joues, 2 vis de chaque côté'])
    poignet = [(SUPPORT, C['poignet']), (BARRE, C['poignet']), (SERVO_ROT, GS)]
    pcs = poignet + [(T(ADAPT, (25, 0, 0)), C['adapt'])]
    for y, z in vis_pal(): pcs.append((G.cyl_x(XP + G.SOUS_TETE + 25, XP + G.SOUS_TETE + 25 + 5.3, y, z, 3.0) + G.cyl_x(XP + G.SOUS_TETE + 25 + 5.3, XP + G.SOUS_TETE + 25 + 7.8, y, z, 5.0), NOIR))
    PM.dessiner(a1, pcs, vue=(25, 40), marge=0.7)
    for y, z in vis_pal(): PM.guide(a1, (XP + 25, y, z), (XP, y, z))
    PM.etiquette(a1, (XP + 33, YA_P, ZA + 12), '4 vis M3 de 5,3', (70, 60), taille=11)
    dy = G.ADAPT_DEMI[0]
    main = [(CADRE, C['cadre']), (BLOC, GRIS), (CAPOT, GRIS)] + [(s, GS) for s in SERVOS] + [(p, GRIS) for p in POULIES] + doigts(gris=True)
    pcs = poignet + [(ADAPT, C['adapt'])] + main
    for z in (ZA - 6, ZA + 6):
        pcs += [(PM.vis(XJ, z, YA_P + dy + G.EP + 9, 8, -1), NOIR), (PM.vis(XJ, z, YA_P - dy - G.EP - 9, 8, 1), NOIR)]
    PM.dessiner(a2, pcs, vue=(28, 50), marge=0.55)
    PM.etiquette(a2, (XJ, YA_P + dy + G.EP + 12, ZA + 6), '2 vis M3 × 8 par joue', (60, 60), taille=11)

def page_pieces(pdf):
    fig = plt.figure(figsize=(16.5, 11.7)); fig.patch.set_facecolor('white')
    fig.suptitle('La main à 4 doigts : les pièces', fontsize=20, weight='bold', y=0.985)
    monte = [(CADRE, C['cadre']), (BLOC, C['bloc']), (CAPOT, C['capot'])] + [(s, C['servo']) for s in SERVOS] + [(p, C['pal']) for p in PALS] + [(p, C['poulie']) for p in POULIES] + doigts() + fils() + elastiques()
    for k, (nom, pcs, c, vue) in enumerate([('main_cadre.stl', [(CADRE, C['cadre'])], C['cadre'], DOS), ('main_bloc_doigts.stl', [(BLOC, C['bloc'])], '#8a6a2a', (32, 118)),
                                            ('main_capot.stl (vu de dessous)', [(CAPOT, C['capot'])], C['capot'], (-30, 130)),
                                            ('main_adaptateur_poignet.stl', [(ADAPT, C['adapt'])], C['adapt'], (25, 60)),
                                            ('Montée, vue du côté paume', monte, '#111', PAUME), ('Montée, vue du dos', monte, '#111', DOS)]):
        ax = fig.add_subplot(2, 3, k + 1, projection='3d'); PM.dessiner(ax, pcs, vue=vue, marge=0.7); ax.set_title(nom, fontsize=14, weight='bold', color=c)
    fig.text(0.03, 0.02, 'Déjà imprimé par toi : main_cadre, main_bloc_doigts, main_capot, main_adaptateur_poignet.\n'
             'Encore à imprimer : 4 × doigt_phalange_1_tranchee.stl, 4 × doigt_phalange_2_gorge_profonde.stl, 4 × doigt_phalange_3_gorge_profonde.stl, \n'
             '4 × banc_doigt_poulie_trous_traversants.stl (PETG, sans supports).\n'
             'Visserie : 16 inserts M3 longs · 4 vis M3 × 25 (capot) · 8 vis M3 × 8 (joues : 4 pour le bloc, 4 pour l\'adaptateur) · 4 vis M3 × 8 + 4 rondelles M3 (élastiques) ·\n'
             '4 vis M3 de 5,3 (fournies avec les STS3215 : adaptateur) · 4 vis M2,5 × 6 + 4 rondelles M2,5 (fils) · 4 palonniers ronds + vis (sachets). Fil de pêche, élastique de 1 mm.\n'
             'ALIMENTATION : la carte de la MAIN, en 5 V. Jamais de 12 V sur ces servos. Pas encore dessinés : le pouce, le rangement des câbles (15 cm : rallonges à prévoir), les cartes de dérivation.\n'
             'PROTOTYPE : vérifié par le calcul, jamais monté. Dans les étapes : EN COULEUR = ce que tu poses · GRIS = déjà monté · pointillés rouges = le trajet.', fontsize=12)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.93, bottom=0.19, hspace=0.12, wspace=0.02)
    fig.savefig(D.OUT / 'plan_montage_main_00.png', dpi=90); pdf.savefig(fig); plt.close(fig)

if __name__ == '__main__':
    with PdfPages(D.OUT / 'plan_montage_main.pdf') as pdf:
        page_pieces(pdf)
        for n, (titre, il_faut, faire, attention, leg, f) in enumerate(ETAPES, 1):
            fig = plt.figure(figsize=(16.5, 11.7)); fig.patch.set_facecolor('white'); f(fig)
            PM.mise_en_page(fig, n, len(ETAPES), titre, il_faut, faire, attention, leg)
            fig.savefig(D.OUT / f'plan_montage_main_{n:02d}.png', dpi=90); pdf.savefig(fig); plt.close(fig)
    print('ok', len(ETAPES), 'étapes')
