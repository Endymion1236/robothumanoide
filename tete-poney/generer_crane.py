"""Crâne de Câlin (tête de poney, style peluche) — V1, 14/12/2026. PROTOTYPE, jamais imprimé.

Demandé par Nicolas (« oui ça me va, dessine le crâne ») d'après la maquette `apercu_implantation.py`.
Pièces :
  - tete_coque.stl       : la boîte du crâne (160 × 120 × 150), ouverte à l'arrière. S'imprime LA FACE SUR LE PLATEAU, sans support.
                           Fond vissé sur le plateau de tête du cou (4 vis M3 × 10), 2 logements de micro-servo MF90 dans le toit
                           (oreilles), 2 trous d'œil, fenêtre de la webcam, 4 bossages à insert pour le futur support de webcam,
                           3 trous + un passage de câble pour le museau, 4 bossages à insert pour le dos.
  - tete_dos.stl         : le cadre arrière (4 vis M3 × 8), avec une grande fenêtre d'accès et une encoche pour les câbles.
  - tete_oeil_coupelle.stl (× 2) : coupelle qui porte un anneau de LED, glissée par l'intérieur dans le trou d'œil (2 vis M3 × 10 + écrous frein).
  - tete_oeil_pupille.stl  (× 2) : disque noir vissé au centre (M3 × 10 + écrou frein) qui serre l'anneau par son bord intérieur.
  - tete_bride_webcam.stl  : cadre vissé derrière la webcam (2 vis M3 × 25) : il plaque son corps contre la face, autour de la fenêtre.
PAS dessinés (cotes manquantes) : le museau et la mâchoire,
le support de l'ESP32 (carte jamais mesurée), les oreilles elles-mêmes, les dômes des yeux.
Repère : X vers l'avant, Y vers la gauche, Z vers le haut ; origine au centre du dessus du plateau de tête du cou.

Lancer : python generer_crane.py   → sortie/tete_*.stl, sortie/verification_crane.json"""
import sys, json, math
from pathlib import Path
import numpy as np, manifold3d as mf
ICI = Path(__file__).resolve().parent; RACINE = ICI.parent; OUT = ICI / 'sortie'; OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(RACINE / 'cou'))
import generer_cou as C
box, cyl_x, cyl_z, mesh = C.box, C.cyl_x, C.cyl_z, C.mesh
def cyl_y(x, z, y0, y1, d, n=32): return mf.Manifold.cylinder(y1 - y0, d / 2, d / 2, n).rotate((-90, 0, 0)).translate((x, y0, z))
def hull(*m): return mf.Manifold.batch_hull(list(m))

# ---------------- Cotes MESURÉES par Nicolas (voir CLAUDE.md) ----------------
ANNEAU_DE, ANNEAU_DI, ANNEAU_EP = 49.6, 35.9, 2.8            # anneau de 12 LED
MF90_L, MF90_l, MF90_H = 22.4, 11.9, 22.1                    # boîtier du micro-servo
MF90_PATTES, MF90_EP_PATTE, MF90_SOUS_PATTES = 32.1, 2.5, 15.4
MF90_ENTRAXE, MF90_CROIX, MF90_AXE = 27.1, 15.2, 4.5         # trous des pattes ; dessus de la croix au-dessus du dessous des pattes ; axe → bout
VIS_SERVO_D = 1.6                                            # vis longues du sachet (8,8 mm tête comprise)
WEBCAM = (81.5, 23.6, 25.8); WEBCAM_HT, PINCE_L, PINCE_P = 45.8, 42.4, 48.0   # corps (long, épais, haut), hauteur avec la pince, pince (largeur, profondeur mesurée le 14/12/2026)
TROUS_PLATEAU = C.TROUS_TETE                                 # 4 inserts M3 du plateau de tête : rectangle de 48 × 58
# ---------------- Cotes CHOISIES ----------------
LARG, PROF, HAUT, RAYON = 160.0, 120.0, 150.0, 30.0          # validé par Nicolas le 14/12/2026
XB, XF = -52.0, 68.0                                         # arrière et avant du crâne : le cou est 8 mm en arrière du milieu
EP, EP_FACE, EP_FOND, EP_TOIT = 2.0, 2.4, 5.0, 6.0           # parois ; face ; fond et toit, là où ils portent
XI = XF - EP_FACE                                            # face intérieure de la face
Y_OEIL, Z_OEIL = 46.0, 64.0                                  # centre des yeux (92 mm entre eux)
JEU_ANNEAU = 0.4
D_COUPE_INT = ANNEAU_DE + 2 * JEU_ANNEAU; D_COUPE_EXT = D_COUPE_INT + 3.2; D_TROU_OEIL = D_COUPE_EXT + 0.8
R_VIS_OEIL = 32.0                                            # les 2 vis de la coupelle, au-dessus et au-dessous de l'œil
FENETRE = (78.0, 22.0, 110.0)                                # fenêtre de la webcam : largeur, hauteur, hauteur du centre (plus petite que le corps : il s'appuie autour)
BOSS_CAM = [(47.0, 111.0), (-47.0, 111.0), (30.0, 132.0), (-30.0, 132.0)]     # 4 inserts M3 pour le futur support de webcam
TROUS_MUSEAU = [(12.0, 40.5), (-12.0, 40.5), (-3.5, 29.0)]; CABLE_MUSEAU = (-13.0, 29.2, 12.0)   # 3 vis M3 × 8 du museau (generer_museau_oreilles.py) et le câble du servo de mâchoire
X_SERVO, Y_SERVO = -15.0, 40.0                               # milieu du boîtier du servo d'oreille
JEU_SERVO = 0.5
BOSS_DOS = [(s * 67.7, z) for s in (1, -1) for z in (12.3, HAUT - 12.3)]      # 4 bossages du dos, dans les coins
INSERT_D, INSERT_P = C.INSERT_D, C.INSERT_P                  # Ø 4,0 × 6,5 : accepte les deux types d'inserts de Nicolas
DENSITE = 1.27e-3                                            # PETG, g/mm³

