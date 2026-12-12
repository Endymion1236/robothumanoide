"""PAUME de la main de Câlin, étape 1 : les 4 doigts et leurs 4 servos (le pouce viendra sur une plaque vissée dessous).
PROTOTYPE : vérifié par le calcul, rien n'est imprimé ni monté.

Choix de Nicolas (10/12/2026) : servos SCS0009 dans la paume, doigts = le doigt d'essai tel quel (un fil qui plie + un élastique),
main droite sur le bras 2 (devenue main GAUCHE le 12/12/2026 : mêmes pièces, l'index est le doigt côté −Y, cadre étroit ; voir plan_montage_main.py), paume « large » acceptée.

Principe : un servo DEBOUT derrière chaque doigt, axe perpendiculaire à la paume, corps du côté du DOS de la main. Sa poulie (celle
du banc, à trous traversants, sans changement) tourne à plat sous le servo ; le fil du bas sort de la base du doigt et va TOUT DROIT
se poser dans la gorge « ferme », tangent, sans aucun renvoi. Les poulies, plus larges que l'entraxe des doigts, sont sur deux rangées.

Pièces :
  - BLOC DES DOIGTS : les 4 bases à serre-élastique (la base du banc, sans ses pattes) d'un seul bloc ; il s'imprime à plat ;
  - CADRE : une dalle épaisse où les 4 servos descendent par le dos (pattes posées au fond d'un logement, comme contre la cloison du
    banc), deux flancs, une cloison fendue derrière les doigts (les fils y passent), un mur arrière et deux joues pour le poignet.
    Il s'imprime le DOS SUR LE PLATEAU, sans support ;
  - CAPOT : une plaque sur 4 colonnes, avec un patin qui appuie sur le dessous de chaque servo (comme l'étrier du banc) ;
  - ADAPTATEUR DE POIGNET : vissé sur le palonnier du servo de rotation (4 vis M3 de 5,3 fournies), pris entre les deux joues du cadre.
Le même générateur sort un JEU D'ESSAI à UN doigt (essai_*), à imprimer d'abord.

Repère : X le long des doigts (vers le bout), Y vers le pouce (l'index est du côté +Y), Z vers le dos de la main ; origine sur l'axe
des premières charnières, au milieu des 4 doigts.
Lancer : python generer_paume.py → sortie/main_*.stl, sortie/essai_*.stl, sortie/verification_paume.json"""
import json, math, sys, os
import numpy as np, manifold3d as mf
import generer_doigt as D, generer_banc_doigt as B

OUT = D.OUT
box, cyl_x, cyl_y, cyl_z, mesh = D.box, D.cyl_x, D.cyl_y, D.cyl_z, D.mesh
VIDE = mf.Manifold()

PAS = 17.5                                         # entraxe des doigts (maquette du 29/11/2026)
Y_MAIN = [1.5 * PAS, 0.5 * PAS, -0.5 * PAS, -1.5 * PAS]   # index, majeur, annulaire, auriculaire
X_AR = -D.L_BASE - D.BLOC_L                        # arrière du talon des bases : −41
H_FIL = sum(B.GORGES[0]) / 2                       # gorge « ferme » dans le repère du servo (h = 35,65 au-dessus de son dessous)
Z0 = -D.Z_FIL + H_FIL                              # z du DESSOUS du boîtier des servos (côté dos) : 32,05
def z_h(h): return Z0 - h                          # hauteur h du servo → z dans la main
X_RANGS = [-55.5, -69.0]                           # axe des servos : rangée avant (index, annulaire), rangée arrière (majeur, auriculaire)
JEU = 0.25
R_LIBRE = B.R_BASE + 1.05                          # rayon gardé libre autour de chaque poulie (base Ø 20,9, vis des fils comprises)

