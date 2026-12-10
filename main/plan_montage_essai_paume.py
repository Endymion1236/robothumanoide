"""Plan de montage illustré du JEU D'ESSAI de la paume (un doigt, un servo debout) : une page par étape.
Lancer : python plan_montage_essai_paume.py → sortie/plan_montage_essai_paume.pdf (+ une image par page)
PROTOTYPE : les pièces sont vérifiées par le calcul (generer_paume.py), rien n'est imprimé ni monté."""
import sys, os, math
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); sys.path.insert(0, os.path.join(ICI, '..', 'epaule'))
import numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import generer_banc_doigt as B, generer_doigt as D, generer_paume as G, plan_montage_epaule_outils as PM

C = {'cadre': '#7fb069', 'bloc': '#c9a35a', 'capot': '#9b6fd0', 'servo': '#3a3a3a', 'pal': '#f2f2f2', 'poulie': '#e0602a',
     'ph': ['#5b8bd6', '#3aa6a6', '#d6a62e'], 'fil': '#d0302a', 'elastique': '#111111', 'insert': PM.LAITON}
GRIS, GS, NOIR = PM.GRIS, PM.GRIS_SERVO, PM.NOIR
T = lambda m, d: m.translate(d)
M = G.Main([G.Y_MAIN[0]], [0], poignet=False)
YF = M.ys[0]; XA, YA = M.axes[0]                         # plan du doigt ; axe du servo
CADRE, BLOC, CAPOT, SERVO = M.cadre(), M.bloc_doigts(), M.capot(), M.servos()[0]
PAL = M.vers_main(B.palonnier(), 0)
A_POULIE = 180.0                                         # poulie tournée pour que le trou rond du bas soit à l'opposé de l'arrivée du fil
POULIE = M.vers_main(B.POULIE.rotate((0, 0, A_POULIE)), 0)
ZD0, ZD1 = G.Z_DALLE
DOS, PAUME, PROFIL = (30, 130), (-35, -125), (4, -90)

def doigt(angles=(0, 0, 0), gris=False): return [(p, GRIS if gris else c) for p, c in zip(M.doigts(list(angles))[0], C['ph'])]
def vis_z(x, y, z, L, d=3.0): return D.cyl_z(x, y, z - L, z, d, 12) + D.cyl_z(x, y, z, z + d, d * 1.8, 20)       # tête au-dessus de z
def insert_z(x, y, z): return D.cyl_z(x, y, z, z + 5.7, 4.6, 20)
def pt(r, a, h):                                         # point du repère du servo (rayon, angle, hauteur) → repère de la main
    t = math.radians(a); return np.array([XA + r * math.cos(t), YA - r * math.sin(t), G.z_h(h)])
def trajet_fil():
    """Le fil qui plie : talon du bloc → tout droit jusqu'à la gorge du bas → demi-tour → trou rond → fente → vis du chapeau."""
    a_fente, g, sortie, a_vis = B.ANCRES[0]; h = sum(B.GORGES[g]) / 2; r = B.R_FOND + 0.3; haut = B.H_P3 + 0.4
    arc = [pt(r, 90 + 180 * i / 24, h) for i in range(25)]                      # il arrive tangent (angle 90°) et fait un demi-tour
    af = a_fente + A_POULIE
    return [np.array([G.X_AR, YF, -D.Z_FIL])] + arc + [pt(B.R_FOND - 0.3, af, h), pt(B.R_FOND + 0.6, af, h), pt(B.R_FOND + 0.6, af, haut), pt(B.R_VIS_FIL, a_vis + A_POULIE, haut)]
def fil(d=0.9, complet=True):
    q = trajet_fil() if complet else [np.array([G.X_AR - 22, YF, -D.Z_FIL]), np.array([G.X_AR, YF, -D.Z_FIL])]
    return [(B.tige(a, b, d), C['fil']) for a, b in zip(q[:-1], q[1:]) if np.linalg.norm(b - a) > 1e-3]
X_BOUT = max(float(np.asarray(p.to_mesh().vert_properties)[:, 0].max()) for p in M.doigts([0, 0, 0])[0])
def elastique(d=1.0):
    q = [(X_BOUT - 4, YF, D.Z_FIL), (6, YF, D.Z_FIL), (-4, YF, D.R + 0.6), (-D.L_BASE + 1, YF, D.R - 0.6), (D.X_VIS, YF + D.Y_VIS, D.Z_BLOC + 0.6)]
    q = [np.array(p, float) for p in q]
    return [(B.tige(a, b, d), C['elastique']) for a, b in zip(q[:-1], q[1:])]