def profil(x0, x1, retrait=0.0):
    """Rectangle arrondi 160 × 150 (dans le plan Y-Z), extrudé le long de X. retrait : épaisseur enlevée tout autour."""
    r = RAYON - retrait; c = [(s * (LARG / 2 - RAYON), z) for s in (1, -1) for z in (RAYON, HAUT - RAYON)]
    return hull(*[cyl_x(y, z, x0, x1, 2 * r, 96) for y, z in c])
def renfort(x0, x1, y0, y1, z0, z1, pente):
    """Sur-épaisseur intérieure sans porte-à-faux : le côté tourné vers la face (+X) monte à 45° depuis la paroi (z1 ou z0 = la paroi)."""
    b = box(x0, y0, z0, x1, y1, z1); zp = z1 if pente > 0 else z0
    return hull(b, box(x1, y0, min(zp, zp - 0.02 * pente), x1 + abs(z1 - z0), y1, max(zp, zp - 0.02 * pente)))
def bossage_dos(y, z):
    """Bossage du dos : cylindre de 10 mm au bord arrière, qui s'efface à 45° vers la face en s'appuyant sur la paroi du coin."""
    cy, cz = math.copysign(LARG / 2 - RAYON, y), (RAYON if z < HAUT / 2 else HAUT - RAYON)
    d = math.hypot(y - cy, z - cz); k = (RAYON - EP + 0.5) / d; yp, zp = cy + (y - cy) * k, cz + (z - cz) * k
    return hull(cyl_x(y, z, XB, XB + 10, 8.5), cyl_x(yp, zp, XB + 19, XB + 19.2, 1.0))

