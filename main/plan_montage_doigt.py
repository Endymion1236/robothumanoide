"""Plan de montage illustré du banc d'essai du doigt motorisé : une page par étape, PDF + PNG → sortie/plan_montage_doigt.pdf"""
import sys, os
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ICI, '..', 'epaule'))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import generer_banc_doigt as B, generer_doigt as D, plan_montage_epaule_outils as PM

C = {'banc': '#7fb069', 'console': '#2f9fae', 'etrier': '#9b6fd0', 'servo': '#3a3a3a', 'pal': '#f2f2f2', 'poulie': '#e0602a',
     'doigt': '#c9a35a', 'insert': '#d4a72c', 'fil': '#d0302a', 'rondelle': '#5b8bd6', 'ecrou': '#8a8a8a'}
GRIS, GS, NOIR = PM.GRIS, PM.GRIS_SERVO, PM.NOIR
T = lambda m, d: m.translate(d)
def vis_z(x, y, z, L, d=3.0): return D.cyl_z(x, y, z - L, z, d, 12) + D.cyl_z(x, y, z, z + d, d * 1.8, 20)          # tête en haut, en z
def vis_y(x, y, z, L, d=3.0): return D.cyl_y(x, z, y - L, y, d, 12) + D.cyl_y(x, z, y, y + d, d * 1.8, 20)         # tête vers +y
def insert_z(x, y, z): return D.cyl_z(x, y, z - 3.8, z, 4.7, 20)
DOIGT = lambda angles=(0, 0, 0): [(p, c) for p, c in zip(B.doigt_a(list(angles)), [C['doigt'], '#5b8bd6', '#3aa6a6', '#d6a62e'])]
DOIGT_GRIS = lambda angles=(0, 0, 0): [(p, GRIS) for p in B.doigt_a(list(angles))]
VUE = (24, 62)
DY = B.DECAL_Y_TENDEUR                                   # avec la console à tendeur, le doigt est 3 mm plus loin du servo
DOIGT_T = lambda angles=(0, 0, 0): [(T(p, (0, DY, 0)), c) for p, c in DOIGT(angles)]
DOIGT_T_GRIS = lambda angles=(0, 0, 0): [(T(p, (0, DY, 0)), GRIS) for p in B.doigt_a(list(angles))]
PATTES_T = [(x, y + DY) for x, y in B.PATTES_DOIGT]
import math, numpy as np
def pt(r, a, h):                                         # point de la poulie (rayon, angle en degrés, hauteur) → repère du banc
    t = math.radians(a); return np.array([B.XP + r * math.cos(t), B.y_de_h(h), B.H + r * math.sin(t)])
def trajet_fil(k):
    """Fil k (0 = dessous, ferme ; 1 = dessus, ouvre), servo au milieu : doigt → tangente du tambour → demi-tour dans la gorge →
    trou traversant → fente → dessus du chapeau → vis."""
    a_fente, g, sortie, a_vis = B.ANCRES[k]
    h = sum(B.GORGES[g]) / 2; r = B.R_FOND + 0.3
    depart, sens = (270.0, -1) if k == 0 else (90.0, 1)
    fin = sortie if sens * (sortie - depart) > 0 else sortie + sens * 360
    n = 24; arc = [pt(r, depart + (fin - depart) * i / n, h) for i in range(n + 1)]
    doigt = np.array([B.X_DOIGT0 - 1, B.Y_FILS + DY, B.H + (-1 if k == 0 else 1) * D.Z_FIL])
    haut = B.H_P3 + 0.4
    return [doigt] + arc + [pt(B.R_FOND - 0.3, a_fente, h), pt(B.R_FOND + 0.6, a_fente, h), pt(B.R_FOND + 0.6, a_fente, haut), pt(B.R_VIS_FIL, a_vis, haut)]
def fils_poulie(d=0.9):
    out = []
    for k in (0, 1):
        q = trajet_fil(k)
        out += [(B.tige(a, b, d), C['fil'] if k == 0 else '#2b6fd6') for a, b in zip(q[:-1], q[1:]) if np.linalg.norm(b - a) > 1e-3]
    return out
