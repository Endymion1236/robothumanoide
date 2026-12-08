"""Grande pince À ENGRENAGES du bras 2 (V5, 06/12/2026). PROTOTYPE : rien d'imprimé.

Demande de Nicolas : une grande pince à engrenages pour le bras 2, « dans le même esprit que la pince échecs », pour la
comparer à la pince V4 du bras 1 (une mâchoire fixe, une mobile). Ici les DEUX mâchoires bougent : l'objet reste au
milieu, sur l'axe du bras.

Ce qui est repris de la pince « échecs » :
  - les deux engrenages sont pris ENTRE le servo / la base en dessous et une PLAQUE DU DESSUS : ils ne peuvent ni monter,
    ni descendre, ni pencher ;
  - chaque axe est tenu DES DEUX CÔTÉS : A par le servo dessous et un roulement 623 dans la plaque du dessus ; B par DEUX
    roulements 623 logés dans l'engrenage, sur une vis M3 fixe qui va du poteau de la base à la plaque du dessus ;
  - PLUS DE BRAS LIBRES : chaque doigt est d'une seule pièce avec son engrenage (les doigts pivotent, ils ne restent pas
    parallèles : les mâchoires creusées en arc rattrapent l'inclinaison) ;
  - grosses dents : module 2, 15 dents.

Ce qui est repris de la pince V3 / V4 (déjà dans `poignet_base_pince`, prévue pour le bras 2) : la BASE du poignet, la BRIDE,
le servo debout et sa place, les poteaux (ceux des anciens bras libres portent maintenant la plaque du dessus), la forme des
mâchoires (arc de rayon 45, 40 mm de long, bas à −20) et leur milieu au même endroit que la V4 : le programme du bras garde
sa géométrie, seule la mâchoire fixe disparaît (MACHOIRE_FIXE = 0).

Repère = celui de `generer_pince.py` (V3) : servo debout, axe du palonnier en (AX, AY), Z vers le haut.
Lancer : python generer_pince_v5.py → sortie/pince_v5_*.stl, sortie/verification_pince_v5.json, sortie/apercu_pince_v5.png"""
import sys, os, math, json
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI); sys.path.insert(0, os.path.join(ICI, '..', 'poignet'))
from pathlib import Path
import numpy as np, manifold3d as mf
import generer_pince as G
from generer_pince import box, cyl, extruder, AX, AY, Z0, CERCLE_TROUS, M3, M2_5, PAD_LONG, PAD_EP, PAD_BAS, PAD_R, P_LIBRE
import generer_poignet as P

OUT = Path(ICI) / 'sortie'; OUT.mkdir(exist_ok=True)
def tourner_z(m, cx, cy, deg): return m.translate((-cx, -cy, 0)).rotate((0, 0, deg)).translate((cx, cy, 0))
def mesh(m): return G.mesh(m)
def gap(a, b, cherche=5.0):
    if (a ^ b).volume() > 1e-3: return -1.0
    return a.min_gap(b, cherche)

# ---------------- Visserie et pièces du commerce ----------------
ROUL_D, ROUL_EP = 10.1, 4.0        # roulement 623 (10 × 3 × 4, confirmé par Nicolas le 05/12/2026), logement serré de 0,1
BAGUE_INT = 2.6                    # rayon du bossage qui n'appuie que sur la bague intérieure
TROU_LEVRE = 6.5                   # lèvre au-dessus d'un roulement : la tête de vis (5,5) n'appuie que sur la bague intérieure
INSERT_D, INSERT_P = 4.0, 6.5      # inserts M3 de Nicolas (5,7 × Ø 4,6)
# Engrenage A sur le palonnier du servo de la pince : les trous du palonnier du STS3215 sont filetés en M3 (Nicolas, 07/12/2026,
# en voulant y visser les M2,5 × 8 : « les pas de vis des servos, c'est du 3 »). Vis M3 × 8 : 5,5 mm de plastique sous la tête,
# 2,5 mm dans le palonnier, comme prévu pour les M2,5. Trou de passage 3,4, logement de tête Ø 6,4 (tête cylindrique Ø 5,5).
D_VIS_A, TETE_VIS_A, VIS_A = 3.4, 6.4, 8.0
EP_RONDELLE = 0.5                  # rondelle M3 sur le poteau de B (comme en V3)

