"""Cou de Câlin, étage « hocher » (oui de la tête) — V1, 04/12/2026. PROTOTYPE, jamais imprimé.

Principe : on reprend ce qui marche déjà sur les bras.
  - « Tourner » (non de la tête) : le SOCLE TOURNANT du bras, tel quel (socle/, à imprimer une fois de plus).
  - « Hocher » : un servo STS3215 couché dans le BERCEAU À INSERTS du coude (pièce existante, avec sa bride), vissé sur le MUR
    d'un petit BÂTI qui se visse sur le plateau du socle par les 4 mêmes trous que le bâti de l'épaule.
    Le berceau est tourné d'un quart de tour : le corps du servo pend sous l'axe, la fourche part vers le HAUT.
  - Une FOURCHE courte (deux moitiés vissées sur les deux disques du servo, comme l'avant-bras) porte le PLATEAU DE TÊTE.
Repère : origine sur l'axe de rotation du socle, à la hauteur de l'axe « hocher » ; X vers l'avant du robot, Y le long de l'axe
« hocher », Z vers le haut. Angle : 0° = tête droite, positif = la tête bascule vers l'avant.

Lancer : python generer_cou.py   → sortie/*.stl, sortie/verification_cou.json"""
import sys, json, math
from pathlib import Path
import numpy as np, trimesh as tm, manifold3d as mf
ICI = Path(__file__).resolve().parent; RACINE = ICI.parent
OUT = ICI / 'sortie'; OUT.mkdir(exist_ok=True)
sys.path.insert(0, str(RACINE / 'epaule')); sys.path.insert(0, str(RACINE / 'socle'))
import generer_epaule as E
import generer_socle as S
B, F, box, cyl_y, mesh = E.B, E.F, E.box, E.cyl_y, E.mesh
def cyl_x(y, z, x0, x1, d, n=32): return mf.Manifold.cylinder(x1 - x0, d / 2, d / 2, n).rotate((0, 90, 0)).translate((x0, y, z))
def cyl_z(x, y, z0, z1, d, n=32): return mf.Manifold.cylinder(z1 - z0, d / 2, d / 2, n).translate((x, y, z0))

# ---------------- Cotes ----------------
INSERT_D, INSERT_P = 4.0, 6.5       # logement d'insert M3 : accepte les deux types de Nicolas (Ø 4,7 × 3,8 et 5,7 × Ø 4,6)
X_BLOC0, X_BLOC1 = F.entretoise_A_X, 66.0     # bloc d'entretoise de la fourche : de 50 à 66 mm de l'axe (12 mm à l'avant-bras)
DEMI_BLOC = 18.0                    # demi-largeur du bloc (12 à l'avant-bras) : la place de 2 inserts en bout, de part et d'autre des vis M3 x 30
VIS_ENT_Z = E.VIS_ENT_Z             # vis M3 x 30 qui serrent les deux moitiés : à ± 7,5 du milieu, comme au bras
X_VIS_ENT = X_BLOC0 + 6.0           # à 56 mm de l'axe
Z_INSERT_BOUT = 13.0                # inserts en bout de fourche (vis du plateau de tête) : à ± 13 du milieu
PROF_BOUT = 9.0                     # profondeur des trous en bout : une vis M3 x 10 y entre de 7,2 mm
EP_PLATEAU, DEMI_X, DEMI_Y = 6.0, 30.0, 35.0  # plateau de tête : 60 (avant-arrière) × 70 × 6
TROUS_TETE = [(sx * 24.0, sy * 29.0) for sx in (1, -1) for sy in (1, -1)]   # 4 inserts M3 pour le futur crâne : rectangle de 48 × 58
Y_MILIEU = (E.Y_FOURCHE + E.Y_FACE) / 2       # milieu de la fourche, dans le repère du berceau : 31,15 → placé sur l'axe du socle
H_AXE = 70.0                        # axe « hocher » au-dessus du dessus du pied (le corps du servo descend de 54,5 mm sous l'axe)
EP_PIED, EP_MUR = 6.0, 6.0
DEMI_MUR = 33.5                     # demi-largeur du mur (le socle du berceau fait 60 de large ; le pied s'arrête à 34 vers l'avant)
Z_MUR_HAUT = B.sx + B.cyl_offset + 1.5        # le mur monte jusqu'au bout du socle du berceau : 27 au-dessus de l'axe
NOD_MAX = 40.0                      # contrôles de collision de −40 à +40° ; butées conseillées : ± 35°
AX, AY = S.AXE_DANS_PIED
TROUS_PIED = [(x - AX, y - AY) for x, y in S.TROUS_PIED]                    # les 4 inserts du plateau du socle