Z_DALLE = (z_h(B.H_PATTE0 + B.EP_PATTE) - 4.0, 20.0)   # dalle : 4 mm sous les pattes (9,85), dessus à 20
Z_APPUI = z_h(B.H_PATTE0 + B.EP_PATTE)             # fond des logements : les pattes s'y posent (13,85)
Z_BAS = -17.0                                      # bas des flancs, côté paume (les poulies descendent à −15,9)
EP = 3.0                                           # épaisseur des flancs et du mur arrière
X_CLOISON = (-43.0, X_AR - 0.2)                    # cloison fendue derrière les talons
X_MUR = -92.4                                      # face intérieure du mur arrière
X_JOUE_AV = -20.0                                  # les flancs se prolongent en joues le long du bloc des doigts, jusque-là
VIS_BLOC = [(-36.5, -2.5), (-25.0, 0.0)]           # (x, z) des 2 vis M3 × 8 de chaque côté : joue → insert du bloc des doigts
INSERT_D, INSERT_P = 4.0, 6.5                      # inserts M3 de Nicolas (5,7 × Ø 4,6)
Z_CAPOT = Z0 + 3.0                                 # dessous de la plaque du capot : 3 mm au-dessus des servos pour leurs câbles
EP_CAPOT, VIS_CAPOT = 2.0, 25.0                    # plaque de 2 ; vis M3 × 25
# poignet : palonnier du servo de rotation (STS3215), comme poignet_base_pince_m3
CERCLE_PAL, SOUS_TETE, COL_D, COL_L, EP_ADAPT = 13.6, 2.8, 19.8, 4.4, 8.0   # cercle des 4 trous MESURÉ le 02/12 (13,6) ; vis M3 de 5,3
Z_AXE_POIGNET = 6.0
ADAPT_DEMI = (16.0, 11.3)                          # demi-largeur (y) et demi-hauteur (z) du bloc de l'adaptateur