VIS_EL = (D.X_VIS, YF + D.Y_VIS, D.Z_BLOC)
YP, YM = M.YP - 0.15, M.YM + 0.15                        # flancs du bloc
ETAPES = []
def etape(titre, il_faut, faire, attention=None, leg=()):
    def deco(f): ETAPES.append((titre, il_faut, faire, attention, leg, f)); return f
    return deco

@etape('Neuf inserts', ['le cadre d\'essai et le bloc du doigt', '9 inserts M3 LONGS (Ø 4,6 × 5,7)', 'le fer à souder'],
       ['Cadre, le DOS vers toi (la face où s\'ouvre le logement du servo) : 1 insert dans chacun des 4 trous des coins.',
        'Bloc du doigt : 2 inserts dans chaque FLANC (4 en tout).',
        'Bloc du doigt : 1 insert dans le dessus du talon, à l\'arrière. C\'est celui de la vis qui pince l\'élastique.',
        'Chaque insert bien droit, à fleur. Laisse refroidir sans toucher.'],
       'Les 4 trous du DESSOUS du cadre (côté paume) restent VIDES : ils serviront à la plaque du pouce, plus tard.',
       [(C['cadre'], 'cadre d\'essai'), (C['bloc'], 'bloc du doigt')])
def e1(fig):
    a1, a2 = PM.panneaux(fig, 2, ['A. Cadre, vu du dos : 4 inserts', 'B. Bloc du doigt : 4 sur les flancs, 1 sur le talon'])
    pcs = [(CADRE, C['cadre'])] + [(insert_z(x, y, ZD1 + 9), C['insert']) for x, y in M.coins]
    PM.dessiner(a1, pcs, vue=DOS, marge=0.72)
    for x, y in M.coins: PM.guide(a1, (x, y, ZD1 + 9), (x, y, ZD1))
    PM.etiquette(a1, (XA, YA, G.Z_APPUI), 'logement du servo', (-40, -80), taille=11)
    pcs = [(BLOC, C['bloc']), (insert_z(*VIS_EL[:2], VIS_EL[2] + 9), C['insert'])]
    for x, z in G.VIS_BLOC: pcs += [(PM.cy(x, z, YP + 8, YP + 13.7, 4.6, 20), C['insert']), (PM.cy(x, z, YM - 13.7, YM - 8, 4.6, 20), C['insert'])]
    PM.dessiner(a2, pcs, vue=(32, 118), marge=0.78)
    for x, z in G.VIS_BLOC: PM.guide(a2, (x, YP + 8, z), (x, YP, z)); PM.guide(a2, (x, YM - 8, z), (x, YM, z))
    PM.guide(a2, (VIS_EL[0], VIS_EL[1], VIS_EL[2] + 9), VIS_EL)
    PM.etiquette(a2, (VIS_EL[0], VIS_EL[1], VIS_EL[2] + 14), 'talon : 1 insert', (-110, 30), taille=11)

@etape('Le doigt sur son bloc, le fil et l\'élastique', ['3 phalanges : la n° 1 « tranchée », les n° 2 et 3 « gorge profonde »', '3 axes en filament, comme sur le banc',
        'le fil (tresse de pêche), 30 cm', 'l\'élastique de 1 mm, 15 cm', '1 vis M3 × 8 et 1 rondelle M3'],
       ['Monte les 3 phalanges sur le bloc avec leurs axes, exactement comme sur la base du banc. Le doigt doit plier librement.',
        'Fil : nœud au bout du doigt, puis par les trous du BAS des 3 phalanges et du bloc. Il ressort derrière le talon. Laisse 15 cm.',
        'Élastique : nœud au bout du doigt, par le dessus des phalanges, PAR-DESSUS le pont du bloc, dans la rainure, jusqu\'au talon.',
        'Doigt bien droit : tends l\'élastique de 3 mm seulement, passe-le sous la rondelle, serre la vis M3 × 8.',
        'Plie le doigt à fond à la main et lâche : il doit revenir droit tout seul.'],
       'Mêmes pièces et même élastique que le doigt qui vient de faire ses 100 cycles. Ne tends pas plus l\'élastique : le servo devrait forcer contre lui.',
       [(C['bloc'], 'bloc du doigt'), (C['ph'][0], 'phalanges'), (C['fil'], 'fil (il plie)'), (C['elastique'], 'élastique (il rouvre)')])
