"""Plan de montage illustré du COUDE du bras 2 : une page par étape (PDF + PNG), même présentation que le socle et l'épaule.
Demandé par Nicolas le 04/12/2026. Épaule STS3095 déjà montée (socle n° 11, épaule n° 12) ; le coude est un STS3215, n° 13.
Les pièces sont celles du bras 1 (berceau à inserts à parois hautes, bride, fourche V1.2) : seul l'ordre est rappelé ici.
Lancer après generer_epaule_3095.py."""
import sys, os, math
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import plan_montage_epaule_outils as PM
import generer_epaule_3095 as G
E = PM.E; F = E.F
C = {'berceau': '#5b8bd6', 'bride': '#9b6fd0', 'bas': '#f0a030', 'haut': '#e0602a', 'servo': '#3a3a3a', 'fbas': '#2f9fae', 'fhaut': '#1f6f7a'}
GRIS, GRIS_SERVO, LAITON, NOIR = PM.GRIS, PM.GRIS_SERVO, PM.LAITON, PM.NOIR
T = lambda m, d: m.translate(d)
XC = E.L_BRAS                                   # axe du coude, dans le repère de l'épaule : 120 mm devant l'axe de l'épaule
Y0 = E.Y_AVANT_BRAS + G.DY                      # dessous de la fourche de l'avant-bras
Y_BAS_INT, Y_HAUT_INT, Y1 = Y0 + F.plaque_T, Y0 + F.z_haut, Y0 + F.z_haut + F.plaque_T
YJ = Y0 + F.plaque_T + F.demi_H                 # dessus des demi-entretoises de la moitié basse (là où vont ses 4 inserts)
DISQUE = [(XC + F.cercle_trous / 2 * math.cos(math.radians(45 + 90 * k)), F.cercle_trous / 2 * math.sin(math.radians(45 + 90 * k))) for k in range(4)]
ENT = [(XC + x + l / 2, s * F.vis_M3_Y) for x, l in ((F.entretoise_A_X, F.entretoise_A_L), (F.ent_B_X, F.entretoise_B_L)) for s in (1, -1)]
COLONNES = [(95.1, 19.4), (95.1, -19.4)]        # vis de la bride du coude, en haut des deux colonnes du berceau
Y_COL = 127.9                                   # dessus des colonnes (dessous de la bride)

def moitie(haut):
    """Une moitié de la fourche V1.2 (plaque + ses deux demi-entretoises), à sa place sur le bras, avant-bras dans l'axe."""
    zp = F.z_haut if haut else 0
    d = E.box(0, zp, -F.plaque_W / 2, F.avant_bras_L, zp + F.plaque_T, F.plaque_W / 2) + E.cyl_y(0, 0, zp, zp + F.plaque_T, 2 * F.bout_R)
    zb = F.plaque_T + F.demi_H + F.jeu_serrage if haut else F.plaque_T
    for x, l in ((F.entretoise_A_X, F.entretoise_A_L), (F.ent_B_X, F.entretoise_B_L)): d += E.box(x, zb, -F.plaque_W / 2, x + l, zb + F.demi_H, F.plaque_W / 2)
    d = d.translate((XC, Y0, 0))
    for x, z in DISQUE: d -= PM.cy(x, z, Y0 - 1, Y1 + 1, F.vis_disque_D, 16)
    d -= PM.cy(XC, 0, Y0 - 1, Y1 + 1, F.centre_D, 24)
    for x, z in ENT: d -= PM.cy(x, z, Y0 - 1, Y1 + 1, F.vis_M3_D if haut else F.insert_D, 16)
    return d
F_BAS, F_HAUT = moitie(False), moitie(True)
SERVO = G.SERVO_COUDE
EPAULE_GRIS = [(G.BRAS_BAS, GRIS), (G.BRAS_HAUT, GRIS)]
ETAPES = []
def etape(titre, il_faut, faire, attention=None, leg=()):
    def deco(f): ETAPES.append((titre, il_faut, faire, attention, leg, f)); return f
    return deco

