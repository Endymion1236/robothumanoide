"""Doigt d'essai pour la future main de Câlin (mécanisme « deux fils », décision du 18/11/2026). Prototype : rien n'est imprimé.

Ce doigt s'essaie À LA MAIN, sans servo : on tire sur le fil du dessous pour le fermer, sur celui du dessus pour l'ouvrir.
Il sert à valider les charnières, les butées et le passage des fils AVANT de dessiner la poulie et le support du petit servo
(qui ne sont pas dessinés : le servo n'est pas encore reçu ni mesuré).

4 pièces : une base (vissée sur une planchette par 2 vis M3) et 3 phalanges. Chaque charnière est une languette prise dans
une fourche ; l'axe est un morceau de FILAMENT de 1,75 mm (serré dans la fourche, libre dans la languette).
Butées : doigt tendu (0°) et doigt plié. Deux canaux de fil traversent tout le doigt, à 3,6 mm de part et d'autre des axes.
Repère d'une phalange : X le long du doigt, Y = axe des charnières, Z vers le dos de la main.
Lancer : python generer_doigt.py → sortie/doigt_*.stl, sortie/verification_doigt.json"""
import json, math
from pathlib import Path
import numpy as np, manifold3d as mf, trimesh as tm

OUT = Path(__file__).resolve().parent / 'sortie'; OUT.mkdir(exist_ok=True)
LARGEUR, HAUTEUR = 14.0, 14.0; R = HAUTEUR / 2
LONGUEURS = [30.0, 22.0, 18.0]            # 3 phalanges, d'axe en axe (la dernière : de son axe au bout)
L_BASE = 32.0                             # base : du bord arrière à l'axe de la première charnière
EP_LANGUETTE, JEU = 5.0, 0.25             # languette de 5 mm dans une fente de 5,5
D_AXE_SERRE, D_AXE_LIBRE = 2.15, 2.5      # filament de 1,75. Les trous imprimés sortent plus petits que dessinés : à 1,9 et 2,3 le
                                          # filament n'entrait presque pas (essai de Nicolas, 22/11/2026). L'axe est retenu en écrasant ses deux bouts à chaud.
BAISSE = 2.0                              # la languette est plus basse de 2 mm côté dos : un pont de la fourche vient buter dessus (doigt tendu)
Z_FIL, D_FIL = 3.6, 1.6                   # canaux des fils : à 3,6 mm au-dessus et au-dessous des axes
# Version À ÉLASTIQUE (07/12/2026, demande de Nicolas) : le canal du HAUT porte un élastique de mercerie de 1,5 mm au lieu d'une
# tresse de 0,28. Essai du 1 mm dans le canal de 1,6 : trop de frottement, la dernière phalange ne se redressait pas et l'élastique
# s'effilochait sur les arêtes. Ici : canal du haut de 2,6 dessiné (un trou imprimé sort plus petit ; une fente passée à la main
# doit faire 2,5 au moins), gorge du dos de la languette élargie à 2,6, bouches du canal du haut évasées en cône (plus d'arête
# vive), puits du bout de 3,4. Le canal du BAS (fil de pêche) ne change pas.
D_HAUT = 2.6                              # canal du haut (élastique de 1,5)
L_GORGE_HAUT = 2.6                        # gorge du dos de la languette, où passe l'élastique
EVASE, EVASE_L = 1.6, 1.2                 # bouche évasée : diamètre + 1,6 mm à l'entrée, sur 1,2 mm de long
D_PUITS = 3.4
SUFFIXE = '_elastique15'
# Version du 08/12/2026 (choix « C » de Nicolas). Essai réel : la phalange COLLÉE AU SOCLE ne se redressait pas avec un élastique de
# 1 mm, elle se redresse avec deux brins bien tendus → c'est la force qui manque à cette articulation, qui porte tout le doigt ;
# et le nœud se relâchait pendant qu'il le faisait. Deux ajouts, sur la BASE et la PHALANGE 1 seulement :
#  1. un SERRE-ÉLASTIQUE à vis derrière la base : l'élastique passe sous une rondelle et une vis M3 (insert) ; on tire, on serre ;
#  2. un PASSAGE HAUT à la première articulation : l'élastique court dans une rainure sur le DESSUS de la base, passe PAR-DESSUS
#     le pont de butée, et plonge dans le canal de la phalange 1 par une tranchée ouverte sur son dos. Doigt tendu, il tire à
#     ≈ 8 mm de l'axe au lieu de 3,6. Le canal du haut de la base reste là : le passage bas (sous le pont) est toujours possible.
NOMS = {'doigt_base': 'doigt_base_serre_elastique', 'doigt_phalange_1': 'doigt_phalange_1_tranchee',
        'doigt_phalange_2': 'doigt_phalange_2_gorge_profonde', 'doigt_phalange_3': 'doigt_phalange_3_gorge_profonde'}   # les autres gardent SUFFIXE
