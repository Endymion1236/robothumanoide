"""Petite pince À ENGRENAGES du bras 2, pour le jeu d'échecs « spécial Câlin » (05/12/2026). PROTOTYPE : rien d'imprimé.

Demande de Nicolas : « tout doit être fixé, rien ne doit sortir, ni les bras ni les engrenages ».
Défauts de la V3 qu'on ne veut plus revoir : engrenages qui montent ou descendent et sautent des dents, engrenage B qui
bascule sur son unique roulement, bras libres qui sortent de leur logement. Ce qui change ici :
  - les deux engrenages sont pris ENTRE DEUX PLAQUES (0,5 mm de jeu de chaque côté) : ils ne peuvent ni monter, ni
    descendre, ni pencher ;
  - chaque axe est tenu DES DEUX CÔTÉS : A par le servo dessous et un roulement 623 dans la plaque du dessus ; B par un
    623 dans la plaque du dessous et un 623 dans celle du dessus, serrés sur une vis M3 × 25 et un écrou frein ;
  - PLUS DE BRAS LIBRES : chaque doigt est d'une seule pièce avec son engrenage (doigts qui pivotent, pas parallèles :
    sur un col de Ø 14 toujours le même, c'est suffisant, et il n'y a plus rien qui puisse se décrocher) ;
  - grosses dents : module 1,5, 16 dents ; elles ne travaillent que sur un petit secteur (≈ 22° de course).
  - mâchoires à rainure en V : elles centrent le col des deux côtés ; la collerette sous le col (Ø 18) empêche la pièce
    de glisser vers le bas, la tête (Ø 22) de glisser vers le haut.

Pince montée sur le palonnier du servo de ROTATION du poignet (n° 15 au bras 2), comme `poignet_base_pince` : même col
Ø 19,8, mêmes 4 trous. Le servo de la pince (STS3215, n° 14) est couché dans un berceau, axe perpendiculaire à l'avant-bras.
Repère = celui de `poignet/generer_poignet.py` : X dans l'axe de l'avant-bras (vers les doigts), axe de rotation du poignet
= droite Y = 0, Z = 0. Les doigts serrent selon Y, dans le plan Z = 0 : la pièce saisie est SUR l'axe de rotation.

Mesures utilisées : servo STS3215 (README « Repères sur le servo »), inserts M3 de 5,7 × Ø 4,6 (logement Ø 4,0 × 6,5),
pièces d'échecs de `objets/generer_echecs.py`. NON MESURÉ : roulements 623 (cotes du catalogue 3 × 10 × 4, à vérifier
au pied à coulisse avant d'imprimer), écrou frein M3 (5,5 sur plats, 4 de haut, catalogue).
Lancer : python generer_pince_echecs.py → sortie/pince_echecs_*.stl, sortie/verification_pince_echecs.json"""
import sys, os, math, json
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI); sys.path.insert(0, os.path.join(ICI, '..', 'poignet')); sys.path.insert(0, os.path.join(ICI, '..', 'objets'))
from pathlib import Path
import numpy as np, manifold3d as mf, trimesh as tm
import generer_pince as G
from generer_pince import box, cyl, extruder, SL, SW, H_BAS, H_HAUT, HAUT_DEBUT, HAUT_ARC, AXE_BOUT, PAL_D, PAL_H, CERCLE_TROUS, BOSS_L, BOSS_W, BOSS_BORD, RELIEF, JEU, M3, M2_5
import generer_poignet as P
import generer_echecs as E

OUT = Path(ICI) / 'sortie'; OUT.mkdir(exist_ok=True)
def cyl_x(x0, x1, y, z, d, n=48): return mf.Manifold.cylinder(x1 - x0, d / 2, d / 2, n).rotate((0, 90, 0)).translate((x0, y, z))
def tourner_z(m, cx, cy, deg): return m.translate((-cx, -cy, 0)).rotate((0, 0, deg)).translate((cx, cy, 0))
def mesh(m): return G.mesh(m)

