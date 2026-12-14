"""Museau, mâchoire et oreilles de Câlin — V1, 14/12/2026. PROTOTYPE, jamais imprimé. Se monte sur le crâne de generer_crane.py.

  - tete_museau.stl   : tunnel en arche vissé sur la face (3 vis M3 × 8 par l'intérieur du crâne, dans 3 inserts). Il porte, sur une
                        cloison, le micro-servo MF90 de la mâchoire (axe en travers) et, en face, le pivot (vis M3 × 12 + écrou frein).
                        S'imprime l'arrière sur le plateau, sans support.
  - tete_machoire.stl : auge (fond + 2 joues + menton) qui pivote DANS le museau : la joue droite se visse sur la croix du servo
                        (2 vis Ø 1,6 dans des fentes : la place des trous de la croix n'est pas mesurée), la gauche tourne sur le pivot.
                        S'imprime le fond sur le plateau, sans support.
  - tete_oreille.stl (× 2) : oreille creuse sur un disque, vissée sur la croix du servo d'oreille (2 vis Ø 1,6 dans des fentes).
NON mesuré : largeur des bras de la croix (7 mm supposés au plus), place de ses trous (d'où les fentes), tête des vis Ø 1,6.
Repère : celui du crâne (X avant, Y gauche, Z haut).   Lancer : python generer_museau_oreilles.py"""
import sys, json, math
import numpy as np, manifold3d as mf
import generer_crane as G
box, cyl_x, cyl_y, cyl_z, hull, mesh = G.box, G.cyl_x, G.cyl_y, G.cyl_z, G.hull, G.mesh
XF, OUT = G.XF, G.OUT

# ---------------- Museau ----------------
X_NEZ = XF + 68.0                    # bout du museau
DEMI_L, Z_BAS, Z_COIN, R_COIN = 28.0, 24.0, 36.0, 12.0      # arche : 56 de large, de Z = 24 à 48
EP = 2.0
X_AXE, Z_AXE = XF + 20.0, 32.3       # axe de la mâchoire (= axe du servo), en travers
Y_CROIX = 22.0                       # dessus de la croix du servo = face intérieure de la joue droite
Y_PATTES = Y_CROIX - G.MF90_CROIX    # dessous des pattes : 6,8 → la cloison est juste derrière
EP_CLOISON = 5.0
X_CORPS0 = X_AXE - G.MF90_AXE; X_CORPS1 = X_CORPS0 + G.MF90_L; X_MILIEU = (X_CORPS0 + X_CORPS1) / 2
OUVERTURE_MAX = 22.0                 # contrôles de 0 à 22° ; butée conseillée dans le programme : 20°
def prisme(pts, y0, y1): return hull(*[cyl_y(x, z, y0, y1, 0.02, 8) for x, z in pts])    # contour CONVEXE (X, Z) extrudé le long de Y
def arche(x0, x1, retrait=0.0, bas=Z_BAS):
    r = R_COIN - retrait
    return hull(*[cyl_x(s * (DEMI_L - R_COIN), Z_COIN, x0, x1, 2 * r, 64) for s in (1, -1)], box(x0, -DEMI_L + retrait, bas, x1, DEMI_L - retrait, Z_COIN))
def bossage(y, z, x0, lon=6.5, d=8.5):
    """Bossage d'insert au ras de l'arrière, qui s'efface à 45° vers l'avant en s'appuyant sur le plafond."""
    return hull(cyl_x(y, z, x0, x0 + lon, d), cyl_x(y, z + d / 2, x0 + lon + d - 1.0, x0 + lon + d - 0.8, 0.6))
