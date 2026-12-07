"""Plan de montage illustré de la grande pince à engrenages V5 du bras 2 : une page par étape, PDF + PNG. PROTOTYPE.
Lancer : python plan_montage_v5.py → sortie/plan_montage_pince_v5.pdf, sortie/plan_montage_v5_00..NN.png"""
import sys, os, math
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); sys.path.insert(0, os.path.join(ICI, '..', 'epaule'))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import manifold3d as mf
import generer_pince_v5 as V, plan_montage_epaule_outils as PM
from generer_pince_v5 import G, P, cyl, A_C, B_C
C = {'base': '#c9a35a', 'servo': '#3a3a3a', 'haut': '#7fb069', 'A': '#e0602a', 'B': '#5b8bd6', 'roul': '#b8b8c8', 'mach': '#d9b8e8', 'bride': '#c96a6a'}
GRIS, GS, NOIR, LAITON = PM.GRIS, PM.GRIS_SERVO, PM.NOIR, PM.LAITON
W = P.vers_poignet                                   # repère de la pince → repère du poignet (palonnier de rotation sur l'axe X)
DZ = -G.ZC                                           # décalage en hauteur du même passage
T = lambda m, dz: m.translate((0, 0, dz))
def cyl_x(x0, x1, y, z, d, n=24): return mf.Manifold.cylinder(x1 - x0, d / 2, d / 2, n).rotate((0, 90, 0)).translate((x0, y, z))
def vis_haut(x, y, z_bas, L, d=3.0): return cyl(x, y, z_bas, z_bas + L, d, 12) + cyl(x, y, z_bas + L, z_bas + L + d, d * 1.8, 20)
def vis_x(y, z, x_tete, L, d=2.5): return cyl_x(x_tete - L, x_tete, y, z, d, 12) + cyl_x(x_tete, x_tete + d, y, z, d * 1.8, 20)
def insert(x, y, z_haut): return cyl(x, y, z_haut - 5.7, z_haut, 4.6, 20) - cyl(x, y, z_haut - 5.8, z_haut + 0.1, 2.6, 12)
def rondelle(x, y, z): return cyl(x, y, z, z + 0.5, 7.0, 24) - cyl(x, y, z - 0.1, z + 0.6, 3.2, 12)

# Repères (repère de la pince, Z vers le haut)
POT_B = (B_C[0], B_C[1], V.Z0 - V.EP_RONDELLE)                       # dessus du poteau de B (33,6)
POT_L = [(x, y, V.ZH0) for x, y in V.P_LIBRE]                      # dessus des poteaux des anciens bras libres (44,6)
PIL_BRIDE = [(G.BRIDE_X0 + 5, y0 + 4, G.BRIDE_Z) for y0 in (G.SY0 - G.JEU - 3 - 8, G.SY1 + G.JEU + 3)]
VA = [(A_C[0] + V.CERCLE_TROUS / 2 * math.cos(math.radians(45 + 90 * k)), A_C[1] + V.CERCLE_TROUS / 2 * math.sin(math.radians(45 + 90 * k))) for k in range(4)]
VM = {s: V.vis_machoire(s) for s in (1, -1)}
SERVO = G.servo_ref()
ROUL_A = V.roulement(A_C, V.ZG1)                                   # dans la plaque, au-dessus de A
ROUL_B = [V.roulement(B_C, V.ZRB0), V.roulement(B_C, V.ZRH1 - V.ROUL_EP)]
PALONNIER_ROT = cyl_x(P.X_PAL - 4.3, P.X_PAL, 0, 0, 19.7) + cyl_x(P.X_PAL - 25, P.X_PAL - 4.3, 0, 0, 24)
CADRE = (P.X_PAL - 10, 200, -65, 65, -45, 50)
ETAPES = []
def etape(titre, il_faut, faire, attention=None, leg=()):
    def deco(f): ETAPES.append((titre, il_faut, faire, attention, leg, f)); return f
    return deco
def w(pieces): return [(W(m), c) for m, c in pieces]
def wp(p): return (p[0] + P.DEC, p[1], p[2] + DZ)                    # un point du repère de la pince → poignet

