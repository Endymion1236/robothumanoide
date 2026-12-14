"""Museau, mâchoire et oreilles de Câlin — V1, 14/12/2026. PROTOTYPE, jamais imprimé. Se monte sur le crâne de generer_crane.py.

  - tete_museau.stl   : museau « cheval » (demande de Nicolas : « quelque chose qui ressemble à un cheval ») : long nez de 123 mm qui se
                        resserre, chanfrein qui monte entre les yeux, bout arrondi à 2 naseaux ; coque de 1,6 mm ouverte dessous, vissée
                        sur la face (3 vis M3 × 8 par l'intérieur du crâne, dans 3 inserts). Il porte, sur une cloison, le micro-servo
                        MF90 de la mâchoire (axe en travers) et, en face, le pivot (vis M3 × 12 + écrou frein).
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

# ---------------- Museau « cheval » : un long nez qui se resserre, et un chanfrein qui monte entre les yeux ----------------
X_NEZ = XF + 105.0                   # fin du corps du museau ; le bout arrondi (à 45°) ajoute LON_BOUT
LON_BOUT = 18.0
DEMI_L, Z_BAS, Z_COIN, R_COIN = 30.0, 24.0, 35.0, 12.0      # contre la face : 60 de large, de Z = 24 à 47 (les 2 inserts du haut y logent)
DEMI_NEZ, Z_NEZ = 24.0, 42.0         # au bout du nez : 48 de large, dessus à Z = 42
DEMI_CHANFREIN, Z_CHANFREIN = 13.0, 88.0                    # chanfrein contre la face : 26 de large, jusqu'à Z = 88 (sous la fenêtre de la webcam)
EP = 1.6                             # paroi : 4 passes de buse de 0,4
X_AXE, Z_AXE = XF + 20.0, 32.3       # axe de la mâchoire (= axe du servo), en travers
Y_CROIX = 22.0                       # dessus de la croix du servo = face intérieure de la joue droite
Y_PATTES = Y_CROIX - G.MF90_CROIX    # dessous des pattes : 6,8 → la cloison est juste derrière
EP_CLOISON = 5.0; EP_FOND = 2.0
X_CORPS0 = X_AXE - G.MF90_AXE; X_CORPS1 = X_CORPS0 + G.MF90_L; X_MILIEU = (X_CORPS0 + X_CORPS1) / 2
OUVERTURE_MAX = 22.0                 # contrôles de 0 à 22° ; butée conseillée dans le programme : 20°
def prisme(pts, y0, y1): return hull(*[cyl_y(x, z, y0, y1, 0.02, 8) for x, z in pts])    # contour CONVEXE (X, Z) extrudé le long de Y
def section(x, demi, haut, r, retrait=0.0, bas=Z_BAS):
    """Tranche mince du museau en x : rectangle à coins du haut arrondis, de `bas` à `haut`."""
    r = min(r, demi - 1) - retrait
    return hull(*[cyl_x(sg * (demi - retrait - r), haut - retrait - r, x, x + 0.02, 2 * r, 48) for sg in (1, -1)], box(x, -demi + retrait, bas, x + 0.02, demi - retrait, haut - retrait - r))
def forme(retrait=0.0, bas=Z_BAS, x0=XF):
    """Volume extérieur (retrait = 0) ou intérieur du museau : le corps, le chanfrein, et le bout du nez refermé à 45°."""
    nez = section(X_NEZ, DEMI_NEZ, Z_NEZ, 12.0, retrait, bas)
    bout = section(X_NEZ + LON_BOUT - retrait, DEMI_NEZ - LON_BOUT, Z_NEZ - 12.0, 5.0, 0.0, bas)
    corps = hull(section(x0, DEMI_L, Z_COIN + R_COIN, R_COIN, retrait, bas), nez)
    chanfrein = hull(section(x0, DEMI_CHANFREIN, Z_CHANFREIN, DEMI_CHANFREIN - 1, retrait, bas), nez)
    return (corps + chanfrein + hull(nez, bout)) ^ box(x0 - 1, -100, bas, X_NEZ + 50, 100, 200)        # les coins arrondis ne descendent pas sous le bas
def bossage(y, z, x0, lon=6.5, d=8.5):
    """Bossage d'insert au ras de l'arrière, qui s'efface à 45° vers l'avant en s'appuyant sur le plafond."""
    return hull(cyl_x(y, z, x0, x0 + lon, d), cyl_x(y, z + d / 2, x0 + lon + d - 1.0, x0 + lon + d - 0.8, 0.6))
