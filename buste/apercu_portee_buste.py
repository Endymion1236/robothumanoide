"""Image vue de dessus : où les bras saisissent un pion, planche actuelle / buste V4 (calcul : bras/etude_buste.py).
Lancer depuis bras/ : python ../buste/apercu_portee_buste.py"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'bras'))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import etude_buste as S

def carte(ax, titre, montage, ecart, H, buste, avant, miroir):
    S.regler(montage); S.AVANT_BUSTE = avant; bras = S.bras_du_buste(ecart, montage, miroir)
    cou = {'g': '#4a90d9', 'd': '#e07b39'}
    for x in range(-400, 401, 10):
        for y in range(-120, 501, 10):
            k = [n for n, (sx, p) in bras.items() if S.saisit(x, y, sx, p, H, buste)]
            if k: ax.add_patch(Rectangle((x - 5, y - 5), 10, 10, color='#7a5fb0' if len(k) == 2 else cou[k[0]], alpha=.45, lw=0))
    if buste: ax.add_patch(Rectangle((-S.LARGEUR / 2, avant - S.PROFONDEUR), S.LARGEUR, S.PROFONDEUR, fc='#888', ec='k', alpha=.8))
    for n, (sx, p) in bras.items(): ax.plot(sx, 0, 'k^', ms=9)
    yc = 225 if buste else 230
    for i in range(4):
        ax.plot([-1.5 * S.CASE, 1.5 * S.CASE], [yc - 1.5 * S.CASE + i * S.CASE] * 2, 'k-', lw=1)
        ax.plot([-1.5 * S.CASE + i * S.CASE] * 2, [yc - 1.5 * S.CASE, yc + 1.5 * S.CASE], 'k-', lw=1)
    ax.set_title(titre, fontsize=10); ax.set_aspect('equal'); ax.set_xlim(-420, 420); ax.set_ylim(-130, 510); ax.grid(alpha=.3)
    ax.set_xlabel('mm (vu de derrière le robot : gauche du robot à gauche)')

fig, axs = plt.subplots(1, 3, figsize=(18, 6.5))
carte(axs[0], 'Aujourd\'hui : planche, socles posés, épaule à 199 mm, 450 mm', 'pose', 450, 199, False, 75, False)
carte(axs[1], 'Buste : modules retournés, épaule à 345 mm, 350 mm,\népaules au ras de la face avant, bras identiques', 'retourne', 350, 345, True, 0, False)
carte(axs[2], 'Idem, bras gauche EN MIROIR du droit', 'retourne', 350, 345, True, 0, True)
fig.suptitle('Où un pion de 40 mm peut être saisi (bleu = bras gauche, orange = bras droit, violet = les deux) — grille de morpion à cases de 90 mm', fontsize=12)
fig.tight_layout(); fig.savefig(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sortie', 'portee_buste.png'), dpi=90)