# ---------------- Visserie et pièces du commerce ----------------
ROUL_D, ROUL_EP = 10.1, 4.0         # roulement 623 : Ø 10 (logement serré de 0,1) × 4 — CATALOGUE, à mesurer
BAGUE_INT = 2.6                     # rayon du bossage qui appuie sur la bague intérieure seulement (bague ≈ Ø 5)
TROU_LEVRE, TROU_LEVRE_ECROU = 6.5, 7.2   # trou de la lèvre au bout d'un roulement : tête de vis Ø 5,5 / écrou frein (6,4 sur les angles)
INSERT_D, INSERT_P = 4.0, 6.5       # nouveaux inserts M3 de Nicolas (5,7 × Ø 4,6) : logement Ø 4,0 × 6,5
VIS_M25 = 8.0                       # vis M2,5 × 8 du coffret Okeno ; 2,5 mm de prise dans le palonnier (comme avant)
SOUS_TETE = VIS_M25 - 2.5           # 5,5 mm de plastique sous la tête
TETE_M25 = 5.4

# ---------------- Engrenages ----------------
MOD, DENTS = 1.5, 16
RP = MOD * DENTS / 2                # 12 : rayon primitif = demi-entraxe
RA = RP + MOD                       # 13,5 : rayon de tête
EP = 10.0                           # épaisseur des engrenages (Z de −5 à +5) : dents larges
Z0, Z1 = -EP / 2, EP / 2
GAP = 0.5                           # jeu entre engrenage et plaque
ZPL = Z0 - 1.0                      # dessus du palonnier du servo de la pince (patin de 1 mm sous l'engrenage A)

# ---------------- Base sur le palonnier de rotation ----------------
X_PAL, X_BASE = P.X_PAL, P.X_BASE   # 40,1 / 44,5 : le col reste dans Ø 19,8 tant qu'on est près du support du poignet
EP_PLAQUE = 6.0
XP1 = X_BASE + EP_PLAQUE            # devant de la plaque arrière (50,5)

# ---------------- Servo de la pince, couché ----------------
XS0 = XP1 + JEU                     # arrière du servo
XS1 = XS0 + SL                      # avant du servo
XG = XS1 - AXE_BOUT                 # axe du servo = axe de l'engrenage A (87,8)
A_C, B_C = (XG, RP), (XG, -RP)      # centres des engrenages
YS0, YS1 = RP - SW / 2, RP + SW / 2 # le servo est centré sous l'engrenage A
ZS_HAUT_PAL = ZPL - PAL_H           # dessus de la partie basse du servo (côté palonnier)
ZS0 = ZS_HAUT_PAL - H_BAS           # dessous du servo (−39,1)
ZS_HAUT = ZS0 + H_HAUT              # dessus de la partie haute (−6,1)
def servo(palonnier=True):
    s = box(XS0, YS0, ZS0, XS1, YS1, ZS_HAUT_PAL)
    s += box(XS0, YS0, ZS_HAUT_PAL, XG - (HAUT_DEBUT - AXE_BOUT), YS1, ZS_HAUT) - cyl(XG, RP, ZS0, ZS_HAUT + 1, 2 * HAUT_ARC)
    if palonnier: s += cyl(XG, RP, ZS_HAUT_PAL, ZPL, PAL_D)
    s += cyl(XG, RP, ZS0 - RELIEF, ZS0, 5.5)                                         # reliefs du dessous
    s += box(XS0 + BOSS_BORD, RP - BOSS_W / 2, ZS0 - RELIEF, XS0 + BOSS_BORD + BOSS_L, RP + BOSS_W / 2, ZS0)
    return s

# ---------------- Doigts ----------------
HAUT_MIN_DOIGT = 28.0 + 3.0         # tête du roi : 28 mm au-dessus du milieu du col ; + 3 mm de marge
V_PROF = 1.5                # rainure en V à 120° dans la mâchoire, 1,5 de profondeur
Y_FACE = E.R_COL / math.sin(math.radians(60)) - V_PROF     # 6,58 : face de la mâchoire quand elle serre un col de Ø 14
Y_BARRE0, Y_BARRE1 = 13.0, 19.0     # le doigt passe à 13 mm de l'axe : la tête (Ø 22, rayon 11) passe dedans
MACH_H = 6.0                        # hauteur de la mâchoire (le col fait 8)
XT = XG + RA + 2.5                  # devant des plaques
XJ = XT + HAUT_MIN_DOIGT            # milieu des mâchoires = milieu du col saisi
PHI_FERME, PHI_OUVERT = -7.0, 14.0  # course de chaque engrenage (0 = serre un col de Ø 14)

