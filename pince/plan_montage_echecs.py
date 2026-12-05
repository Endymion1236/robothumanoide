"""Plan de montage illustré de la petite pince « échecs » du bras 2 : une page par étape, PDF + PNG. PROTOTYPE."""
import sys, os, math
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); sys.path.insert(0, os.path.join(ICI, '..', 'epaule'))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import generer_pince_echecs as Q, plan_montage_epaule_outils as PM
from generer_pince_echecs import cyl, cyl_x
C = {'base': '#c9a35a', 'servo': '#3a3a3a', 'haut': '#7fb069', 'A': '#e0602a', 'B': '#5b8bd6', 'roul': '#b8b8c8', 'rot': '#555555'}
GRIS, GS, NOIR, LAITON = PM.GRIS, PM.GRIS_SERVO, PM.NOIR, PM.LAITON
T = lambda m, dz: m.translate((0, 0, dz))
def vis_haut(x, y, z_bas, L, d=3.0): return cyl(x, y, z_bas, z_bas + L, d, 12) + cyl(x, y, z_bas + L, z_bas + L + d, d * 1.8, 20)
def vis_bas(x, y, z_haut, L, d=3.0): return cyl(x, y, z_haut - L, z_haut, d, 12) + cyl(x, y, z_haut - L - d, z_haut - L, d * 1.8, 20)
def vis_x(y, z, x_tete, L, d=2.5): return cyl_x(x_tete - L, x_tete, y, z, d, 12) + cyl_x(x_tete, x_tete + d, y, z, d * 1.8, 20)
def insert(x, y, z_haut): return cyl(x, y, z_haut - 5.7, z_haut, 4.6, 20) - cyl(x, y, z_haut - 5.8, z_haut + 0.1, 2.6, 12)
def ecrou(x, y, z): return cyl(x, y, z, z + 4.0, 6.3, 6)
VA = [(Q.A_C[0] + Q.CERCLE_TROUS / 2 * math.cos(math.radians(45 + 90 * k)), Q.A_C[1] + Q.CERCLE_TROUS / 2 * math.sin(math.radians(45 + 90 * k))) for k in range(4)]
PALONNIER_ROT = cyl_x(Q.X_PAL - 4.3, Q.X_PAL, 0, 0, 19.7) + cyl_x(Q.X_PAL - 25, Q.X_PAL - 4.3, 0, 0, 24)
CADRE = (30, 150, -45, 45, -45, 40)
ETAPES = []
def etape(titre, il_faut, faire, attention=None, leg=()):
    def deco(f): ETAPES.append((titre, il_faut, faire, attention, leg, f)); return f
    return deco

@etape('Les 5 inserts', ['la base, l\'engrenage A (4 trous autour du centre)', '5 inserts M3 longs (5,7 × Ø 4,6)', 'le fer à souder avec sa panne à inserts'],
       ['Base : un insert en tête de chacun des 4 poteaux ronds.', 'Engrenage A : un insert au centre de la face SANS patin (la face plate).',
        'Enfonce chaque insert bien droit, jusqu\'à ce qu\'il affleure, puis laisse refroidir.'],
       'L\'insert de A ne doit pas déboucher de l\'autre côté : arrête-toi dès qu\'il affleure.', [(C['base'], 'base'), (C['A'], 'engrenage A')])
def e1(fig):
    a1, a2 = PM.panneaux(fig, 2, ['A. Base : 4 poteaux', 'B. Engrenage A : au centre'])
    PM.dessiner(a1, [(Q.BASE, C['base'])] + [(insert(x, y, Q.ZH0 + 12), LAITON) for x, y in Q.POTEAUX], vue=(35, -60), marge=0.7)
    for x, y in Q.POTEAUX: PM.guide(a1, (x, y, Q.ZH0 + 6), (x, y, Q.ZH0))
    PM.dessiner(a2, [(Q.ENG_A, C['A']), (insert(*Q.A_C, Q.Z1 + 12), LAITON)], vue=(35, -60), marge=0.8)
    PM.guide(a2, (*Q.A_C, Q.Z1 + 6), (*Q.A_C, Q.Z1))

