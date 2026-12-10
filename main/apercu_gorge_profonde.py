"""Coupe de la charnière du bout dans le plan des fils, pliée : l'ancienne gorge (élastique coincé sous le pont) et la nouvelle.
Lancer : python apercu_gorge_profonde.py → sortie/apercu_gorge_profonde.png"""
import math, numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle
import generer_doigt as D

def coupe(m): return [np.asarray(p, float) for p in m.rotate((-90, 0, 0)).slice(0.0).to_polygons()]
def aire(p): return 0.5 * float(np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]))
PLI, L2 = 75.0, D.LONGUEURS[1]
avant_piece = D.PHALANGES[1].translate((-L2, 0, 0))                    # phalange 2, sa fourche ramenée sur l'axe de la charnière 3
fig, axs = plt.subplots(1, 2, figsize=(11, 5.6), dpi=130)
for ax, (titre, rg, d, coul) in zip(axs, [('AVANT : gorge à 4,2 mm de l\'axe', D.R_GORGE, 1.0, '#c0392b'), ('MAINTENANT : gorge à 3,0 mm de l\'axe', D.R_GORGE_PROFONDE, 1.0, '#1e8449')]):
    bout = D.phalange(D.LONGUEURS[2], True, r_gorge=rg).rotate((0, PLI, 0))
    for piece, c in ((avant_piece, '#aab7c4'), (bout, '#f5c16c')):
        for p in sorted(coupe(piece), key=lambda q: -abs(aire(q))):
            ax.add_patch(Polygon(p, closed=True, facecolor=c if aire(p) > 0 else 'white', edgecolor='#333', linewidth=0.8))
    # élastique posé au fond de la gorge, là où il passe sous le coin arrière du pont (x = 0,5)
    th = math.acos(0.5 / (rg + d / 2)); ex, ez = 0.5, (rg + d / 2) * math.sin(th)
    ax.add_patch(Circle((ex, ez), d / 2, facecolor='#111', edgecolor='none', zorder=5))
    zp = D.R_L + 0.15; place = zp - (ez + d / 2)
    ax.annotate('pont de butée', (2.0, zp + 0.9), ha='center', fontsize=10)
    ax.annotate('élastique\nde 1 mm', (ex, ez), (-5.6, 7.6), fontsize=10, arrowprops=dict(arrowstyle='->', color='#111'))
    ax.annotate(('coincé contre le pont' if place < 0.1 else 'libre : ' + f'{place:.1f} mm'.replace('.', ',') + ' au-dessus'), (ex, zp), (3.2, 9.2), fontsize=11, color=coul, weight='bold',
                arrowprops=dict(arrowstyle='->', color=coul))
    ax.plot(0, 0, '+', color='#333', ms=10); ax.annotate('axe', (0.3, -0.9), fontsize=9)
    ax.annotate('phalange 2', (-9.5, -5.5), fontsize=10); ax.annotate('phalange 3\n(pliée)', (4.2, -8.5), fontsize=10)
    ax.set_title(titre, fontsize=12, color=coul, weight='bold'); ax.set_xlim(-11, 10.5); ax.set_ylim(-11, 10.5); ax.set_aspect('equal'); ax.axis('off')
fig.suptitle('Charnière du bout, coupée au milieu, doigt plié : la place de l\'élastique sous le pont', fontsize=12.5)
fig.tight_layout(); fig.savefig(D.OUT / 'apercu_gorge_profonde.png'); print('écrit', D.OUT / 'apercu_gorge_profonde.png')