@etape('Les inserts', ['la base du poignet (poignet_base_pince_m3)', 'l\'engrenage A (4 trous autour du centre)', 'les 2 mâchoires', 'inserts M3 longs (5,7 × Ø 4,6) : 10 en tout', 'le fer à souder avec sa panne à inserts'],
       ['Base : un insert en tête des 3 grands poteaux ronds (les 2 du fond et celui de l\'engrenage B) et des 2 piliers de la bride.',
        'Engrenage A : un insert au centre de la face PLATE (celle sans patin rond).',
        'Mâchoires : 2 inserts dans le dessus de chacune (la petite face plate, en haut quand le creux regarde vers l\'objet).',
        'Enfonce chaque insert bien droit, jusqu\'à ce qu\'il affleure, puis laisse refroidir.'],
       'Si la base a déjà ses inserts (pince V4), ne les refais pas. L\'insert de A ne doit pas déboucher de l\'autre côté.',
       [(C['base'], 'base'), (C['A'], 'engrenage A'), (C['mach'], 'mâchoire')])
def e1(fig):
    a1, a2, a3 = PM.panneaux(fig, 3, ['A. Base : 5 inserts', 'B. Engrenage A : au centre', 'C. Mâchoire : 2 inserts (×2)'])
    pts = POT_L + [POT_B] + PIL_BRIDE
    PM.dessiner(a1, [(V.BASE_V3, C['base'])] + [(insert(x, y, z + 12), LAITON) for x, y, z in pts], vue=(35, -60), marge=0.75)
    for x, y, z in pts: PM.guide(a1, (x, y, z + 6), (x, y, z))
    PM.dessiner(a2, [(V.ENG_A, C['A']), (insert(*A_C, V.ZG1 + 12), LAITON)], vue=(35, -60), marge=0.8)
    PM.guide(a2, (*A_C, V.ZG1 + 6), (*A_C, V.ZG1))
    PM.dessiner(a3, [(V.MACH[1], C['mach'])] + [(insert(x, y, V.ZG0 + 12), LAITON) for x, y in VM[1]], vue=(25, -60), marge=0.8)
    for x, y in VM[1]: PM.guide(a3, (x, y, V.ZG0 + 6), (x, y, V.ZG0))

@etape('La base sur le servo de rotation (n° 15)', ['la base', '4 vis M3 de 5,3 mm (celles fournies avec les servos)', 'le servo de rotation du poignet, monté et étalonné'],
       ['Mets le servo de rotation à son milieu (tester_poignet_bras2, commande m), puis coupe le 12 V.',
        'Pose le col rond de la base sur le palonnier, le logement du servo de la pince vers le HAUT quand le poignet est droit.',
        'Tourne-la jusqu\'à voir les 4 trous du palonnier au fond des 4 puits.', 'Visse les 4 vis M3 de 5,3 mm par l\'avant, à tour de rôle, sans forcer.'],
       'Pas de vis plus longues ici : elles entreraient trop loin dans le palonnier. À faire AVANT de mettre le servo de la pince : une fois posé, il cache ces 4 vis.', [(C['base'], 'base')])
def e2(fig):
    ax, = PM.panneaux(fig, 1); dx = 25
    pcs = [(PALONNIER_ROT, GS), (P.BASE.translate((dx, 0, 0)), C['base'])] + [(vis_x(y, z, P.X_PAL + P.SOUS_TETE + dx + 12, 5.3), NOIR) for y, z in P.TROUS]
    PM.dessiner(ax, pcs, vue=(25, -50), cadre=(P.X_PAL - 30, 175, -60, 60, -45, 50), marge=0.62)
    for y, z in P.TROUS: PM.guide(ax, (P.X_PAL + dx + 4, y, z), (P.X_PAL, y, z))
    PM.etiquette(ax, (P.X_PAL - 5, 0, 12), 'palonnier du\nservo de rotation', (-60, 70)); PM.etiquette(ax, (P.X_PAL + dx + 20, 6, 6), '4 × M3 de 5,3 mm', (80, 80))

@etape('Le servo de la pince (n° 14) et la bride', ['le servo STS3215 n° 14 (numéroté seul, mis au milieu)', 'un câble de servo', 'la bride', '2 vis M3 × 10'],
       ['Branche le câble AVANT de poser le servo.', 'Palonnier en haut, à l\'avant : descends le servo tout droit dans son logement, le câble sort par une fente du côté.',
        'Pose la bride en travers sur l\'arrière du servo et visse-la dans les 2 piliers (M3 × 10) : elle appuie un peu sur le servo, c\'est voulu.'],
       'Jamais brancher ou débrancher le câble avec le 12 V allumé. Comme pour la V4 : rien de nouveau ici.', [(C['servo'], 'servo de la pince'), (C['bride'], 'bride')])