class Main:
    """Une paume pour les doigts placés en `ys` (rang 0 = rangée avant de servos, 1 = arrière)."""
    def __init__(self, ys, rangs, poignet=True):
        self.ys, self.rangs, self.poignet = ys, rangs, poignet
        self.YM = min(ys) - D.LARGEUR / 2 - EP             # face intérieure du flanc côté auriculaire (3 mm de peau sur le bloc des doigts)
        self.YP = max(ys) + B.R_FOND + B.R_BASE + 0.85     # face intérieure du flanc côté index : la poulie de l'index doit passer
        self.axes = [(X_RANGS[r], y + B.R_FOND) for y, r in zip(ys, rangs)]   # axe de chaque servo : le fil arrive tangent, dans le plan de son doigt
        self.y_axe = (self.YM + self.YP) / 2               # axe de rotation du poignet
        self.coins = [(x, y) for x in (-45.0, X_MUR + 4.0) for y in (self.YM + 0.5, self.YP - 0.5)]   # 4 inserts du capot (dessus) et 4 de la future plaque de paume (dessous)

    # ---- ce qui est acheté ou déjà dessiné, mis en place
    def vers_main(self, m, k):
        x, y = self.axes[k]; return m.rotate((180, 0, 0)).translate((x, y, Z0))   # h vers la paume, bout proche du servo vers les doigts
    def servos(self): return [self.vers_main(B.servo(), k) for k in range(len(self.ys))]
    def poulies(self, angle=0.0): return [self.vers_main((B.POULIE + B.palonnier()).rotate((0, 0, angle)), k) for k in range(len(self.ys))]
    def doigts(self, angles): return [[p.translate((0, y, 0)) for p in D.doigt(angles)[1:]] for y in self.ys]
    def fils(self, d=1.2): return [cyl_x(self.axes[k][0], X_AR, y, -D.Z_FIL, d) for k, y in enumerate(self.ys)]

    # ---- les pièces
    def bloc_doigts(self):
        nue = D.BASE ^ box(-60, -D.LARGEUR / 2, -20, 30, D.BLOC_Y1 + 0.01, 20)       # la base du banc sans ses deux pattes
        m = VIDE
        for y in self.ys: m += nue.translate((0, y, 0))
        ys = sorted(self.ys, reverse=True); r = D.LARGEUR / 2
        for yh, yl in zip(ys, ys[1:]):                                                # entre deux bases : plein
            m += box(-D.L_BASE, yl + r - 0.01, -D.R, -10, yh - r + 0.01, D.R) + box(X_AR, yl + D.BLOC_Y1 - 0.01, -D.R, -D.L_BASE + 0.01, yh - r + 0.01, D.Z_BLOC)
        yp, ym = self.YP - 0.15, self.YM + 0.15
        m += box(-D.L_BASE, ys[0] + r - 0.01, -D.R, X_JOUE_AV, yp, D.R) + box(X_AR, ys[0] + D.BLOC_Y1 - 0.01, -D.R, -D.L_BASE + 0.01, yp, D.R)   # côté index
        m += box(X_AR, ym, -D.R, X_JOUE_AV, ys[-1] - r + 0.01, D.R)                                                                        # côté auriculaire
        for x, z in VIS_BLOC: m -= cyl_y(x, z, yp - INSERT_P, yp + 0.1, INSERT_D) + cyl_y(x, z, ym - 0.1, ym + INSERT_P, INSERT_D)
        return m

    def cadre(self):
        YM, YP = self.YM, self.YP; zd0, zd1 = Z_DALLE
        m = box(X_MUR - EP, YM - EP, zd0, X_AR, YP + EP, zd1)                                        # la dalle
        for s, y0 in ((-1, YM - EP), (1, YP)):
            m += box(X_MUR - EP, y0, Z_BAS, X_AR, y0 + EP, zd1) + box(X_AR - 0.01, y0, -D.R, X_JOUE_AV, y0 + EP, zd1)   # flanc + joue du bloc des doigts
        m += box(X_MUR - EP, YM - EP, Z_BAS, X_MUR, YP + EP, zd1)                                    # mur arrière
        m += box(X_CLOISON[0], YM - EP, -D.R, X_CLOISON[1], YP + EP, zd0 + 0.01)                     # cloison derrière les talons
        for y in self.ys: m -= box(X_CLOISON[0] - 1, y - 1.5, -D.R - 1, X_CLOISON[1] + 1, y + 1.5, -1.5)   # fente du fil, ouverte côté paume
        for x, y in self.coins:                                                                      # 4 poteaux (inserts de la future plaque de paume)
            xa, xb = (X_MUR - 0.01, X_MUR + 8.0) if x < -60 else (-49.0, X_CLOISON[1])
            ya, yb = (YM - 0.01, YM + 4.0) if y < self.y_axe else (YP - 4.0, YP + 0.01)
            m += box(xa, ya, Z_BAS, xb, yb, zd0 + 0.01)
        for (x, y) in self.axes:
            m -= box(x - B.L_LOIN - (B.L_PATTES - 23.1) / 2 - JEU, y - B.LARG / 2 - 0.2, Z_APPUI, x + B.L_PRES + (B.L_PATTES - 23.1) / 2 + JEU, y + B.LARG / 2 + 0.2, zd1 + 1)   # logement : boîtier + pattes
            m -= box(x - B.L_LOIN - JEU, y - B.LARG / 2 - 0.2, zd0 - 1, x + B.L_PRES + JEU, y + B.LARG / 2 + 0.2, Z_APPUI + 0.01)                                              # fenêtre : le nez du boîtier et la sortie
            m -= cyl_z(x, y, Z_BAS - 1, zd0 - 4.5, 2 * R_LIBRE, 96)                                  # rien autour de la poulie
        for x, y in self.coins:
            m -= cyl_z(x, y, zd1 - 9.0, zd1 + 0.1, INSERT_D, 32) + cyl_z(x, y, Z_BAS - 0.1, Z_BAS + INSERT_P, INSERT_D, 32)   # inserts : capot (dessus), plaque de paume (dessous)
        for x, z in VIS_BLOC: m -= cyl_y(x, z, YM - EP - 1, YP + EP + 1, 3.4)                        # vis des joues
        if self.poignet:
            ya, (dy, dz) = self.y_axe, ADAPT_DEMI; xa = X_MUR - EP - EP_ADAPT
            for s in (-1, 1):                                                                        # deux joues derrière le mur, jusqu'au plateau d'impression
                y0 = ya + s * (dy + 0.2) + (0 if s > 0 else -EP)
                m += box(xa, y0, Z_AXE_POIGNET - dz, X_MUR - EP + 0.01, y0 + EP, zd1)
            for z in (Z_AXE_POIGNET - 6, Z_AXE_POIGNET + 6): m -= cyl_y(xa + EP_ADAPT / 2, z, ya - dy - EP - 2, ya + dy + EP + 2, 3.4)
        return m

    def adaptateur(self):
        ya, (dy, dz) = self.y_axe, ADAPT_DEMI; x1 = X_MUR - EP - 0.2; x0 = x1 - EP_ADAPT + 0.2; xp = x0 - COL_L   # xp = face du palonnier
        m = box(x0, ya - dy, Z_AXE_POIGNET - dz, x1, ya + dy, Z_AXE_POIGNET + dz) + cyl_x(xp, x0 + 0.01, ya, Z_AXE_POIGNET, COL_D, 64)
        for k in range(4):
            a = math.radians(45 + 90 * k); y, z = ya + CERCLE_PAL / 2 * math.cos(a), Z_AXE_POIGNET + CERCLE_PAL / 2 * math.sin(a)
            m -= cyl_x(xp - 0.1, x1 + 0.1, y, z, 3.4) + cyl_x(xp + SOUS_TETE, x1 + 0.1, y, z, 5.4)   # vis M3 de 5,3 : 2,8 de plastique sous la tête
        m -= cyl_x(xp - 0.1, xp + 3.0, ya, Z_AXE_POIGNET, 7.0)                                       # vis centrale du palonnier
        for s in (-1, 1):
            for z in (Z_AXE_POIGNET - 6, Z_AXE_POIGNET + 6):
                y0, y1 = (ya + dy - INSERT_P, ya + dy + 0.1) if s > 0 else (ya - dy - 0.1, ya - dy + INSERT_P)
                m -= cyl_y((x0 + x1) / 2, z, y0, y1, INSERT_D)
        return m

    def capot(self):
        YM, YP = self.YM, self.YP; z1 = Z_DALLE[1]
        m = box(X_MUR - EP, YM - EP, Z_CAPOT, X_AR, YP + EP, Z_CAPOT + EP_CAPOT)
        for x, y in self.coins:
            xa, xb = (X_MUR - EP, X_MUR + 8.0) if x < -60 else (-49.0, X_AR)
            ya, yb = (YM - EP, YM + 4.0) if y < self.y_axe else (YP - 4.0, YP + EP)
            m += box(xa, ya, z1, xb, yb, Z_CAPOT + 0.01)                                             # colonne
        for x, y in self.axes: m += box(x - 10.0, y - 5.0, Z0 + 0.1, x, y + 5.0, Z_CAPOT + 0.01)     # patin sur le dessous du servo ; la sortie du câble (bout lointain) reste libre
        for x, y in self.coins: m -= cyl_z(x, y, z1 - 1, Z_CAPOT + EP_CAPOT + 1, 3.4)
        return m

    # ---- les contrôles
    def verifier(self, nom):
        r = {}; cadre, bloc, capot = self.cadre(), self.bloc_doigts(), self.capot()
        vol = lambda a, b: (a ^ b).volume()
        for p, n in ((cadre, 'cadre'), (bloc, 'bloc des doigts'), (capot, 'capot')): assert len(p.decompose()) == 1, f'{nom} : {n} en plusieurs morceaux'
        servos = self.servos()
        deb = (B.L_PATTES - 23.1) / 2 + JEU                                             # parois gardées autour des logements et de la cloison
        assert min(x for x, _ in self.axes) - B.L_LOIN - deb - X_MUR >= 1.95, f'{nom} : paroi trop mince derrière un logement de servo'
        assert X_AR - (max(x for x, _ in self.axes) + B.L_PRES + deb) >= 2.5, f'{nom} : paroi trop mince devant un logement de servo'
        assert max(x for x, _ in self.axes) + R_LIBRE <= X_CLOISON[0] - 0.9, f'{nom} : une poulie entamerait la cloison'
        assert self.YP - max(y for _, y in self.axes) - B.LARG / 2 >= 3 and min(y for _, y in self.axes) - B.LARG / 2 - self.YM >= 3, f'{nom} : logement trop près d\'un flanc'
        r['parois_des_logements_mm'] = {'derrière': round(min(x for x, _ in self.axes) - B.L_LOIN - deb - X_MUR, 2), 'devant': round(X_AR - (max(x for x, _ in self.axes) + B.L_PRES + deb), 2), 'poulie → cloison': round(X_CLOISON[0] - max(x for x, _ in self.axes) - B.R_BASE, 2)}
        for k, s in enumerate(servos):
            assert vol(cadre, s) < 0.01, f'{nom} : le cadre touche le servo {k + 1} ({vol(cadre, s):.2f} mm³)'
            assert vol(capot, s) < 0.01, f'{nom} : le capot touche le servo {k + 1}'
            assert vol(bloc, s) < 0.01, f'{nom} : le bloc des doigts touche le servo {k + 1}'
            for j in range(k): assert vol(s, servos[j]) < 0.01, f'{nom} : deux servos se touchent'
        for a in range(0, 360, 30):
            pl = self.poulies(a)
            for k, p in enumerate(pl):
                assert vol(cadre, p) < 0.01, f'{nom} : la poulie {k + 1} touche le cadre à {a}° ({vol(cadre, p):.2f})'
                assert vol(bloc, p) < 0.01, f'{nom} : la poulie {k + 1} touche le bloc des doigts'
                for j in range(k): assert vol(p, pl[j]) < 0.01, f'{nom} : les poulies {j + 1} et {k + 1} se touchent'
        tetes = [self.vers_main(mf.Manifold.cylinder(4.0, B.R_VIS_FIL + 3.6, B.R_VIS_FIL + 3.6, 48).translate((0, 0, B.H_P3)), k) for k in range(len(self.ys))]   # têtes + rondelles des vis des fils, en tournant
        for k, t in enumerate(tetes):
            assert vol(cadre, t) < 0.01, f'{nom} : une vis de fil de la poulie {k + 1} toucherait le cadre'
            for j in range(k): assert vol(t, tetes[j]) < 0.01, f'{nom} : les vis des fils de deux poulies se croisent'
        r['vis_des_fils_plus_bas_point_z'] = round(z_h(B.H_P3 + 4.0), 1)
        pl0 = self.poulies(0)
        for k, f in enumerate(self.fils()):                                           # chaque fil : libre de la base à sa gorge
            assert vol(cadre, f) < 0.001 and vol(bloc, f.translate((-0.5, 0, 0))) < 0.3, f'{nom} : le fil {k + 1} frotte'
            for j, p in enumerate(pl0):
                if j != k: assert vol(mf.Manifold.cylinder(40, R_LIBRE - 0.5, R_LIBRE - 0.5, 48).translate((self.axes[j][0], self.axes[j][1], -20)), f) < 0.001, f'{nom} : le fil {k + 1} passe dans la poulie {j + 1}'
        fixe = cadre + capot
        for p in pl0: fixe += p
        pire = 0.0
        for ang in [(a, a, a) for a in range(0, 86, 5)] + [(85, 0, 0), (0, 85, 85), (85, 85, 0), (-3, -3, -3), (85, 40, 0)]:
            for dg in self.doigts(ang):
                for ph in dg: pire = max(pire, vol(fixe, ph))
        assert pire < 0.01, f'{nom} : un doigt plié touche la paume ({pire:.2f} mm³)'
        assert vol(cadre, bloc) < 0.01, f'{nom} : le bloc des doigts ne rentre pas dans le cadre ({vol(cadre, bloc):.2f})'
        for y in self.ys:                                                             # tournevis sur la vis du serre-élastique, par le dos
            tv = cyl_z(D.X_VIS, y + D.Y_VIS, D.Z_BLOC + 0.5, 70, 6.0)
            assert vol(fixe, tv) < 0.01, f'{nom} : pas de passage du tournevis vers la vis de l\'élastique'
        for x, y in self.axes:                                                        # le servo descend par le dos, la poulie monte par la paume
            assert vol(cadre, box(x - B.L_LOIN - 4.6, y - 6.0, Z_APPUI + 0.05, x + B.L_PRES + 4.6, y + 6.0, 60)) < 0.01, f'{nom} : un servo ne descend pas dans son logement'
            assert vol(cadre, cyl_z(x, y, -40, z_h(B.H_P0) + 0.5, 2 * B.R_BASE + 0.6, 64)) < 0.01, f'{nom} : une poulie ne monte pas par la paume'
        r['vis_du_capot'] = f'4 × M3 × {VIS_CAPOT:.0f} : {VIS_CAPOT - (Z_CAPOT + EP_CAPOT - Z_DALLE[1]):.1f} mm dans la dalle (insert en haut du trou de 9)'
        assert 4.5 <= VIS_CAPOT - (Z_CAPOT + EP_CAPOT - Z_DALLE[1]) <= 8.8
        pts = np.vstack([np.asarray(p.to_mesh().vert_properties)[:, :3] for p in [cadre, capot, bloc] + pl0]); lo, hi = pts.min(0), pts.max(0)
        r['encombrement_mm'] = {'longueur derrière l\'axe des doigts': round(float(-lo[0]), 1), 'largeur': round(float(hi[1] - lo[1]), 1), 'épaisseur': round(float(hi[2] - lo[2]), 1), 'dos (z)': round(float(hi[2]), 1), 'paume (z)': round(float(lo[2]), 1)}
        r['plastique_cm3'] = {'cadre': round(cadre.volume() / 1000, 1), 'bloc des doigts': round(bloc.volume() / 1000, 1), 'capot': round(capot.volume() / 1000, 1)}
        return r, cadre, bloc, capot