def e2(fig):
    a1, a2 = PM.panneaux(fig, 2, ['A. Les 3 phalanges sur le bloc', 'B. Le fil dessous, l\'élastique dessus'])
    PM.dessiner(a1, [(BLOC, C['bloc'])] + [(T(p, (14 * (k + 1), 0, 0)), c) for k, (p, c) in enumerate(doigt())], vue=(28, 118), marge=0.62)
    pcs = [(BLOC, C['bloc'])] + doigt() + elastique() + fil(complet=False) + [(vis_z(*VIS_EL[:2], VIS_EL[2] + 1.0, 4), NOIR)]
    PM.dessiner(a2, pcs, vue=(28, 118), marge=0.62)
    PM.etiquette(a2, VIS_EL, 'vis M3 × 8 + rondelle', (70, 80), taille=11)
    PM.etiquette(a2, (G.X_AR - 14, YF, -D.Z_FIL), 'le fil ressort ici', (-40, -60), taille=11)
    PM.etiquette(a2, (-4, YF, D.R + 0.6), 'par-dessus le pont', (-90, 70), taille=11)

@etape('Le bloc entre les deux joues du cadre', ['le cadre, le bloc avec son doigt', '4 vis M3 × 8'],
       ['Tiens le cadre le dos vers le haut. Glisse le bloc entre les deux joues, le talon contre la cloison, le doigt vers l\'extérieur.',
        'Le fil passe dans la FENTE de la cloison (elle est ouverte du côté paume) et arrive sous la dalle.',
        'Aligne les trous : 2 vis M3 × 8 par côté, à travers les joues, dans les inserts du bloc.',
        'Vérifie : le doigt plie vers la PAUME (du côté opposé au logement du servo), sans rien toucher.'],
       'Si le bloc force entre les joues, ne tape pas dessus : dis-moi de combien il manque, je corrige le jeu (0,15 mm par côté au dessin).',
       [(C['cadre'], 'cadre'), (C['bloc'], 'bloc du doigt'), (C['fil'], 'fil')])
def e3(fig):
    a1, a2 = PM.panneaux(fig, 2, ['A. Le bloc glisse entre les joues (vu du dos)', 'B. Côté paume : le fil dans la fente'])
    d = (26, 0, 0)
    pcs = [(CADRE, C['cadre']), (T(BLOC, d), C['bloc'])] + [(T(p, d), c) for p, c in doigt()]
    for x, z in G.VIS_BLOC: pcs += [(PM.vis(x, z, M.YP + G.EP + 9, 8, -1), NOIR), (PM.vis(x, z, M.YM - G.EP - 9, 8, 1), NOIR)]
    PM.dessiner(a1, pcs, vue=DOS, marge=0.58)
    for x, z in G.VIS_BLOC: PM.guide(a1, (x, M.YP + G.EP + 9, z), (x, M.YP + G.EP, z))
    PM.etiquette(a1, (G.VIS_BLOC[0][0], M.YP + G.EP + 12, G.VIS_BLOC[0][1]), '2 vis M3 × 8 par côté', (70, 50), taille=11)
    q = [np.array([G.X_AR, YF, -D.Z_FIL]), np.array([G.X_AR - 30, YF, -D.Z_FIL])]
    PM.dessiner(a2, [(CADRE, C['cadre']), (BLOC, C['bloc'])] + doigt() + [(B.tige(q[0], q[1], 1.2), C['fil'])], vue=PAUME, marge=0.5)
    PM.etiquette(a2, (G.X_CLOISON[0], YF, -D.R), 'fente de la cloison', (-90, -50), taille=11)

@etape('Préparer le servo, SANS rien dessus', ['un servo SCS0009 et son câble', 'la carte de la MAIN (5 V), jamais celle d\'un bras', 'tester_doigt.bat (dossier main)'],
       ['Coupe l\'alimentation. Branche ce servo SEUL sur la carte de la main, puis la carte en USB.',
        'Remets l\'alimentation, lance tester_doigt.bat.',
        'Servo NEUF : tape  n 23  (il prend le numéro 23), colle une étiquette. Si tu reprends celui du banc, il garde son 22.',
        'Tape  v  : il fait ± 20° et revient.',
        'Tape  q , coupe l\'alimentation, débranche le servo.'],
       'JAMAIS sur une carte en 12 V : ces servos ne supportent que 4 à 7,4 V. Un servo neuf porte le n° 1 : numérote-le SEUL sur la carte.',
       [(C['servo'], 'servo SCS0009')])