@etape('La base sur le servo de rotation (n° 15)', ['la base', '4 vis M2,5 × 8 (coffret)', 'le servo de rotation du poignet, monté et étalonné'],
       ['Mets le servo de rotation à son milieu (tester_poignet_bras2, commande m), puis coupe le 12 V.',
        'Pose le petit col rond de la base sur le palonnier, le berceau vers le BAS quand le poignet est droit.',
        'Tourne-la jusqu\'à voir les 4 trous du palonnier au fond des 4 puits.', 'Visse les 4 M2,5 × 8 par l\'avant, à tour de rôle, sans forcer.'],
       'À faire AVANT de mettre le servo de la pince : une fois posé, il cache ces 4 vis.', [(C['base'], 'base')])
def e2(fig):
    ax, = PM.panneaux(fig, 1); dx = 25
    pcs = [(PALONNIER_ROT, GS), (Q.BASE.translate((dx, 0, 0)), C['base'])] + [(vis_x(y, z, Q.X_PAL + Q.SOUS_TETE + dx + 12, 8), NOIR) for y, z in Q.P.TROUS]
    PM.dessiner(ax, pcs, vue=(25, -50), cadre=(10, 150, -45, 45, -45, 40), marge=0.62)
    for y, z in Q.P.TROUS: PM.guide(ax, (Q.X_PAL + dx + 4, y, z), (Q.X_PAL, y, z))
    PM.etiquette(ax, (Q.X_PAL - 5, 0, 12), 'palonnier du\nservo de rotation', (-60, 70)); PM.etiquette(ax, (Q.XP1 + dx + 10, 6, 6), '4 × M2,5 × 8', (80, 80))

@etape('Les 3 roulements', ['3 roulements 623', 'la base (déjà sur le poignet)', 'la plaque du haut'],
       ['Base : enfonce 1 roulement dans le logement rond de la plaque du bas, par le HAUT, jusqu\'au fond.',
        'Plaque du haut : retourne-la et enfonce 2 roulements par la face du DESSOUS (celle où l\'on voit les 2 grands trous ronds).',
        'Pousse sur la bague extérieure, avec le pouce ou une douille, jamais sur le milieu.'],
       'Ils entrent un peu serrés (0,1 mm). Si un roulement entre sans forcer du tout, dis-le : il pourrait sortir.', [(C['roul'], 'roulement 623'), (C['haut'], 'plaque du haut')])
def e3(fig):
    a1, a2 = PM.panneaux(fig, 2, ['A. Plaque du bas (base)', 'B. Plaque du haut, vue de dessous'])
    bx, by = Q.B_C
    PM.dessiner(a1, [(Q.BASE, GRIS), (T(Q.ROULEMENTS[2], 16), C['roul'])], vue=(50, -70), cadre=(bx - 30, bx + 30, by - 25, by + 25, -20, 20), marge=0.9)
    PM.guide(a1, (bx, by, Q.Z0 + 12), (bx, by, Q.Z0 - 4))
    h = Q.HAUT.rotate((180, 0, 0)); r = [m.rotate((180, 0, 0)).translate((0, 0, 14)) for m in Q.ROULEMENTS[:2]]
    PM.dessiner(a2, [(h, C['haut'])] + [(m, C['roul']) for m in r], vue=(35, -60), marge=0.75)

@etape('Le servo de la pince (n° 14) dans son berceau', ['le servo STS3215 n° 14, déjà numéroté SEUL sur la carte et mis au milieu', 'un câble de servo'],
       ['Branche le câble AVANT de poser le servo.', 'Palonnier vers le haut et vers les doigts, descends le servo tout droit dans le berceau.',
        'Le câble sort par la fente ouverte du côté (côté engrenage A), puis repart vers l\'arrière. Si la prise est du mauvais côté, dis-le-moi.', 'Le servo touche le fond et la plaque arrière : il ne doit pas pouvoir avancer ni reculer.'],
       'Jamais brancher ou débrancher le câble avec le 12 V allumé.', [(C['servo'], 'servo de la pince')])
def e4(fig):
    ax, = PM.panneaux(fig, 1)
    PM.dessiner(ax, [(PALONNIER_ROT, GS), (Q.BASE, GRIS), (T(Q.SERVO, 40), C['servo'])], vue=(30, -60), cadre=(30, 150, -45, 45, -45, 70), marge=0.62)
    PM.guide(ax, (Q.XG, Q.RP, Q.ZPL + 38), (Q.XG, Q.RP, Q.ZPL))
    PM.etiquette(ax, (sum(Q.CABLE_X) / 2, Q.YS1 + 3, Q.ZS0 + 10), 'fente du câble', (110, -40))