@etape('Le servo du coude, tout seul', ['un servo STS3215 neuf', 'la carte + 12 V', 'le logiciel FD', 'tester_coude_bras2.bat'],
       ['12 V coupé : débranche le bras 2 de la carte, branche CE servo seul (neuf, il porte le n° 1).',
        'Remets le 12 V. Dans FD : donne-lui le n° 13. Ferme FD.',
        'Lance bras\\tester_coude_bras2.bat. Il propose de régler les butées (908 et 3188) : réponds o.',
        'Tape c : le servo va au CENTRE. Tape q, coupe le 12 V, débranche.',
        'Ne tourne plus le palonnier à la main jusqu\'à la fin du montage.'],
       'Centre (2048) = avant-bras dans le prolongement du haut du bras. Tout le montage se fait dans cette position.',
       [(C['servo'], 'servo du coude (n° 13)')])
def e1(fig):
    ax, = PM.panneaux(fig, 1); PM.dessiner(ax, [(SERVO, C['servo'])], vue=(26, 52), marge=0.9)
    PM.etiquette(ax, (XC, 128.4, 0), 'palonnier\n(côté de la moitié HAUTE)', (130, 60)); PM.etiquette(ax, (XC, 93.4, 0), 'dessous : disque libre\n(côté de la moitié BASSE)', (-150, -90))

@etape('Les 10 inserts', ['le berceau du coude', 'la moitié basse de la fourche', '10 inserts M3, fer à 230 °C'],
       ['Berceau : 4 inserts dans le socle, par la face PLATE qui ira contre la platine. Au ras de cette face.',
        'Berceau : 2 inserts en haut des deux colonnes (pour la bride).',
        'Moitié basse de la fourche : 4 inserts sur le dessus de ses 2 blocs (les demi-entretoises).',
        'Chaque insert bien droit.'],
       'Tes nouveaux inserts font 5,7 mm et le socle du berceau 5 mm : s\'ils dépassent, c\'est côté servo. Vérifie alors que rien ne dépasse du côté de la platine.',
       [(C['berceau'], 'berceau du coude'), (C['fbas'], 'moitié basse de la fourche')])
def e2(fig):
    a1, a2, a3 = PM.panneaux(fig, 3, ['A. Socle du berceau : 4', 'B. Haut des colonnes : 2', 'C. Moitié basse : 4'])[:3]
    PM.dessiner(a1, [(G.BERCEAU_COUDE, C['berceau'])] + [(PM.insert(x, z, G.Y_FACE - 12, 1), LAITON) for x, z in G.TROUS_PLATINE], vue=(18, -62), marge=0.8)
    for x, z in G.TROUS_PLATINE: PM.guide(a1, (x, G.Y_FACE - 12, z), (x, G.Y_FACE, z))
    PM.dessiner(a2, [(G.BERCEAU_COUDE, C['berceau'])] + [(PM.insert(x, z, Y_COL + 14, -1), LAITON) for x, z in COLONNES], vue=(30, 50), marge=0.8)
    for x, z in COLONNES: PM.guide(a2, (x, Y_COL + 14, z), (x, Y_COL, z))
    PM.dessiner(a3, [(F_BAS, C['fbas'])] + [(PM.insert(x, z, YJ + 14, -1), LAITON) for x, z in ENT], vue=(30, 62), marge=0.8)
    for x, z in ENT: PM.guide(a3, (x, YJ + 14, z), (x, YJ, z))

@etape('La moitié basse sur le disque libre (servo sur la table)', ['le servo (au centre)', 'le disque libre du sachet', 'la moitié basse', '4 vis M2,5 × 6 du coffret'],
       ['Enfonce le disque libre sur le petit cylindre du DESSOUS du servo.',
        'Pose la moitié basse dessus, blocs (inserts) tournés vers le servo, l\'avant-bras partant du côté OPPOSÉ au grand bout du boîtier.',
        '4 vis M2,5 × 6 par l\'extérieur, dans les 4 trous autour du centre. Serre en croix, sans forcer.'],
       'À faire MAINTENANT, servo sur la table : une fois le servo dans son berceau, ces 4 vis sont contre le socle, on ne les atteint plus.',
       [(C['fbas'], 'moitié basse'), (C['servo'], 'servo')])