def e3(fig):
    ax, = PM.panneaux(fig, 1)
    pcs = [(PALONNIER_ROT, GS)] + w([(V.BASE_V3, GRIS), (T(SERVO, 30), C['servo']), (T(V.BRIDE, 55), C['bride'])])
    pcs += [(W(vis_haut(x, y, z + 4 + 55 + 6, 10)), NOIR) for x, y, z in PIL_BRIDE]
    PM.dessiner(ax, pcs, vue=(30, -60), cadre=(P.X_PAL - 10, 175, -60, 60, -45, 110), marge=0.62)
    PM.guide(ax, wp((A_C[0], A_C[1], G.H_BAS + 30)), wp((A_C[0], A_C[1], G.H_BAS)))
    for x, y, z in PIL_BRIDE: PM.guide(ax, wp((x, y, z + 55)), wp((x, y, z)))

@etape('L\'engrenage B et ses deux roulements', ['l\'engrenage B (grand trou au centre)', '2 roulements 623', 'l\'entretoise (petit tube)', '1 rondelle M3'],
       ['Sur la table : enfonce un roulement dans B par le DESSOUS, jusqu\'à l\'épaulement.', 'Retourne B, glisse l\'entretoise dans le trou (elle vient sur la bague du milieu du premier roulement).',
        'Enfonce le deuxième roulement par le DESSUS : il dépasse un tout petit peu (0,5 mm), c\'est voulu.',
        'Pose la rondelle M3 sur le poteau de B (à côté du servo), puis B dessus, ses dents contre celles de A plus tard.'],
       'Pousse les roulements par la bague extérieure, jamais par le milieu. L\'entretoise doit rester libre au centre.',
       [(C['B'], 'engrenage B'), (C['roul'], 'roulement 623'), (NOIR, 'entretoise, rondelle')])
def e4(fig):
    a1, a2 = PM.panneaux(fig, 2, ['A. Sur la table : B, 2 roulements, entretoise', 'B. B posé sur son poteau'])
    PM.dessiner(a1, [(V.ENG_B, C['B']), (T(ROUL_B[0], -16), C['roul']), (T(V.ENTR, 14), NOIR), (T(ROUL_B[1], 26), C['roul'])],
                vue=(30, -60), cadre=(B_C[0] - 30, B_C[0] + 30, B_C[1] - 25, B_C[1] + 25, V.ZG0 - 25, V.ZG1 + 35), marge=0.9)
    PM.guide(a1, (*B_C, V.ZG0 - 10), (*B_C, V.ZG0)); PM.guide(a1, (*B_C, V.ZG1 + 25), (*B_C, V.ZG1))
    pcs = [(PALONNIER_ROT, GS)] + w([(V.BASE_V3, GRIS), (SERVO, GS), (V.BRIDE, GRIS), (rondelle(*POT_B), NOIR), (T(V.ENG_B + ROUL_B[0] + ROUL_B[1] + V.ENTR, 25), C['B'])])
    PM.dessiner(a2, pcs, vue=(35, -60), cadre=CADRE, marge=0.7)
    PM.guide(a2, wp((*B_C, V.ZG0 + 25)), wp(POT_B)); PM.etiquette(a2, wp(POT_B), 'rondelle M3\nsur le poteau', (-90, -50))

@etape('L\'engrenage A sur le palonnier', ['l\'engrenage A (avec son insert) : fichier pince_v5_engrenage_a_m3', '4 vis M3 × 8'],
       ['Le patin rond de A (le côté sans insert) se pose sur le palonnier du servo de la pince, dents engrenées avec B.',
        'Les deux doigts doivent être SYMÉTRIQUES (même angle des deux côtés). Sinon : soulève A et décale-le d\'une dent.',
        'Visse les 4 M3 × 8 au fond des 4 puits, à tour de rôle (les trous du palonnier sont filetés en M3).'],
       'B n\'est pas encore tenu en haut : ne force pas sur son doigt avant la plaque du dessus.', [(C['A'], 'engrenage A')])