BLOC_L, BLOC_Y1, Z_BLOC = 9.0, 10.0, 2.0  # talon derrière la base : 9 mm de long, élargi d'un côté jusqu'à y = +10, dessus à z = +2 (sous la sortie du canal du haut)
X_VIS, Y_VIS = -L_BASE - BLOC_L / 2, 5.0  # vis M3 du serre-élastique : à côté du plan des fils (le fil du bas passe au milieu, dessous)
INSERT_D, INSERT_P = 4.0, 7.5             # insert M3 de Nicolas (5,7 × Ø 4,6) ; trou de 7,5 : une M3 × 8 n'y touche pas le fond
D_RONDELLE = 7.0                          # rondelle M3 (DIN 125), déjà utilisée sur la pince V3
RAINURE_P = 1.0                           # rainure de guidage sur le dessus de la base
X_TRANCHEE, L_TRANCHEE = 14.0, 3.2        # phalange 1 : tranchée ouverte sur le dos jusqu'à 14 mm de son axe, 3,2 de large (elle s'imprime en pont)
PLI_MAX = 85.0                            # angle de pliage visé à chaque charnière

def box(x0, y0, z0, x1, y1, z1): return mf.Manifold.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))
def cyl_y(x, z, y0, y1, d, n=48): return mf.Manifold.cylinder(y1 - y0, d / 2, d / 2, n).rotate((-90, 0, 0)).translate((x, y0, z))
def cyl_x(x0, x1, y, z, d, n=24): return mf.Manifold.cylinder(x1 - x0, d / 2, d / 2, n).rotate((0, 90, 0)).translate((x0, y, z))
def cyl_z(x, y, z0, z1, d, n=24): return mf.Manifold.cylinder(z1 - z0, d / 2, d / 2, n).translate((x, y, z0))
def evase(x_bouche, sens, z, d):
    """Cône qui adoucit la bouche d'un canal le long de X : large (d + EVASE) à x_bouche, d à EVASE_L mm à l'intérieur ;
    sens = +1 si le canal part vers +X depuis la bouche."""
    c = mf.Manifold.cylinder(EVASE_L + 0.3, (d + EVASE) / 2 + 0.15, d / 2 - 0.05, 32).rotate((0, 90, 0))   # large en x = 0, vers +X
    if sens < 0: c = c.rotate((0, 0, 180))
    return c.translate((x_bouche - sens * 0.3, 0, z))
def mesh(m):
    g = m.to_mesh(); return tm.Trimesh(vertices=np.asarray(g.vert_properties)[:, :3], faces=np.asarray(g.tri_verts), process=True)
def plier(m, angle, x_axe): return m.translate((-x_axe, 0, 0)).rotate((0, angle, 0)).translate((x_axe, 0, 0))   # angle > 0 : le doigt se ferme (vers −Z)

R_L = R - BAISSE                          # rayon de la languette autour de l'axe : elle tourne SOUS le pont de butée