def e4(fig):
    ax, = PM.panneaux(fig, 1); PM.dessiner(ax, [(SERVO, C['servo'])], vue=PAUME, marge=0.8)
    PM.etiquette(ax, (XA, YA, G.z_h(B.H_AXE)), 'axe doré', (80, -60)); PM.etiquette(ax, (XA - 20, YA, G.z_h(B.H_PATTE0)), 'pattes', (-110, -30))

@etape('Le servo descend par le dos, le capot le tient', ['le servo', 'le capot', '4 vis M3 × 25'],
       ['Cadre le dos vers le haut. Présente le servo au-dessus de son logement, l\'axe doré vers le BAS, le bout où est l\'axe du côté des DOIGTS.',
        'Descends-le : ses 2 pattes se posent au fond du logement, l\'axe doré dépasse de l\'autre côté de la dalle.',
        'Couche le câble sur le côté, pour qu\'il sorte entre deux colonnes du capot.',
        'Pose le capot : ses 4 colonnes sur les 4 coins, son patin sur le servo. 4 vis M3 × 25.',
        'Serre en croix, sans forcer : le servo ne doit plus bouger du tout.'],
       'Je n\'ai pas la mesure de l\'endroit où le câble sort du servo. Si le patin du capot tombe SUR le câble, ne serre pas : dis-le-moi, je décale le patin.',
       [(C['servo'], 'servo'), (C['capot'], 'capot')])
def e5(fig):
    a1, a2 = PM.panneaux(fig, 2, ['A. Le servo descend dans son logement', 'B. Le capot et ses 4 vis'])
    base = [(CADRE, GRIS), (BLOC, GRIS)] + doigt(gris=True)
    PM.dessiner(a1, base + [(T(SERVO, (0, 0, 30)), C['servo'])], vue=DOS, marge=0.62)
    PM.guide(a1, (XA, YA, G.z_h(B.H_AXE) + 30), (XA, YA, G.z_h(B.H_AXE)))
    PM.etiquette(a1, (XA + B.L_PRES, YA, G.Z0 + 30), 'ce bout-là vers les doigts', (90, 50), taille=11)
    zc = G.Z_CAPOT + G.EP_CAPOT
    pcs = base + [(SERVO, GS), (T(CAPOT, (0, 0, 22)), C['capot'])] + [(vis_z(x, y, zc + 44, G.VIS_CAPOT), NOIR) for x, y in M.coins]
    PM.dessiner(a2, pcs, vue=DOS, marge=0.58)
    for x, y in M.coins: PM.guide(a2, (x, y, zc + 44 - G.VIS_CAPOT), (x, y, ZD1))
    PM.etiquette(a2, (M.coins[0][0], M.coins[0][1], zc + 48), '4 vis M3 × 25', (70, 40), taille=11)

@etape('Le palonnier rond, puis la poulie, côté paume', ['le palonnier ROND du sachet et sa vis centrale', 'une poulie à TROUS TRAVERSANTS', '1 petite vis du sachet (Ø 1,3 × 6,1)'],
       ['Retourne le tout : la paume vers toi. L\'axe doré dépasse de la dalle.',
        'Enfonce le palonnier rond sur l\'axe, face plate vers toi. Visse sa vis centrale, sans forcer.',
        'Pose la poulie par-dessus : le disque du palonnier entre dans son creux.',
        'Tourne la poulie pour qu\'un de ses 2 petits trous tombe sur un des 2 trous les PLUS ÉCARTÉS du palonnier, et visse la petite vis à la main.',
        'Fais tourner la poulie à la main, doucement : elle ne doit frotter ni la dalle, ni la cloison, ni le flanc.'],
       'Exactement comme sur le banc. Si la poulie frotte quelque part, note OÙ avant de démonter : c\'est ce que cet essai doit montrer.',
       [(C['pal'], 'palonnier rond'), (C['poulie'], 'poulie')])