def e5(fig):
    ax, = PM.panneaux(fig, 1); dz = 22
    pcs = [(PALONNIER_ROT, GS)] + w([(V.BASE_V3, GRIS), (SERVO, GS), (V.BRIDE, GRIS), (V.ENG_B, GRIS), (T(V.ENG_A, dz), C['A'])])
    pcs += [(W(vis_haut(x, y, V.ZG0 - 1 + 5.5 + dz + 12, 8, 3.0)), NOIR) for x, y in VA]
    PM.dessiner(ax, pcs, vue=(35, -60), cadre=CADRE, marge=0.62)
    for x, y in VA: PM.guide(ax, wp((x, y, V.ZG1 + dz + 10)), wp((x, y, V.ZG0)))

@etape('La plaque du dessus', ['la plaque du dessus', '1 roulement 623', '1 vis M3 × 10 (axe de A)', '1 vis M3 × 20 (axe de B)', '2 vis M3 × 10 (poteaux du fond)'],
       ['Enfonce le roulement dans la plaque par le DESSOUS (le logement rond, côté A).',
        'Pose la plaque : son roulement au-dessus du centre de A, son petit trou au-dessus de B, ses deux bouts sur les 2 poteaux du fond.',
        'M3 × 20 dans le trou de B : elle traverse les roulements et l\'entretoise et se visse dans le poteau. Serre jusqu\'au contact.',
        'M3 × 10 au centre de A (dans son insert), puis 2 M3 × 10 dans les poteaux du fond.'],
       'Après chaque vis, tourne un doigt à la main : si ça devient dur, desserre la dernière vis d\'un quart de tour.', [(C['haut'], 'plaque du dessus'), (NOIR, 'vis')])
def e6(fig):
    ax, = PM.panneaux(fig, 1); dz = 25
    pcs = [(PALONNIER_ROT, GS)] + w([(V.BASE_V3, GRIS), (SERVO, GS), (V.BRIDE, GRIS), (V.ENG_A, GRIS), (V.ENG_B, GRIS), (T(V.HAUT, dz), C['haut']), (T(ROUL_A, dz), C['roul'])])
    pcs += [(W(vis_haut(*A_C, V.ZG1 + 4 + dz + 10, 10)), NOIR), (W(vis_haut(*B_C, V.ZH1 + dz + 10, 20)), NOIR)]
    pcs += [(W(vis_haut(x, y, V.ZH1 + dz + 10, 10)), NOIR) for x, y, _ in POT_L]
    PM.dessiner(ax, pcs, vue=(35, -60), cadre=(P.X_PAL - 10, 200, -65, 65, -45, 90), marge=0.62)
    for x, y, z in POT_L + [(*B_C, V.ZH0)]: PM.guide(ax, wp((x, y, V.ZH1 + dz + 8)), wp((x, y, V.ZH0)))
    PM.etiquette(ax, wp((*B_C, V.ZH1 + dz + 22)), 'M3 × 20 (axe de B)', (-90, 40)); PM.etiquette(ax, wp((*A_C, V.ZG1 + dz + 22)), 'M3 × 10 (axe de A)', (90, 50))

@etape('Les deux mâchoires', ['les 2 mâchoires (avec leurs inserts)', '4 vis M3 × 16'],
       ['Glisse une mâchoire SOUS le bout de chaque doigt, le creux tourné vers l\'autre mâchoire.',
        'Visse 2 M3 × 16 par le dessus du doigt dans les inserts de la mâchoire.', 'Les deux mâchoires sont la même pièce : l\'une est simplement retournée.'],
       'Colle ensuite le tapis antidérapant de 2 mm dans les creux, comme sur la V4.', [(C['mach'], 'mâchoire')])
def e7(fig):
    ax, = PM.panneaux(fig, 1); dz = -22
    pcs = [(PALONNIER_ROT, GS)] + w([(V.BASE_V3, GRIS), (SERVO, GS), (V.BRIDE, GRIS), (V.ENG_A, GRIS), (V.ENG_B, GRIS), (V.HAUT, GRIS),
                                     (T(V.MACH[1], dz), C['mach']), (T(V.MACH[-1], dz), C['mach'])])
    for s in (1, -1): pcs += [(W(vis_haut(x, y, V.ZG1 + 10, 16)), NOIR) for x, y in VM[s]]
    PM.dessiner(ax, pcs, vue=(25, -60), cadre=(P.X_PAL - 10, 200, -65, 65, -70, 60), marge=0.62)
    for s in (1, -1):
        for x, y in VM[s]: PM.guide(ax, wp((x, y, V.ZG1 + 10)), wp((x, y, V.ZG0 + dz)))