def e3(fig):
    ax, = PM.panneaux(fig, 1)
    PM.dessiner(ax, [(SERVO, C['servo']), (T(F_BAS, (0, -16, 0)), C['fbas'])] + [(PM.vis(x, z, Y0 - 34, 6, 1, d=2.5), NOIR) for x, z in DISQUE], vue=(18, -60), marge=0.7)
    for x, z in DISQUE: PM.guide(ax, (x, Y0 - 34, z), (x, Y0, z))
    PM.etiquette(ax, (XC + 85, Y0 - 16, 0), 'moitié basse', (60, -90)); PM.etiquette(ax, (XC - 30, 100, 0), 'grand bout\ndu servo', (-130, 50))
    PM.etiquette(ax, (XC + 56, YJ - 16, 0), 'blocs vers\nle servo', (40, 110))

@etape('La moitié haute, puis les 4 longues vis', ['la moitié haute (celle qui a un petit patin rond)', '4 vis M2,5 × 6', '4 vis M3 × 30'],
       ['Pose la moitié haute sur le palonnier, patin rond contre le palonnier, bien alignée sur la moitié basse.',
        'Avant-bras DANS L\'AXE du boîtier du servo (le servo est au centre).',
        '4 vis M2,5 × 6 dans le palonnier, par l\'extérieur. Serre en croix.',
        '4 vis M3 × 30 dans les blocs : elles se vissent dans les inserts de la moitié basse. Doucement, en croix, un peu chacune.'],
       'Il reste 0,4 mm de jour entre les blocs avant serrage : il se ferme en serrant. Arrête-toi dès que ça plaque, sans écraser.',
       [(C['fhaut'], 'moitié haute'), (C['fbas'], 'moitié basse (déjà posée)')])
def e4(fig):
    ax, = PM.panneaux(fig, 1); d = 22
    PM.dessiner(ax, [(SERVO, GRIS_SERVO), (F_BAS, GRIS), (T(F_HAUT, (0, d, 0)), C['fhaut'])]
                + [(PM.vis(x, z, Y1 + d + 26, 6, -1, d=2.5), NOIR) for x, z in DISQUE] + [(PM.vis(x, z, Y1 + d + 44, 30, -1), NOIR) for x, z in ENT], vue=(24, 55), marge=0.62)
    for x, z in DISQUE: PM.guide(ax, (x, Y1 + d + 26, z), (x, Y1, z))
    for x, z in ENT: PM.guide(ax, (x, Y1 + d + 44, z), (x, YJ, z))
    PM.etiquette(ax, (XC, Y1 + d + 26, 8), '4 vis M2,5 × 6', (-150, 50)); PM.etiquette(ax, (XC + 112, Y1 + d + 44, 6), '4 vis M3 × 30', (40, 80))

@etape('Le berceau du coude sur la platine', ['l\'épaule montée (haut du bras fermé)', 'le berceau du coude', '4 vis M3 × 10'],
       ['D\'ABORD : contrôle le serrage des 4 vis M3 × 30 du haut du bras. Le socle du berceau va recouvrir 2 de leurs têtes.',
        'Pose le socle du berceau sur la face EXTÉRIEURE de la platine (dessin A), la place du servo tournée vers l\'épaule.',
        'Les 4 vis M3 × 10 entrent par la face intérieure (dessin B), de chaque côté de la moitié basse du bras, dans les inserts du socle.',
        'Serre en croix.'],
       'Sur le dessin B, le servo de l\'épaule et son berceau ne sont pas montrés, pour y voir clair.',
       [(C['berceau'], 'berceau du coude'), (C['haut'], 'haut du bras (moitié haute, avec la platine)')])