def museau():
    plein = arche(XF, X_NEZ)
    m = plein - arche(XF - 1, X_NEZ + 1, EP, bas=Z_BAS - 1)
    m += box(XF, Y_PATTES - EP_CLOISON, Z_BAS - 1, X_CORPS1 + 6.5, Y_PATTES, 60) ^ plein                      # cloison du servo, du plateau d'impression jusqu'après le servo
    for y, z in G.TROUS_MUSEAU: m += bossage(y, z, XF) ^ plein
    m += cyl_y(X_AXE, Z_AXE, -DEMI_L + EP - 0.01, -DEMI_L + EP + 1.6, 8.0)                                    # portée du pivot, côté gauche
    j = G.JEU_SERVO / 2
    m -= box(X_CORPS0 - j, Y_PATTES - EP_CLOISON - 0.1, Z_AXE - G.MF90_l / 2 - j, X_CORPS1 + j, Y_PATTES + 0.1, Z_AXE + G.MF90_l / 2 + j)   # le boîtier traverse la cloison
    for sx in (1, -1): m -= cyl_y(X_MILIEU + sx * G.MF90_ENTRAXE / 2, Z_AXE, Y_PATTES - EP_CLOISON - 0.1, Y_PATTES + 0.1, 1.2, 12)
    m -= prisme([(XF + 4, Z_BAS - 1), (XF + 4, 40), (X_CORPS1 + 6.5, 40), (X_CORPS1 + 6.5 + 17, Z_BAS - 1)], DEMI_L - EP - 0.5, DEMI_L + 1)  # échancrure du flanc droit : entrée du servo et du tournevis
    m -= cyl_y(X_AXE, Z_AXE, -DEMI_L - 1, -DEMI_L + EP + 2, 3.2, 24)                                          # pivot : vis M3 × 12
    for y, z in G.TROUS_MUSEAU: m -= cyl_x(y, z, XF - 0.1, XF + G.INSERT_P, G.INSERT_D)
    return m
# ---------------- Mâchoire (dessinée fermée) ----------------
Y_JOUE = Y_CROIX; EP_JOUE = 2.0
Z_FOND, X_MENTON = 8.0, X_NEZ - 2.0
CONTOUR = [(X_AXE - 15.5, Z_AXE - 3.5), (X_AXE - 15.5, Z_AXE + 3.5), (X_AXE + 15.5, Z_AXE + 3.5), (X_MENTON, 22.0), (X_MENTON, Z_FOND), (X_AXE - 2, Z_FOND)]
def machoire():
    m = prisme(CONTOUR, Y_JOUE, Y_JOUE + EP_JOUE) + prisme(CONTOUR, -Y_JOUE - EP_JOUE, -Y_JOUE)
    m += box(X_AXE - 2, -Y_JOUE - EP_JOUE, Z_FOND, X_MENTON, Y_JOUE + EP_JOUE, Z_FOND + 2)                     # fond
    m += box(X_MENTON - 2, -Y_JOUE - EP_JOUE, Z_FOND, X_MENTON, Y_JOUE + EP_JOUE, 22.0)                        # menton
    m -= cyl_y(X_AXE, Z_AXE, Y_JOUE - 1, Y_JOUE + EP_JOUE + 1, 6.0, 24)                                        # tête de la vis centrale de la croix
    for sx in (1, -1): m -= hull(*[cyl_y(X_AXE + sx * r, Z_AXE, Y_JOUE - 1, Y_JOUE + EP_JOUE + 1, 1.9, 12) for r in (5.0, 13.5)])   # 2 fentes pour les vis Ø 1,6
    return m - cyl_y(X_AXE, Z_AXE, -Y_JOUE - EP_JOUE - 1, -Y_JOUE + 1, 3.2, 24)
def ouvrir(m, angle):
    """Tourne autour de l'axe de la mâchoire. Angle positif : le menton descend."""
    return m.translate((-X_AXE, 0, -Z_AXE)).rotate((0, angle, 0)).translate((X_AXE, 0, Z_AXE))
def servo_machoire():
    b = box(X_CORPS0, Y_PATTES - G.MF90_SOUS_PATTES, Z_AXE - G.MF90_l / 2, X_CORPS1, Y_PATTES - G.MF90_SOUS_PATTES + G.MF90_H, Z_AXE + G.MF90_l / 2)
    p = box(X_MILIEU - G.MF90_PATTES / 2, Y_PATTES, Z_AXE - G.MF90_l / 2, X_MILIEU + G.MF90_PATTES / 2, Y_PATTES + G.MF90_EP_PATTE, Z_AXE + G.MF90_l / 2)
    return b + p + cyl_y(X_AXE, Z_AXE, Y_PATTES, Y_CROIX - 4.4, 12.0)
