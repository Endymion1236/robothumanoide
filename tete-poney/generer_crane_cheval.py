"""Crâne « cheval » de Câlin — 14/12/2026. PROTOTYPE, jamais imprimé. Remplace la boîte de generer_crane.py (qui reste dans le dépôt).
Choix de Nicolas (14/12/2026) : tête qui ressemble à un cheval, WEBCAM DEBOUT, carte ESP32 AU PIED DU COU, yeux tournés vers l'avant.

  - tete_crane_cheval.stl        : coque arrondie (deux boules reliées, coupées à plat devant, derrière, dessous et dessus), 156 de large ×
                                   120 de profond × 150 de haut. Face avant plate (le museau s'y visse, la webcam regarde par sa fente),
                                   deux PANS COUPÉS À 45° pour les yeux. S'imprime LA FACE SUR LE PLATEAU, sans support : toutes les parois
                                   montent à 45° au plus (c'est ce qui fixe l'angle des yeux à 45°).
  - tete_dos_cheval.stl          : couvercle arrière (4 vis M3 × 8), grande fenêtre et encoche pour les câbles.
  - tete_bride_webcam_debout.stl : 2 exemplaires. Barrette qui plaque le corps de la webcam (debout) contre la face, 2 vis M3 × 25 chacune.
  - yeux : tete_oeil_coupelle.stl et tete_oeil_pupille.stl de generer_crane.py, inchangés ; museau, mâchoire, oreilles : generer_museau_oreilles.py.
Repère : X avant, Y gauche, Z haut, origine au centre du dessus du plateau de tête.   Lancer : python generer_crane_cheval.py"""
import sys, json, math
import numpy as np, manifold3d as mf
import generer_crane as G
import generer_museau_oreilles as M
C = G.C
box, cyl_x, cyl_y, cyl_z, hull, mesh = G.box, G.cyl_x, G.cyl_y, G.cyl_z, G.hull, G.mesh
XB, XF, HAUT, OUT = G.XB, G.XF, G.HAUT, G.OUT                # mêmes plans avant / arrière / dessus que la boîte : museau et cou inchangés
EP, EP_FACE, EP_FOND, EP_TOIT = 2.0, G.EP_FACE, G.EP_FOND, G.EP_TOIT; XI = XF - EP_FACE
RAYONS, RECUL, Z_CENTRE = (60.0, 78.0, 88.0), 33.0, 70.0      # boules de 120 × 156 × 176, coupées à 33 mm de leur centre : la paroi y est à 45°
CENTRES = (XF - RECUL, XB + RECUL)
Y_PAN, Z_OEIL, DEMI_PAN = 34.0, 76.0, 38.0                    # pan coupé à 45° : il part de la face à Y = ±34, de Z = 38 à 114
T_OEIL = 21.5                                                 # centre de l'œil, le long du pan (en X et en Y)
Z_CAM = 100.0                                                 # objectif de la webcam (corps DEBOUT : 81,5 de haut, pince sur le côté +Y)
FENTE = (22.0, 91.0, 138.0)                                   # fente de la webcam dans la face : largeur, bas, haut (l'objectif et le micro du haut)
Z_BRIDES, Y_BRIDE = (66.0, 134.0), 24.0                       # 2 barrettes, sous et sur la pince ; leurs vis à Y = ±24
X_SERVO, Y_SERVO = -15.0, 18.0                                # servos d'oreille, rapprochés (le toit plat est étroit)
BOSS_DOS = [(s * 44.0, z) for s in (1, -1) for z in (26.0, 114.0)]
def boule(x, retrait=0.0): return mf.Manifold.sphere(1.0, 96).scale(tuple(r - retrait for r in RAYONS)).translate((x, 0, Z_CENTRE))
def rond(retrait=0.0): return hull(*[boule(x, retrait) for x in CENTRES])
def coin(s, y0, z0, z1):
    """Ce qui est DEVANT le pan coupé à 45° du côté s (prisme vertical)."""
    return hull(*[cyl_z(x, s * y, z0, z1, 0.02, 6) for x, y in ((XF - 70, y0 + 70), (XF + 5, y0 - 5), (XF + 5, y0 + 70))])