# ---- Passage des fils dans la languette (refait le 29/11/2026 après le premier essai réel) ----
# Avant, chaque fil traversait la languette dans un tunnel droit. Pour le fil du BAS c'était faux : en pliant, l'entrée de ce tunnel
# remonte derrière l'axe, le bras de levier tombe à zéro vers 20° puis s'inverse (−4,9 mm à 85°). Chez Nicolas : les phalanges ne
# pliaient qu'à 45° en tirant le fil (90° à la main), « la deuxième se redresse un petit peu », et le fil du haut, qui devait
# rendre 7,5 mm par charnière quand celui du bas n'en prenait que 2 à 5, retenait le doigt.
# Maintenant : le fil du bas saute en ligne droite de la bouche du canal de la phalange d'avant (7,6 mm derrière l'axe) à la bouche
# du canal de celle-ci, placée DEVANT l'axe (A_BAS) ; le fil du haut s'enroule sur le dos de la languette dans une gorge (R_GORGE).
# Ces deux cotes sont choisies pour que les deux fils bougent d'autant : 6,31 et 6,33 mm par charnière de 85°, écart de 0,14 mm au
# plus sur toute la course ; bras de levier du fil du bas : 3,1 à 4,7 mm, toujours dans le bon sens.
A_BAS = 3.0                               # bouche du canal du bas : 3 mm DEVANT l'axe
R_GORGE = 4.2                             # fond de la gorge du fil du haut, autour de l'axe
# 10/12/2026, essai de Nicolas : la dernière phalange « reste pliée », un petit coup vers le haut la débloque. Pliée, l'élastique
# enroulé sur cette gorge passe SOUS le pont de butée de la fourche (dessous à R_L + 0,15 = 5,15) : 0,95 mm de place pour un
# élastique de 1 mm, rien pour le 1,5 mm. Aux charnières 2 et 3 la gorge est donc creusée jusqu'à 3,0 mm de l'axe.
R_GORGE_PROFONDE = 3.0                    # fond de la gorge des phalanges 2 et 3 (élastique sous le pont)
D_ELASTIQUE_MAX, JEU_SOUS_PONT = 1.5, 0.4 # le plus gros élastique de Nicolas, et la place libre exigée au-dessus de lui sous le pont
L_GORGE, Z_DEGAGE = 1.8, 2.7              # largeur des gorges (fil de 0,28) ; sous l'axe, tout est dégagé en dessous de z = −2,7
def languette(r_gorge=R_GORGE):
    """Bout arrière d'une phalange : une languette arrondie autour de l'axe (x = 0), dont le dessus est plat et abaissé, avec dans
    le plan des fils (au milieu, 1,8 mm de large) le dégagement du fil du bas et la gorge du fil du haut."""
    e, g, gh = EP_LANGUETTE / 2, L_GORGE / 2, L_GORGE_HAUT / 2
    m = cyl_y(0, 0, -e, e, 2 * R_L, 64) + box(0, -e, -R, R + 1.0, e, R_L)
    m -= box(-R_L - 1.5, -g, -R - 1, A_BAS, g, -Z_DEGAGE)                                            # fil du bas : libre sous l'axe, jusqu'à sa bouche
    m -= box(A_BAS - 0.1, -g, -R - 1, A_BAS + 1.0, g, -Z_FIL - D_FIL / 2 + 0.2)                      # lèvre du bas de la bouche adoucie : doigt plié, le fil y arrive par-dessous
    m -= box(-R_L - 1.5, -gh, -Z_DEGAGE, -1.9, gh, R + 1) - cyl_y(0, 0, -e, e, 2 * r_gorge, 64)       # élastique : gorge sur le dos, derrière l'axe
    return m - cyl_y(0, 0, -e - 1, e + 1, D_AXE_LIBRE, 32)

def fourche(x):
    """Bout avant (axe en x) : deux oreilles, une fente pour la languette, et un petit pont côté dos, juste devant l'axe :
    doigt tendu, le dessus plat de la languette vient buter dessous."""
    e = EP_LANGUETTE / 2 + JEU
    m = box(x - R - 3, -LARGEUR / 2, -R, x, LARGEUR / 2, R) + cyl_y(x, 0, -LARGEUR / 2, LARGEUR / 2, 2 * R, 64)
    fente = cyl_y(x, 0, -e, e, 2 * (R_L + 0.6), 64) + box(x, -e, -R - 1, x + R + 2, e, R + 1)
    fente += box(x - R - 0.6, -e, -R - 1, x + 1, e, 0)                           # dégagement côté paume : la languette y descend quand le doigt plie
    fente -= box(x + 0.5, -e - 1, R_L + 0.15, x + 3.5, e + 1, R + 1)               # le pont de butée
    return m - fente - cyl_y(x, 0, -LARGEUR / 2 - 1, LARGEUR / 2 + 1, D_AXE_SERRE, 32)