@etape('L\'engrenage A sur le palonnier', ['l\'engrenage A (avec son insert)', '4 vis M2,5 × 8 (coffret)'],
       ['Le patin rond de A (côté sans insert) se pose sur le palonnier du servo de la pince.', 'Tourne A pour que son doigt pointe tout droit vers l\'avant, dans l\'axe de la pince.',
        'Visse les 4 M2,5 × 8 au fond des 4 puits, à tour de rôle.'],
       'Le doigt n\'a pas besoin d\'être pile droit : le programme réglera le milieu. À un cran près, c\'est bon.', [(C['A'], 'engrenage A')])
def e5(fig):
    ax, = PM.panneaux(fig, 1); dz = 22
    pcs = [(PALONNIER_ROT, GS), (Q.BASE, GRIS), (Q.SERVO, GS), (Q.ROULEMENTS[2], GRIS), (T(Q.ENG_A, dz), C['A'])] + [(vis_haut(x, y, Q.ZPL + Q.SOUS_TETE + dz + 10, 8, 2.5), NOIR) for x, y in VA]
    PM.dessiner(ax, pcs, vue=(35, -60), cadre=CADRE, marge=0.62)
    for x, y in VA: PM.guide(ax, (x, y, Q.Z1 + dz + 8), (x, y, Q.ZPL))

@etape('L\'engrenage B et son axe', ['l\'engrenage B (un seul trou au centre)', '1 vis M3 × 25'],
       ['Pose B à côté de A, les dents engrenées, pour que les deux doigts soient SYMÉTRIQUES (même angle des deux côtés).',
        'Si ce n\'est pas symétrique, soulève B et décale-le d\'une dent.', 'Passe la vis M3 × 25 par le DESSOUS, dans le roulement du bas, puis dans B : la tête vient contre le roulement.'],
       'Tiens la vis par en dessous tant que la plaque du haut n\'est pas posée.', [(C['B'], 'engrenage B'), (NOIR, 'vis M3 × 25')])
def e6(fig):
    ax, = PM.panneaux(fig, 1); dz = 22
    pcs = [(PALONNIER_ROT, GS), (Q.BASE, GRIS), (Q.SERVO, GS), (Q.ROULEMENTS[2], GRIS), (Q.ENG_A, GRIS), (T(Q.ENG_B, dz), C['B']), (vis_bas(*Q.B_C, Q.ZB0 - 1.5 - 12 + 25, 25), NOIR)]
    PM.dessiner(ax, pcs, vue=(35, -60), cadre=CADRE, marge=0.62)
    PM.guide(ax, (*Q.B_C, Q.Z1 + dz), (*Q.B_C, Q.Z1)); PM.etiquette(ax, (*Q.B_C, Q.ZB0 - 20), 'M3 × 25 par dessous', (-90, -40))

@etape('La plaque du haut', ['la plaque du haut (avec ses 2 roulements)', '1 vis M3 × 10 (axe de A)', '1 écrou frein M3 (axe de B)', '4 vis M3 × 10 (poteaux)'],
       ['Descends la plaque : la vis de B traverse son roulement, le roulement de A vient au-dessus de A.', 'M3 × 10 au centre de A, dans son insert.',
        'Écrou frein sur la vis de B : serre jusqu\'au contact, puis vérifie que B tourne encore librement.', '4 M3 × 10 dans les poteaux.'],
       'Si les doigts deviennent durs en serrant, desserre l\'écrou frein d\'un quart de tour.', [(C['haut'], 'plaque du haut'), (NOIR, 'vis et écrou')])