# ---------------- Engrenages ----------------
MOD, DENTS = 2.0, 15
RP = MOD * DENTS / 2               # 15 = AY : l'entraxe (30) est imposé par la base existante
RA = RP + MOD
assert abs(RP - AY) < 1e-9
EP = 10.0
ZG0, ZG1 = Z0, Z0 + EP             # engrenages de 34,1 à 44,1 ; patin de A de 33,1 à 34,1 sur le palonnier
GAP = 0.5
ZH0 = ZG1 + GAP                    # dessous de la plaque du dessus = dessus des poteaux des anciens bras libres (44,6)
ZH1 = ZH0 + 5.0
assert abs(ZH0 - (G.Z_LIBRE - G.EP_RONDELLE)) < 1e-6, 'la plaque du dessus doit poser sur les poteaux des anciens bras libres'
A_C, B_C = (AX, AY), (AX, -AY)

# ---------------- Doigts et mâchoires ----------------
W0 = 72.0                          # à φ = 0 les mâchoires sont parallèles et serrent un objet de 72 mm (comme la V4)
XM0 = 97.0                         # avant de la mâchoire... arrière de la mâchoire (comme la V3/V4) : milieu à 117
XM_MIL = XM0 + PAD_LONG / 2
PAD_FLECHE = PAD_R - math.sqrt(PAD_R ** 2 - (PAD_LONG / 2) ** 2)
VIS_U = 14.0                       # 2 vis M3 par mâchoire, à 14 mm de part et d'autre de son milieu
LARG_DOIGT = 12.0

def _yi(s): return s * W0 / 2      # face de serrage au creux de l'arc, à φ = 0

def profil_machoire(s, z0, z1):
    """Le « dessus couvert » du DOIGT, au-dessus de la mâchoire, tel qu'il est imprimé (07/12/2026) : face plate vers l'objet
    (à W0/2 − 4,7), creux dans le dos. Jusqu'au 08/12/2026 la mâchoire prenait cette forme par erreur (cylindre du mauvais côté :
    + s au lieu de − s) ; elle prend maintenant profil_serrage. Conséquence connue, voulue ou non au dessin du 06/12 : la barre du
    doigt et ce dessus avancent de 5 à 6 mm au-delà du creux des mâchoires → la V5 serre ce qui passe SOUS les doigts (54 mm de
    mâchoire) ; un objet plus haut, pris par le côté, touche les doigts avant les tapis (contrôle 4 bis)."""
    yi = _yi(s); y_bout = yi - s * PAD_FLECHE
    y0, y1 = (y_bout, yi + PAD_EP) if s > 0 else (yi - PAD_EP, y_bout)
    return box(XM0, y0, z0, XM0 + PAD_LONG, y1, z1) - cyl(XM_MIL, yi + s * PAD_R, z0 - 1, z1 + 1, 2 * PAD_R, 192)

DOS_MACHOIRE = PAD_EP + 2.0        # dos de la mâchoire au ras du dos de la barre du doigt (les trous déjà imprimés des doigts y tombent)
def profil_serrage(s, z0, z1):
    """La mâchoire vue de dessus, comme la V3 / V4 : creusée en arc de rayon 45 CÔTÉ OBJET (creux à W0/2, bouts 4,7 mm plus
    près de l'objet), dos plat."""
    yi = _yi(s); y_bout = yi - s * PAD_FLECHE; y_dos = yi + s * DOS_MACHOIRE
    y0, y1 = (y_bout, y_dos) if s > 0 else (y_dos, y_bout)
    return box(XM0, y0, z0, XM0 + PAD_LONG, y1, z1) - cyl(XM_MIL, yi - s * PAD_R, z0 - 1, z1 + 1, 2 * PAD_R, 192)