def forme():
    m = rond() ^ box(XB, -100, 0, XF, 100, HAUT)
    for s in (1, -1): m -= coin(s, Y_PAN, Z_OEIL - DEMI_PAN, Z_OEIL + DEMI_PAN)
    return m
def creux():
    m = rond(EP) ^ box(XB - 1, -100, EP_FOND, XI, 100, HAUT - EP_TOIT)
    for s in (1, -1): m -= coin(s, Y_PAN - EP_FACE * math.sqrt(2), Z_OEIL - DEMI_PAN - EP, Z_OEIL + DEMI_PAN + EP)
    return m
N = lambda s: (math.sqrt(0.5), s * math.sqrt(0.5), 0.0)       # vers où regarde l'œil du côté s
def centre_oeil(s, recul=0.0): return (XF - T_OEIL - recul * N(s)[0], s * (Y_PAN + T_OEIL) - recul * N(s)[1], Z_OEIL)
def selon_oeil(m, s, recul=0.0):
    """Pose sur le pan de l'œil une forme dessinée le long de X autour de l'origine."""
    return m.rotate((0, 0, s * 45.0)).translate(centre_oeil(s, recul))
def bossage_dos(y, z):
    k = 1.0 / math.sqrt((y / 65.1) ** 2 + ((z - Z_CENTRE) / 73.5) ** 2); yp, zp = y * k, Z_CENTRE + (z - Z_CENTRE) * k
    d = math.hypot(yp - y, zp - z)
    return hull(cyl_x(y, z, XB, XB + 10, 8.5), cyl_x(yp, zp, XB + 10 + d, XB + 10.2 + d, 1.0))
def crane():
    plein = forme()
    m = plein - creux()
    for s in (1, -1):
        for z in Z_BRIDES: m += cyl_x(s * Y_BRIDE, z, XI - G.H_BOSS_CAM, XI + 0.01, 8.5)       # bossages des barrettes de la webcam
    for y, z in BOSS_DOS: m += bossage_dos(y, z)
    m = m ^ plein
    for x, y in G.TROUS_PLATEAU:
        m -= cyl_z(x, y, -0.1, EP_FOND + 0.1, 3.4)                                              # 4 vis M3 × 10 dans les inserts du plateau de tête
        m -= cyl_z(x, y, HAUT - EP_TOIT - 12, HAUT + 0.1, 6.5)                                  # passage de la clé, par le toit
    for s in (1, -1):
        m -= selon_oeil(cyl_x(0, 0, -12, 6, G.D_TROU_OEIL, 96), s)                              # trou d'œil
        for sz in (1, -1): m -= selon_oeil(cyl_x(0, sz * G.R_VIS_OEIL, -12, 6, 3.4), s)         # 2 vis M3 × 10 de la coupelle
        j = G.JEU_SERVO / 2
        m -= box(X_SERVO - G.MF90_L / 2 - j, s * Y_SERVO - G.MF90_l / 2 - j, HAUT - EP_TOIT - 0.1, X_SERVO + G.MF90_L / 2 + j, s * Y_SERVO + G.MF90_l / 2 + j, HAUT + 0.1)
        for sx in (1, -1): m -= cyl_z(X_SERVO + sx * G.MF90_ENTRAXE / 2, s * Y_SERVO, HAUT - EP_TOIT - 0.1, HAUT + 0.1, 1.2, 12)
        for z in Z_BRIDES: m -= cyl_x(s * Y_BRIDE, z, XI - G.H_BOSS_CAM - 0.1, XI - G.H_BOSS_CAM + G.INSERT_P, G.INSERT_D)
    l, z0, z1 = FENTE; m -= box(XI - 0.1, -l / 2, z0, XF + 0.1, l / 2, z1)
    for y, z in G.TROUS_MUSEAU: m -= cyl_x(y, z, XI - 0.1, XF + 0.1, 3.4)
    m -= cyl_x(G.CABLE_MUSEAU[0], G.CABLE_MUSEAU[1], XI - 0.1, XF + 0.1, G.CABLE_MUSEAU[2])
    for y, z in BOSS_DOS: m -= cyl_x(y, z, XB - 0.1, XB + G.INSERT_P, G.INSERT_D)
    return m