def doigt(s):
    """Doigt du côté s (+1 : engrenage A, −1 : B), position « serre un col de Ø 14 » (φ = 0)."""
    y = lambda a, b: (min(s * a, s * b), max(s * a, s * b))
    y0, y1 = y(Y_BARRE0, Y_BARRE1)
    m = box(XG, y0, Z0, XJ + MACH_H / 2, y1, Z1)                                    # barre
    y0, y1 = y(Y_FACE, Y_BARRE0 + 0.5)
    m += box(XJ - MACH_H / 2, y0, Z0, XJ + MACH_H / 2, y1, Z1)                       # mâchoire
    # rainure en V à 120°, le long de X
    m -= _rainure(s)
    # chanfreins à 45° sur les arêtes intérieures haut et bas de la mâchoire (elle glisse sur la tête ou la collerette)
    for xa, sens in ((XJ - MACH_H / 2, -1), (XJ + MACH_H / 2, 1)):
        c = 1.5
        tri = [(xa + sens * 0.01, s * (Y_FACE - 0.1)), (xa - sens * c, s * (Y_FACE - 0.1)), (xa + sens * 0.01, s * (Y_FACE + c))]
        if (sens * s) > 0: tri = tri[::-1]
        m -= extruder(tri, Z0 - 1, Z1 + 1)
    # bout extérieur de la barre arrondi au chanfrein
    c = 3.0
    tri = [(XJ + MACH_H / 2 + 0.01, s * (Y_BARRE1 + 0.01)), (XJ + MACH_H / 2 - c, s * (Y_BARRE1 + 0.01)), (XJ + MACH_H / 2 + 0.01, s * (Y_BARRE1 - c))]
    if s < 0: tri = tri[::-1]
    m -= extruder(tri, Z0 - 1, Z1 + 1)
    return m

def _rainure(s):
    """Prisme triangulaire (section dans le plan Y-Z) qui creuse la rainure en V de la mâchoire, le long de X."""
    w = (V_PROF + 0.1) * math.tan(math.radians(60))
    hull = [(XJ - MACH_H / 2 - 1, s * (Y_FACE - 0.1), -w), (XJ - MACH_H / 2 - 1, s * (Y_FACE - 0.1), w), (XJ - MACH_H / 2 - 1, s * (Y_FACE + V_PROF), 0),
            (XJ + MACH_H / 2 + 1, s * (Y_FACE - 0.1), -w), (XJ + MACH_H / 2 + 1, s * (Y_FACE - 0.1), w), (XJ + MACH_H / 2 + 1, s * (Y_FACE + V_PROF), 0)]
    return mf.Manifold.hull_points(hull)

def recess(c, z_face, sens):
    """Creux annulaire de 0,6 mm sur la face d'un engrenage : seule la bague INTÉRIEURE du roulement y appuie."""
    z0, z1 = (z_face - 0.6, z_face + 0.1) if sens > 0 else (z_face - 0.1, z_face + 0.6)
    return cyl(c[0], c[1], z0, z1, 12.0) - cyl(c[0], c[1], z0 - 1, z1 + 1, 2 * BAGUE_INT)

def engrenage_a():
    prof = G.profil_engrenage(dents=DENTS, module=MOD)
    m = extruder(prof, Z0, Z1).translate((A_C[0], A_C[1], 0)) + doigt(1)
    m += cyl(A_C[0], A_C[1], ZPL, Z0, 18)                                           # patin sur le palonnier
    m -= recess(A_C, Z1, 1)
    for k in range(4):                                                              # 4 vis M2,5 × 8 dans le palonnier
        a = math.radians(45 + 90 * k); x, y = A_C[0] + CERCLE_TROUS / 2 * math.cos(a), A_C[1] + CERCLE_TROUS / 2 * math.sin(a)
        m -= cyl(x, y, ZPL - 0.1, Z1 + 0.1, M2_5, 24); m -= cyl(x, y, ZPL + SOUS_TETE, Z1 + 0.1, TETE_M25, 24)
    m -= cyl(A_C[0], A_C[1], ZPL - 0.1, ZPL + 3.0, 7.0)                              # tête de la vis centrale du palonnier
    m -= cyl(A_C[0], A_C[1], Z1 - INSERT_P, Z1 + 0.1, INSERT_D, 32)                  # insert M3 de l'axe du haut
    return m

