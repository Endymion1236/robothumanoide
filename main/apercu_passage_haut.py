"""Dessin annoté du trajet de l'élastique sur le doigt (base à serre-élastique + passage haut, 08/12/2026).
Lancer : python apercu_passage_haut.py → sortie/apercu_doigt_passage_haut.png"""
import math
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
import manifold3d as mf
import generer_doigt as D

def proj(ax, objets, M, titre):
    T, C, Z = [], [], []
    for m, c in objets:
        t = D.mesh(m); v = t.vertices @ M.T; tri = v[t.faces]; n = t.face_normals @ M.T; vis = n[:, 2] > 0.02
        g = (0.45 + 0.55 * np.clip(n[vis] @ np.array([0.25, -0.35, 0.9]), 0, 1))[:, None] * np.array(matplotlib.colors.to_rgb(c))
        T.append(tri[vis][:, :, :2]); C.append(g); Z.append(tri[vis][:, :, 2].mean(axis=1))
    T, C, Z = np.concatenate(T), np.concatenate(C), np.concatenate(Z); o = np.argsort(Z)
    ax.add_collection(PolyCollection(T[o], facecolors=np.clip(C[o], 0, 1), edgecolors=(0, 0, 0, 0.12), linewidths=0.15))
    ax.set_aspect('equal'); ax.axis('off'); ax.set_title(titre, fontsize=12, loc='left')

def corde(p, q, d=1.5):
    p, q = np.array(p, float), np.array(q, float); v = q - p; L = np.linalg.norm(v); c = mf.Manifold.cylinder(L, d / 2, d / 2, 16)
    k = np.cross([0, 0, 1], v / L); s = np.linalg.norm(k)
    if s > 1e-9:
        k /= s; ang = math.atan2(s, v[2] / L); K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
        Rm = np.eye(3) + math.sin(ang) * K + (1 - math.cos(ang)) * K @ K; c = c.transform(np.hstack([Rm, np.zeros((3, 1))]).tolist())
    return c.translate(tuple(p))

if __name__ == '__main__':
    pcs = D.doigt((0, 0, 0)); zt = D.Z_FIL + D.D_HAUT / 2 - 0.75
    pts = [(D.X_VIS - 4.5, D.Y_VIS + 1.6, D.Z_BLOC + 0.75), (D.X_VIS + 0.3, D.Y_VIS - 2.3, D.Z_BLOC + 0.75), (-D.L_BASE + 0.5, 0, D.R - 0.3), (-8, 0, D.R - 0.3),
           (3.5, 0, D.R + 0.75), (D.X_TRANCHEE, 0, zt), (D.LONGUEURS[0] - 12, 0, D.Z_FIL)]
    el = [corde(a, b) for a, b in zip(pts, pts[1:])]
    vis = mf.Manifold.cylinder(0.5, 3.5, 3.5, 32).translate((D.X_VIS, D.Y_VIS, D.Z_BLOC + 1.5)) + mf.Manifold.cylinder(2.4, 2.75, 2.75, 6).translate((D.X_VIS, D.Y_VIS, D.Z_BLOC + 2.0))
    objets = [(pcs[0], '#c8a560'), (pcs[1], '#5b8bd8'), (pcs[2], '#3aa39a'), (pcs[3], '#d8a82c'), (vis, '#444444')] + [(e, '#e02020') for e in el]
    fig, axes = plt.subplots(2, 1, figsize=(13, 9.5))
    cote = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)
    a = math.radians(38); dessus = np.array([[1, 0, 0], [0, math.cos(a), math.sin(a)], [0, -math.sin(a), math.cos(a)]])
    proj(axes[0], objets, dessus, 'Vue de dessus (le dos du doigt) : l\'élastique en rouge')
    proj(axes[1], objets, cote, 'Vue de côté')
    bulle = dict(boxstyle='round', fc='white', ec='0.4'); fleche = dict(arrowstyle='->', color='black', lw=1.1)
    for txt, xy, xt in (('1. vis M3 × 8 + rondelle :\non tire l\'élastique, on serre', (D.X_VIS, 9.5), (-58, 36)), ('2. rainure sur le dessus\nde la base', (-20, 9.5), (-24, 26)),
                        ('3. PAR-DESSUS le petit pont', (2.5, 10), (6, 38)), ('4. il plonge dans la tranchée\nde la phalange 1', (12, 8), (40, 27))):
        axes[0].annotate(txt, xy=xy, xytext=xt, fontsize=10, ha='center', arrowprops=fleche, bbox=bulle)
    axes[0].set_ylim(-16, 44); axes[0].set_xlim(-80, 80)
    for txt, xy, xt in (('talon du serre-élastique\n(nouveau)', (-37, -1), (-60, -17)), ('le fil du bas ne change pas :\ncanal du dessous, vers la poulie', (-20, -3.6), (6, -18)),
                        ('doigt tendu, l\'élastique tire à 8,5 mm\nau-dessus de l\'axe (3,6 avant)', (1, 7.6), (42, 19))):
        axes[1].annotate(txt, xy=xy, xytext=xt, fontsize=10, ha='center', arrowprops=fleche, bbox=bulle)
    axes[1].set_ylim(-24, 25); axes[1].set_xlim(-80, 80)
    fig.suptitle('Doigt à élastique — base à serre-élastique et passage haut (PROTOTYPE, jamais imprimé)', fontsize=13)
    fig.savefig(D.OUT / 'apercu_doigt_passage_haut.png', dpi=110, bbox_inches='tight')
