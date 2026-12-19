"""Forme du doigt « arrondi » (les STL sont faits par generer_doigt_arrondi.py) : le doigt « arrondi » demandé par Nicolas le 19/12/2026, à côté du doigt actuel.
→ sortie/apercu_doigt_arrondi.png

Principe : on ne fait qu'ENLEVER de la matière au doigt validé (10/12/2026 : 100 cycles), jamais en ajouter : chaque phalange
est recoupée par une enveloppe arrondie. Charnières, axes, canaux, gorge profonde, tranchée, puits et butée « tendu » ne changent
pas. Section de l'enveloppe : les 4 arêtes longues arrondies au rayon de 5 mm, l'arrondi s'arrêtant à 45° sur les flancs (petit
pan incliné) pour que la pièce s'imprime toujours couchée sur le flanc, sans support. Bout du doigt : dôme (sphère de 7 mm, avec un petit méplat à 45° sur chaque flanc, pour l'impression).
Pas de « pulpe » en relief sous les phalanges : pliées à 85°, les dessous se rejoignent, il n'y a pas la place."""
import sys, os, math
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ICI, '..', 'epaule'))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import manifold3d as mf
import generer_doigt as D, plan_montage_epaule_outils as PM

R_ARETE = 5.0                                   # rayon des arêtes longues
def profil(n=8):
    """Section (y, z) : carré de 14 × 14 aux coins arrondis, l'arc coupé à 45° côté flanc (imprimable sans support)."""
    h, c = D.LARGEUR / 2, D.LARGEUR / 2 - R_ARETE; pts = []
    for sy, sz in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        arc = [(sy * (c + R_ARETE * math.cos(a)), sz * (c + R_ARETE * math.sin(a))) for a in [math.radians(45 + 45 * k / n) for k in range(n + 1)]]
        pts += [(sy * h, sz * (c + R_ARETE * (math.sqrt(2) - 1)))] + arc     # pied du pan à 45° sur le flanc, puis l'arc jusqu'au dos
    return pts
def enveloppe(x0, x1, dome=None):
    pts = [(x, y, z) for x in (x0, x1) for y, z in profil()]
    m = mf.Manifold.hull_points(pts)
    if dome is not None: m = mf.Manifold.hull(m + boule().translate((dome, 0, 0)))
    return m
def boule():
    """Dôme du bout : une sphère de 7 mm dont les deux calottes, côté flancs, sont remplacées par un cône à 45° terminé par un
    petit méplat (Ø 5,8) : couchée sur le flanc, la pièce s'imprime sans surplomb de plus de 45°."""
    k = D.R * math.cos(math.radians(45)); r = k - (D.R - k)
    s = mf.Manifold.sphere(D.R, 64) ^ D.box(-D.R, -k, -D.R, D.R, k, D.R)
    return mf.Manifold.hull(s + D.cyl_y(0, 0, -D.R, D.R, 2 * r, 64))
def arrondie(k):
    L = D.LONGUEURS[k]; dernier = k == len(D.LONGUEURS) - 1
    return D.PHALANGES[k] ^ (enveloppe(-12, L - D.R * 0.6, dome=L - D.R * 0.6) if dernier else enveloppe(-12, L + 12))
ARRONDIES = [arrondie(k) for k in range(3)]

def doigt(phalanges, angles):
    out, transf = [D.BASE], []
    for k, ph in enumerate(phalanges):
        p = ph.rotate((0, angles[k], 0))
        for a, L in reversed(transf): p = p.translate((L, 0, 0)).rotate((0, a, 0))
        out.append(p); transf.append((angles[k], D.LONGUEURS[k]))
    return out

if __name__ == '__main__':
    for k, ph in enumerate(ARRONDIES):          # contrôles : rien d'ajouté, courses, parois des canaux
        assert (ph - D.PHALANGES[k]).volume() < 1e-6
        avant = D.BASE if k == 0 else ARRONDIES[k - 1].translate((-D.LONGUEURS[k - 1], 0, 0))
        libre = lambda a: (ph.rotate((0, a, 0)) ^ avant).volume() < 0.05
        plie = next((a - 1 for a in range(5, 131) if not libre(a)), 130); tendu = next((a + 1 for a in range(5, -41, -1) if not libre(a)), -40)
        print(f'phalange {k + 1} : {D.PHALANGES[k].volume() / 1000:.2f} → {ph.volume() / 1000:.2f} cm³ ; course {tendu}° à {plie}°')
    C = ['#c9a35a', '#5b8bd6', '#3aa6a6', '#e0602a']
    fig = plt.figure(figsize=(18, 12)); fig.patch.set_facecolor('white')
    vues = [('Doigt ACTUEL, tendu', doigt(D.PHALANGES, [0, 0, 0]), (28, -50)), ('Doigt ARRONDI, tendu', doigt(ARRONDIES, [0, 0, 0]), (28, -50)),
            ('Doigt ACTUEL, à moitié plié', doigt(D.PHALANGES, [45, 45, 45]), (14, -75)), ('Doigt ARRONDI, à moitié plié', doigt(ARRONDIES, [45, 45, 45]), (14, -75)),
            ('Bout du doigt ACTUEL', [D.PHALANGES[2]], (25, -35)), ('Bout du doigt ARRONDI (dôme)', [ARRONDIES[2]], (25, -35))]
    for k, (titre, pcs, vue) in enumerate(vues):
        ax = fig.add_subplot(3, 2, k + 1, projection='3d'); PM.dessiner(ax, list(zip(pcs, C if len(pcs) > 1 else C[3:])), vue=vue, marge=(0.5 if 'tendu' in titre else 0.62)); ax.set_title(titre, fontsize=15, weight='bold')
    fig.suptitle('Doigt arrondi, rayon 5 mm : PROTOTYPE jamais imprimé (la base ne change pas)', fontsize=13)
    fig.subplots_adjust(left=0, right=1, top=0.93, bottom=0, hspace=0.08, wspace=0)
    fig.savefig(D.OUT / 'apercu_doigt_arrondi.png', dpi=80); print('ok')