def engrenage_b():
    prof = [(x, -y) for x, y in reversed(G.profil_engrenage(dents=DENTS, module=MOD))]
    m = extruder(prof, Z0, Z1).rotate((0, 0, 180 / DENTS)).translate((B_C[0], B_C[1], 0)) + doigt(-1)
    m -= recess(B_C, Z1, 1); m -= recess(B_C, Z0, -1)
    m -= cyl(B_C[0], B_C[1], Z0 - 0.1, Z1 + 0.1, M3, 32)
    return m

# ---------------- Partie fixe ----------------
ZB1 = Z0 - GAP                      # dessus de la plaque du bas (−5,5)
ZB0 = ZB1 - 5.0                     # dessous (−10,5)
ZH0 = Z1 + GAP                      # dessous de la plaque du haut (5,5)
ZH1 = ZH0 + 5.0                     # dessus (10,5)
MUR = 3.0
Z_PLANCHER0 = ZS0 - RELIEF - JEU    # dessous du plancher = sous les reliefs du servo
CABLE_X = (XS0 + 17 - 1, XS0 + 29 + 1)   # fiche du câble, côté +Y (comme les fenêtres de la base V3)
POTEAUX = [(XG - 18.0, -6.0), (XS0 + 5.5, YS1 + JEU + MUR + 2.5), (XG + 12.0, -29.0), (XG + 12.0, 30.0)]
R_POT = 4.0