# ---------------- Du repère du berceau (celui de l'épaule) au repère du cou ----------------
# berceau : x = sens de la fourche, y = le long de l'axe (0 = face du mur), z = largeur.  cou : X = −z, Y = y − 31,15, Z = x
M_COU = [[0, 0, -1, 0], [0, 1, 0, -Y_MILIEU], [1, 0, 0, 0]]
def vers_cou(m): return m.transform(M_COU)
def hocher(m, angle):
    """Tourne autour de l'axe « hocher » (Y). Angle positif : le haut part vers l'avant (+X)."""
    return m.rotate((0, angle, 0))

# ---------------- La fourche (dessinée dans le repère du berceau, comme le haut du bras) ----------------
def fourche_bas():
    """Moitié basse : côté mur, vissée sur le disque libre du servo. Porte les inserts des 2 vis M3 x 30 et 2 inserts en bout."""
    y0 = E.Y_FOURCHE; y1 = y0 + F.plaque_T + F.demi_H
    m = box(0, y0, -F.plaque_W / 2, X_BLOC0 + 0.1, y0 + F.plaque_T, F.plaque_W / 2) + cyl_y(0, 0, y0, y0 + F.plaque_T, 2 * F.bout_R, 96)
    m += box(X_BLOC0, y0, -DEMI_BLOC, X_BLOC1, y1, DEMI_BLOC)
    for s in (1, -1):
        m -= cyl_y(X_VIS_ENT, s * VIS_ENT_Z, y1 - F.insert_P, y1 + 0.1, F.insert_D, 24)
        m -= cyl_x((y0 + y1) / 2, s * Z_INSERT_BOUT, X_BLOC1 - PROF_BOUT, X_BLOC1 + 0.1, INSERT_D)
    for sx in (1, -1):
        for sz in (1, -1):
            m -= cyl_y(sx * F.trou_d, sz * F.trou_d, y0 - 0.1, y0 + F.plaque_T + 0.1, F.vis_disque_D, 24)
            m -= cyl_y(sx * F.trou_d, sz * F.trou_d, y0 - 0.1, y0 + F.lamage_P, F.lamage_D, 24)
    return m - cyl_y(0, 0, y0 - 0.1, y0 + F.plaque_T + 0.1, F.centre_D, 32)

def fourche_haut():
    """Moitié haute : côté palonnier. Plaque de 7 mm (têtes noyées), 2 inserts en bout."""
    y0, y1 = E.Y_PL_HAUT, E.Y_FACE; yb = E.Y_FOURCHE + F.plaque_T + F.demi_H + F.jeu_serrage
    m = box(0, y0, -F.plaque_W / 2, X_BLOC0 + 0.1, y1, F.plaque_W / 2) + cyl_y(0, 0, y0, y1, 2 * F.bout_R, 96)
    m += cyl_y(0, 0, y0 - F.surelev, y0, 2 * F.patin_R, 64)                                   # patin : seul en appui sur le palonnier
    m += box(X_BLOC0, yb, -DEMI_BLOC, X_BLOC1, y1, DEMI_BLOC)
    for s in (1, -1):
        m -= cyl_y(X_VIS_ENT, s * VIS_ENT_Z, yb - 0.1, y1 + 0.1, F.vis_M3_D, 24)
        m -= cyl_y(X_VIS_ENT, s * VIS_ENT_Z, y1 - 3.0, y1 + 0.1, 6.2, 32)                      # têtes noyées
        m -= cyl_x((yb + y1) / 2, s * Z_INSERT_BOUT, X_BLOC1 - PROF_BOUT, X_BLOC1 + 0.1, INSERT_D)
    prof_lamage = E.EP_HAUT - (F.plaque_T - F.lamage_P)
    for sx in (1, -1):
        for sz in (1, -1):
            m -= cyl_y(sx * F.trou_d, sz * F.trou_d, y0 - F.surelev - 0.1, y1 + 0.1, F.vis_disque_D, 24)
            m -= cyl_y(sx * F.trou_d, sz * F.trou_d, y1 - prof_lamage, y1 + 0.1, F.lamage_D, 24)
    return m - cyl_y(0, 0, y0 - F.surelev - 0.1, y1 + 0.1, F.centre_D, 32)

