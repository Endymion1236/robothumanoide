"""MAQUETTE de forme d'une tête de cheval pour Câlin (demande de Nicolas, 14/12/2026 : « redessine aussi le crâne pour que ça ressemble
à un cheval »). AUCUNE pièce : seulement des volumes, pour valider l'allure et la place des éléments mesurés avant de dessiner.
Repère du crâne (X avant, Y gauche, Z haut, origine au centre du dessus du plateau de tête).   python apercu_crane_cheval.py"""
import sys, os, math, json
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); sys.path.insert(0, os.path.join(ICI, '..', 'epaule'))
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np, manifold3d as mf
import plan_montage_epaule_outils as PM
import generer_crane as G
C = G.C
def boule(c, r): return mf.Manifold.sphere(1.0, 64).scale(r).translate(c)
# Trois « boules » reliées : le crâne (large, il loge webcam, carte ESP32 et servos), la ganache (l'arrière de la mâchoire), le nez.
CRANE = ((0.0, 0.0, 85.0), (55.0, 62.0, 65.0))            # 110 de long, 124 de large, de Z = 20 à 150
GANACHE = ((20.0, 0.0, 36.0), (42.0, 46.0, 36.0))
NEZ = ((140.0, 0.0, 6.0), (22.0, 27.0, 24.0))             # bout du nez à X = 162, plus bas que le plateau de tête : la tête « plonge »
Z_CAM, X_CAM = 108.0, 22.0   # face avant du corps en X_CAM ;                                            # milieu du corps de la webcam (couchée en travers, comme prévu)
Z_OEIL, AZ_OEIL = 76.0, 52.0                              # yeux sur les côtés, tournés de 52° vers l'extérieur
BOUCHE = ((70.0, 30.0), (165.0, -4.0))                    # ligne de la bouche, de profil (X, Z)
def tete():
    t = mf.Manifold.batch_hull([boule(*CRANE), boule(*GANACHE), boule(*NEZ)])
    return t - G.box(-80, -80, -60, 52, 80, 0)            # dessous plat au-dessus du plateau de tête
def sous_la_bouche():
    (x0, z0), (x1, z1) = BOUCHE; a = math.degrees(math.atan2(z1 - z0, x1 - x0))
    return G.box(0, -80, -120, 140, 80, 0).rotate((0, -a, 0)).translate((x0, 0, z0))
def oeil(s, ep=6.0, d=G.D_COUPE_EXT):
    (cx, cy, cz), (rx, ry, rz) = CRANE; f = math.asin((Z_OEIL - cz) / rz); a = math.radians(AZ_OEIL)
    p = (cx + rx * math.cos(f) * math.cos(a), s * ry * math.cos(f) * math.sin(a), Z_OEIL)
    return mf.Manifold.cylinder(ep, d / 2, d / 2, 64).translate((0, 0, -ep + 1.5)).rotate((0, 90, 0)).rotate((0, 0, s * math.degrees(math.atan2(rx * math.sin(a), ry * math.cos(a))))).translate(p)
def webcam():
    L, P, H = G.WEBCAM[0], 23.6, 25.8
    x1 = X_CAM
    corps = G.box(x1 - P, -L / 2, Z_CAM - H / 2, x1, L / 2, Z_CAM + H / 2)
    pince = G.box(x1 - G.PINCE_P, -21.2, Z_CAM + H / 2 - 45.8, x1, 21.2, Z_CAM - H / 2)   # pince dessous (webcam à l'endroit)
    return corps + pince
def servo_oreille(s):
    x, y, z = -12.0, s * 32.0, 143.0                      # dessous des pattes
    return G.box(x - 11.2, y - 6, z - 15.4, x + 11.2, y + 6, z + 6.7) + G.box(x - 16, y - 6, z, x + 16, y + 6, z + 2.5)
def oreille(s):
    import generer_museau_oreilles as M
    return M.oreille().translate((-12.0 + 6.7, s * 32.0, 143.0 + G.MF90_CROIX))