def base():
    m = mf.Manifold.cylinder(1.0, 9.0, 9.9, 64).rotate((0, 90, 0)).translate((X_PAL, 0, 0))       # patin en cône sur le palonnier
    m += cyl_x(X_PAL + 1.0, X_BASE + 0.1, 0, 0, 19.8, 64)                                         # col
    yb0, yb1 = YS0 - JEU - MUR, YS1 + JEU + MUR
    m += box(X_BASE, -12.0, Z_PLANCHER0, XP1, yb1, 10.0)                                          # plaque arrière
    m += box(X_BASE, yb1 - 0.1, Z_PLANCHER0, XP1, POTEAUX[1][1] + R_POT, ZH0)
    # berceau du servo : plancher, deux murs, mur avant (sous le palonnier)
    m += box(X_BASE, yb0, Z_PLANCHER0, XS1 + JEU + MUR, yb1, ZS0 - JEU)
    m += box(X_BASE, yb0, Z_PLANCHER0, XS1 + JEU + MUR, YS0 - JEU, ZB1)                           # mur côté B (monte jusqu'à la plaque du bas)
    m += box(X_BASE, YS1 + JEU, Z_PLANCHER0, XS1 + JEU + MUR, yb1, Z0 - 1.5)                       # mur côté A (sous l'engrenage A)
    m += box(XS1 + JEU, yb0, Z_PLANCHER0, XS1 + JEU + MUR, yb1, ZS_HAUT_PAL - 0.2)                 # mur avant
    m -= box(CABLE_X[0], YS1 - 4, ZS0 - 4, CABLE_X[1], yb1 + 1, ZH0 + 1)                           # fente du câble, ouverte vers le haut
    # fenêtres des reliefs du dessous du servo
    m -= cyl(XG, RP, Z_PLANCHER0 - 1, ZS0, 7.0)
    m -= box(XS0 + BOSS_BORD - 0.5, RP - BOSS_W / 2 - 0.5, Z_PLANCHER0 - 1, XS0 + BOSS_BORD + BOSS_L + 0.5, RP + BOSS_W / 2 + 0.5, ZS0)
    # plaque du bas, côté B : englobe le roulement de B et deux poteaux
    pts = []
    for (x, y), r in ((B_C, 9.0), (POTEAUX[0], R_POT + 2), (POTEAUX[2], R_POT + 2), ((XS0, -6.0), 2.0), ((XS0, YS0 - JEU - 0.01), 1.0), ((XT, YS0 - JEU - 0.01), 1.0)):
        pts += [(x + r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
    plaque = mf.Manifold.extrude(mf.CrossSection([pts]).hull(), ZB1 - ZB0).translate((0, 0, ZB0))
    plaque = plaque.translate((0, 0, 0)) - box(XS0 - 0.01, YS0 - JEU, ZB0 - 1, XS1 + 5, YS1 + 5, ZB1 + 1)
    m += plaque
    m += box(X_BASE, -12.0, ZB0, XS0 + 0.1, YS0 - JEU, ZB1)                                        # relie la plaque du bas à la plaque arrière
    # poteaux jusqu'à la plaque du haut, avec un insert en tête
    for i, (x, y) in enumerate(POTEAUX):
        z_pied = ZB0 if y < 0 else Z_PLANCHER0
        m += cyl(x, y, z_pied, ZH0, 2 * R_POT, 48)
        if i == 3: m += box(XS1 + JEU, YS1 + JEU, Z_PLANCHER0, x, y + R_POT, ZS_HAUT_PAL - 0.2) + box(x - R_POT, YS1 + JEU, Z_PLANCHER0, x + R_POT, y, Z0 - 1.5)
        m -= cyl(x, y, ZH0 - INSERT_P, ZH0 + 0.1, INSERT_D, 32)
    # roulement du bas de B : logement ouvert vers le haut, lèvre en dessous percée pour la tête de la vis
    m -= cyl(B_C[0], B_C[1], ZB1 - (ROUL_EP - GAP), ZB1 + 0.1, ROUL_D, 64)
    m -= cyl(B_C[0], B_C[1], ZB0 - 0.1, ZB1, TROU_LEVRE, 48)
    # 4 vis M2,5 × 8 dans le palonnier de rotation, têtes au fond de puits ouverts vers l'avant
    for y, z in P.TROUS:
        m -= cyl_x(X_PAL - 0.1, XP1 + 0.1, y, z, M2_5, 24)
        m -= cyl_x(X_PAL + SOUS_TETE, XP1 + 0.1, y, z, TETE_M25, 24)
    m -= cyl_x(X_PAL - 0.1, X_PAL + 3.0, 0, 0, 7.0)                                               # vis centrale du palonnier
    return m

def plaque_haut():
    pts = []
    for (x, y), r in ((A_C, 9.0), (B_C, 9.0), *((p, R_POT + 2) for p in POTEAUX)):
        pts += [(x + r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
    m = mf.Manifold.extrude(mf.CrossSection([pts]).hull(), ZH1 - ZH0).translate((0, 0, ZH0))
    for c, trou in ((A_C, TROU_LEVRE), (B_C, TROU_LEVRE_ECROU)):
        m -= cyl(c[0], c[1], ZH0 - 0.1, Z1 + ROUL_EP, ROUL_D, 64)          # logement ouvert vers le bas (le roulement dépasse de 0,5)
        m -= cyl(c[0], c[1], ZH0 - 0.1, ZH1 + 0.1, trou, 48)
    for x, y in POTEAUX: m -= cyl(x, y, ZH0 - 0.1, ZH1 + 0.1, M3, 24)
    return m

def roulement(c, z0):
    return cyl(c[0], c[1], z0, z0 + ROUL_EP, 10.0) - cyl(c[0], c[1], z0 - 1, z0 + ROUL_EP + 1, 3.0)

SERVO, BASE, HAUT = servo(), base(), plaque_haut()
ENG_A, ENG_B = engrenage_a(), engrenage_b()
ROULEMENTS = [roulement(A_C, Z1), roulement(B_C, Z1), roulement(B_C, Z0 - ROUL_EP)]

def mobiles(phi):
    """Engrenages à l'angle φ (degrés, + = ouvre). A tourne de +φ, B de −φ."""
    return tourner_z(ENG_A, A_C[0], A_C[1], phi), tourner_z(ENG_B, B_C[0], B_C[1], -phi)

def gap(a, b, cherche=5.0):
    if (a ^ b).volume() > 1e-3: return -1.0
    return a.min_gap(b, cherche)

def piece_en_place(nom, dy=0.0, dz=0.0, case=(0, 0), psi=0.0):
    """Pièce d'échecs placée sous la pince verticale : son col au niveau des mâchoires (X = XJ), case voisine (i, j)
    à 50 mm, ψ = rotation du poignet par rapport aux lignes de l'échiquier."""
    h, pied, zc = E.PIECES[nom]
    p = E.piece(nom)                                             # Z vers le haut, pied à z = 0
    p = p.translate((0, 0, -zc)).rotate((0, -90, 0))            # axe de la pièce sur X : pied vers +X, tête vers les engrenages
    a = math.radians(psi); i, j = case
    oy, oz = 50 * (i * math.cos(a) - j * math.sin(a)), 50 * (i * math.sin(a) + j * math.cos(a))
    return p.translate((XJ, oy + dy, oz + dz))

def apercu(phi_vue):
    """Deux vues à plat : de dessus (plaque du haut retirée) et de côté, pince ouverte, un pion entre les mâchoires."""
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection
    a, b = mobiles(phi_vue)
    fig, axes = plt.subplots(1, 2, figsize=(16, 7))
    for ax, (vue, axe_x, axe_y, objets, titre) in zip(axes, (
            ('dessus', 0, 1, [(BASE, '#c9c9c9'), (SERVO, '#555555'), (a, '#e8a23a'), (b, '#3a8ee8'), (piece_en_place('pion'), '#eeeeee')], 'De dessus (plaque du haut retirée)'),
            ('cote', 0, 2, [(BASE, '#c9c9c9'), (SERVO, '#555555'), (HAUT, '#9fd29f'), (a, '#e8a23a'), (piece_en_place('pion'), '#eeeeee')], 'De côté'))):
        prof = 2 if vue == 'dessus' else 1
        lum = np.array([0.3, -0.5, 0.8]) if vue == 'dessus' else np.array([0.3, -0.8, 0.5]); lum /= np.linalg.norm(lum)
        tris, cols, profs = [], [], []
        for m, c in objets:
            t = mesh(m); tri = t.vertices[t.faces]; n = t.face_normals
            vis = n[:, prof] > 0 if vue == 'dessus' else n[:, prof] < 0
            rgb = np.array(matplotlib.colors.to_rgb(c))
            g = (0.45 + 0.55 * np.clip(n[vis] @ lum, 0, 1))[:, None] * rgb
            tris.append(tri[vis][:, :, [axe_x, axe_y]]); cols.append(g); profs.append(tri[vis][:, :, prof].mean(axis=1) * (1 if vue == 'dessus' else -1))
        tri, col, pr = np.concatenate(tris), np.concatenate(cols), np.concatenate(profs); o = np.argsort(pr)
        ax.add_collection(PolyCollection(tri[o], facecolors=np.clip(col[o], 0, 1), edgecolors='none'))
        ax.set_xlim(X_PAL - 8, XJ + 25); ax.set_ylim(-48, 48) if vue == 'dessus' else ax.set_ylim(-48, 48)
        ax.set_aspect('equal'); ax.set_title(titre); ax.set_xlabel('mm (0 = bout de l\'avant-bras)')
        ax.axvline(XJ, color='#d22', lw=0.8, ls='--')
    fig.suptitle('Petite pince à engrenages « échecs » du bras 2 — PROTOTYPE, pince ouverte (trait rouge : milieu du col saisi)', fontsize=12)
    fig.savefig(OUT / 'apercu_pince_echecs.png', dpi=110, bbox_inches='tight'); plt.close(fig)

if __name__ == '__main__':
    r = {'etat': 'PROTOTYPE, rien d\'imprimé ; roulements 623 et écrou frein : cotes du catalogue, non mesurées'}
    # 0) contrôle du sens de la pièce d'échecs placée : col sur X = XJ, tête du côté des engrenages
    pion = piece_en_place('pion'); bb = pion.bounding_box()
    assert bb[0] < XJ - 10 and bb[3] > XJ + 30, f'pièce mal placée {bb}'
    # 1) pièces d'un seul bloc
    for nom, m in (('base', BASE), ('plaque_haut', HAUT), ('engrenage_a', ENG_A), ('engrenage_b', ENG_B)):
        assert len(m.decompose()) == 1, f'{nom} en plusieurs morceaux'
    # 2) servo à sa place, et il descend par le haut dans son berceau
    assert (BASE ^ SERVO).volume() < 0.01, 'la base touche le servo'
    for dz in range(0, 46, 2):
        assert (BASE ^ servo(False).translate((0, 0, dz))).volume() < 0.01 or dz == 0, f'le servo ne descend pas dans le berceau (bloqué à {dz} mm)'
    r['servo_descend_par_le_haut'] = 'oui (avant la plaque du haut et les engrenages)'
    # 3) course : rien ne touche, sauf ce qui doit toucher
    fixes = {'base': BASE, 'plaque du haut': HAUT, 'servo (sans palonnier)': servo(False)}
    pire = {}
    for phi in np.linspace(PHI_FERME, PHI_OUVERT, 12):
        a, b = mobiles(phi)
        for nom, f in fixes.items():
            for n2, mo in (('A', a), ('B', b)):
                if nom.startswith('servo') and n2 == 'A':
                    g = gap(mo - cyl(A_C[0], A_C[1], ZPL - 1, Z0, 20), f)                 # le patin de A est posé sur le palonnier
                else: g = gap(mo, f)
                k = f'{n2} / {nom}'; pire[k] = min(pire.get(k, 99), g)
        pire['A / B'] = min(pire.get('A / B', 99), gap(a, b, 2.0))
    r['jeu_mini_sur_la_course_mm'] = {k: round(v, 2) for k, v in pire.items()}
    assert min(pire.values()) >= 0.3, f'contact sur la course : {pire}'
    # 4) dents : elles restent engrenées et ne se touchent pas (jeu entre les dents) sur toute la course
    prof = G.profil_engrenage(dents=DENTS, module=MOD)
    ga = mf.CrossSection([prof]).translate((A_C[0], A_C[1]))
    gb = mf.CrossSection([[(x, -y) for x, y in reversed(prof)]]).rotate(180 / DENTS).translate((B_C[0], B_C[1]))
    jeux = []
    for phi in np.linspace(PHI_FERME - 5, PHI_OUVERT + 5, 60):
        A2 = mf.Manifold.extrude(ga.translate((-A_C[0], -A_C[1])).rotate(phi).translate(A_C), 1)
        B2 = mf.Manifold.extrude(gb.translate((-B_C[0], -B_C[1])).rotate(-phi).translate(B_C), 1)
        jeux.append(gap(A2, B2, 2.0))
    r['jeu_entre_dents_mm'] = {'mini': round(min(jeux), 2), 'maxi': round(max(jeux), 2)}
    assert min(jeux) > 0.1, 'les dents se touchent'
    # profondeur d'engrènement : la tête des dents de A entre de 2 modules moins le jeu dans B ; plaques = pas d'écartement possible
    r['entraxe_mm'] = 2 * RP
    # 5) ouverture, fermeture, la pièce entre et ressort
    def demi_ecart(phi):
        a, b = mobiles(phi); return a, b
    r['course_par_engrenage_deg'] = [PHI_FERME, PHI_OUVERT]
    ouvert = mobiles(PHI_OUVERT)
    # écart entre les fonds de rainure (milieu de la mâchoire), pince ouverte
    pt = np.array([XJ, Y_FACE]); a = math.radians(PHI_OUVERT)
    v = pt - np.array(A_C); y_ouv = A_C[1] + v[0] * math.sin(a) + v[1] * math.cos(a)
    r['ouverture_aux_machoires_mm'] = round(2 * y_ouv, 1)
    r['marge_de_visee_pour_un_col_de_14_mm'] = round(y_ouv - E.R_COL, 1)
    res = {}
    for nom in E.PIECES:
        p = piece_en_place(nom)
        a, b = mobiles(0.0)
        # serrée : la pièce touche les deux mâchoires (intersection ≈ 0, jeu ≈ 0) et rien d'autre
        reste = BASE + HAUT
        g_fixe = gap(p, reste, 10.0)
        g_doigts = min(gap(p, a, 2.0), gap(p, b, 2.0))
        # ouverte : la pièce entre sans toucher, même à 5 mm de côté
        go = min(gap(piece_en_place(nom, dy, dz), m, 3.0) for dy, dz in ((0, 0), (5, 0), (-5, 0), (0, 5), (0, -5)) for m in ouvert)
        res[nom] = {'jeu_avec_la_partie_fixe': round(g_fixe, 1), 'serree_jeu_aux_machoires': round(g_doigts, 2), 'ouverte_jeu_mini_decalee_de_5mm': ('≥ 3' if go >= 2.99 else round(go, 2))}
        assert g_fixe > 2.0, f'{nom} : la pièce touche la base ou la plaque'
        assert -1 < g_doigts < 0.3, f'{nom} : la pièce n\'est pas tenue par les deux mâchoires ({g_doigts})'
        assert go > 0.0, f'{nom} : elle ne passe pas entre les mâchoires ouvertes'
    r['pieces'] = res
    # 6) pièces voisines, pince OUVERTE, pour plusieurs orientations ψ du poignet (rotation par rapport aux lignes)
    ouv_parts = (BASE, HAUT, SERVO, *ouvert)
    def jeu_voisins(saisie, voisine, psi):
        dec = E.PIECES[saisie][2] - E.PIECES[voisine][2]          # la voisine est posée sur le même échiquier
        pire = 99.0
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                if i == j == 0: continue
                v = piece_en_place(voisine, case=(i, j), psi=psi).translate((dec, 0, 0))
                for m in ouv_parts: pire = min(pire, v.min_gap(m, 15.0) if (v ^ m).volume() < 1e-3 else -1.0)
        return round(pire, 1)
    voisins = {}
    for saisie, voisine in (('pion', 'pion'), ('roi', 'roi'), ('pion', 'fou'), ('pion', 'dame'), ('pion', 'roi')):
        voisins[f'{saisie} saisi, 8 {voisine}s autour'] = {f'{psi} deg': jeu_voisins(saisie, voisine, psi) for psi in (0, 45, 75, 90)}
    r['jeu_mini_avec_les_8_cases_voisines_occupees_mm (-1 = contact)'] = voisins
    assert min(voisins['pion saisi, 8 pions autour'].values()) > 5 and min(voisins['roi saisi, 8 rois autour'].values()) > 2
    r['a_savoir_voisins'] = ("Les doigts passent partout (≥ 10 mm). Le BERCEAU du servo descend à 41 mm de l'axe : une dame ou un roi juste à "
                             "côté d'une pièce basse (pion, tour, cavalier) peut le toucher. Le programme devra tourner le poignet pour que "
                             "le berceau regarde une case libre ou basse (ψ ≈ 75° : 1,3 mm même avec 8 rois autour, trop juste pour viser à 1 cm près).")
    # 7) encombrement, masse
    tout = BASE + HAUT + SERVO + ouvert[0] + ouvert[1]
    bb = tout.bounding_box()
    r['encombrement_mm'] = {'X (longueur depuis le palonnier de rotation)': round(XJ + MACH_H / 2 - X_PAL, 1),
                            'Y': [round(bb[1], 1), round(bb[4], 1)], 'Z': [round(bb[2], 1), round(bb[5], 1)]}
    r['du_palonnier_de_rotation_au_milieu_des_machoires_mm'] = round(XJ - X_PAL, 1)
    dens = 1.25e-3
    masses = {'base': BASE.volume() * dens, 'plaque du haut': HAUT.volume() * dens, 'engrenage A + doigt': ENG_A.volume() * dens,
              'engrenage B + doigt': ENG_B.volume() * dens, 'servo': 55, 'roulements et vis (estimé)': 12}
    r['masses_g'] = {k: round(v) for k, v in masses.items()}; r['masse_totale_g'] = round(sum(masses.values()))
    r['visserie'] = ['4 × M2,5 × 8 : base sur le palonnier du servo de rotation (n° 15)',
                     '4 × M2,5 × 8 : engrenage A sur le palonnier du servo de la pince (n° 14)',
                     '1 × M3 × 10 : axe du haut de A, dans un insert de l\'engrenage A',
                     '1 × M3 × 25 + 1 écrou frein M3 : axe de B (tête en dessous)',
                     '4 × M3 × 10 : plaque du haut sur les 4 poteaux',
                     '5 inserts M3 (5,7 × Ø 4,6) : 4 poteaux + engrenage A',
                     '3 roulements 623 : 1 au-dessus de A, 2 pour B (dessus et dessous)']
    # export : pièces posées pour l'impression
    exp = {'pince_echecs_base': BASE.translate((0, 0, -Z_PLANCHER0)),
           'pince_echecs_plaque_haut': HAUT.rotate((180, 0, 0)).translate((0, 0, ZH1)),
           'pince_echecs_engrenage_a': ENG_A.rotate((180, 0, 0)).translate((0, 0, Z1)),
           'pince_echecs_engrenage_b': ENG_B.translate((0, 0, -Z0))}
    for nom, m in exp.items():
        bb = m.bounding_box(); assert abs(bb[2]) < 1e-6, f'{nom} pas posé à plat'
        mesh(m).export(OUT / f'{nom}.stl'); r.setdefault('stl', []).append(f'{nom}.stl')
    apercu(phi_vue=PHI_OUVERT)
    json.dump(r, open(OUT / 'verification_pince_echecs.json', 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(r, ensure_ascii=False, indent=1))