def e6(fig):
    ax, = PM.panneaux(fig, 1)
    pcs = [(CADRE, GRIS), (BLOC, GRIS), (CAPOT, GRIS), (SERVO, GS)] + doigt(gris=True) + [(T(PAL, (0, 0, -12)), C['pal']), (T(POULIE, (0, 0, -30)), C['poulie'])]
    PM.dessiner(ax, pcs, vue=PAUME, marge=0.6)
    PM.guide(ax, (XA, YA, G.z_h(B.H_P0) - 30), (XA, YA, G.z_h(B.H_AXE)))
    PM.etiquette(ax, (XA, YA, G.z_h(B.H_AXE) - 12), 'palonnier rond', (-120, -30), taille=11)
    PM.etiquette(ax, (XA, YA, G.z_h(B.H_P3) - 30), 'poulie', (70, -50), taille=11)

@etape('Le fil sur la poulie', ['1 vis M2,5 × 6 du coffret et 1 rondelle M2,5', 'une aiguille ou une pince à épiler', 'la carte de la main alimentée, tester_doigt.bat'],
       ['Branche le servo, remets le courant, lance tester_doigt.bat. Tape  b  : le servo va au bout de sa course, puis tourne de 30° dans le sens qui ENROULERA le fil, et revient.',
        'Regarde ce sens (voir « Attention »). Puis  q  et coupe le courant.',
        'Doigt bien DROIT. Le fil arrive tout droit du doigt à la gorge du BAS de la poulie (celle qui est contre la base).',
        'Il fait un demi-tour dans cette gorge, entre dans le trou rond, traverse la poulie, ressort dans la fente et monte au chapeau.',
        'Nœud d\'arrêt, sous la rondelle, tire pour enlever le mou (sans plier le doigt), serre la vis M2,5 × 6.'],
       'Le sens montré par  b  doit TIRER le fil posé comme sur le dessin (demi-tour par l\'arrière de la poulie). S\'il le détendrait, n\'insiste pas et ne croise pas le fil : dis-le-moi, c\'est le programme que je changerai, pas la pièce.',
       [(C['fil'], 'fil'), (C['poulie'], 'poulie')])
def e7(fig):
    a1, a2 = PM.panneaux(fig, 2, ['A. Côté paume : le fil va tout droit à la poulie', 'B. De près : demi-tour, trou rond, fente, vis'])
    base = [(CADRE, GRIS), (BLOC, GRIS), (CAPOT, GRIS), (SERVO, GS), (PAL, C['pal']), (POULIE, C['poulie'])]
    PM.dessiner(a1, base + doigt(gris=True) + fil(), vue=PAUME, marge=0.6)
    q = trajet_fil()
    PM.etiquette(a1, tuple((q[0] + q[1]) / 2), 'tout droit, sans renvoi', (-110, -60), taille=11)
    v = B.ANCRES[0][3] + A_POULIE; pv = pt(B.R_VIS_FIL, v, B.H_P3)
    tete = D.cyl_z(pv[0], pv[1], G.z_h(B.H_P3 + 1.5), G.z_h(B.H_P3), 4.5)
    PM.dessiner(a2, [(POULIE, C['poulie']), (tete, NOIR)] + fil(0.7), vue=(-38, -110), marge=0.95,
                cadre=(XA - 14, XA + 16, YA - 14, YA + 14, G.z_h(B.H_P3) - 3, G.z_h(B.H_P0) + 2))
    PM.etiquette(a2, tuple(q[1]), 'il arrive ici', (90, 30), taille=11)
    PM.etiquette(a2, tuple(q[25]), 'trou rond du bas', (-100, 40), taille=11)
    PM.etiquette(a2, tuple(pv), 'vis M2,5 × 6 + rondelle', (-40, -70), taille=11)

@etape('L\'essai : apprendre la course, puis 20 cycles', ['un serre-joint', 'la carte de la main alimentée', 'tester_doigt.bat'],
       ['Serre le cadre au bord de la table par son arrière, le doigt dans le vide, libre de plier.',
        'Courant branché :  b  (bout de course), vérifie que le fil est juste tendu, doigt droit.',
        'Tape  e  : le servo plie le doigt jusqu\'à sa butée et apprend la course.',
        'Essaie  p  (plié) et  t  (tendu) trois ou quatre fois.',
        'Tape  x 20  : 20 cycles. Compte les fois où le doigt ne revient pas droit.'],
       'À me dire : la course trouvée (sur le banc : 237°), le compte rendu des 20 cycles, et si quelque chose frotte ou touche (poulie, fil dans la fente, doigt plié contre la poulie, câble sous le capot).',
       [(C['cadre'], 'cadre'), (C['capot'], 'capot'), (C['ph'][0], 'doigt')])