XE, ZV = sum(B.X_ETRIER) / 2, B.Z_VIS
Y_ARR = B.Y_CLOISON - B.EP_CLOISON
ETAPES = []
def etape(titre, il_faut, faire, attention=None, leg=()):
    def deco(f): ETAPES.append((titre, il_faut, faire, attention, leg, f)); return f
    return deco

@etape('Préparer le petit servo, SANS rien dessus', ['un servo SCS0009, son câble', 'la DEUXIÈME carte Waveshare, alimentée (voir l\'encadré)', 'tester_doigt.bat (dossier main)'],
       ['Coupe l\'alimentation. Branche le servo SEUL sur la deuxième carte, puis la carte en USB.', 'Remets l\'alimentation et lance tester_doigt.bat.',
        'Tape  n 22  : il prend le numéro 22 (l\'index). Colle une étiquette « 22 » sur le servo.', 'Tape  v  : il fait ± 20° et revient. Rien n\'est monté dessus, aucun risque.',
        'Tape  m  : il se met au milieu de sa course. Tape  q , coupe l\'alimentation.'],
       'JAMAIS sur la carte du bras (12 V) : ces servos ne supportent que 4 à 7,4 V. Le programme refuse une carte à plus de 8 V, mais un seul branchement suffit à griller le servo.',
       [(C['servo'], 'servo SCS0009')])
def e1(fig):
    ax, = PM.panneaux(fig, 1); PM.dessiner(ax, [(B.SERVO, C['servo'])], vue=(28, 40), marge=0.8)
    PM.etiquette(ax, (B.XP, B.y_de_h(B.H_AXE), B.H), 'axe doré', (80, 60)); PM.etiquette(ax, (B.XP - 20, B.y_de_h(B.H_PATTE0), B.H), 'pattes', (-120, 40))

@etape('Six inserts', ['la platine, la console, l\'étrier', '6 inserts M3 (Ø 4,7 × 3,8)', 'le fer à souder'],
       ['Platine : 2 inserts dans le dessus du petit montant (sous la console).', 'Console À TENDEUR : 2 inserts dans les 2 trous RONDS près de son bout, ceux où se visse le doigt. Les 2 trous longs (oblongs) restent lisses.',
        'Étrier : 1 insert au bout de chaque jambe.', 'Chaque insert bien droit, à fleur. Laisse refroidir sans toucher.'],
       'Les 2 trous LONGS de la console ne prennent PAS d\'insert : les vis y passent et la console doit pouvoir y glisser. On reconnaît la console à tendeur à ces 2 trous longs dans le sens du doigt et au petit talon dessous.', [(C['insert'], 'insert M3')])
def e2(fig):
    a1, a2 = PM.panneaux(fig, 2, ['Platine et console', 'Étrier (jambes en l\'air)'])
    zc = B.H_MARCHE - B.EP_CONSOLE
    pcs = [(B.BANC, C['banc']), (T(B.TENDEUR, (0, 0, 25)), C['console'])]
    pcs += [(insert_z(x, y, zc + 8), C['insert']) for x, y in B.VIS_CONSOLE] + [(insert_z(x, y, B.H_MARCHE + 25 + 8), C['insert']) for x, y in PATTES_T]
    PM.dessiner(a1, pcs, vue=(30, 40), marge=0.7)
    for x, y in B.VIS_CONSOLE: PM.guide(a1, (x, y, zc + 8), (x, y, zc))
    for x, y in PATTES_T: PM.guide(a1, (x, y, B.H_MARCHE + 33), (x, y, B.H_MARCHE + 25))
    PM.etiquette(a1, (B.VIS_CONSOLE[0][0], B.VIS_CONSOLE[0][1], zc), 'montant : 2 inserts', (-160, -40), taille=11)
    PM.etiquette(a1, (PATTES_T[0][0], PATTES_T[0][1], B.H_MARCHE + 25), 'console : 2 inserts', (60, 60), taille=11)
    et = B.ETRIER.transform([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, -(B.Y_FOND - 3.0)]])
    bb = et.bounding_box(); zt = bb[5]
    PM.dessiner(a2, [(et, C['etrier'])] + [(D.cyl_z(XE, -z, zt + 6, zt + 9.8, 4.7, 20), C['insert']) for z in ZV], vue=(30, 40), marge=0.8)
    for z in ZV: PM.guide(a2, (XE, -z, zt + 6), (XE, -z, zt))