def dos():
    m = rond() ^ box(XB - EP, -100, 0, XB, 100, HAUT)
    for y, z in BOSS_DOS: m -= cyl_x(y, z, XB - EP - 0.1, XB + 0.1, 3.4)
    m -= hull(*[cyl_x(sy * 22, z, XB - EP - 0.1, XB + 0.1, 40, 48) for sy in (1, -1) for z in (62, 96)])    # fenêtre d'accès (le tissu la couvre)
    return m - box(XB - EP - 0.1, -16, -0.1, XB + 0.1, 16, 16)                                    # encoche des câbles
def webcam():
    """Volume réservé : corps debout derrière la fente, pince repliée sur le côté +Y."""
    l, e, h = G.WEBCAM
    return box(XI - e, -h / 2, Z_CAM - l / 2, XI, h / 2, Z_CAM + l / 2) + box(XI - G.PINCE_P, h / 2, Z_CAM - G.PINCE_L / 2, XI, G.WEBCAM_HT - h / 2, Z_CAM + G.PINCE_L / 2)
def bride(z):
    xa = XI - G.WEBCAM[1] - G.JEU_CAM
    m = box(xa - G.EP_BRIDE, -Y_BRIDE - 4.5, z - 4, xa, Y_BRIDE + 4.5, z + 4)
    for s in (1, -1): m += cyl_x(s * Y_BRIDE, z, xa - G.EP_BRIDE, XI - G.H_BOSS_CAM, 9.0)
    for s in (1, -1): m -= cyl_x(s * Y_BRIDE, z, xa - G.EP_BRIDE - 0.1, XI, 3.4)
    return m
def servo_oreille(s): return G.servo_oreille(1).translate((X_SERVO - G.X_SERVO, s * Y_SERVO - G.Y_SERVO, 0))
def oreille(s, angle=0.0): return M.oreille().rotate((0, 0, angle)).translate((X_SERVO + G.MF90_L / 2 - G.MF90_AXE, s * Y_SERVO, HAUT + G.MF90_CROIX))
def coupelle(s): return selon_oeil(G.COUPELLE.rotate((0, 90, 0)), s, EP_FACE + G.EP_FOND_OEIL + 0.02)
def pupille(s): return selon_oeil(G.PUPILLE.rotate((0, 90, 0)), s, EP_FACE - G.ANNEAU_EP + 1.0)

CRANE, DOS = crane(), dos()
BRIDES = [bride(z) for z in Z_BRIDES]