def e8(fig):
    a1, a2 = PM.panneaux(fig, 2, ['Tendu ( t )', 'Plié ( p )'])
    base = [(CADRE, C['cadre']), (BLOC, C['bloc']), (CAPOT, C['capot']), (SERVO, C['servo']), (PAL, C['pal'])]
    cadre = (G.X_MUR - 6, X_BOUT + 2, YF - 45, YF + 45, -50, 40)
    PM.dessiner(a1, base + [(POULIE, C['poulie'])] + doigt() + fil(), vue=PROFIL, marge=0.6, cadre=cadre)
    plie = M.vers_main(B.POULIE.rotate((0, 0, A_POULIE + 237)), 0)
    PM.dessiner(a2, base + [(plie, C['poulie'])] + doigt((85, 85, 85)), vue=PROFIL, marge=0.6, cadre=cadre)
    PM.etiquette(a1, (XA, YA, G.Z_CAPOT + 2), 'dos de la main', (170, 30), taille=11); PM.etiquette(a1, (XA, YA, G.Z_BAS), 'paume', (170, -45), taille=11)

def page_pieces(pdf):
    fig = plt.figure(figsize=(16.5, 11.7)); fig.patch.set_facecolor('white')
    fig.suptitle('Paume de la main, jeu d\'ESSAI à un doigt : les pièces', fontsize=20, weight='bold', y=0.985)
    monte = [(CADRE, C['cadre']), (BLOC, C['bloc']), (CAPOT, C['capot']), (SERVO, C['servo']), (PAL, C['pal']), (POULIE, C['poulie'])] + doigt() + fil() + elastique()
    for k, (nom, pcs, c, vue) in enumerate([('essai_cadre.stl', [(CADRE, C['cadre'])], C['cadre'], DOS), ('essai_bloc_doigt.stl', [(BLOC, C['bloc'])], '#8a6a2a', (32, 118)),
                                            ('essai_capot.stl (vu de dessous)', [(CAPOT, C['capot'])], C['capot'], (-30, 130)), ('Monté, vu du côté paume', monte, '#111', PAUME)]):
        ax = fig.add_subplot(2, 2, k + 1, projection='3d'); PM.dessiner(ax, pcs, vue=vue, marge=0.7); ax.set_title(nom, fontsize=14, weight='bold', color=c)
    fig.text(0.03, 0.025, 'À imprimer : essai_cadre.stl (le dos sur le plateau), essai_capot.stl (la plaque sur le plateau), essai_bloc_doigt.stl (tel que le fichier arrive, comme la base du banc). PETG, sans supports.\n'
             'Pour garder le banc monté comme référence, imprime aussi : une 2e poulie banc_doigt_poulie_trous_traversants.stl, doigt_phalange_1_tranchee.stl, doigt_phalange_2_gorge_profonde.stl et\n'
             'doigt_phalange_3_gorge_profonde.stl. Sinon, démonte le servo, la poulie et les 3 phalanges du banc.\n'
             'Visserie : 9 inserts M3 longs, 4 vis M3 × 25, 5 vis M3 × 8, 1 rondelle M3, 1 vis M2,5 × 6 + 1 rondelle M2,5, le palonnier rond et 2 petites vis du sachet du servo. Fil de pêche, élastique de 1 mm.\n'
             'ALIMENTATION : la carte de la MAIN, en 5 V, comme pour le banc. Jamais de 12 V sur ces servos.\n'
             'PROTOTYPE : vérifié par le calcul, jamais imprimé ni monté. Dans les étapes : EN COULEUR = ce que tu poses · GRIS = déjà monté · pointillés rouges = le trajet.', fontsize=12.5)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.92, bottom=0.16, hspace=0.12, wspace=0.02)
    fig.savefig(D.OUT / 'plan_montage_essai_paume_00.png', dpi=90); pdf.savefig(fig); plt.close(fig)

if __name__ == '__main__':
    with PdfPages(D.OUT / 'plan_montage_essai_paume.pdf') as pdf:
        page_pieces(pdf)
        for n, (titre, il_faut, faire, attention, leg, f) in enumerate(ETAPES, 1):
            fig = plt.figure(figsize=(16.5, 11.7)); fig.patch.set_facecolor('white'); f(fig)
            PM.mise_en_page(fig, n, len(ETAPES), titre, il_faut, faire, attention, leg)
            fig.savefig(D.OUT / f'plan_montage_essai_paume_{n:02d}.png', dpi=90); pdf.savefig(fig); plt.close(fig)
    print('ok', len(ETAPES), 'étapes')