@etape('La console à tendeur sur le montant, le doigt dessus', ['la console à tendeur (2 trous longs, un talon dessous)', '1 écrou M2,5 et 1 vis M2,5 × 20 du coffret',
        'le doigt d\'essai monté (base + 3 phalanges)', '4 vis M3 × 10', 'les 2 rondelles imprimées'],
       ['Retourne la console : glisse l\'écrou M2,5 dans la fente du talon, par-dessous, jusqu\'à ce qu\'il soit en face du trou.',
        'Visse la vis M2,5 × 20 dans le talon, côté doigt, à travers l\'écrou, jusqu\'à ce que sa pointe dépasse juste de l\'autre côté.',
        'Pose la console sur le montant, les 2 trous longs au-dessus des 2 inserts, le talon DEVANT le montant. Pousse-la vers le servo (fils les plus mous).',
        'Visse les 2 vis M3 × 10 SANS les serrer : la console doit encore glisser.',
        'Pose la base du doigt sur la console, ses 2 pattes sur les 2 inserts, le doigt vers l\'EXTÉRIEUR. Une rondelle sous chaque vis, visse les 2 vis M3 × 10.',
        'Plie le doigt à la main : il doit plier vers le BAS, librement.'],
       'Sans les rondelles, la pointe des vis dépasse sous la console et le doigt plié vient y frotter. Pas de console à tendeur ? La réglable marche aussi (sans écrou ni vis M2,5).',
       [(C['console'], 'console à tendeur'), (C['doigt'], 'doigt'), (C['rondelle'], 'rondelles'), (C['ecrou'], 'écrou M2,5')])
def e3(fig):
    a1, a2 = PM.panneaux(fig, 2, ['A. L\'écrou et la vis du tendeur (console retournée)', 'B. Console et doigt en place'])
    xe = B.X_TALON[0] + 1.5 + B.ECROU[1] / 2; zv = B.Z_TENDEUR
    ecrou = B.cyl_x_(B.Y_TENDEUR, zv, xe - B.ECROU[1] / 2, xe + B.ECROU[1] / 2, B.ECROU[0] / math.cos(math.radians(30))) - B.cyl_x_(B.Y_TENDEUR, zv, xe - 2, xe + 2, 2.5)
    vis_t = B.cyl_x_(B.Y_TENDEUR, zv, B.X_FIN_PLATINE + 0.5, B.X_FIN_PLATINE + 20.5, 2.5) + B.cyl_x_(B.Y_TENDEUR, zv, B.X_FIN_PLATINE + 20.5, B.X_FIN_PLATINE + 23, 4.5)
    retourne = lambda m: m.rotate((180, 0, 0)).translate((0, 0, B.H_MARCHE))
    PM.dessiner(a1, [(retourne(B.TENDEUR), C['console']), (retourne(T(ecrou, (0, 0, -9))), C['ecrou']), (retourne(T(vis_t, (12, 0, 0))), NOIR)], vue=(35, 20), marge=0.75)
    PM.guide(a1, tuple(np.array([xe, -B.Y_TENDEUR, B.H_MARCHE - zv + 9])), tuple(np.array([xe, -B.Y_TENDEUR, B.H_MARCHE - zv])))
    PM.guide(a1, (B.X_FIN_PLATINE + 12, -B.Y_TENDEUR, B.H_MARCHE - zv), (B.X_FIN_PLATINE, -B.Y_TENDEUR, B.H_MARCHE - zv))
    PM.etiquette(a1, (xe, -B.Y_TENDEUR, B.H_MARCHE - zv + 9), 'écrou M2,5', (-90, 50), taille=11)
    PM.etiquette(a1, (B.X_FIN_PLATINE + 30, -B.Y_TENDEUR, B.H_MARCHE - zv), 'vis M2,5 × 20', (60, -50), taille=11)
    dz = 30
    pcs = [(B.BANC, GRIS), (B.TENDEUR, C['console']), (ecrou, C['ecrou']), (vis_t, NOIR)] + [(T(p, (0, 0, dz)), c) for p, c in DOIGT_T()]
    zt = B.H_MARCHE + 4 + B.RONDELLE + dz + 12
    pcs += [(vis_z(x, y, zt, 10), NOIR) for x, y in PATTES_T] + [(T(D.cyl_z(x, y, 0, B.RONDELLE, 8.0) - D.cyl_z(x, y, -1, 3, 3.4), (0, 0, zt - 6)), C['rondelle']) for x, y in PATTES_T]
    pcs += [(vis_z(x, y, B.H_MARCHE, 10), NOIR) for x, y in B.VIS_CONSOLE]
    PM.dessiner(a2, pcs, vue=(26, 50), marge=0.62)
    for x, y in PATTES_T: PM.guide(a2, (x, y, zt - 10), (x, y, B.H_MARCHE))
    PM.etiquette(a2, (B.VIS_CONSOLE[0][0], B.VIS_CONSOLE[0][1], B.H_MARCHE + 3), '2 vis M3 × 10, pas serrées', (-150, 30), taille=11)
    PM.etiquette(a2, (PATTES_T[0][0], PATTES_T[0][1], zt + 4), '2 vis M3 × 10 + rondelles', (40, 60), taille=11)