def canaux(m, x0, x1, bas_depuis=None):
    """Les deux canaux des fils. bas_depuis : le canal du BAS ne commence qu'à cette abscisse (dans une phalange : A_BAS, devant
    l'axe ; le tunnel droit d'avant est supprimé)."""
    m -= cyl_x(x0 - 1, x1 + 1, 0, Z_FIL, D_HAUT, 32)
    return m - cyl_x((x0 if bas_depuis is None else bas_depuis) - 1, x1 + 1, 0, -Z_FIL, D_FIL)

X_GORGE = -math.sqrt(R_GORGE ** 2 - Z_FIL ** 2)          # où le canal du haut sort sur la gorge de la languette (−2,17)
X_FENTE = -math.sqrt((R_L + 0.6) ** 2 - Z_FIL ** 2)      # où il débouche dans la fente de la fourche, par rapport à l'axe (−4,29)
CHANFREIN = 0.6                           # arêtes cassées à 45° le long du chemin de l'élastique
def chanfreins_languette(m, corps0):
    """Arêtes vives sur le chemin de l'élastique, cassées à 45° (07/12/2026, demande de Nicolas : l'élastique s'effilochait) :
    bords du dessus de la gouttière, et bords de la gorge du dos là où ils rencontrent l'arrondi de la languette."""
    gh, c = L_GORGE_HAUT / 2, CHANFREIN
    for s in (1, -1):                                                            # gouttière : bords du dessus (z = R_L)
        tri = [(s * gh - s * 0.01, R_L - c), (s * gh - s * 0.01, R_L + 0.1), (s * (gh + c + 0.1), R_L + 0.1)]
        if s < 0: tri = tri[::-1]
        m -= _prisme_x(tri, X_GORGE - 0.5, corps0)
    # gorge : anneau en V autour de l'axe, au ras de l'arrondi de la languette, limité au dos derrière l'axe
    prof = [(R_L - c, -gh + 0.01), (R_L + 0.2, -gh + 0.01), (R_L + 0.2, -gh - c - 0.2)]
    anneau = None
    for sgn in (1, -1):
        p = [(x, sgn * y) for x, y in prof]
        if sgn < 0: p = p[::-1]
        a = mf.Manifold.revolve(mf.CrossSection.hull_points(p), 96).rotate((-90, 0, 0))
        anneau = a if anneau is None else anneau + a
    return m - (anneau ^ box(-R_L - 2, -3, -Z_DEGAGE, -1.9, 3, R + 1))

def _prisme_x(tri_yz, x0, x1):
    """Prisme de section triangulaire (points (y, z)) le long de X, de x0 à x1."""
    pts = [(x, y, z) for x in (x0, x1) for (y, z) in tri_yz]
    return mf.Manifold.hull_points(pts)

def gouttiere(m, corps0):
    """Sur la languette (dessus abaissé à R_L = 5), le canal de 2,6 ne laisserait que 0,1 mm de plastique au-dessus : on l'ouvre en
    gouttière jusqu'au corps de la phalange, et sa bouche dans le corps est évasée."""
    m -= box(X_GORGE - 0.5, -D_HAUT / 2, Z_FIL, corps0, D_HAUT / 2, R + 1)
    return m - evase(corps0, 1, Z_FIL, D_HAUT)

def bouches(m, x_entree=None, x_fourche=None):
    """Évase les bouches du canal du haut : à l'entrée côté languette (ou au dos de la base) et à la sortie dans la fente."""
    if x_entree is not None: m -= evase(x_entree, 1, Z_FIL, D_HAUT)
    if x_fourche is not None: m -= evase(x_fourche, -1, Z_FIL, D_HAUT)
    return m