def coque():
    m = profil(XB, XF) - profil(XB - 1, XI, EP)
    m += renfort(-30, 30, -35, 35, EP - 0.01, EP_FOND, -1)                                    # fond : appui sur le plateau de tête
    for s in (1, -1):
        m += renfort(X_SERVO - 19, X_SERVO + 19, s * Y_SERVO - 12, s * Y_SERVO + 12, HAUT - EP_TOIT, HAUT - EP + 0.01, 1)   # toit : appui des pattes du servo
    for y, z in BOSS_CAM: m += cyl_x(y, z, XI - 7.0, XI + 0.01, 8.5)                         # bossages du support de webcam
    for y, z in BOSS_DOS: m += bossage_dos(y, z)
    m = m ^ profil(XB, XF)                                                                    # rien ne dépasse du crâne
    # --- les trous ---
    for x, y in TROUS_PLATEAU:
        m -= cyl_z(x, y, -0.1, EP_FOND + 0.1, 3.4)                                            # 4 vis M3 × 10 dans les inserts du plateau de tête
        m -= cyl_z(x, y, HAUT - EP_TOIT - 0.1, HAUT + 0.1, 6.5)                               # et, dans le toit, le passage de la clé pour les serrer
    for s in (1, -1):
        m -= cyl_x(s * Y_OEIL, Z_OEIL, XI - 0.1, XF + 0.1, D_TROU_OEIL, 96)                   # trou d'œil
        for sz in (1, -1): m -= cyl_x(s * Y_OEIL, Z_OEIL + sz * R_VIS_OEIL, XI - 0.1, XF + 0.1, 3.4)
        m -= box(X_SERVO - MF90_L / 2 - JEU_SERVO / 2, s * Y_SERVO - MF90_l / 2 - JEU_SERVO / 2, HAUT - EP_TOIT - 0.1,
                 X_SERVO + MF90_L / 2 + JEU_SERVO / 2, s * Y_SERVO + MF90_l / 2 + JEU_SERVO / 2, HAUT + 0.1)   # le boîtier du servo descend par le toit
        for sx in (1, -1): m -= cyl_z(X_SERVO + sx * MF90_ENTRAXE / 2, s * Y_SERVO, HAUT - EP_TOIT - 0.1, HAUT + 0.1, 1.2, 12)   # avant-trous des vis Ø 1,6
        m -= fenetre_flanc(s)
    l, h, zc = FENETRE; m -= box(XI - 0.1, -l / 2, zc - h / 2, XF + 0.1, l / 2, zc + h / 2)
    for y, z in BOSS_CAM: m -= cyl_x(y, z, XI - 7.1, XI - 7.0 + INSERT_P, INSERT_D)           # insert posé par l'intérieur ; la face reste fermée
    for y, z in TROUS_MUSEAU: m -= cyl_x(y, z, XI - 0.1, XF + 0.1, 3.4)
    m -= cyl_x(CABLE_MUSEAU[0], CABLE_MUSEAU[1], XI - 0.1, XF + 0.1, CABLE_MUSEAU[2])
    for y, z in BOSS_DOS: m -= cyl_x(y, z, XB - 0.1, XB + INSERT_P, INSERT_D)
    return m
def fenetre_flanc(s):
    """Fenêtre d'allègement et d'accès dans chaque flanc : pentagone dont le haut (à l'impression) est en toit à 45°."""
    pts = [(40, 45), (40, 105), (-8, 105), (-38, 75), (-8, 45)]                               # (X, Z)
    return hull(*[cyl_y(x, z, s * 70 if s > 0 else -90, 90 if s > 0 else -70, 0.02, 8) for x, z in pts])
def dos():
    m = profil(XB - EP, XB)
    for y, z in BOSS_DOS: m -= cyl_x(y, z, XB - EP - 0.1, XB + 0.1, 3.4)
    m -= hull(*[cyl_x(sy * 38, z, XB - EP - 0.1, XB + 0.1, 36, 48) for sy in (1, -1) for z in (48, HAUT - 48)])   # grande fenêtre : accès et allègement (le tissu la couvre)
    return m - box(XB - EP - 0.1, -18, -0.1, XB + 0.1, 18, 14)                                # encoche : câbles de la webcam, des servos et de l'ESP32
# ---------------- L'œil (repère propre : Z = vers l'avant, 0 = dessous de la coupelle = face intérieure de la face) ----------------
EP_FOND_OEIL, H_BOSSE, EP_PUPILLE, D_PUPILLE = 2.0, 0.8, 1.6, 37.2
def coupelle():
    """Disque de fond + couronne qui centre l'anneau + bosse centrale basse. S'imprime le fond sur le plateau, sans support."""
    m = mf.Manifold.cylinder(EP_FOND_OEIL, D_COUPE_EXT / 2, D_COUPE_EXT / 2, 96)
    for sz in (1, -1): m += hull(mf.Manifold.cylinder(EP_FOND_OEIL, 10, 10, 48), mf.Manifold.cylinder(EP_FOND_OEIL, 5, 5, 32).translate((sz * R_VIS_OEIL, 0, 0)))   # 2 pattes
    m += mf.Manifold.cylinder(EP_FOND_OEIL + ANNEAU_EP + 0.4, D_COUPE_EXT / 2, D_COUPE_EXT / 2, 96) - mf.Manifold.cylinder(20, D_COUPE_INT / 2, D_COUPE_INT / 2, 96).translate((0, 0, EP_FOND_OEIL))
    m += mf.Manifold.cylinder(EP_FOND_OEIL + H_BOSSE, (ANNEAU_DI - 0.6) / 2, (ANNEAU_DI - 0.6) / 2, 96)
    for sz in (1, -1): m -= mf.Manifold.cylinder(10, 1.7, 1.7, 24).translate((sz * R_VIS_OEIL, 0, -1))   # les pattes sont sur l'axe X de la coupelle : en place, au-dessus et au-dessous de l'œil
    m -= mf.Manifold.cylinder(10, 1.7, 1.7, 24).translate((0, 0, -1))                          # vis de la pupille
    secteur = (mf.Manifold.cylinder(10, 24.4, 24.4, 96) - mf.Manifold.cylinder(11, 18.6, 18.6, 96)).translate((0, 0, -1)) ^ hull(*[mf.Manifold.cylinder(10, 0.01, 0.01, 6).translate((40 * math.sin(math.radians(a)), -40 * math.cos(math.radians(a)), -1)) for a in (-32, 0, 32)] + [mf.Manifold.cylinder(10, 0.01, 0.01, 6).translate((0, 0, -1))])
    return m - secteur                                                                         # lumière pour les 3 fils soudés au dos de l'anneau