@etape('Le servo dans la cloison, l\'étrier derrière', ['le servo n° 22', 'l\'étrier', '2 vis M3 × 10'],
       ['Présente le servo DEVANT la cloison (côté doigt), axe doré vers TOI, le câble en arrière.', 'L\'axe doré est du côté du doigt ; le bout d\'où sort le câble est à l\'opposé.',
        'Enfonce-le dans la fenêtre jusqu\'à ce que ses 2 pattes touchent la cloison. Le câble passe derrière.', 'Derrière, pose l\'étrier : sa traverse appuie sur le dessous du servo, ses jambes au-dessus et au-dessous.',
        'Par l\'avant de la cloison, visse les 2 vis M3 × 10 dans les inserts de l\'étrier.'],
       'Le servo doit être serré, sans jeu : c\'est lui qui retient la tension des fils.', [(C['servo'], 'servo n° 22'), (C['etrier'], 'étrier')])
def e4(fig):
    a1, a2 = PM.panneaux(fig, 2, ['A. Le servo entre par l\'avant', 'B. L\'étrier, vu de derrière'])
    PM.dessiner(a1, [(B.BANC, GRIS), (B.TENDEUR, GRIS)] + DOIGT_T_GRIS() + [(T(B.SERVO, (0, 30, 0)), C['servo'])], vue=VUE, marge=0.62)
    PM.guide(a1, (B.XP - 5, 30 + B.y_de_h(10), B.H), (B.XP - 5, B.y_de_h(10), B.H))
    pcs = [(B.BANC, GRIS), (B.SERVO, GS), (T(B.ETRIER, (0, -22, 0)), C['etrier'])] + [(vis_y(XE, B.Y_CLOISON + 3, z, 10), NOIR) for z in ZV]
    PM.dessiner(a2, pcs, vue=(24, -125), marge=0.7)
    for z in ZV: PM.guide(a2, (XE, Y_ARR - 22, z), (XE, Y_ARR, z))
    PM.etiquette(a2, (XE, Y_ARR - 22, ZV[1]), 'étrier', (-60, 60), taille=11)

@etape('Le palonnier rond, puis la poulie', ['le palonnier ROND du sachet et sa vis centrale', 'la poulie À TROUS TRAVERSANTS (deux trous ronds dans le tambour)', '1 petite vis du sachet (Ø 1,3 × 6,1)'],
       ['Le servo est resté au milieu (étape 1). Enfonce le palonnier rond sur l\'axe doré, face plate vers toi.', 'Visse sa vis centrale, sans forcer : c\'est elle qui le tient sur l\'axe.',
        'Pose la poulie par-dessus : le disque du palonnier entre dans le creux de dessous.', 'Tourne la poulie pour qu\'un de ses 2 petits trous tombe sur un des 2 trous les PLUS ÉCARTÉS du palonnier.',
        'Visse la petite vis dans ce trou, à la main, jusqu\'au contact.'],
       'Si la petite vis n\'entre pas dans le trou du palonnier (0,7 mm), agrandis-le d\'abord avec une aiguille chauffée. Ne force pas, le palonnier se fendrait.',
       [(C['pal'], 'palonnier rond'), (C['poulie'], 'poulie')])