@etape('Contrôle à la main', ['la pince montée', 'un gobelet, un pion'],
       ['12 V COUPÉ : tourne doucement un doigt à la main. Les deux doigts s\'ouvrent et se ferment ENSEMBLE, sans point dur.',
        'Essaie de soulever chaque engrenage par son doigt : il ne doit ni monter, ni pencher.',
        'Ouvre en grand, mets un gobelet au milieu, referme : les deux mâchoires le serrent, il reste au milieu.',
        'Envoie-moi une photo : les butées et l\'étalonnage de la pince se font ensuite dans le programme.'],
       'Pas encore d\'essai au moteur : il faut d\'abord régler les butées du servo n° 14 (33° de course seulement).',
       [(C['A'], 'engrenage A'), (C['B'], 'engrenage B'), (C['mach'], 'mâchoires')])
def e8(fig):
    ax, = PM.panneaux(fig, 1); a, b = V.mobiles(3.0)
    PM.dessiner(ax, [(PALONNIER_ROT, GS)] + w([(V.BASE_V3, GRIS), (SERVO, GS), (V.BRIDE, GRIS), (V.HAUT, C['haut']), (a, C['A']), (b, C['B']), (V.objet(70), '#eeeeee')]),
                vue=(35, -55), cadre=(P.X_PAL - 10, 200, -65, 65, -45, 50), marge=0.62)

def page_pieces(pdf):
    fig = plt.figure(figsize=(16.5, 11.7)); fig.patch.set_facecolor('white')
    fig.suptitle('Grande pince à engrenages V5 du bras 2 (PROTOTYPE) : les pièces à imprimer', fontsize=20, weight='bold', y=0.985)
    for k, (nom, m, c, vue) in enumerate([('Engrenage A : 4 trous autour du centre', V.ENG_A, C['A'], (40, -60)), ('Engrenage B : grand trou au centre', V.ENG_B, C['B'], (40, -60)),
                                          ('Plaque du dessus', V.HAUT, C['haut'], (35, -60)), ('Mâchoire (× 2)', V.MACH[1], C['mach'], (25, -60)),
                                          ('Entretoise (petit tube Ø 5 × 2,5)', V.ENTR, NOIR, (30, -60)), ('Base du poignet (déjà prévue pour la V4)', V.BASE_V3, C['base'], (30, -60))]):
        ax = fig.add_subplot(2, 3, k + 1, projection='3d'); PM.dessiner(ax, [(m, c)], vue=vue, marge=0.72); ax.set_title(nom, fontsize=13, weight='bold', color=c)
    fig.text(0.03, 0.03, 'Visserie : 4 × M3 × 8 (engrenage A) + 4 × M3 de 5,3 mm (base, vis fournies avec les servos) · 5 × M3 × 10 · 1 × M3 × 20 + 1 rondelle M3 · 4 × M3 × 16 · inserts M3 longs · 3 roulements 623 · '
             'servo STS3215 n° 14 · bride de la V4.\nDans les étapes : EN COULEUR = ce que tu poses maintenant · GRIS = déjà monté · pointillés rouges = où ça va.', fontsize=12)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.92, bottom=0.1, hspace=0.15, wspace=0.02)
    fig.savefig(V.OUT / 'plan_montage_v5_00.png', dpi=90); pdf.savefig(fig); plt.close(fig)

if __name__ == '__main__':
    with PdfPages(V.OUT / 'plan_montage_pince_v5.pdf') as pdf:
        page_pieces(pdf)
        for n, (titre, il_faut, faire, attention, leg, f) in enumerate(ETAPES, 1):
            fig = plt.figure(figsize=(16.5, 11.7)); fig.patch.set_facecolor('white'); f(fig)
            PM.mise_en_page(fig, n, len(ETAPES), titre, il_faut, faire, attention, leg)
            fig.savefig(V.OUT / f'plan_montage_v5_{n:02d}.png', dpi=90); pdf.savefig(fig); plt.close(fig)
    print('ok', len(ETAPES), 'étapes')