def museau():
    plein = forme()
    m = plein - forme(EP, bas=Z_BAS - 1, x0=XF - 1)
    fond = (box(XF, -80, Z_BAS, XF + EP_FOND, 80, 120) ^ plein) - cyl_x(G.CABLE_MUSEAU[0], G.CABLE_MUSEAU[1], XF - 1, XF + 5, G.CABLE_MUSEAU[2])
    m += fond                                                                                                 # fond contre la face du crâne : il relie les bossages et raidit le chanfrein
    for sg in (1, -1): m -= cyl_x(sg * 12.0, 34.0, X_NEZ - 2, X_NEZ + LON_BOUT + 2, 7.0)                        # naseaux
    m += box(XF, Y_PATTES - EP_CLOISON, Z_BAS - 1, X_CORPS1 + 6.5, Y_PATTES, 60) ^ plein                      # cloison du servo, du plateau d'impression jusqu'après le servo
    for y, z in G.TROUS_MUSEAU: m += bossage(y, z, XF) ^ plein
    m += cyl_y(X_AXE, Z_AXE, -Y_CROIX - 2.0 - 5.5, -Y_CROIX - 2.0 - 0.4, 8.0)                                    # portée du pivot, côté gauche
    j = G.JEU_SERVO / 2
    m -= box(X_CORPS0 - j, Y_PATTES - EP_CLOISON - 0.1, Z_AXE - G.MF90_l / 2 - j, X_CORPS1 + j, Y_PATTES + 0.1, Z_AXE + G.MF90_l / 2 + j)   # le boîtier traverse la cloison
    for sx in (1, -1): m -= cyl_y(X_MILIEU + sx * G.MF90_ENTRAXE / 2, Z_AXE, Y_PATTES - EP_CLOISON - 0.1, Y_PATTES + 0.1, 1.2, 12)
    m -= prisme([(XF + 4, Z_BAS - 1), (XF + 4, 40), (X_CORPS1 + 6.5, 40), (X_CORPS1 + 6.5 + 17, Z_BAS - 1)], Y_CROIX + 2.4, DEMI_L + 1)  # échancrure du flanc droit : entrée du servo et du tournevis
    m -= cyl_y(X_AXE, Z_AXE, -DEMI_L - 1, -Y_CROIX, 3.2, 24)                                          # pivot : vis M3 × 12
    for y, z in G.TROUS_MUSEAU: m -= cyl_x(y, z, XF - 0.1, XF + G.INSERT_P, G.INSERT_D)
    return m