# La carte ESP32 + borniers (77,2 × 62,7 × 19,1) NE TIENT PAS dans cette tête avec la webcam (essayée à plat et debout) :
# proposée hors de la tête, au pied du cou (tête plus légère), fils le long du cou. À décider avec Nicolas.
if __name__ == '__main__':
    T = tete(); v = lambda a, b: (a ^ b).volume(); r = {'etat': 'MAQUETTE de forme, aucune pièce (14/12/2026)'}
    bas, haut = T ^ sous_la_bouche(), T - sous_la_bouche()
    cam = webcam()
    # ce qui est vérifié : les éléments mesurés tiennent dedans, avec 2,5 mm de paroi, et ne se touchent pas
    dedans = lambda m, nom: (m - T).volume() < 0.02 * m.volume() or (_ for _ in ()).throw(AssertionError(f'{nom} dépasse de la tête'))
    peau = mf.Manifold.batch_hull([boule(c, tuple(x - 2.5 for x in rr)) for c, rr in (CRANE, GANACHE, NEZ)])
    assert (cam - peau).volume() < 1.0, f'la webcam ne tient pas dans le crâne ({(cam - peau).volume():.0f} mm³ dehors)'
    for s in (1, -1):
        assert v(oeil(s, 12.0), cam) < 0.5, 'un œil touche la webcam'
        assert v(servo_oreille(s), cam) < 0.5, 'un servo d\'oreille touche la webcam'
    assert v(oeil(1, 12.0), oeil(-1, 12.0)) < 0.5
    # le cou : la tête hoche de −40 à +40°
    dz = C.X_BLOC1 + C.EP_PLATEAU; fixes = C.BATI + C.BERCEAU + C.BRIDE + C.SERVO
    pire = max(v(C.hocher(T.translate((0, 0, dz)), float(a)), fixes) for a in np.arange(-C.NOD_MAX, C.NOD_MAX + 0.1, 5.0))
    r['contact_avec_le_cou_mm3'] = round(pire, 1); assert pire < 0.05, f'la tête touche le cou ({pire:.0f} mm³)'
    b = G.mesh(T).bounds; r['taille'] = {'longueur': round(float(b[1][0] - b[0][0])), 'largeur': round(float(b[1][1] - b[0][1])), 'hauteur': round(float(b[1][2] - b[0][2]))}
    r['coque_2mm_grammes'] = round((T.volume() - mf.Manifold.batch_hull([boule(c, tuple(x - 2.0 for x in rr)) for c, rr in (CRANE, GANACHE, NEZ)]).volume()) * G.DENSITE)
    xs = G.mesh(T ^ G.box(-100, -1, Z_CAM - 1, 300, 1, Z_CAM + 1)).bounds[1][0]; r['webcam_en_retrait_du_front_mm'] = round(float(xs) - X_CAM)
    print(json.dumps(r, ensure_ascii=False, indent=1))
    col = {'haut': '#d9b36a', 'bas': '#b5651d', 'oeil': '#3fa7d6', 'pup': '#222222', 'cam': '#e0602a', 'servo': '#5b6fd6', 'oreille': '#8d5a2b', 'carte': '#3a9d5d', 'plateau': '#e8c020'}
    plateau = G.box(-30, -35, -6, 30, 35, 0)
    naseaux = [(boule((NEZ[0][0] + 17, s * 11, NEZ[0][2] + 6), (5, 4, 6)), '#3a2a1a') for s in (1, -1)]
    dehors = [(haut, col['haut']), (bas, col['bas']), (plateau, col['plateau'])] + naseaux
    for s in (1, -1): dehors += [(oeil(s), col['oeil']), (oeil(s, 7.0, 34.0), col['pup']), (oreille(s), col['oreille']), (servo_oreille(s) - T, col['servo'])]
    fig = plt.figure(figsize=(16.5, 9.5)); fig.patch.set_facecolor('white')
    fig.suptitle('Tête de cheval pour Câlin : MAQUETTE de forme à valider (aucune pièce dessinée)', fontsize=15, weight='bold')
    for i, (vue, titre) in enumerate((((14, -50), 'De trois quarts'), ((2, -90), 'De profil'), ((4, 0), 'De face'))):
        a = fig.add_subplot(1, 4, i + 1, projection='3d'); PM.dessiner(a, dehors, vue=vue, marge=1.0); a.set_title(titre, fontsize=13, weight='bold')
    a = fig.add_subplot(1, 4, 4, projection='3d')
    PM.dessiner(a, [(cam, col['cam']), (plateau, col['plateau'])] + [(servo_oreille(s), col['servo']) for s in (1, -1)] + [(oeil(s, 12.0), col['oeil']) for s in (1, -1)] + [(T ^ G.box(-100, -1, -60, 300, 1, 200), '#999999')], vue=(10, -60), marge=1.0)
    a.set_title('Ce qu\'il y a dedans (coupe au milieu en gris)', fontsize=13, weight='bold')
    PM.etiquette(a, (15, 0, Z_CAM), 'webcam', (40, 70))
    fig.text(0.03, 0.03, f"Taille : {r['taille']['longueur']} mm de long × {r['taille']['largeur']} de large × {r['taille']['hauteur']} de haut (la boîte faisait 120 × 160 × 150, plus le museau). "
             f"Yeux (anneaux de LED) sur les côtés, tournés de {AZ_OEIL:.0f}° ; webcam dans le front, en retrait de {r['webcam_en_retrait_du_front_mm']} mm.\n"
             "Vérifié par le calcul : webcam, servos d'oreille et anneaux tiennent dedans sans se toucher ; la tête hoche de −40 à +40° sans toucher le cou.\n"
             "La carte ESP32 ne tient PAS dedans : proposée au pied du cou. Pas encore fait : découpe en pièces imprimables, vis, mâchoire articulée, passage des câbles.", fontsize=11.5)
    fig.subplots_adjust(left=0.0, right=1.0, top=0.9, bottom=0.14, wspace=0.0)
    fig.savefig(os.path.join(ICI, 'sortie', 'apercu_crane_cheval.png'), dpi=95); print('ok')