def pupille():
    m = mf.Manifold.cylinder(EP_PUPILLE, D_PUPILLE / 2, D_PUPILLE / 2, 96)
    return m - mf.Manifold.cylinder(10, 1.7, 1.7, 24).translate((0, 0, -1))
def en_place(m, s):
    """Coupelle ou pupille posée dans le crâne : son Z devient +X, son dessous contre la face intérieure... par l'INTÉRIEUR du crâne."""
    return m.rotate((0, 90, 0)).translate((XI, s * Y_OEIL, Z_OEIL))

COQUE, DOS, COUPELLE, PUPILLE = coque(), dos(), coupelle(), pupille()
def servo_oreille(s):
    """Volume du MF90 monté par le toit : boîtier, pattes posées sur le toit, sortie jusqu'au dessus de la croix."""
    z0 = HAUT - MF90_SOUS_PATTES
    return (box(X_SERVO - MF90_L / 2, s * Y_SERVO - MF90_l / 2, z0, X_SERVO + MF90_L / 2, s * Y_SERVO + MF90_l / 2, z0 + MF90_H)
            + box(X_SERVO - MF90_PATTES / 2, s * Y_SERVO - MF90_l / 2, HAUT, X_SERVO + MF90_PATTES / 2, s * Y_SERVO + MF90_l / 2, HAUT + MF90_EP_PATTE)
            + cyl_z(X_SERVO + MF90_L / 2 - MF90_AXE, s * Y_SERVO, HAUT, HAUT + MF90_CROIX, 12.0))
def webcam():
    """Volume réservé : corps derrière la fenêtre, pince au-dessus (webcam tête en bas, image retournée par le programme)."""
    l, e, h = WEBCAM; z0 = FENETRE[2] - h / 2
    return box(XI - e, -l / 2, z0, XI, l / 2, z0 + h) + box(XI - PINCE_P, -PINCE_L / 2, z0 + h, XI, PINCE_L / 2, z0 + WEBCAM_HT)
JEU_CAM, EP_BRIDE, H_BOSS_CAM = 0.5, 3.0, 7.0
def bride_webcam():
    """Cadre qui plaque le corps de la webcam contre la face : 2 lisses derrière le corps (le câble passe entre elles),
    2 pieds vissés dans les 2 bossages du bas (M3 × 25). S'imprime les lisses sur le plateau, pieds vers le haut."""
    zc = FENETRE[2]; xa = XI - WEBCAM[1] - JEU_CAM                      # plan arrière du corps
    m = None
    for s in (1, -1):
        lisse = box(xa - EP_BRIDE, -51, zc + s * 7.5 - 3, xa, 51, zc + s * 7.5 + 3)             # de 4,5 à 10,5 mm du milieu : 9 mm libres pour le câble
        pied = cyl_x(s * BOSS_CAM[0][0], BOSS_CAM[0][1], xa - EP_BRIDE, XI - H_BOSS_CAM, 9.0)
        joue = box(xa - EP_BRIDE, s * 47 - 4.5, zc - 10.5, xa, s * 47 + 4.5, zc + 10.5)
        for x in (lisse, pied, joue): m = x if m is None else m + x
    for s in (1, -1): m -= cyl_x(s * BOSS_CAM[0][0], BOSS_CAM[0][1], xa - EP_BRIDE - 0.1, XI, 3.4)
    return m