def vis_machoire(s):
    """Les 2 vis d'une mâchoire. NE PAS DÉPLACER : ce sont les trous des doigts tels qu'ils sont imprimés (06/12/2026)."""
    creux = PAD_R - math.sqrt(PAD_R ** 2 - VIS_U ** 2)
    return [(XM_MIL + u, _yi(s) + s * (PAD_EP + creux) / 2) for u in (-VIS_U, VIS_U)]

PAROI_INSERT = 1.8                 # mm de plastique au moins autour d'un insert
def machoire(s):
    """Mâchoire vissée SOUS le doigt par 2 M3 × 16 (inserts dans son dessus). S'imprime couchée sur le dos.
    Corrigée le 08/12/2026 (Nicolas : « pas de trou dans les mâchoires V5 ») : la première était dessinée à l'envers (creux dans
    le dos) et ses deux trous d'insert tombaient dans le vide. Fichier : pince_v5_machoire_inserts.stl."""
    plein = profil_serrage(s, PAD_BAS, ZG0); m = plein
    for x, y in vis_machoire(s):
        trou = cyl(x, y, ZG0 - INSERT_P, ZG0 + 0.1, INSERT_D, 48)
        assert abs((plein ^ trou).volume() - math.pi * (INSERT_D / 2) ** 2 * INSERT_P) < 2.0, 'un trou d\'insert de la mâchoire sort de la matière'
        assert ((plein ^ cyl(x, y, ZG0 - INSERT_P, ZG0, INSERT_D + 2 * PAROI_INSERT, 48)).volume()
                > 0.995 * math.pi * (INSERT_D / 2 + PAROI_INSERT) ** 2 * INSERT_P), f'moins de {PAROI_INSERT} mm de paroi autour d\'un insert de la mâchoire'
        m -= trou
    return m

def doigt(s):
    """Doigt d'une pièce avec son engrenage (s = +1 : A, −1 : B), dans le plan des engrenages, à φ = 0."""
    c = A_C if s > 0 else B_C
    yi = _yi(s); ydos = yi + s * PAD_EP
    pts = []
    for (x, y), r in (((c[0], c[1]), 9.0),):
        pts += [(x + r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 48, endpoint=False)]
    # barre du doigt : du moyeu jusqu'au-dessus de la mâchoire (enveloppe convexe du moyeu et du dessus de la mâchoire)
    pts += [(XM0, yi), (XM0 + PAD_LONG, yi), (XM0 + PAD_LONG, ydos + s * 2.0), (XM0, ydos + s * 2.0)]
    m = mf.Manifold.extrude(mf.CrossSection.hull_points(pts), EP).translate((0, 0, ZG0))
    m += profil_machoire(s, ZG0, ZG1)                      # dessus de la mâchoire couvert (forme d'origine : les doigts sont imprimés)
    for x, y in vis_machoire(s): m -= cyl(x, y, ZG0 - 0.1, ZG1 + 0.1, M3, 24)
    return m

def recess(c, z_face, sens):
    z0, z1 = (z_face - 0.6, z_face + 0.1) if sens > 0 else (z_face - 0.1, z_face + 0.6)
    return cyl(c[0], c[1], z0, z1, 12.0) - cyl(c[0], c[1], z0 - 1, z1 + 1, 2 * BAGUE_INT)