def y_inserts_bout():
    y0 = E.Y_FOURCHE; y1 = y0 + F.plaque_T + F.demi_H; yb = y1 + F.jeu_serrage
    return [(y0 + y1) / 2 - Y_MILIEU, (yb + E.Y_FACE) / 2 - Y_MILIEU]                          # dans le repère du cou

# ---------------- Le plateau de tête (repère du cou, tête droite) ----------------
def plateau_tete():
    """Plaque posée sur le bout des deux moitiés de la fourche : 4 vis M3 x 10 à tête noyée. 4 inserts M3 pour le crâne."""
    z0 = X_BLOC1; m = box(-DEMI_X, -DEMI_Y, z0, DEMI_X, DEMI_Y, z0 + EP_PLATEAU)
    for y in y_inserts_bout():
        for s in (1, -1):
            m -= cyl_z(s * Z_INSERT_BOUT, y, z0 - 0.1, z0 + EP_PLATEAU + 0.1, 3.4)
            m -= cyl_z(s * Z_INSERT_BOUT, y, z0 + EP_PLATEAU - 3.2, z0 + EP_PLATEAU + 0.1, 6.4)
    for x, y in TROUS_TETE: m -= cyl_z(x, y, z0 - 0.1, z0 + EP_PLATEAU + 0.1, INSERT_D)
    for s in (1, -1): m -= box(s * DEMI_X - 6 if s > 0 else -DEMI_X - 1, -7, z0 - 0.1, DEMI_X + 1 if s > 0 else -DEMI_X + 6, 7, z0 + EP_PLATEAU + 0.1)   # 2 encoches : passage des câbles de la tête
    return m

# ---------------- Le bâti ----------------
def bati():
    """Pied (mêmes 4 trous que le bâti de l'épaule) + mur du berceau + nervures. S'imprime posé sur son pied, sans support."""
    zp = -H_AXE; ym = -Y_MILIEU                                    # face du mur où se visse le berceau
    x0, x1, y0, y1 = S.PIED_X0 - AX, S.PIED_X1 - AX, S.PIED_Y0 - AY, S.PIED_Y1 - AY
    pied = S.arrondi(x0, y0, x1, y1, S.PIED_R, zp - EP_PIED, zp)
    mur = box(-DEMI_MUR, ym - EP_MUR, zp - 0.01, DEMI_MUR, ym, Z_MUR_HAUT)
    m = pied + mur
    def nervure(pts, xa, xb):                                     # contour (y, z) extrudé le long de X
        return E.prisme_xz(pts, -xb, -xa).rotate((0, 0, 90))
    for xa, xb in ((DEMI_MUR - 3, DEMI_MUR), (-DEMI_MUR, -DEMI_MUR + 3)):
        m += nervure([(ym - EP_MUR + 0.01, zp - 0.01), (y0 + 3, zp - 0.01), (ym - EP_MUR + 0.01, zp + 60)], xa, xb)   # derrière le mur
        m += nervure([(ym - 0.01, zp - 0.01), (ym + 40, zp - 0.01), (ym - 0.01, zp + 40)], xa, xb)                    # devant, de chaque côté du berceau
    for bx, bz in E.TROUS_MUR: m -= cyl_y(-bz, bx, ym - EP_MUR - 0.1, ym + 0.1, 3.4, 24)     # 4 vis M3 x 10 du berceau, par-derrière
    for x, y in TROUS_PIED: m -= cyl_z(x, y, zp - EP_PIED - 0.1, zp + 0.1, 3.4)               # 4 vis M3 x 12 dans les inserts du plateau du socle
    return m