if __name__ == '__main__':
    v = lambda a, b: (a ^ b).volume()
    r = {'etat': 'PROTOTYPE, jamais imprimé (14/12/2026)', 'pieces': {}}
    cam = webcam(); creux_ = creux()
    # 1. les vis : plateau de tête (et la clé par le toit, AVANT de poser la webcam), dos, barrettes, museau, coupelles
    for x, y in G.TROUS_PLATEAU:
        assert v(cyl_z(x, y, -1, EP_FOND + 1, 3.0), CRANE) < 0.01, 'vis du plateau de tête'
        assert v(cyl_z(x, y, EP_FOND + 1, HAUT + 5, 6.0), CRANE) < 0.01, 'la clé ne descend pas jusqu\'à une vis du fond'
        assert v(cyl_z(x, y, EP_FOND + 0.2, EP_FOND + 3.2, 6.0), creux_) > 80, 'pas de place pour la tête d\'une vis du fond'
    assert v(box(-30, -35, -1, 30, 35, 0.5), forme()) > 0.9 * 60 * 70 * 0.5, 'le fond ne couvre pas le plateau de tête'
    for y, z in BOSS_DOS:
        assert v(cyl_x(y, z, XB - EP - 1, XB + G.INSERT_P - 0.2, 3.0), CRANE + DOS) < 0.01, 'vis du dos'
        bague = cyl_x(y, z, XB + 0.2, XB + G.INSERT_P, G.INSERT_D + 2.4) - cyl_x(y, z, XB - 1, XB + 8, G.INSERT_D + 0.05)
        assert v(bague, CRANE) > 0.95 * bague.volume(), 'pas assez de matière autour d\'un insert du dos'
    assert v(DOS, CRANE) < 0.05
    for b in BRIDES:
        assert v(b, CRANE) < 0.05 and v(b, cam) < 0.05, 'une barrette touche la coque ou la webcam'
        assert v(b.translate((G.JEU_CAM + 0.3, 0, 0)), cam) > 15, 'une barrette n\'appuie pas sur le corps de la webcam'
    for s in (1, -1):
        for z in Z_BRIDES:
            assert v(cyl_x(s * Y_BRIDE, z, XI - G.WEBCAM[1] - 5, XI - 0.6, 3.0), CRANE + BRIDES[0] + BRIDES[1]) < 0.01, 'vis d\'une barrette'
            bague = cyl_x(s * Y_BRIDE, z, XI - 6.8, XI - 0.5, G.INSERT_D + 2.4) - cyl_x(s * Y_BRIDE, z, XI - 8, XI, G.INSERT_D + 0.05)
            assert v(bague, CRANE) > 0.95 * bague.volume(), 'pas assez de matière autour d\'un insert de barrette'
    # 2. la webcam debout : dans le creux, derrière sa fente, sans toucher ni les yeux ni les servos
    assert (cam - creux_).volume() < 0.5, f'la webcam ne tient pas ({(cam - creux_).volume():.0f} mm³ dans la paroi)'
    assert FENTE[0] < G.WEBCAM[2] - 2 and FENTE[1] > M.Z_CHANFREIN + 2, 'la fente de la webcam est mal placée'
    # 3. les yeux : coupelle contre l'intérieur du pan, sa couronne dans le trou, ses 2 vis, rien devant
    yeux = None
    for s in (1, -1):
        cp, pu = coupelle(s), pupille(s); yeux = cp + pu if yeux is None else yeux + cp + pu
        assert v(cp, CRANE) < 0.05, f'une coupelle touche la coque ({v(cp, CRANE):.1f} mm³)'
        assert v(selon_oeil(cyl_x(0, 0, -EP_FACE - G.EP_FOND_OEIL + 0.05, -EP_FACE - 0.05, G.D_COUPE_EXT + 16), s) ^ cp, creux_) > 0.9 * (selon_oeil(cyl_x(0, 0, -EP_FACE - G.EP_FOND_OEIL + 0.05, -EP_FACE - 0.05, G.D_COUPE_EXT + 16), s) ^ cp).volume(), 'une coupelle sort du creux'
        for sz in (1, -1): assert v(selon_oeil(cyl_x(0, sz * G.R_VIS_OEIL, -EP_FACE - G.EP_FOND_OEIL - 3, 3, 3.0), s), CRANE + cp) < 0.01, 'vis d\'une coupelle'
        for sz in (1, -1): assert v(selon_oeil(cyl_x(0, sz * G.R_VIS_OEIL, -EP_FACE + 0.1, -0.1, 7.0), s), CRANE) > 0.75 * 2.2 * math.pi * (3.5 ** 2 - 1.7 ** 2), 'pas de matière autour d\'une vis de coupelle'
        assert v(cp, cam) < 0.05 and v(cp, BRIDES[0] + BRIDES[1]) < 0.05, 'une coupelle touche la webcam ou une barrette'
        regard = selon_oeil(cyl_x(0, 0, 0.5, 160, G.D_TROU_OEIL), s)
        assert v(regard, M.MUSEAU + M.ouvrir(M.MACHOIRE, M.OUVERTURE_MAX) + CRANE) < 0.01, 'quelque chose passe devant un œil'
    # 4. les servos d'oreille et les oreilles
    for s in (1, -1):
        sv = servo_oreille(s); assert v(sv, CRANE) < 0.05 and v(sv, cam) < 0.05, 'un servo d\'oreille touche'
        for sx in (1, -1):
            x = X_SERVO + sx * G.MF90_ENTRAXE / 2
            assert v(cyl_z(x, s * Y_SERVO, HAUT - EP_TOIT + 0.2, HAUT - 0.2, 4.0) - cyl_z(x, s * Y_SERVO, HAUT - 8, HAUT + 1, 1.25, 12), CRANE) > 50, 'pas de matière sous une patte de servo'
        for a in range(0, 360, 30): assert v(oreille(s, a), CRANE + sv) < 0.01, 'une oreille touche'
    assert v(servo_oreille(1), servo_oreille(-1)) < 0.01
    assert max(v(oreille(1, a), oreille(-1, b)) for a in range(0, 360, 45) for b in range(0, 360, 45)) < 0.01, 'les deux oreilles se touchent en tournant'
    # 5. le museau et la mâchoire sur la nouvelle face
    assert v(M.MUSEAU, CRANE) < 0.05 and v(M.MUSEAU.translate((-0.3, 0, 0)), CRANE) > 5, 'le museau ne s\'appuie pas sur la face'
    for y, z in G.TROUS_MUSEAU: assert v(cyl_x(y, z, XI - 3, XF + G.INSERT_P - 0.3, 3.0), CRANE + M.MUSEAU) < 0.01, 'vis du museau'
    assert v(cyl_x(G.CABLE_MUSEAU[0], G.CABLE_MUSEAU[1], XI - 1, XF + 12, 10.0), CRANE + M.MUSEAU) < 0.01, 'le câble de la mâchoire ne passe pas'
    assert max(v(M.ouvrir(M.MACHOIRE, float(a)), CRANE) for a in (0, 10, M.OUVERTURE_MAX)) < 0.05, 'la mâchoire touche le crâne'
    # 6. le cou : la tête complète hoche de −40 à +40°, bouche ouverte
    dz = C.X_BLOC1 + C.EP_PLATEAU; fixes = C.BATI + C.BERCEAU + C.BRIDE + C.SERVO
    tout = (CRANE + DOS + M.MUSEAU + M.ouvrir(M.MACHOIRE, M.OUVERTURE_MAX)).translate((0, 0, dz))
    pire = max(v(C.hocher(tout, float(a)), fixes) for a in np.arange(-C.NOD_MAX, C.NOD_MAX + 0.1, 5.0)); assert pire < 0.05, f'la tête touche le cou ({pire:.1f} mm³)'
    assert v(tout, C.PLATEAU + C.F_BAS + C.F_HAUT) < 0.05, 'le crâne entre dans le plateau de tête'
    # 7. impression sans support, la face sur le plateau
    aire, ou = G.porte_a_faux(CRANE); r['porte_a_faux_mm2'] = round(aire, 1); r['porte_a_faux_ou'] = ou
    # 521 mm² connus et admis : 2 ponts de 12,5 mm aux logements des servos d'oreille (2 × 75), hauts des trous de vis et de clé, fonds des inserts. La coque elle-même : 0.
    assert aire < 540, f'crâne : {aire:.0f} mm² en porte-à-faux, vers {ou}'
    for nom, m, nb in (('tete_crane_cheval', CRANE, 1), ('tete_dos_cheval', DOS, 1), ('tete_bride_webcam_debout', BRIDES[0], 2)):
        t = mesh(m); assert t.is_watertight, nom; t.export(OUT / f'{nom}.stl')
        r['pieces'][nom] = {'nombre': nb, 'grammes_plein': round(m.volume() * G.DENSITE, 1), 'taille': [round(float(x), 1) for x in t.extents]}
    imprime = CRANE.volume() + DOS.volume() + 2 * BRIDES[0].volume() + 2 * (G.COUPELLE.volume() + G.PUPILLE.volume()) + M.MUSEAU.volume() + M.MACHOIRE.volume() + 2 * M.OREILLE.volume()
    r['poids'] = {'imprime_plein_g': round(imprime * G.DENSITE), 'avec_webcam_et_3_servos_g': round(imprime * G.DENSITE) + 88 + 36}
    r['yeux'] = {'tournes_de_deg': 45, 'ecart_des_centres_mm': round(2 * (Y_PAN + T_OEIL), 1)}
    r['non_verifie'] = ['champ de la webcam debout derrière sa fente de 22 mm (image tournée d\'un quart de tour, à corriger dans le programme)', 'le micro du bas de la webcam est derrière la face', 'croix du MF90 (fentes)']
    (OUT / 'verification_crane_cheval.json').write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding='utf-8')
    print(json.dumps(r, ensure_ascii=False, indent=1))