# ---------------- Mâchoire (dessinée fermée) ----------------
Y_JOUE = Y_CROIX; EP_JOUE = 2.0
Z_FOND, X_MENTON = 8.0, X_NEZ + 4.0
CONTOUR = [(X_AXE - 15.5, Z_AXE - 3.5), (X_AXE - 15.5, Z_AXE + 3.5), (X_AXE + 15.5, Z_AXE + 3.5), (X_AXE + 30.0, 23.0), (X_AXE + 30.0, Z_FOND), (X_AXE - 2, Z_FOND)]   # la joue autour de l'axe
CONTOUR_AVANT = [(X_AXE - 2, Z_FOND), (X_AXE + 30.0, 23.0), (X_MENTON, 22.0), (X_MENTON, Z_FOND)]              # puis la longue mâchoire, qui reste SOUS le museau
def machoire():
    joue = lambda y0, y1: prisme(CONTOUR, y0, y1) + prisme(CONTOUR_AVANT, y0, y1)
    m = joue(Y_JOUE, Y_JOUE + EP_JOUE) + joue(-Y_JOUE - EP_JOUE, -Y_JOUE)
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
H_OREILLE, D_BASE = 66.0, 32.0
def oreille():
    def ell(l, p, z, dx, h=0.6): return mf.Manifold.cylinder(h, 0.5, 0.5, 48).scale((p, l, 1.0)).translate((dx, 0, z))   # tranche ovale : l de large (Y), p de profond (X)
    def feuille(k, dx):                                                                                         # étroite en bas, large au tiers, pointue en haut
        return hull(ell(15 * k, 9 * k, 1.9, dx), ell(27 * k, 13 * k, 24.0, dx - 1.0)) + hull(ell(27 * k, 13 * k, 24.0, dx - 1.0), ell(3 * k, 2 * k, H_OREILLE - 0.6 - (1 - k) * 40, dx - 5.0))
    m = mf.Manifold.cylinder(2.0, D_BASE / 2, D_BASE / 2, 96) + (feuille(1.0, 0.0) - feuille(0.8, 4.0))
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
    for s in (1, -1): assert v(MUSEAU + MACHOIRE, cyl_x(s * G.Y_OEIL, G.Z_OEIL, XF, XF + 140, G.D_TROU_OEIL)) < 0.01, 'le museau passe devant un œil'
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
    bas = min(float(mesh(ouvrir(MACHOIRE, a)).bounds[0][2]) for a in (0.0, OUVERTURE_MAX))
    # 3 bis. le cou : tête qui hoche de −40 à +40°, bouche fermée puis grande ouverte, rien ne touche le bâti, le berceau ni le servo du cou
    C = G.C; dz = C.X_BLOC1 + C.EP_PLATEAU; fixes = C.BATI + C.BERCEAU + C.BRIDE + C.SERVO
    for ang in (0.0, OUVERTURE_MAX):
        nez = (MUSEAU + ouvrir(MACHOIRE, ang)).translate((0, 0, dz))
        assert max(v(C.hocher(nez, float(a)), fixes) for a in np.arange(-C.NOD_MAX, C.NOD_MAX + 0.1, 5.0)) < 0.05, 'le museau ou la mâchoire touche le cou'
    r['menton_bouche_ouverte_sous_le_plateau_de_tete_mm'] = round(-bas, 1)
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
    aire = float(t.area_faces[k].sum()); r['porte_a_faux_mm2']['tete_museau'] = round(aire, 1); assert aire < 230, f'museau : {aire:.0f} mm² en porte-à-faux'   # attendu (localisé par le calcul) : le pont de 11,9 mm qui ferme le logement du servo (≈ 62 mm²), le petit plafond du bout du nez (pont de 12 mm, ≈ 50 mm²), le fond des logements d'insert, de petits bords
    for nom, m, nb in (('tete_museau', MUSEAU, 1), ('tete_machoire', MACHOIRE, 1), ('tete_oreille', OREILLE, 2)):
        t = mesh(m); assert t.is_watertight, nom; t.export(OUT / f'{nom}.stl')
        r['pieces'][nom] = {'nombre': nb, 'grammes_plein': round(m.volume() * G.DENSITE, 1), 'taille': [round(float(x), 1) for x in t.extents]}
    r['non_mesure'] = ['champ de la webcam (le bout du nez peut entrer en bas de l\'image)', 'largeur des bras de la croix du MF90 (7 mm supposés au plus)', 'place des trous de la croix (fentes)', 'tête des vis Ø 1,6']
    (OUT / 'verification_museau_oreilles.json').write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(r, ensure_ascii=False, indent=1))