def verifier_poignet(M, cadre, adapt):
    """L'adaptateur et l'arrière du cadre tournent autour de l'axe du poignet sans toucher le support du servo de rotation."""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'poignet'))
    import generer_poignet as P
    xp = X_MUR - EP - EP_ADAPT - COL_L
    vers = lambda m: m.translate((-xp + P.X_PAL, -M.y_axe, -Z_AXE_POIGNET))
    fixe = P.SUPPORT + P.BARRE + P.SERVO; tourne = vers(adapt) + vers(cadre)
    pire = max((fixe ^ tourne.rotate((a, 0, 0))).volume() for a in range(-180, 181, 15))
    assert pire < 0.01, f'la main touche le support du poignet en tournant ({pire:.1f} mm³)'
    assert (adapt ^ cadre).volume() < 0.01, 'l\'adaptateur ne rentre pas entre les joues'
    return {'face du palonnier → axe des doigts (mm)': round(-xp, 1), 'vis': '4 × M3 de 5,3 (fournies) sur le palonnier, 4 × M3 × 8 dans les joues',
            'prise dans le palonnier (mm)': round(5.3 - SOUS_TETE, 1)}

if __name__ == '__main__':
    r = {'etat': 'PROTOTYPE, aucune validation physique'}
    main = Main(Y_MAIN, [0, 1, 0, 1]); essai = Main([Y_MAIN[0]], [0], poignet=False)
    r['main'], cadre, bloc, capot = main.verifier('main')
    adapt = main.adaptateur(); assert len(adapt.decompose()) == 1
    r['poignet'] = verifier_poignet(main, cadre, adapt)
    r['essai_un_doigt'], e_cadre, e_bloc, e_capot = essai.verifier('essai')
    masse = lambda v, plein=0.45: round(v / 1000 * 1.27 * plein)          # PETG, coques + remplissage léger : ≈ 45 % du plein (estimation)
    r['masse_estimee_g'] = {'plastique de la paume': masse(cadre.volume() + bloc.volume() + capot.volume() + adapt.volume()), '4 doigts (3 phalanges chacun)': masse(4 * sum(p.volume() for p in D.PHALANGES)),
                            '4 poulies': masse(4 * B.POULIE.volume(), 0.8), '4 servos (6 g mesurés par Nicolas)': 24}
    r['masse_estimee_g']['total sans le pouce ni la visserie'] = sum(r['masse_estimee_g'].values())
    dos = lambda m: m.rotate((180, 0, 0))                                 # le dos sur le plateau
    poses = {'main_cadre': dos(cadre), 'main_bloc_doigts': bloc, 'main_capot': dos(capot), 'main_adaptateur_poignet': adapt.rotate((0, 90, 0)),
             'essai_cadre': dos(e_cadre), 'essai_bloc_doigt': e_bloc, 'essai_capot': dos(e_capot)}
    r['stl'] = []
    for nom, m in poses.items():
        t = mesh(m); t.apply_translation(-t.bounds[0]); assert t.is_watertight, nom
        t.export(OUT / f'{nom}.stl'); r['stl'].append(f'{nom}.stl ({t.extents[0]:.0f} × {t.extents[1]:.0f} × {t.extents[2]:.0f} mm)')
    json.dump(r, open(OUT / 'verification_paume.json', 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(r, ensure_ascii=False, indent=1))