BERCEAU, BRIDE, SERVO = vers_cou(E.BERCEAU_E), vers_cou(E.BRIDE_E), vers_cou(E.SERVO_E)
FOURCHE_BAS, FOURCHE_HAUT = fourche_bas(), fourche_haut()
F_BAS, F_HAUT, PLATEAU, BATI = vers_cou(FOURCHE_BAS), vers_cou(FOURCHE_HAUT), plateau_tete(), bati()
def tete(angle, charge=True):
    """Tout ce qui hoche. charge : un volume de 160 × 120 × 150 au-dessus du plateau, à la place du futur crâne."""
    p = {'fourche basse': F_BAS, 'fourche haute': F_HAUT, 'plateau de tête': PLATEAU}
    if charge: p['crâne (volume réservé)'] = box(-80, -60, X_BLOC1 + EP_PLATEAU, 80, 60, X_BLOC1 + EP_PLATEAU + 150)
    return {n: hocher(m, angle) for n, m in p.items()}

if __name__ == '__main__':
    v = lambda a, b: (a ^ b).volume()
    r = {'etat': 'PROTOTYPE, jamais imprimé. Berceau à inserts et bride : pièces existantes (epaule/sortie).', 'pieces': {}}
    fixes = {'bâti': BATI, 'berceau': BERCEAU, 'bride': BRIDE, 'servo': SERVO}
    # 1. le berceau s'appuie sur le mur sans y entrer ; ses 4 trous tombent en face de ceux du mur
    assert v(BERCEAU, BATI) < 0.05 and v(BERCEAU.translate((0, -0.05, 0)), BATI) > 1, 'le berceau ne s\'appuie pas sur le mur'
    assert v(SERVO, BATI) < 0.05 and v(BRIDE, BATI) < 0.05
    for bx, bz in E.TROUS_MUR:
        vis = cyl_y(-bz, bx, -Y_MILIEU - EP_MUR - 3, -Y_MILIEU + 4, 3.0, 24)
        assert v(vis, BATI) < 0.01, 'une vis du berceau ne passe pas dans le mur'
        assert v(vis, BERCEAU) < 0.01, 'un trou du mur ne tombe pas en face d\'un trou du berceau'
    # 2. la fourche et le plateau : rien ne se touche de −40 à +40°, crâne compris
    pire = {}
    for a in np.arange(-NOD_MAX, NOD_MAX + 0.1, 5.0):
        for n, m in tete(float(a)).items():
            for nf, f in fixes.items():
                if n.startswith('fourche') and nf == 'servo': continue        # la fourche est vissée sur les disques du servo
                c = v(m, f); pire[f'{n} / {nf}'] = max(pire.get(f'{n} / {nf}', 0), c)
    assert max(pire.values()) < 0.05, {k: round(x, 2) for k, x in pire.items() if x >= 0.05}
    r['hocher'] = f'de −{NOD_MAX:.0f} à +{NOD_MAX:.0f}° : la fourche, le plateau et un crâne de 160 × 120 × 150 ne touchent ni le bâti, ni le berceau, ni la bride, ni le servo'
    # jeu le plus faible entre le plateau incliné et le haut du mur / du berceau
    jeu = min(float(np.asarray(mesh(hocher(PLATEAU, a)).vertices)[:, 2].min()) for a in (-NOD_MAX, NOD_MAX)) - Z_MUR_HAUT
    r['jeu_plateau_mur_mm'] = round(jeu, 1)
    # 3. le plateau repose sur les deux moitiés ; ses 4 vis tombent dans les trous en bout
    assert v(PLATEAU, F_BAS) < 0.05 and v(PLATEAU, F_HAUT) < 0.05
    assert v(PLATEAU.translate((0, 0, -0.05)), F_BAS) > 1 and v(PLATEAU.translate((0, 0, -0.05)), F_HAUT) > 1, 'le plateau ne repose pas sur la fourche'
    for y in y_inserts_bout():
        for s in (1, -1):
            vis = cyl_z(s * Z_INSERT_BOUT, y, X_BLOC1 + EP_PLATEAU - 3.2 - 10.0, X_BLOC1 + EP_PLATEAU - 3.2, 3.0)
            assert v(vis, F_BAS) < 0.01 and v(vis, F_HAUT) < 0.01 and v(vis, PLATEAU) < 0.01, 'une vis du plateau touche du plastique'
            for sz in (1, -1):                                                 # elle ne croise pas les vis M3 x 30
                assert v(vis, vers_cou(cyl_y(X_VIS_ENT, sz * VIS_ENT_Z, 0, 60, 4.2, 24))) < 0.01, 'une vis du plateau croise une vis M3 x 30'
    for x, y in TROUS_TETE:                                                    # les inserts du crâne ne tombent pas sur la fourche
        assert v(cyl_z(x, y, X_BLOC1 - 4, X_BLOC1, 5.0), F_BAS + F_HAUT) < 0.01, 'un insert du crâne est au-dessus de la fourche'
    # 4. visserie
    r['visserie'] = {'bâti sur le plateau du socle': '4 vis M3 × 12 (pied de 6 mm : 6 mm dans l\'insert)', 'berceau sur le mur': '4 vis M3 × 10 par-derrière + 4 inserts M3 dans le berceau',
                     'fourche sur les disques du servo': '8 vis M2,5 (4 par disque), comme au coude', 'les deux moitiés de la fourche': '2 vis M3 × 30 + 2 inserts M3',
                     'plateau de tête sur la fourche': f'4 vis M3 × 10 à tête noyée + 4 inserts M3 en bout de fourche ({10 - (EP_PLATEAU - 3.2):.1f} mm dans la fourche)',
                     'crâne sur le plateau': '4 inserts M3 dans le plateau (rectangle de 48 × 58 mm)'}
    # 5. couple : tête de 500 g, centre de gravité 90 mm au-dessus de l'axe et 40 mm en avant, penchée de 35°
    bras_levier = 40 * math.cos(math.radians(35)) + (X_BLOC1 + EP_PLATEAU + 20) * math.sin(math.radians(35))
    r['couple'] = {'hypothèse': 'tête de 500 g, centre de gravité 20 mm au-dessus du plateau et 40 mm en avant, penchée de 35° (NON mesuré)',
                   'bras de levier (mm)': round(bras_levier), 'couple (kg·cm)': round(0.5 * bras_levier / 10, 1), 'part du couple de blocage du STS3215 (30 kg·cm)': f'{0.5 * bras_levier / 10 / 30 * 100:.0f} %'}
    r['cotes'] = {'axe « hocher » au-dessus du plateau du socle (mm)': H_AXE + EP_PIED, 'dessus du plateau de tête au-dessus de l\'axe (mm)': X_BLOC1 + EP_PLATEAU,
                  'dessus du plateau de tête au-dessus de la table (mm)': round(S.Z_PLATEAU + S.EP_PLATEAU + EP_PIED + H_AXE + X_BLOC1 + EP_PLATEAU, 1)}
    # fichiers, posés pour l'impression
    Rx = lambda d: tm.transformations.rotation_matrix(math.radians(d), (1, 0, 0))
    for nom, m, R in (('cou_bati', BATI, None), ('cou_fourche_bas', FOURCHE_BAS, Rx(90)), ('cou_fourche_haut', FOURCHE_HAUT, Rx(-90)), ('cou_plateau_tete', PLATEAU, None)):
        t = mesh(m)
        if R is not None: t.apply_transform(R)
        t.apply_translation(-t.bounds[0]); t.export(OUT / f'{nom}.stl')
        zc, nz = t.triangles_center[:, 2], t.face_normals[:, 2]
        d = {'fermee': bool(t.is_watertight), 'blocs': len(t.split(only_watertight=False)), 'encombrement_mm': [round(float(x), 1) for x in t.extents],
             'masse_g_environ': round(t.volume / 1000 * 1.25 * 0.6), 'surface_sur_le_plateau_mm2': round(float(t.area_faces[(zc < 0.01) & (nz < -0.99)].sum())),
             'plafonds_en_pont_mm2': round(float(t.area_faces[(zc > 0.3) & (nz < -0.7)].sum()))}
        assert d['fermee'] and d['blocs'] == 1, (nom, d)
        r['pieces'][nom] = d
    json.dump(r, open(OUT / 'verification_cou.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(r, ensure_ascii=False, indent=1))
