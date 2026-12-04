"""Image de la poulie à trous traversants, avec la sortie de chaque fil (pour Nicolas, 04/12/2026). Lancer après generer_banc_doigt.py."""
import math, numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import generer_banc_doigt as B

def maillage(ax, m, couleur):
    me = m.to_mesh(); v = np.asarray(me.vert_properties)[:, :3]; f = np.asarray(me.tri_verts)
    tri = v[f]; n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); n /= (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)
    lum = 0.55 + 0.45 * np.clip(n @ np.array([0.3, -0.5, 0.8]), 0, 1)
    c = np.array(matplotlib.colors.to_rgb(couleur)); ax.add_collection3d(Poly3DCollection(tri, facecolors=np.clip(lum[:, None] * c, 0, 1), edgecolors='none'))

fig = plt.figure(figsize=(15, 7.5)); fig.patch.set_facecolor('white')
fig.suptitle('Poulie à trous traversants : chaque fil traverse le tambour à la hauteur de SA gorge', fontsize=16, weight='bold')
PIECE = B.POULIE.translate((0, 0, -B.H_P0))
P = lambda a, rr, zz: np.array([rr * math.cos(math.radians(a)), rr * math.sin(math.radians(a)), zz])
for k, (vue, titre) in enumerate([((20, 75), 'Côté où sort le fil du BAS : le trou du bas, au ras de la base'), ((20, 235), 'Côté où sort le fil du HAUT : le trou du haut, sous le chapeau')]):
    ax = fig.add_subplot(1, 2, k + 1, projection='3d'); maillage(ax, PIECE, '#e0a080')
    for (a, g, s_, av), coul, nom in zip(B.ANCRES, ('#1f5fd0', '#d02020'), ('BAS', 'HAUT')):
        z = (B.GORGES[g][0] + B.GORGES[g][1]) / 2 - B.H_P0
        if k == g:
            q = P(s_, B.R_FOND + 0.4, z); ax.scatter(*q, color=coul, s=140, zorder=20, depthshade=False)
            ax.text2D(0.5, 0.12, f'SORTIE du fil du {nom} : un trou à la hauteur de sa gorge', transform=ax.transAxes, color=coul, fontsize=12, weight='bold', ha='center')
    ax.set_box_aspect((1, 1, 1)); L = 13; ax.set_xlim(-L, L); ax.set_ylim(-L, L); ax.set_zlim(-3, 2 * L - 3); ax.view_init(*vue); ax.set_axis_off(); ax.set_title(titre, fontsize=12, y=0.93)
fig.text(0.5, 0.04, 'Chaque fil part de sa vis (en haut, nœud + rondelle, comme avant), descend dans sa fente, TRAVERSE le tambour par un trou de 2,4 mm\n'
         'et ressort de l\'autre côté, dans sa gorge. De là il fait un demi-tour autour du tambour et part vers le doigt : il ne peut plus sortir en biais.', ha='center', fontsize=12)
fig.subplots_adjust(left=0, right=1, top=0.92, bottom=0.1, wspace=0)
fig.savefig(B.OUT / 'apercu_poulie_trous_traversants.png', dpi=100); print('ok')