def e5(fig):
    ax, = PM.panneaux(fig, 1)
    pcs = [(B.BANC, GRIS), (B.TENDEUR, GRIS), (B.ETRIER, GRIS)] + DOIGT_T_GRIS() + [(B.SERVO, GS), (T(B.PAL, (0, 14, 0)), C['pal']), (T(B.poulie_a(0), (0, 30, 0)), C['poulie'])]
    PM.dessiner(ax, pcs, vue=VUE, marge=0.62)
    PM.guide(ax, (B.XP, 30 + B.y_de_h(B.H_P0), B.H), (B.XP, B.y_de_h(B.H_AXE), B.H))
    PM.etiquette(ax, (B.XP, 14 + B.y_de_h(B.H_AXE), B.H), 'palonnier rond', (-120, 60), taille=11)
    PM.etiquette(ax, (B.XP, 30 + B.y_de_h(B.H_P2), B.H + 5), 'poulie', (40, 70), taille=11)

@etape('Les deux fils', ['les deux fils du doigt', '2 vis M2,5 × 6 du coffret, 2 rondelles M2,5, un tournevis', 'une aiguille ou une pince à épiler'],
       ['Dans tester_doigt, tape m : le servo va au MILIEU de sa course. Puis coupe le courant. Pose les 2 vis avec leur rondelle sur le chapeau de la poulie, de 2 tours seulement.',
        'Plie le doigt à MOITIÉ (environ 45° à chaque charnière) et tiens-le ainsi (un élastique aide).',
        'Fil du DESSOUS (il ferme, en rouge), en premier : il arrive SOUS la poulie, suit la gorge du bas sur un demi-tour, puis ENTRE dans le trou rond du bas (au ras de la base). Il traverse la poulie, ressort dans la fente d\'en face et remonte jusqu\'au chapeau.',
        'Fais un nœud d\'arrêt, passe le fil sous la rondelle de la vis voisine, tire pour tendre, serre la vis.',
        'Fil du DESSUS (il ouvre, en bleu) : pareil PAR-DESSUS la poulie, par la gorge du haut et le trou rond du haut (sous le chapeau), puis sa fente et l\'autre vis.',
        'Tends chaque fil à la main, SANS forcer : juste sans mou. Le réglage fin se fait à l\'étape suivante, avec le tendeur. Coupe le surplus à 1 cm.'],
       'Chaque fil TRAVERSE la poulie par un trou à la hauteur de sa gorge : il ne peut plus sortir en biais. Les deux fils tournent en sens INVERSE autour de la poulie : l\'un s\'enroule quand l\'autre se déroule.',
       [(C['fil'], 'les fils'), (C['poulie'], 'poulie')])
def e6(fig):
    a1, a2 = PM.panneaux(fig, 2, ['Les deux fils, doigt à moitié plié', 'De près, vu du dessus : demi-tour, trou, fente, vis'])
    pcs = [(B.BANC, GRIS), (B.TENDEUR, GRIS), (B.ETRIER, GRIS), (B.SERVO, GS), (B.poulie_a(0), C['poulie'])] + DOIGT_T((45, 45, 45))
    PM.dessiner(a1, pcs + fils_poulie(), vue=VUE, marge=0.62)
    q0, q1 = trajet_fil(0), trajet_fil(1)
    PM.etiquette(a1, tuple((q0[0] + q0[1]) / 2), 'dessous : FERME (rouge)', (40, -70), taille=11); PM.etiquette(a1, tuple((q1[0] + q1[1]) / 2), 'dessus : OUVRE (bleu)', (60, 60), taille=11)
    vis_fil = [(B.du_servo(D.cyl_z(B.R_VIS_FIL * math.cos(math.radians(a)), B.R_VIS_FIL * math.sin(math.radians(a)), B.H_P3, B.H_P3 + 1.5, 4.5)), NOIR) for _, _, _, a in B.ANCRES]
    PM.dessiner(a2, [(B.poulie_a(0), C['poulie'])] + fils_poulie(0.7) + vis_fil, vue=(25, 115), cadre=(B.XP - 14, B.XP + 22, B.y_de_h(B.H_P0) - 2, B.y_de_h(B.H_P3) + 3, B.H - 14, B.H + 14), marge=0.95)
    for k, nom, dec in ((0, 'trou du BAS', (-90, -60)), (1, 'trou du HAUT', (-90, 70))):
        a_fente, g, sortie, _ = B.ANCRES[k]; h = sum(B.GORGES[g]) / 2
        PM.etiquette(a2, tuple((pt(B.R_FOND, a_fente, h) + pt(B.R_FOND, sortie, h)) / 2), nom, dec, taille=11)