def porte_a_faux(m):
    """Surface (mm²) tournée vers le plateau d'impression à moins de 40° de l'horizontale, hors plateau. Impression face en bas : le bas = +X."""
    t = mesh(m); n = t.face_normals; c = t.triangles_center
    k = (n[:, 0] > math.cos(math.radians(40))) & (c[:, 0] < XF - 0.05)
    return float(t.area_faces[k].sum()), [[round(float(v), 1) for v in p] for p in c[k][np.argsort(-t.area_faces[k])[:4]]]

BRIDE_CAM = bride_webcam()

if __name__ == '__main__':
    v = lambda a, b: (a ^ b).volume()
    r = {'etat': 'PROTOTYPE, jamais imprimé (14/12/2026). Webcam, museau, ESP32, oreilles : pas dessinés.', 'pieces': {}}
    # 1. chaque trou existe et traverse (une vis d'essai ne touche pas la matière)
    for x, y in TROUS_PLATEAU: assert v(cyl_z(x, y, -1, EP_FOND + 1, 3.0), COQUE) < 0.01, 'vis du plateau de tête'
    for x, y in TROUS_PLATEAU: assert v(cyl_z(x, y, EP_FOND + 1, HAUT + 5, 6.0), COQUE) < 0.01, 'la clé ne descend pas jusqu\'à une vis du fond'
    for y, z in BOSS_DOS:
        assert v(cyl_x(y, z, XB - EP - 1, XB + INSERT_P - 0.2, 3.0), COQUE + DOS) < 0.01, 'vis du dos'
        assert COQUE.volume() - (COQUE - cyl_x(y, z, XB + INSERT_P + 0.5, XB + 9.5, 8.0)).volume() > 100, 'bossage du dos absent'
        bague = cyl_x(y, z, XB, XB + INSERT_P, INSERT_D + 2.4) - cyl_x(y, z, XB - 1, XB + INSERT_P + 1, INSERT_D + 0.05)
        assert v(bague, COQUE) > 0.97 * bague.volume(), 'pas 1,2 mm de matière autour d\'un insert du dos'
    for y, z in BOSS_CAM:
        bague = cyl_x(y, z, XI - 6.9, XI - 7.0 + INSERT_P, INSERT_D + 2.4) - cyl_x(y, z, XI - 8, XI, INSERT_D + 0.05)
        assert v(bague, COQUE) > 0.97 * bague.volume(), 'pas 1,2 mm de matière autour d\'un insert de la webcam'
        assert v(cyl_x(y, z, XI - 0.3, XF + 1, 3.0), COQUE) > 15, 'un insert de la webcam perce la face'
    # 2. les micro-servos : ils descendent par le toit, les pattes portent, les vis mordent dans 6 mm
    for s in (1, -1):
        so = servo_oreille(s); assert v(so, COQUE) < 0.05, 'le servo d\'oreille touche la coque'
        for sx in (1, -1):
            x = X_SERVO + sx * MF90_ENTRAXE / 2
            assert v(cyl_z(x, s * Y_SERVO, HAUT - EP_TOIT + 0.2, HAUT - 0.2, 4.0) - cyl_z(x, s * Y_SERVO, HAUT - 8, HAUT + 1, 1.25, 12), COQUE) > 60, 'pas de matière sous une patte du servo'
        assert v(so, webcam()) < 0.01, 'le servo d\'oreille touche la webcam'
    # 3. les yeux : la coupelle passe dans son trou, l'anneau entre dans la coupelle, rien ne se touche
    anneau = (mf.Manifold.cylinder(ANNEAU_EP, ANNEAU_DE / 2, ANNEAU_DE / 2, 96) - mf.Manifold.cylinder(9, ANNEAU_DI / 2, ANNEAU_DI / 2, 96).translate((0, 0, -1))).translate((0, 0, EP_FOND_OEIL))
    assert v(anneau, COUPELLE) < 0.01, 'l\'anneau n\'entre pas dans la coupelle'
    assert v(PUPILLE.translate((0, 0, EP_FOND_OEIL + 1.0)), COUPELLE) < 0.01
    assert D_PUPILLE / 2 - ANNEAU_DI / 2 >= 0.6, 'la pupille ne recouvre pas le bord de l\'anneau'
    for s in (1, -1):
        cp = en_place(COUPELLE, s).translate((-EP_FOND_OEIL, 0, 0))                           # fond derrière la face, couronne dans le trou
        assert v(cp, COQUE) < 0.05, 'la coupelle touche la coque'
        for sz in (1, -1): assert v(cyl_x(s * Y_OEIL, Z_OEIL + sz * R_VIS_OEIL, XI - 4, XF + 1, 3.0), COQUE + cp) < 0.01, 'vis de la coupelle'
        assert v(cp, webcam()) < 0.01, 'la coupelle touche la webcam'
        for y, z in BOSS_CAM: assert v(cp, cyl_x(y, z, XI - 7, XI, 8.5)) < 0.01, 'la coupelle touche un bossage de la webcam'
    # 4. la webcam (volume réservé) tient dans le crâne ; sa fenêtre est plus petite que son corps
    assert v(webcam(), COQUE) < 0.05, 'la webcam et sa pince touchent la coque'
    assert FENETRE[0] < WEBCAM[0] - 2 and FENETRE[1] < WEBCAM[2] - 2
    assert v(BRIDE_CAM, COQUE) < 0.05 and v(BRIDE_CAM, webcam()) < 0.05, 'la bride de la webcam touche la coque ou la webcam'
    assert v(BRIDE_CAM.translate((JEU_CAM + 0.3, 0, 0)), webcam()) > 20, 'la bride n\'appuie pas sur le corps de la webcam'
    for s in (1, -1):
        assert v(BRIDE_CAM, en_place(COUPELLE, s).translate((-EP_FOND_OEIL, 0, 0))) < 0.01 and v(BRIDE_CAM, servo_oreille(s)) < 0.01
        y, z = s * BOSS_CAM[0][0], BOSS_CAM[0][1]
        assert v(cyl_x(y, z, XI - WEBCAM[1] - 5, XI - 0.6, 3.0), BRIDE_CAM + COQUE) < 0.01, 'une vis de la bride ne tombe pas dans son insert'
    # 5. le cou : rien ne se touche de −40 à +40°
    dz = C.X_BLOC1 + C.EP_PLATEAU; tout = (COQUE + DOS).translate((0, 0, dz)); fixes = C.BATI + C.BERCEAU + C.BRIDE + C.SERVO
    pire = max(v(C.hocher(tout, float(a)), fixes) for a in np.arange(-C.NOD_MAX, C.NOD_MAX + 0.1, 5.0)); assert pire < 0.05, f'le crâne touche le cou ({pire:.1f} mm³)'
    assert v(tout, C.PLATEAU + C.F_BAS + C.F_HAUT) < 0.05, 'le crâne entre dans le plateau de tête'
    for x, y in TROUS_PLATEAU: assert v(cyl_z(x, y, dz - 5, dz + 1, 3.0), C.PLATEAU) < 0.01, 'un trou du fond ne tombe pas sur un insert du plateau'
    # 6. impression sans support : surfaces en porte-à-faux
    aire, ou = porte_a_faux(COQUE); r['porte_a_faux_coque_mm2'] = round(aire, 1); r['plus_grands_porte_a_faux'] = ou
    # attendu : les 2 ponts de 12,4 mm au-dessus des logements de servo (≈ 150 mm²) et le haut des petits trous ronds couchés (≈ 140 mm²)
    assert aire < 320, f'trop de porte-à-faux dans la coque : {aire:.0f} mm² vers {ou}'
    for nom, m, n in (('tete_coque', COQUE, 1), ('tete_dos', DOS, 1), ('tete_oeil_coupelle', COUPELLE, 2), ('tete_oeil_pupille', PUPILLE, 2), ('tete_bride_webcam', BRIDE_CAM, 1)):
        t = mesh(m); assert t.is_watertight, nom; t.export(OUT / f'{nom}.stl')
        r['pieces'][nom] = {'nombre': n, 'volume_cm3': round(m.volume() / 1000, 1), 'grammes_plein': round(m.volume() * DENSITE), 'taille': [round(float(x), 1) for x in t.extents]}
    imprime = sum(p['grammes_plein'] * p['nombre'] for p in r['pieces'].values())
    r['poids'] = {'pieces_imprimees_g': imprime, 'webcam_g': 88, 'quatre_MF90_g': 48, 'total_connu_g': imprime + 136, 'prevu_au_cou_g': 500,
                  'reste_a_peser': 'anneaux de LED, ESP32, câbles, museau, oreilles, tissu'}
    r['controles'] = ['trous du fond en face des inserts du plateau de tête, clé par le toit', 'servos d\'oreille : logement, appui des pattes, pas de contact',
                      'yeux : anneau dans la coupelle, coupelle dans son trou, vis', 'webcam : volume réservé libre', f'cou : aucun contact de −{C.NOD_MAX:.0f} à +{C.NOD_MAX:.0f}°', 'porte-à-faux de la coque']
    (OUT / 'verification_crane.json').write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(r, ensure_ascii=False, indent=1))