def croix(angle=0.0, bras=7.0):
    c = box(X_AXE - 16.55, Y_CROIX - 4.4, Z_AXE - bras / 2, X_AXE + 16.55, Y_CROIX, Z_AXE + bras / 2) + box(X_AXE - bras / 2, Y_CROIX - 4.4, Z_AXE - 8, X_AXE + bras / 2, Y_CROIX, Z_AXE + 8)
    return ouvrir(c, angle)
# ---------------- Oreille (repère propre : Z = axe du servo, 0 = dessus de la croix ; le creux regarde vers +X) ----------------
H_OREILLE, D_BASE = 62.0, 36.0
def oreille():
    def feuille(k, dx):
        base = mf.Manifold.cylinder(2.0, 16.0 * k, 16.0 * k, 64).scale((0.6, 1.0, 1.0)).translate((dx, 0, 1.9))
        return hull(base, mf.Manifold.cylinder(1.0, 2.0 * k, 2.0 * k, 16).translate((dx - 3.0, 0, H_OREILLE - 1.0 - (1 - k) * 30)))
    m = mf.Manifold.cylinder(2.0, D_BASE / 2, D_BASE / 2, 96) + (feuille(1.0, 0.0) - feuille(0.86, 3.2))
    m -= mf.Manifold.cylinder(6, 3.25, 3.25, 24).translate((0, 0, -1))                                         # tête de la vis centrale de la croix
    for sy in (1, -1): m -= hull(*[mf.Manifold.cylinder(6, 0.95, 0.95, 12).translate((0, sy * r, -1)) for r in (5.0, 12.0)])
    return m
def oreille_en_place(s, angle=0.0):
    return oreille().rotate((0, 0, angle)).translate((G.X_SERVO + G.MF90_L / 2 - G.MF90_AXE, s * G.Y_SERVO, G.HAUT + G.MF90_CROIX))

MUSEAU, MACHOIRE, OREILLE = museau(), machoire(), oreille()