@etape('Tendre les deux fils avec le tendeur', ['un tournevis ou une clé pour la vis M2,5 × 20', 'une clé pour les 2 vis M3 × 10 de la console'],
       ['Le servo est toujours au milieu, courant coupé. Les 2 vis M3 × 10 de la console sont encore desserrées d\'un demi-tour.',
        'Visse la vis du tendeur : sa pointe pousse sur le montant, la console et le doigt s\'éloignent de la poulie. Les DEUX fils se tendent ensemble.',
        'Un tour de vis = moins d\'un demi-millimètre. Va doucement, un demi-tour à la fois.',
        'Arrête quand les deux fils sont tendus comme une corde de guitare molle, le doigt toujours à moitié plié.',
        'Serre les 2 vis M3 × 10 de la console : elle ne bouge plus.',
        'Un fil plus mou que l\'autre ? Ne touche pas au tendeur : desserre la vis du chapeau de CE fil d\'un quart de tour, retends-le à la main, resserre.'],
       'Pour DÉTENDRE : desserre les 2 vis M3, dévisse le tendeur d\'un tour, et repousse la console vers le servo avec le doigt. Le tendeur ne fait que pousser, il ne tire pas.',
       [(C['console'], 'console à tendeur'), (C['fil'], 'les fils')])
def e6b(fig):
    a1, a2 = PM.panneaux(fig, 2, ['Fils mous : console poussée vers le servo', 'Vis du tendeur vissée : console et doigt reculés'])
    vis_t = B.cyl_x_(B.Y_TENDEUR, B.Z_TENDEUR, B.X_FIN_PLATINE + 0.5, B.X_FIN_PLATINE + 20.5, 2.5) + B.cyl_x_(B.Y_TENDEUR, B.Z_TENDEUR, B.X_FIN_PLATINE + 20.5, B.X_FIN_PLATINE + 23, 4.5)
    for ax, d in ((a1, 0.0), (a2, 4.0)):                 # la pointe de la vis reste contre le montant : c'est la console qui recule
        pcs = [(B.BANC, GRIS), (B.ETRIER, GRIS), (B.SERVO, GS), (B.poulie_a(0), GRIS), (T(B.TENDEUR, (d, 0, 0)), C['console']), (vis_t, NOIR)]
        pcs += [(T(p, (d, DY, 0)), GRIS) for p in B.doigt_a([45, 45, 45])]
        PM.dessiner(ax, pcs, vue=(-22, -75), marge=0.62)
    PM.etiquette(a2, (B.X_FIN_PLATINE + 22, B.Y_TENDEUR, B.Z_TENDEUR), 'visser = tendre', (40, -60), taille=11)

@etape('Brancher et faire apprendre la course', ['un serre-joint', 'la carte de la main alimentée', 'tester_doigt.bat'],
       ['Pose le banc au BORD de la table : la console et le doigt dans le vide. Serre la platine avec le serre-joint.', 'Alimentation allumée, lance tester_doigt.bat.',
        'Tape  c  : le servo tourne doucement d\'un côté jusqu\'à sentir la butée du doigt, puis de l\'autre.', 'Il te demande si le doigt est plié ou tendu : réponds  p  ou  t .',
        'Essaie :  t  (tendu),  p  (plié),  a 50  (à moitié),  +  et  - .', 'Dis-moi la course trouvée (le calcul en prévoit 221°) et si le doigt se ferme jusqu\'au bout.'],
       'Si le doigt se coince, le servo s\'arrête de lui-même et tient sa place. Tape  r  pour le relâcher : un doigt ne porte rien, il ne tombe pas.', [(C['doigt'], 'doigt'), (C['poulie'], 'poulie')])