def engrenage_a():
    prof = G.profil_engrenage(dents=DENTS, module=MOD)
    m = extruder(prof, ZG0, ZG1).translate((A_C[0], A_C[1], 0)) + doigt(1)
    m += cyl(A_C[0], A_C[1], ZG0 - 1.0, ZG0, 18)                                   # patin sur le palonnier
    m -= recess(A_C, ZG1, 1)                                                       # seul l'intérieur du roulement du dessus appuie
    sous_tete = VIS_A - 2.5
    for k in range(4):                                                             # 4 vis M3 × 8 dans le palonnier du servo n° 14
        a = math.radians(45 + 90 * k); x, y = A_C[0] + CERCLE_TROUS / 2 * math.cos(a), A_C[1] + CERCLE_TROUS / 2 * math.sin(a)
        m -= cyl(x, y, ZG0 - 1.1, ZG1 + 0.1, D_VIS_A, 24); m -= cyl(x, y, ZG0 - 1.0 + sous_tete, ZG1 + 0.1, TETE_VIS_A, 32)
    m -= cyl(A_C[0], A_C[1], ZG0 - 1.1, ZG0 + 2.0, 7.0)                             # tête de la vis centrale du palonnier
    m -= cyl(A_C[0], A_C[1], ZG1 - INSERT_P, ZG1 + 0.1, INSERT_D, 32)               # insert de l'axe du dessus
    return m

# B : deux roulements dans l'engrenage. Celui du bas pose sur la rondelle du poteau, celui du haut dépasse de 0,5 et
# touche la plaque ; entre leurs bagues intérieures, une entretoise imprimée de 2,5 mm. La vis serre tout cela sur le
# poteau : l'axe ne bouge pas, l'engrenage tourne sur les bagues extérieures, tenu en hauteur par deux épaulements.
ZRB0 = ZG0                          # roulement du bas : 34,1 → 38,1
ZRH1 = ZH0                          # roulement du haut : 40,6 → 44,6 (dépasse de 0,5 au-dessus de l'engrenage)
ENTRETOISE = (ZRB0 + ROUL_EP, ZRH1 - ROUL_EP)
def engrenage_b():
    prof = [(x, -y) for x, y in reversed(G.profil_engrenage(dents=DENTS, module=MOD))]
    m = extruder(prof, ZG0, ZG1).rotate((0, 0, 180 / DENTS)).translate((B_C[0], B_C[1], 0)) + doigt(-1)
    m -= cyl(B_C[0], B_C[1], ZG0 - 0.1, ZRB0 + ROUL_EP, ROUL_D, 64)
    m -= cyl(B_C[0], B_C[1], ZRH1 - ROUL_EP, ZG1 + 0.1, ROUL_D, 64)
    m -= cyl(B_C[0], B_C[1], ZG0 - 0.1, ZG1 + 0.1, 7.0, 48)                         # entre les deux : l'entretoise passe sans toucher
    return m

def entretoise():
    return cyl(B_C[0], B_C[1], ENTRETOISE[0], ENTRETOISE[1], 5.0, 48) - cyl(B_C[0], B_C[1], ENTRETOISE[0] - 0.1, ENTRETOISE[1] + 0.1, M3, 24)

def plaque_haut():
    pts = []
    for (x, y), r in ((A_C, 9.0), (B_C, 9.0), (P_LIBRE[0], 7.0), (P_LIBRE[1], 7.0)):
        pts += [(x + r * math.cos(t), y + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 48, endpoint=False)]
    m = mf.Manifold.extrude(mf.CrossSection.hull_points(pts), ZH1 - ZH0).translate((0, 0, ZH0))
    m -= cyl(A_C[0], A_C[1], ZH0 - 0.1, ZG1 + ROUL_EP, ROUL_D, 64)                 # roulement de A, ouvert vers le bas (dépasse de 0,5)
    m -= cyl(A_C[0], A_C[1], ZH0 - 0.1, ZH1 + 0.1, TROU_LEVRE, 48)
    m -= cyl(B_C[0], B_C[1], ZH0 - 0.1, ZH1 + 0.1, M3, 24)                          # vis de B (tête sur la plaque)
    for x, y in P_LIBRE: m -= cyl(x, y, ZH0 - 0.1, ZH1 + 0.1, M3, 24)
    return m