def e5(fig):
    a1, a2 = PM.panneaux(fig, 2, ['A. Face extérieure : le berceau', 'B. Face intérieure : les 4 vis'])
    dy = 28
    PM.dessiner(a1, [(G.BRAS_HAUT, C['haut']), (G.BRAS_BAS, GRIS), (T(G.BERCEAU_COUDE, (0, dy, 0)), C['berceau'])], vue=(28, 55), marge=0.6)
    for x, z in G.TROUS_PLATINE: PM.guide(a1, (x, G.Y_FACE, z), (x, G.Y_FACE + dy, z))
    PM.etiquette(a1, (130, G.Y_FACE, -28), 'platine', (60, -60)); PM.etiquette(a1, (110, G.Y_FACE + dy + 45, 20), 'berceau du coude', (60, 60))
    yi = G.Y_FACE - G.EP_HAUT
    PM.dessiner(a2, [(G.BRAS_HAUT, C['haut']), (G.BRAS_BAS, GRIS), (G.BERCEAU_COUDE, GRIS)] + [(PM.vis(x, z, yi - 18, 10, 1), NOIR) for x, z in G.TROUS_PLATINE], vue=(20, -125), marge=0.6)
    for x, z in G.TROUS_PLATINE: PM.guide(a2, (x, yi - 18, z), (x, yi, z))
    PM.etiquette(a2, (G.TROUS_PLATINE[0][0], yi - 20, 22), '4 vis M3 × 10', (90, -60))

@etape('Les câbles, le servo dans son berceau, la bride', ['le servo avec sa fourche', '2 câbles de servo', 'la bride du berceau', '2 vis M3 × 10'],
       ['CÂBLES D\'ABORD : branche 2 câbles sur les 2 prises du servo (un vers l\'épaule, un pour le poignet). Après, on ne les atteint plus.',
        'Descends le servo dans le berceau, dessous du servo vers le socle : la moitié basse passe entre le socle et le servo.',
        'Câbles couchés dans la rainure, un de chaque côté. Le servo doit se poser à fond, sans forcer.',
        'Pose la bride sur les deux colonnes : 2 vis M3 × 10. Le servo ne doit plus bouger.'],
       'L\'avant-bras passe À CÔTÉ du haut du bras, jamais dedans. Câble épaule → coude : laisse une boucle souple près de l\'axe de l\'épaule.',
       [(C['servo'], 'servo du coude'), (C['fbas'], 'fourche (avant-bras)'), (C['bride'], 'bride')])
def e6(fig):
    a1, a2 = PM.panneaux(fig, 2, ['A. Le servo descend dans le berceau', 'B. La bride'])
    h = (0, 46, 0)
    PM.dessiner(a1, EPAULE_GRIS + [(G.BERCEAU_COUDE, GRIS)] + [(T(SERVO, h), C['servo']), (T(F_BAS, h), C['fbas']), (T(F_HAUT, h), C['fhaut'])], vue=(26, 58), marge=0.55)
    for x in (95, 125): PM.guide(a1, (x, 93.4 + 46, 0), (x, 93.4, 0))
    PM.dessiner(a2, EPAULE_GRIS + [(G.BERCEAU_COUDE, GRIS), (SERVO, GRIS_SERVO), (F_BAS, GRIS), (F_HAUT, GRIS), (T(G.BRIDE_COUDE, (0, 24, 0)), C['bride'])]
                + [(PM.vis(x, z, Y_COL + 5.4 + 40, 10, -1), NOIR) for x, z in COLONNES], vue=(26, 58), marge=0.55)
    for x, z in COLONNES: PM.guide(a2, (x, Y_COL + 45, z), (x, Y_COL, z))
    PM.etiquette(a2, (95, Y_COL + 24, 0), 'bride', (-110, 70))

@etape('Contrôle à la main, niveau, puis essai au moteur', ['le bras monté, servos DÉBRANCHÉS', 'ton téléphone (niveau)', 'ensuite : tester_coude_bras2.bat'],
       ['À la main : plie l\'avant-bras des deux côtés. Aucun point dur, aucun frottement, aucun câble tendu.',
        'Aucun jeu entre la fourche et le servo, ni entre le servo et le berceau.',
        'Niveau : téléphone contre le flanc de l\'avant-bras, bras au repos. Note la valeur (haut du bras : 0,6°).',
        'Essai : 12 V coupé, branche le coude à la suite de l\'épaule. Remets le 12 V, lance bras\\tester_coude_bras2.bat : c, puis g et d.'],
       'Pendant l\'essai du coude, l\'épaule n\'est PAS tenue par son servo : pose le haut du bras sur une cale, ou tiens-le.',
       [(C['fbas'], 'avant-bras'), (C['servo'], 'servo du coude')])