def phalange(L, dernier=False, tranchee=False, r_gorge=R_GORGE):
    corps0, corps1 = R + 1.0, (L - R * 0.6 if dernier else L - R - 3)
    m = languette(r_gorge) + box(corps0, -LARGEUR / 2, -R, corps1, LARGEUR / 2, R)
    m = chanfreins_languette(gouttiere(m, corps0), corps0)
    if tranchee:                                # passage haut : le dos du corps est ouvert jusqu'au canal, de la languette à X_TRANCHEE
        t, c = L_TRANCHEE / 2, CHANFREIN
        m -= box(corps0 - 0.5, -t, Z_FIL - D_HAUT / 2, X_TRANCHEE, t, R + 1)
        m -= evase(X_TRANCHEE, 1, Z_FIL, D_HAUT + 0.6)   # bouche du canal au bout de la tranchée, en cône : l'élastique y plonge sans arête vive
        for sg in (1, -1):                      # bords du dessus cassés à 45°
            tri = [(sg * t - sg * 0.01, R - c), (sg * t - sg * 0.01, R + 0.1), (sg * (t + c + 0.1), R + 0.1)]
            m -= _prisme_x(tri if sg > 0 else tri[::-1], corps0 - 0.5, X_TRANCHEE + 1.0)
    if dernier:
        m += cyl_y(L - R * 0.6, 0, -LARGEUR / 2, LARGEUR / 2, 2 * R, 64) ^ box(corps1, -LARGEUR / 2, -R, L + R, LARGEUR / 2, R)   # bout arrondi
        m = canaux(m, -R - 1, L - 9.0, bas_depuis=A_BAS + 1)
        m -= cyl_z(L - 9.0, 0, -R - 1, R + 1, D_PUITS, 32)                          # puits vertical : le fil et l'élastique s'y rejoignent et s'y nouent
        m -= evase(L - 9.0 - D_PUITS / 2, -1, Z_FIL, D_HAUT)                         # bouche du canal du haut dans le puits, adoucie
        m -= mf.Manifold.cylinder(1.2, D_PUITS / 2, D_PUITS / 2 + 1.0, 32).translate((L - 9.0, 0, R - 1.2))   # bord du puits au dos, adouci
        m = bouches(m, x_entree=X_GORGE)
    else:
        m = canaux(m + fourche(L), -R - 1, L + R + 2, bas_depuis=A_BAS + 1)
        m = bouches(m, x_entree=X_GORGE, x_fourche=L + X_FENTE)
    return m

X_RAINURE1 = -(R_L + 0.6) + 0.01           # la rainure du dessus débouche dans la fente de la fourche
def base():
    m = box(-L_BASE, -LARGEUR / 2, -R, -R - 3, LARGEUR / 2, R) + fourche(0.0)
    m += box(-L_BASE, -LARGEUR / 2 - 9, -R, -L_BASE + 12, LARGEUR / 2 + 9, -R + 4)   # deux pattes pour visser la base sur une planchette
    for s in (1, -1): m -= cyl_z(-L_BASE + 6, s * (LARGEUR / 2 + 4.5), -R - 1, -R + 5, 3.4)
    m += box(-L_BASE - BLOC_L, -LARGEUR / 2, -R, -L_BASE + 0.01, BLOC_Y1, Z_BLOC)     # talon du serre-élastique
    m -= cyl_z(X_VIS, Y_VIS, Z_BLOC - INSERT_P, Z_BLOC + 0.1, INSERT_D, 32)           # insert M3, par le dessus
    m = bouches(canaux(m, -L_BASE - BLOC_L - 1, R + 2), x_entree=-L_BASE, x_fourche=X_FENTE)   # le canal du BAS traverse le talon ; celui du haut passe au-dessus
    g, c = D_HAUT / 2, CHANFREIN
    m -= box(-L_BASE - 1, -g, R - RAINURE_P, X_RAINURE1, g, R + 1)                    # rainure de guidage du passage haut
    for sg in (1, -1):
        tri = [(sg * g - sg * 0.01, R - c), (sg * g - sg * 0.01, R + 0.1), (sg * (g + c + 0.1), R + 0.1)]
        m -= _prisme_x(tri if sg > 0 else tri[::-1], -L_BASE - 1, X_RAINURE1)
    m -= mf.Manifold.hull_points([(-L_BASE - 0.1, y, z) for y in (-g, g) for z in (R - RAINURE_P - 2.5, R + 1)] +
                                 [(-L_BASE + 2.5, y, z) for y in (-g, g) for z in (R - RAINURE_P, R + 1)])   # entrée de la rainure adoucie, côté talon
    return m