def roulement(c, z0): return cyl(c[0], c[1], z0, z0 + ROUL_EP, 10.0) - cyl(c[0], c[1], z0 - 1, z0 + ROUL_EP + 1, 3.0)

BASE, BRIDE, SERVO = P.base_pince(), G.bride(), G.servo_ref()
BASE_V3 = G.base(manchon=False)                    # même base dans le repère de la pince (P.base_pince = elle + col, déplacée)
HAUT, ENG_A, ENG_B, ENTR = plaque_haut(), engrenage_a(), engrenage_b(), entretoise()
MACH = {1: machoire(1), -1: machoire(-1)}

def mobiles(phi):
    """A (+ sa mâchoire) tourne de +φ, B (+ sa mâchoire) de −φ ; φ > 0 ouvre."""
    a = tourner_z(ENG_A + MACH[1], *A_C, phi); b = tourner_z(ENG_B + MACH[-1], *B_C, -phi)
    return a, b

def face(phi):
    """Position du creux de la mâchoire A (x, y) et inclinaison (°) pour l'angle φ."""
    v = np.array([XM_MIL - A_C[0], W0 / 2 - A_C[1]]); a = math.radians(phi)
    return A_C[0] + v[0] * math.cos(a) - v[1] * math.sin(a), A_C[1] + v[0] * math.sin(a) + v[1] * math.cos(a)

def objet(d, h0=PAD_BAS + 2, h1=ZG0 - 3, dy=0.0): return cyl(XM_MIL, dy, h0, h1, d, 96)

def apercu(chemin):
    """Trois vues de dessus (plaque du haut en transparence retirée) : fermée sur un pion de 28, sur un gobelet de 70, ouverte."""
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection
    vues = [(-12.5, 28, 'serre un pion de 28 mm'), (3.0, 70, 'serre un gobelet de 70 mm'), (15.0, None, 'grande ouverte (110 mm)')]
    fig, axes = plt.subplots(1, 3, figsize=(18, 7))
    lum = np.array([0.3, -0.5, 0.8]); lum /= np.linalg.norm(lum)
    for ax, (phi, d, titre) in zip(axes, vues):
        a, b = mobiles(phi)
        objets = [(BASE_V3, '#c9c9c9'), (BRIDE, '#9a9a9a'), (G.servo_ref(), '#555555'), (a, '#e8a23a'), (b, '#3a8ee8')]
        if d: objets.append((objet(d), '#f4f4f4'))
        tris, cols, profs = [], [], []
        for m, c in objets:
            t = mesh(m); tri = t.vertices[t.faces]; n = t.face_normals; vis = n[:, 2] > 0
            rgb = np.array(matplotlib.colors.to_rgb(c)); g = (0.45 + 0.55 * np.clip(n[vis] @ lum, 0, 1))[:, None] * rgb
            tris.append(tri[vis][:, :, :2]); cols.append(g); profs.append(tri[vis][:, :, 2].mean(axis=1))
        tri, col, pr = np.concatenate(tris), np.concatenate(cols), np.concatenate(profs); o = np.argsort(pr)
        ax.add_collection(PolyCollection(tri[o], facecolors=np.clip(col[o], 0, 1), edgecolors='none'))
        pts = []
        for (x, y), rr in ((A_C, 9.0), (B_C, 9.0), (P_LIBRE[0], 7.0), (P_LIBRE[1], 7.0)):
            pts += [(x + rr * math.cos(t), y + rr * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 48)]
        h = mf.CrossSection.hull_points(pts).to_polygons()[0]
        ax.fill(h[:, 0], h[:, 1], facecolor='#9fd29f', alpha=0.35, edgecolor='#3c8c3c', lw=1.2, ls='--')
        ax.set_xlim(-12, 145); ax.set_ylim(-75, 75); ax.set_aspect('equal'); ax.set_title(titre); ax.set_xlabel('mm')
    fig.suptitle('Grande pince à engrenages V5 du bras 2 — PROTOTYPE, vue de dessus (vert pointillé : plaque du dessus ; orange : engrenage A + doigt ; bleu : B)', fontsize=12)
    fig.savefig(chemin, dpi=110, bbox_inches='tight'); plt.close(fig)