def e7(fig):
    a1, a2 = PM.panneaux(fig, 2, ['Tendu (0 %)', 'Plié (100 %)'])
    base = [(B.BANC, C['banc']), (B.TENDEUR, C['console']), (B.ETRIER, C['etrier']), (B.SERVO, C['servo'])]
    PM.dessiner(a1, base + [(B.poulie_a(0), C['poulie'])] + DOIGT_T() + fils_poulie(), vue=VUE, marge=0.62)
    PM.dessiner(a2, base + [(B.poulie_a(220), C['poulie'])] + DOIGT_T((80, 80, 80)), vue=VUE, marge=0.62)

def page_pieces(pdf):
    fig = plt.figure(figsize=(16.5, 11.7)); fig.patch.set_facecolor('white')
    fig.suptitle('Doigt motorisé, banc d\'essai : les pièces', fontsize=20, weight='bold', y=0.985)
    for k, (nom, m, c, vue) in enumerate([('Platine (à imprimer)', B.BANC, C['banc'], (28, 40)), ('Console à tendeur (à imprimer)', B.TENDEUR, C['console'], (35, 40)),
                                          ('Étrier (à imprimer)', B.ETRIER, C['etrier'], (24, -125)), ('Poulie à trous traversants (à imprimer)', B.POULIE, C['poulie'], (35, 40))]):
        ax = fig.add_subplot(2, 2, k + 1, projection='3d'); PM.dessiner(ax, [(m, c)], vue=vue, marge=0.72); ax.set_title(nom, fontsize=14, weight='bold', color=c)
    fig.text(0.03, 0.03, 'Fichiers : banc_doigt_poulie_trous_traversants.stl (deux trous ronds dans le tambour) · banc_doigt_console_tendeur.stl (deux trous longs, un talon dessous)\n'
             '+ 2 rondelles (banc_doigt_rondelles.stl). Platine et étrier : ceux que tu as déjà. Le doigt d\'essai (base + 3 phalanges) aussi.\n'
             'Visserie : 6 vis M3 × 10, 6 inserts M3, 1 petite vis du sachet du servo, 2 vis M2,5 × 6 + 2 rondelles M2,5 (fils), 1 vis M2,5 × 20 + 1 écrou M2,5 (tendeur). PETG, 4 périmètres, 40 %, sans supports.\n'
             'ALIMENTATION de la carte de la main : 6 V (l\'UBEC, cavalier enlevé) ou, pour ce premier essai, le petit boîtier 5 V. Mesure au multimètre AVANT de brancher le servo.\n'
             'PROTOTYPE : vérifié par le calcul, jamais monté. Dans les étapes : EN COULEUR = ce que tu poses · GRIS = déjà monté · pointillés rouges = le trajet.', fontsize=12.5)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.92, bottom=0.13, hspace=0.15, wspace=0.02)
    fig.savefig(B.OUT / 'plan_montage_doigt_00.png', dpi=90); pdf.savefig(fig); plt.close(fig)

if __name__ == '__main__':
    with PdfPages(B.OUT / 'plan_montage_doigt.pdf') as pdf:
        page_pieces(pdf)
        for n, (titre, il_faut, faire, attention, leg, f) in enumerate(ETAPES, 1):
            fig = plt.figure(figsize=(16.5, 11.7)); fig.patch.set_facecolor('white'); f(fig)
            PM.mise_en_page(fig, n, len(ETAPES), titre, il_faut, faire, attention, leg)
            fig.savefig(B.OUT / f'plan_montage_doigt_{n:02d}.png', dpi=90); pdf.savefig(fig); plt.close(fig)
    print('ok', len(ETAPES), 'étapes')