# phalange 1 : son élastique passe PAR-DESSUS le pont de la base (tranchée), sa gorge ne sert pas et ne change pas
BASE, PHALANGES = base(), [phalange(L, k == 2, tranchee=(k == 0), r_gorge=(R_GORGE if k == 0 else R_GORGE_PROFONDE)) for k, L in enumerate(LONGUEURS)]
def doigt(angles):
    """Les 4 pièces en place pour 3 angles de pliage (degrés). Renvoie la liste des pièces."""
    pieces, m_tr = [BASE], []
    x = 0.0
    out = [BASE]
    # on place de la base vers le bout : chaque phalange est tournée autour de son propre axe, puis emportée par les précédentes
    transf = []
    for k, ph in enumerate(PHALANGES):
        p = ph.rotate((0, angles[k], 0))
        for (a, L) in reversed(transf): p = p.translate((L, 0, 0)).rotate((0, a, 0))
        out.append(p); transf.append((angles[k], LONGUEURS[k]))
    return out

if __name__ == '__main__':
    r = {'etat': 'PROTOTYPE, rien n\'est imprimé'}
    # course de chaque charnière : on cherche les deux butées par le calcul (première position où les pièces se touchent)
    courses = []
    for k, ph in enumerate(PHALANGES):
        avant = BASE if k == 0 else PHALANGES[k - 1].translate((-LONGUEURS[k - 1], 0, 0))
        libre = lambda a: (ph.rotate((0, a, 0)) ^ avant).volume() < 0.05
        assert libre(5.0), f'charnière {k + 1} : coincée dès le départ'
        plie = next((a - 1 for a in range(5, 131) if not libre(a)), 130); tendu = next((a + 1 for a in range(5, -41, -1) if not libre(a)), -40)
        courses.append((tendu, plie))
        assert tendu >= -3, f'charnière {k + 1} : le doigt se retourne de {-tendu}° avant de buter'
        assert plie >= PLI_MAX - 5, f'charnière {k + 1} : ne plie que de {plie}°'
    r['courses_des_charnieres_deg'] = [{'butée doigt tendu': t, 'butée doigt plié': p} for t, p in courses]
    plis = [min(p, PLI_MAX) for _, p in courses]
    pcs = doigt(plis)
    for i in range(len(pcs)):
        for j in range(i + 2, len(pcs)): assert (pcs[i] ^ pcs[j]).volume() < 0.05, f'doigt plié : les pièces {i} et {j} se touchent'
    r['doigt_plie'] = f'plié de {plis} : aucune pièce ne touche une pièce non voisine'
    # Fil du bas : corde droite de la bouche du canal d'avant (7,6 mm derrière l'axe) à celle du canal suivant (A_BAS devant l'axe).
    # Le rapport donnait encore l'ancien calcul (16 mm, levier constant de 3,6 mm), faux depuis la correction du 29/11/2026.
    def corde(th):
        t = math.radians(-th); x, z = A_BAS, -Z_FIL
        return math.hypot(-7.6 - (x * math.cos(t) - z * math.sin(t)), -Z_FIL - (x * math.sin(t) + z * math.cos(t)))
    leviers = [(corde(a_) - corde(a_ + 1)) / math.radians(1) for a_ in range(0, int(max(plis)))]
    r['fil_a_tirer_mm'] = {'pour plier à fond (fil du bas)': round(sum(corde(0) - corde(p_) for p_ in plis), 1),
                           'bras de levier du fil du bas, de tendu à plié (mm)': [round(min(leviers), 1), round(max(leviers), 1)]}
    r['longueur_du_doigt_mm'] = sum(LONGUEURS) + R * 0.4
    r['masse_g'] = round(sum(m.volume() for m in [BASE] + PHALANGES) * 1.25e-3, 1)
    r['il_faut'] = ['3 morceaux de filament de 1,75 mm, de 14 mm de long (les axes)', 'du fil de pêche tressé (canal du bas)', 'de l\'élastique de 1,5 mm (ou deux brins de 1 mm)', '2 vis à bois ou M3 pour fixer la base sur une planchette', '1 insert M3 (5,7 × Ø 4,6), 1 vis M3 × 8, 1 rondelle M3 : le serre-élastique']
    # parois autour du canal du haut agrandi : jusqu'au dessus de la pièce et jusqu'au trou de l'axe
    r['parois_canal_du_haut_mm'] = {'vers le dos': round(R - Z_FIL - D_HAUT / 2, 2), 'vers le trou d\'axe': round(Z_FIL - D_HAUT / 2 - D_AXE_LIBRE / 2, 2),
                                    'gorge de la languette, de chaque côté': round((EP_LANGUETTE - L_GORGE_HAUT) / 2, 2)}
    assert min(r['parois_canal_du_haut_mm'].values()) >= 1.0, r['parois_canal_du_haut_mm']
    # ---- Serre-élastique et passage haut (08/12/2026) ----
    r['serre_elastique_parois_mm'] = {'insert → bord du talon (côté large)': round(BLOC_Y1 - Y_VIS - INSERT_D / 2, 2), 'insert → canal du fil du bas': round(Y_VIS - INSERT_D / 2 - D_FIL / 2, 2),
                                      'insert → bouts du talon': round(BLOC_L / 2 - INSERT_D / 2, 2), 'fond du trou d\'insert': round(Z_BLOC - INSERT_P + R, 2),
                                      'rondelle → plan du fil du bas': round(Y_VIS - D_RONDELLE / 2, 2), 'rainure du dessus → canal du haut': round(R - RAINURE_P - Z_FIL - D_HAUT / 2, 2)}
    assert min(r['serre_elastique_parois_mm'].values()) >= 1.0, r['serre_elastique_parois_mm']
    assert Z_BLOC < Z_FIL - D_HAUT / 2, 'le talon bouche la sortie du canal du haut'
    # Passage haut : l'élastique (Ø 1,5) va du dessus du pont de la base au bout de la tranchée de la phalange 1.
    re_ = 0.75; pont = np.array([3.5, R + re_])                      # coin avant du dessus du pont, élastique posé dessus
    def bout_tranchee(a):                                            # point où l'élastique entre dans le canal de la phalange 1, pliée de a°
        t = math.radians(a); x, z = X_TRANCHEE, Z_FIL + D_HAUT / 2 - re_
        return np.array([x * math.cos(t) + z * math.sin(t), -x * math.sin(t) + z * math.cos(t)])
    def levier(a):
        q = bout_tranchee(a); d = q - pont
        return abs(pont[0] * d[1] - pont[1] * d[0]) / np.linalg.norm(d)
    haut = {}
    for a in (0, 20, 45, 70, 85):
        q = bout_tranchee(a); d = q - pont; L_ = float(np.linalg.norm(d))
        corde_ = mf.Manifold.cylinder(L_ - 1.5, 0.5, 0.5, 16).translate((0, 0, 0.75)).rotate((0, 90 - math.degrees(math.atan2(d[1], d[0])), 0)).translate((pont[0], 0, pont[1]))
        gene = (corde_ ^ PHALANGES[0].rotate((0, a, 0))).volume() + (corde_ ^ BASE).volume()
        haut[f'{a}°'] = {'bras de levier (mm)': round(float(levier(a)), 1), 'longueur pont → tranchée (mm)': round(L_, 1), 'élastique dans la matière (mm3)': round(gene, 2)}
    r['passage_haut_premiere_articulation'] = haut
    r['passage_haut_resume'] = {'levier doigt tendu (mm)': haut['0°']['bras de levier (mm)'], 'levier du passage bas (mm)': Z_FIL,
                                'allongement de l\'élastique à cette articulation (mm)': round(haut['85°']['longueur pont → tranchée (mm)'] - haut['0°']['longueur pont → tranchée (mm)'], 1)}
    assert haut['0°']['bras de levier (mm)'] >= 1.8 * Z_FIL, 'le passage haut ne double pas le bras de levier doigt tendu'
    # ---- Place de l'élastique SOUS le pont de butée, charnières 2 et 3 (10/12/2026) ----
    # Coupe de la phalange dans le plan des fils (y = 0). Tout point de sa surface qui passe sous le pont pendant le pliage peut
    # porter l'élastique : il faut au-dessus de lui le plus gros élastique + JEU_SOUS_PONT. (La phalange 1 passe par-dessus le pont.)
    Z_PONT = R_L + 0.15
    def place_sous_pont(ph, plie):
        coupe = ph.rotate((-90, 0, 0)).slice(0.0).to_polygons()         # tourné autour de x : la coupe y = 0 devient un contour (x, z)
        pts = []
        for poly in coupe:
            q = np.asarray(poly, float); q = np.vstack([q, q[:1]])
            for a_, b_ in zip(q[:-1], q[1:]):
                n_ = max(2, int(np.linalg.norm(b_ - a_) / 0.05))
                pts.append(a_ + (b_ - a_) * np.linspace(0, 1, n_, endpoint=False)[:, None])
        pts = np.vstack(pts); pts = pts[np.hypot(pts[:, 0], pts[:, 1]) < 6.5]      # autour de l'axe seulement
        pire = (9.0, None)
        for a in np.arange(0.0, plie + 0.01, 1.0):
            t = math.radians(a); x = pts[:, 0] * math.cos(t) + pts[:, 1] * math.sin(t); z = -pts[:, 0] * math.sin(t) + pts[:, 1] * math.cos(t)
            sous = (x >= 0.5) & (x <= 3.5) & (z > 0) & (z < Z_PONT)
            if sous.any() and Z_PONT - z[sous].max() < pire[0]: pire = (float(Z_PONT - z[sous].max()), float(a))
        return pire
    r['place_de_l_elastique_sous_le_pont_mm'] = {}
    for k in (1, 2):
        place, angle = place_sous_pont(PHALANGES[k], plis[k])
        ancienne, _ = place_sous_pont(phalange(LONGUEURS[k], k == 2), plis[k])
        r['place_de_l_elastique_sous_le_pont_mm'][f'charnière {k + 1}'] = {'place au plus juste': round(place, 2), 'à (°)': angle, 'avec l\'ancienne gorge de 4,2': round(ancienne, 2),
            'reste au-dessus d\'un élastique de 1,5': round(place - 1.5, 2), 'reste au-dessus d\'un élastique de 1': round(place - 1.0, 2)}
        assert place >= D_ELASTIQUE_MAX + JEU_SOUS_PONT, f'charnière {k + 1} : {place:.2f} mm sous le pont à {angle}°, il en faut {D_ELASTIQUE_MAX + JEU_SOUS_PONT}'
        assert ancienne < 1.0 + JEU_SOUS_PONT, 'le contrôle ne retrouve pas le défaut vu par Nicolas le 10/12/2026'
    r['gorge_profonde'] = {'fond de la gorge → trou d\'axe (mm)': round(R_GORGE_PROFONDE - D_AXE_LIBRE / 2, 2),
                           'bras de levier du rappel, charnière pliée (mm, élastique de 1)': [round(R_GORGE + 0.5, 1), '→', round(R_GORGE_PROFONDE + 0.5, 1)]}
    assert R_GORGE_PROFONDE - D_AXE_LIBRE / 2 >= 1.5
    R_IMPR = [[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, LARGEUR / 2]]                 # couché sur le flanc : les trous des axes sont verticaux
    for nom, m in [('doigt_base', BASE)] + [(f'doigt_phalange_{k + 1}', p) for k, p in enumerate(PHALANGES)]:
        assert len(m.decompose()) == 1, f'{nom} en plusieurs morceaux'
        pose = m.transform(R_IMPR) if nom != 'doigt_base' else m.translate((0, 0, R))
        fichier = (NOMS[nom] if nom in NOMS else nom + SUFFIXE) + '.stl'
        mesh(pose).export(OUT / fichier); r.setdefault('stl', []).append(fichier)
    json.dump(r, open(OUT / 'verification_doigt.json', 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(r, ensure_ascii=False, indent=1))
