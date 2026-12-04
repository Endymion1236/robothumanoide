"""Image du cou (étage « hocher » sur le socle tournant), pour Nicolas. Lancer après generer_cou.py."""
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import generer_cou as C
S = C.S

def scene(ax, pieces):
    """Toutes les pièces dans UNE collection : matplotlib trie alors les faces entre elles (sinon une pièce cache l'autre à tort)."""
    T, Cc = [], []
    for m, couleur in pieces:
        me = m.to_mesh(); v = np.asarray(me.vert_properties)[:, :3]; tri = v[np.asarray(me.tri_verts)]
        n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); n /= (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)
        lum = 0.55 + 0.45 * np.clip(np.abs(n @ np.array([0.35, 0.5, 0.8])), 0, 1)
        T.append(tri); Cc.append(np.clip(lum[:, None] * np.array(matplotlib.colors.to_rgb(couleur)), 0, 1))
    ax.add_collection3d(Poly3DCollection(np.concatenate(T), facecolors=np.concatenate(Cc), edgecolors='none'))

DZ = -(S.Z_PLATEAU + S.EP_PLATEAU) - C.EP_PIED - C.H_AXE          # le socle, descendu sous le pied du bâti
SOCLE = [(S.BASE, '#5a5a5a'), (S.PALIER, '#777777'), (S.PLATEAU, '#8a8a8a')]
fig = plt.figure(figsize=(16, 8)); fig.patch.set_facecolor('white')
fig.suptitle('Cou de Câlin : le socle tournant du bras (gris) + l\'étage « hocher » (4 pièces à imprimer)', fontsize=16, weight='bold')
for k, (angle, vue, titre) in enumerate([(0, (18, 50), 'Tête droite, vue du côté du servo'), (35, (8, 90), 'Vu de côté : tête penchée de 35° vers l\'avant'), (-35, (8, 90), 'Vu de côté : 35° vers l\'arrière')]):
    ax = fig.add_subplot(1, 3, k + 1, projection='3d')
    pieces = [(m.translate((0, 0, DZ)), c) for m, c in SOCLE] + [(C.BATI, '#2f9fae'), (C.BERCEAU, '#c9c9c9'), (C.BRIDE, '#c9c9c9'), (C.SERVO, '#333333')]
    pieces += list(zip(C.tete(angle, charge=False).values(), ('#e0602a', '#e88a4a', '#e8c020')))
    scene(ax, pieces)
    L = 105; ax.set_box_aspect((1, 1, 1)); ax.set_xlim(-L - 30, L - 30); ax.set_ylim(-L, L); ax.set_zlim(-150, 2 * L - 150 + 0); ax.view_init(*vue); ax.set_axis_off(); ax.set_title(titre, fontsize=12, y=0.97)
fig.text(0.5, 0.035, 'Bleu : le bâti du cou (se visse sur le plateau du socle).   Gris clair : le berceau et sa bride (les mêmes qu\'au coude).   Noir : le servo STS3215.\n'
         'Orange : les deux moitiés de la fourche.   Jaune : le plateau de tête (60 × 70 mm), où se vissera le crâne.', ha='center', fontsize=12)
fig.subplots_adjust(left=0, right=1, top=0.93, bottom=0.09, wspace=-0.05)
fig.savefig(C.OUT / 'apercu_cou.png', dpi=100); print('ok')