if __name__ == '__main__':
    v = lambda a, b: (a ^ b).volume()
    r = {'etat': 'PROTOTYPE, jamais imprimé (14/12/2026)', 'pieces': {}}
    # 1. le museau se pose sur la face sans y entrer ; ses 3 inserts sont en face des 3 trous de la face ; il ne cache pas les yeux
    assert v(MUSEAU, G.COQUE) < 0.05 and v(MUSEAU.translate((-0.3, 0, 0)), G.COQUE) > 5, 'le museau ne s\'appuie pas sur la face'
    for y, z in G.TROUS_MUSEAU:
        assert v(cyl_x(y, z, G.XI - 3, XF + G.INSERT_P - 0.3, 3.0), G.COQUE + MUSEAU) < 0.01, 'une vis du museau ne tombe pas dans son insert'
        bague = cyl_x(y, z, XF + 0.2, XF + G.INSERT_P, G.INSERT_D + 2.4) - cyl_x(y, z, XF - 1, XF + 8, G.INSERT_D + 0.05)
        assert v(bague, MUSEAU) > 0.95 * bague.volume(), 'pas assez de matière autour d\'un insert du museau'
    for s in (1, -1): assert v(MUSEAU + MACHOIRE, cyl_x(s * G.Y_OEIL, G.Z_OEIL, XF, XF + 80, G.D_TROU_OEIL)) < 0.01, 'le museau passe devant un œil'
    assert v(cyl_x(G.CABLE_MUSEAU[0], G.CABLE_MUSEAU[1], G.XI - 1, XF + 12, 10.0), G.COQUE + MUSEAU) < 0.01, 'le passage du câble est bouché'
    # 2. le servo de la mâchoire : logement, appui des pattes, entrée par l'échancrure du flanc droit
    sv = servo_machoire(); assert v(sv, MUSEAU) < 0.05, 'le servo de mâchoire touche le museau'
    for sx in (1, -1):
        x = X_MILIEU + sx * G.MF90_ENTRAXE / 2
        assert v(cyl_y(x, Z_AXE, Y_PATTES - EP_CLOISON + 0.2, Y_PATTES - 0.2, 4.0) - cyl_y(x, Z_AXE, Y_PATTES - 6, Y_PATTES + 1, 1.25, 12), MUSEAU) > 40, 'pas de matière sous une patte'
    for dy in (6, 12, 18, 24, 30): assert v(sv.translate((0, dy, 0)), MUSEAU) < 0.05, f'le servo n\'entre pas par le flanc ({dy} mm)'
    assert v(cyl_y(X_AXE, Z_AXE, -40, -Y_JOUE + 1, 3.0), MUSEAU + MACHOIRE) < 0.01, 'la vis du pivot ne passe pas'
    # 3. la mâchoire : libre de 0 à 22°, sans toucher le museau, le servo, la croix (sauf sa joue), ni la face
    pire = {}
    for a in np.arange(0.0, OUVERTURE_MAX + 0.1, 2.0):
        mj = ouvrir(MACHOIRE, float(a))
        for nom, autre in (('museau', MUSEAU), ('servo', sv), ('crâne', G.COQUE), ('croix', croix(float(a)))):
            pire[nom] = max(pire.get(nom, 0.0), v(mj, autre))
        pire['croix / museau'] = max(pire.get('croix / museau', 0.0), v(croix(float(a)), MUSEAU))
    assert all(x < 0.05 for x in pire.values()), f'la mâchoire touche : {pire}'
    bas = min(float(mesh(ouvrir(MACHOIRE, a)).bounds[0][2]) for a in (0.0, OUVERTURE_MAX)); assert bas > 0.5 - 30, bas
    r['machoire'] = {'ouverture_controlee_deg': OUVERTURE_MAX, 'butee_conseillee_deg': 20, 'menton_descend_de_mm': round(float((X_MENTON - X_AXE) * math.sin(math.radians(20))), 1)}
    # 4. les oreilles : au-dessus du toit, sur la croix, libres sur un tour
    for s in (1, -1):
        for a in range(0, 360, 30):
            o = oreille_en_place(s, a); assert v(o, G.COQUE) < 0.01 and v(o, G.servo_oreille(s)) < 0.01, 'une oreille touche'
    assert v(oreille_en_place(1, 0), oreille_en_place(-1, 0)) < 0.01
    # 5. impression sans support : mâchoire et oreille posées sur leur fond
    for nom, m in (('tete_machoire', MACHOIRE), ('tete_oreille', OREILLE)):
        t = mesh(m); n = t.face_normals; c = t.triangles_center; k = (n[:, 2] < -math.cos(math.radians(40))) & (c[:, 2] > t.bounds[0][2] + 0.05)
        aire = float(t.area_faces[k].sum()); r.setdefault('porte_a_faux_mm2', {})[nom] = round(aire, 1); assert aire < 70, f'{nom} : {aire:.0f} mm² en porte-à-faux'   # attendu : le haut des fentes (ponts de 1,9 mm) et des petits trous couchés
    t = mesh(MUSEAU); n = t.face_normals; c = t.triangles_center; k = (n[:, 0] < -math.cos(math.radians(40))) & (c[:, 0] > XF + 0.05)
    aire = float(t.area_faces[k].sum()); r['porte_a_faux_mm2']['tete_museau'] = round(aire, 1); assert aire < 160, f'museau : {aire:.0f} mm² en porte-à-faux'   # attendu : le pont de 11,9 mm qui ferme le logement du servo dans la cloison (≈ 60 mm², localisé par le calcul), le fond des 3 logements d'insert et de petits bords
    for nom, m, nb in (('tete_museau', MUSEAU, 1), ('tete_machoire', MACHOIRE, 1), ('tete_oreille', OREILLE, 2)):
        t = mesh(m); assert t.is_watertight, nom; t.export(OUT / f'{nom}.stl')
        r['pieces'][nom] = {'nombre': nb, 'grammes_plein': round(m.volume() * G.DENSITE, 1), 'taille': [round(float(x), 1) for x in t.extents]}
    r['non_mesure'] = ['largeur des bras de la croix du MF90 (7 mm supposés au plus)', 'place des trous de la croix (fentes)', 'tête des vis Ø 1,6']
    (OUT / 'verification_museau_oreilles.json').write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(r, ensure_ascii=False, indent=1))