if __name__ == '__main__':
    r = {'etat': 'PROTOTYPE, rien d\'imprimé'}
    for nom, m in (('engrenage_a', ENG_A), ('engrenage_b', ENG_B), ('plaque_haut', HAUT), ('machoire', MACH[1]), ('entretoise', ENTR)):
        assert len(m.decompose()) == 1, f'{nom} en plusieurs morceaux'
    fixes = {'base': BASE_V3, 'bride': BRIDE, 'servo (sans palonnier)': G.servo_ref() - cyl(AX, AY, G.H_BAS, G.H_BAS + G.PAL_H + 0.1, G.PAL_D + 0.2),
             'plaque du haut': HAUT, 'entretoise': ENTR}
    # 1) fermeture : φ où les deux mâchoires se touchent ; ouverture : 110 mm au creux
    phis = np.arange(-40, 0.01, 0.5)
    PHI_SERRE_MIN = None
    ferme = None
    for phi in phis[::-1]:
        a, b = mobiles(phi); devant = box(XM0 - 30, -100, -60, 300, 100, 100)    # doigts et mâchoires (les dents engrènent derrière)
        if gap(a ^ devant, b ^ devant, 1.0) < 1.0: ferme = phi + 0.5; break
    assert ferme is not None
    ouvert = next(p for p in np.arange(0, 60, 0.25) if 2 * face(p)[1] >= 110)
    PHI_F, PHI_O = float(ferme), float(ouvert)
    r['course_par_engrenage_deg'] = [PHI_F, PHI_O]
    r['course_du_servo_deg'] = round(PHI_O - PHI_F, 1)
    r['ecart_au_creux_mm'] = {'fermee': round(2 * face(PHI_F)[1], 1), 'ouverte': round(2 * face(PHI_O)[1], 1)}
    # 2) rien ne touche sur toute la course (sauf le patin de A sur le palonnier)
    pire = {}
    for phi in np.linspace(PHI_F, PHI_O, 14):
        a, b = mobiles(phi)
        for nom, f in fixes.items():
            for n2, mo in (('A', a), ('B', b)):
                k = f'{n2} / {nom}'; pire[k] = min(pire.get(k, 99), gap(mo, f))
        pire['A / B'] = min(pire.get('A / B', 99), gap(a, b, 2.0))
    r['jeu_mini_sur_la_course_mm'] = {k: round(v, 2) for k, v in pire.items()}
    assert min(pire.values()) >= 0.3, f'contact : {pire}'
    # 3) dents
    prof = G.profil_engrenage(dents=DENTS, module=MOD)
    ga = mf.CrossSection([prof]).translate(A_C)
    gb = mf.CrossSection([[(x, -y) for x, y in reversed(prof)]]).rotate(180 / DENTS).translate(B_C)
    jeux = []
    for phi in np.linspace(PHI_F - 3, PHI_O + 3, 80):
        A2 = mf.Manifold.extrude(ga.translate((-A_C[0], -A_C[1])).rotate(phi).translate(A_C), 1)
        B2 = mf.Manifold.extrude(gb.translate((-B_C[0], -B_C[1])).rotate(-phi).translate(B_C), 1)
        jeux.append(gap(A2, B2, 2.0))
    r['jeu_entre_dents_mm'] = {'mini': round(min(jeux), 2), 'maxi': round(max(jeux), 2)}
    assert min(jeux) > 0.1 and max(jeux) < 1.0, 'dents qui se touchent ou qui se quittent'
    # 4) objets : serrés par les deux mâchoires seulement ; ils entrent pince ouverte
    tout_fixe = BASE_V3 + BRIDE + G.servo_ref() + HAUT
    obj = {}
    for d in (28, 36, 53, 70, 90):
        o = objet(d)
        phi = next((p for p in np.arange(PHI_F, PHI_O + 0.01, 0.25) if all(gap(o, m, 0.5) >= 0 for m in mobiles(p))), None)
        assert phi is not None, f'objet de {d} mm trop gros'
        a, b = mobiles(phi)
        contact = [round(gap(o, m, 2.0), 2) for m in (a, b)]
        incl = phi
        corps = [gap(o, tout_fixe, 20.0)]
        # ce qui touche l'objet en premier : la mâchoire ou le doigt ?
        doigts_seuls = (tourner_z(ENG_A, *A_C, phi), tourner_z(ENG_B, *B_C, -phi))
        g_doigt = min(gap(o, m, 5.0) for m in doigts_seuls)
        ouv = min(PHI_O, phi + 8)
        entre = min(gap(objet(d, dy=dy), m, 3.0) for dy in (0, 5, -5) for m in mobiles(ouv))
        obj[f'{d} mm'] = {'phi_deg (= inclinaison des mâchoires)': phi, 'jeu aux mâchoires': contact, 'jeu avec la partie fixe': round(corps[0], 1),
                          'jeu avec la barre des doigts': ('≥ 5' if g_doigt >= 4.99 else round(g_doigt, 1)),
                          'entre pince ouverte de 8° de plus, décalé de 5 mm': ('oui' if entre > 0 else 'NON')}
        assert corps[0] > 2 and g_doigt > 1.0, f'objet de {d} mm : touche autre chose que les mâchoires'
    r['objets_cylindriques_au_milieu_des_machoires'] = obj
    # 4 bis) objet HAUT (il dépasse le dessus des mâchoires, là où passent les doigts) : le « dessus couvert » des doigts imprimés
    # a sa face plate vers l'objet (erreur du 06/12) ; il arrive avant le creux des mâchoires pour les gros diamètres.
    hauts = {}
    for d in (28, 36, 53, 70, 90):
        o = objet(d, h1=ZG1 + 5)
        phi_m = next(p for p in np.arange(PHI_F, PHI_O + 0.01, 0.25) if all(gap(o, tourner_z(MACH[k], *c, k * p), 0.5) >= 0 for k, c in ((1, A_C), (-1, B_C))))
        mord = sum((o ^ tourner_z(e, *c, k * phi_m)).volume() for e, k, c in ((ENG_A, 1, A_C), (ENG_B, -1, B_C)))   # mm3 de doigt DANS l'objet quand les mâchoires le touchent
        hauts[f'{d} mm'] = 'serré par les mâchoires' if mord < 2.0 else f'touche d\'abord le dessus des doigts ({mord:.0f} mm3 dans l\'objet)'
    r['objets_plus_hauts_que_les_machoires'] = hauts
    # 5) rotation du poignet : rien ne touche le support de −90° à +90°
    fixe_p = P.SUPPORT + P.BARRE + P.SERVO + box(-60, -P.FOURCHE_EP / 2, -P.FOURCHE_L / 2, 0, P.FOURCHE_EP / 2, P.FOURCHE_L / 2)
    pire_rot = 0.0
    for phi in (PHI_F, 0.0, PHI_O):
        mob = [P.BASE] + [P.vers_poignet(x) for x in (BRIDE, G.servo_ref(), HAUT, *mobiles(phi))]
        for ang in range(-90, 91, 10):
            for x in mob: pire_rot = max(pire_rot, (P.rouler(x, ang) ^ fixe_p).volume())
    assert pire_rot < 0.01, f'la pince touche le support du poignet en tournant ({pire_rot:.1f} mm3)'
    r['rotation_du_poignet'] = 'aucun contact de −90° à +90°, pince fermée, au milieu, ouverte'
    # 6) encombrement et masse
    a, b = mobiles(PHI_O); bb = (BASE_V3 + HAUT + a + b).bounding_box()
    r['largeur_hors_tout_mm'] = {'fermee': None, 'ouverte': round(bb[4] - bb[1], 1)}
    a, b = mobiles(PHI_F); bb2 = (BASE_V3 + HAUT + a + b).bounding_box(); r['largeur_hors_tout_mm']['fermee'] = round(bb2[4] - bb2[1], 1)
    dens = 1.25e-3
    masses = {'base du poignet (déjà prévue)': P.BASE.volume() * dens, 'bride': BRIDE.volume() * dens, 'servo': 55,
              'plaque du haut': HAUT.volume() * dens, 'engrenage A + doigt': ENG_A.volume() * dens, 'engrenage B + doigt': ENG_B.volume() * dens,
              'mâchoires (×2)': 2 * MACH[1].volume() * dens, 'roulements, vis, inserts (estimé)': 15}
    r['masses_g'] = {k: round(v) for k, v in masses.items()}; r['masse_totale_g'] = round(sum(masses.values()))
    r['milieu_des_machoires'] = 'au même endroit que la V4 (117 mm dans le repère de la pince) : géométrie du bras inchangée'
    r['visserie'] = ['4 × M3 × 8 : engrenage A sur le palonnier du servo de la pince (n° 14) ; trous du palonnier filetés M3 (07/12/2026)',
                     '1 × M3 × 10 : axe de A (tête sur la bague intérieure du roulement de la plaque, vissée dans l\'insert de A)',
                     '1 × M3 × 20 + 1 rondelle M3 : axe de B (de la plaque du haut jusqu\'à l\'insert du poteau de B)',
                     '2 × M3 × 10 : plaque du haut sur les poteaux des anciens bras libres',
                     '4 × M3 × 16 : les deux mâchoires sous les doigts',
                     '2 × M3 × 10 : bride (comme la V4)',
                     '4 × M2,5 de 5,3 mm (vis fournies avec les servos) : base sur le palonnier du servo de rotation (n° 15), comme la V4 ; PAS de × 8 ici',
                     'inserts M3 (5,7 × Ø 4,6) : 1 dans A, 2 par mâchoire, + ceux de la base (poteaux, bride)',
                     '3 roulements 623 : 1 dans la plaque du haut (A), 2 dans l\'engrenage B']
    rc = CERCLE_TROUS / 2
    r['engrenage_A_parois_mm'] = {'logement de tête → insert du centre': round(rc - TETE_VIS_A / 2 - INSERT_D / 2, 2),
                                  'logement de tête → pied des dents': round(RP - 1.25 * MOD - rc - TETE_VIS_A / 2, 2),
                                  'entre deux logements voisins': round(rc * math.sqrt(2) - TETE_VIS_A, 2)}
    assert min(r['engrenage_A_parois_mm'].values()) >= 1.0, r['engrenage_A_parois_mm']
    exp = {'pince_v5_engrenage_a_m3': ENG_A.rotate((180, 0, 0)).translate((0, 0, ZG1)),
           'pince_v5_engrenage_b': ENG_B.translate((0, 0, -ZG0)),
           'pince_v5_plaque_haut': HAUT.rotate((180, 0, 0)).translate((0, 0, ZH1)),
           'pince_v5_machoire_inserts': MACH[1].rotate((-90, 0, 0)),  # couchée sur le dos, creux vers le haut (corrigée le 08/12/2026)
           'pince_v5_entretoise': ENTR.translate((0, 0, -ENTRETOISE[0]))}
    for nom, m in exp.items():
        bb = m.bounding_box(); m = m.translate((-bb[0], -bb[1], -bb[2]))
        mesh(m).export(OUT / f'{nom}.stl'); r.setdefault('stl', []).append(f'{nom}.stl')
    apercu(OUT / 'apercu_pince_v5.png')
    json.dump(r, open(OUT / 'verification_pince_v5.json', 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(r, ensure_ascii=False, indent=1))