def e7(fig):
    a1, a2 = PM.panneaux(fig, 2, ['Coude plié d\'un côté (−60°)', 'Coude plié de l\'autre côté (+60°)'])
    for ax, gamma in ((a1, -60), (a2, 60)):
        t = lambda m: E.tourner_y(T(m, (-XC, 0, 0)), gamma).translate((XC, 0, 0))
        PM.dessiner(ax, EPAULE_GRIS + [(G.BERCEAU_COUDE, C['berceau']), (G.BRIDE_COUDE, C['bride']), (SERVO, C['servo']), (t(F_BAS), C['fbas']), (t(F_HAUT), C['fhaut'])], vue=(24, 58), marge=0.6)

def page_pieces(pdf):
    fig = plt.figure(figsize=(16.5, 11.7)); fig.patch.set_facecolor('white')
    fig.suptitle('Coude du bras 2 : les pièces. Chaque pièce garde SA couleur dans tout le plan', fontsize=19, weight='bold', y=0.985)
    for k, (nom, m, c, q, vue) in enumerate([('Berceau du coude  (epaule/sortie/berceau_a_inserts.stl)', G.BERCEAU_COUDE, C['berceau'], '× 1', (28, 50)),
                                             ('Bride  (epaule/sortie/bride_berceau.stl)', G.BRIDE_COUDE, C['bride'], '× 1', (30, 48)),
                                             ('Servo STS3215, n° 13', SERVO, C['servo'], '× 1', (26, 52)),
                                             ('Fourche, moitié BASSE  (fourche_basse_V1_2.stl)', F_BAS, C['fbas'], '× 1', (30, 62)),
                                             ('Fourche, moitié HAUTE  (fourche_haute_V1_2.stl)', F_HAUT, C['fhaut'], '× 1', (28, -60))]):
        ax = fig.add_subplot(2, 3, k + 1, projection='3d'); PM.dessiner(ax, [(m, c)], vue=vue, marge=0.72); ax.set_title(f'{nom}  {q}', fontsize=11.5, weight='bold', color=c)
    fig.text(0.03, 0.03, 'Visserie : 10 inserts M3 (4 socle du berceau, 2 colonnes, 4 moitié basse) · 6 vis M3 × 10 (4 berceau sur la platine, 2 bride) · 4 vis M3 × 30 (fourche) ·\n'
             '8 vis M2,5 × 6 du coffret (4 par disque) · le disque libre fourni avec le servo.  Fourche : dossier coude-sts3215/outputs/coude_v1_2 (PAS coude_v1).\n'
             'Dans les étapes : EN COULEUR = ce que tu poses maintenant · GRIS = déjà monté · pointillés rouges = où va la vis.  Numéros du bras 2 : socle 11, épaule 12, coude 13.', fontsize=12.5)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.92, bottom=0.12, hspace=0.15, wspace=0.02)
    fig.savefig(G.OUT / 'plan_montage_coude_bras2_00.png', dpi=90); pdf.savefig(fig); plt.close(fig)

if __name__ == '__main__':
    with PdfPages(G.OUT / 'plan_montage_coude_bras2.pdf') as pdf:
        page_pieces(pdf)
        for n, (titre, il_faut, faire, attention, leg, f) in enumerate(ETAPES, 1):
            fig = plt.figure(figsize=(16.5, 11.7)); fig.patch.set_facecolor('white'); f(fig)
            PM.mise_en_page(fig, n, len(ETAPES), titre, il_faut, faire, attention, leg)
            fig.savefig(G.OUT / f'plan_montage_coude_bras2_{n:02d}.png', dpi=90); pdf.savefig(fig); plt.close(fig)
    print('ok', len(ETAPES), 'étapes')