def e7(fig):
    ax, = PM.panneaux(fig, 1); dz = 25
    pcs = [(PALONNIER_ROT, GS), (Q.BASE, GRIS), (Q.SERVO, GS), (Q.ENG_A, GRIS), (Q.ENG_B, GRIS), (T(Q.HAUT, dz), C['haut'])] + [(T(m, dz), C['roul']) for m in Q.ROULEMENTS[:2]]
    pcs += [(vis_haut(*Q.A_C, Q.Z1 + 4 + dz + 8, 10), NOIR), (ecrou(*Q.B_C, Q.Z1 + 4 + dz + 10), NOIR)] + [(vis_haut(x, y, Q.ZH1 + dz + 8, 10), NOIR) for x, y in Q.POTEAUX]
    PM.dessiner(ax, pcs, vue=(35, -60), cadre=(30, 150, -45, 45, -45, 60), marge=0.62)
    for x, y in Q.POTEAUX: PM.guide(ax, (x, y, Q.ZH1 + dz + 8), (x, y, Q.ZH0))
    PM.etiquette(ax, (*Q.B_C, Q.Z1 + dz + 18), 'écrou frein', (-80, 50)); PM.etiquette(ax, (*Q.A_C, Q.Z1 + dz + 20), 'M3 × 10 (axe de A)', (90, 50))

@etape('Contrôle à la main', ['la pince montée', 'une pièce d\'échecs imprimée (un pion)'],
       ['12 V COUPÉ : tourne doucement un doigt à la main. Les deux doigts doivent s\'ouvrir et se fermer ensemble, sans point dur.',
        'Essaie de soulever un engrenage : il ne doit pas monter, ni pencher.', 'Ouvre en grand, glisse le pion entre les mâchoires au niveau du col, referme : il est tenu dans les deux rainures en V.',
        'Envoie-moi une photo : le programme de la pince (butées, étalonnage) se fait après.'],
       'Pas encore d\'essai au moteur : il faut d\'abord régler les butées de la pince dans le programme.', [(C['A'], 'engrenage A'), (C['B'], 'engrenage B')])
def e8(fig):
    ax, = PM.panneaux(fig, 1); a, b = Q.mobiles(Q.PHI_OUVERT)
    PM.dessiner(ax, [(PALONNIER_ROT, GS), (Q.BASE, GRIS), (Q.SERVO, GS), (Q.HAUT, GRIS), (a, C['A']), (b, C['B']), (Q.piece_en_place('pion'), '#eeeeee')], vue=(40, -50), cadre=(30, 190, -45, 45, -45, 40), marge=0.62)

def page_pieces(pdf):
    fig = plt.figure(figsize=(16.5, 11.7)); fig.patch.set_facecolor('white')
    fig.suptitle('Petite pince « échecs » du bras 2 (PROTOTYPE) : les pièces', fontsize=20, weight='bold', y=0.985)
    for k, (nom, m, c, vue) in enumerate([('Base  (supports « sur le plateau uniquement »)', Q.BASE, C['base'], (30, -60)), ('Plaque du haut  (sans support)', Q.HAUT, C['haut'], (35, -60)),
                                          ('Engrenage A : 4 trous autour du centre', Q.ENG_A, C['A'], (40, -60)), ('Engrenage B : 1 seul trou au centre', Q.ENG_B, C['B'], (40, -60))]):
        ax = fig.add_subplot(2, 2, k + 1, projection='3d'); PM.dessiner(ax, [(m, c)], vue=vue, marge=0.72); ax.set_title(nom, fontsize=14, weight='bold', color=c)
    fig.text(0.03, 0.03, 'Visserie : 8 × M2,5 × 8 · 5 × M3 × 10 · 1 × M3 × 25 + 1 écrou frein M3 · 5 inserts M3 longs · 3 roulements 623 · servo STS3215 n° 14.\n'
             'Dans les étapes : EN COULEUR = ce que tu poses maintenant · GRIS = déjà monté · pointillés rouges = où ça va.', fontsize=13)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.92, bottom=0.1, hspace=0.15, wspace=0.02)
    fig.savefig(Q.OUT / 'plan_montage_echecs_00.png', dpi=90); pdf.savefig(fig); plt.close(fig)

if __name__ == '__main__':
    with PdfPages(Q.OUT / 'plan_montage_pince_echecs.pdf') as pdf:
        page_pieces(pdf)
        for n, (titre, il_faut, faire, attention, leg, f) in enumerate(ETAPES, 1):
            fig = plt.figure(figsize=(16.5, 11.7)); fig.patch.set_facecolor('white'); f(fig)
            PM.mise_en_page(fig, n, len(ETAPES), titre, il_faut, faire, attention, leg)
            fig.savefig(Q.OUT / f'plan_montage_echecs_{n:02d}.png', dpi=90); pdf.savefig(fig); plt.close(fig)
    print('ok', len(ETAPES), 'étapes')
