"""Image de la console à tendeur du banc du doigt (pour Nicolas, 04/12/2026). Lancer après generer_banc_doigt.py."""
import numpy as np
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import generer_banc_doigt as B
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

def maillage(ax, m, couleur):
    me = m.to_mesh(); v = np.asarray(me.vert_properties)[:, :3]; f = np.asarray(me.tri_verts)
    tri = v[f]; n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); n /= (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)
    lum = 0.55 + 0.45 * np.clip(np.abs(n @ np.array([0.3, -0.5, 0.8])), 0, 1)
    c = np.array(matplotlib.colors.to_rgb(couleur)); ax.add_collection3d(Poly3DCollection(tri, facecolors=np.clip(lum[:, None] * c, 0, 1), edgecolors='none'))

fig = plt.figure(figsize=(15, 7.5)); fig.patch.set_facecolor('white')
fig.suptitle('Console à tendeur : UNE vis à tourner pour tendre ou détendre les deux fils', fontsize=16, weight='bold')
VIS = B.cyl_x_(B.Y_TENDEUR, B.Z_TENDEUR, B.X_FIN_PLATINE, B.X_TALON[1] + 9, 2.5) + B.cyl_x_(B.Y_TENDEUR, B.Z_TENDEUR, B.X_TALON[1] + 9, B.X_TALON[1] + 11.5, 4.5)
DOIGT = [p.translate((0, B.DECAL_Y_TENDEUR, 0)) for p in B.doigt_a([0, 0, 0])]
for k, (vue, titre) in enumerate([((22, -60), 'Vu de dessus : le doigt sur sa console'), ((-28, -50), 'Vu de DESSOUS : la vis du tendeur pousse sur le montant')]):
    ax = fig.add_subplot(1, 2, k + 1, projection='3d')
    for m, c in [(B.BANC, '#b9b9b9'), (B.SERVO, '#4a4a4a'), (B.poulie_a(0), '#e0602a'), (B.TENDEUR, '#2f9fae'), (VIS, '#d8b020')] + [(d, '#e8e8e8') for d in DOIGT]:
        maillage(ax, m, c)
    ax.set_box_aspect((130, 70, 70)); ax.set_xlim(-95, 35); ax.set_ylim(-35, 35); ax.set_zlim(-25, 45); ax.view_init(*vue); ax.set_axis_off(); ax.set_title(titre, fontsize=12, y=0.95)
fig.text(0.5, 0.03, 'Bleu : la nouvelle console (elle coulisse de 8 mm dans le sens du doigt).   Jaune : la vis M2,5 × 20, son écrou est prisonnier dans le talon.\n'
         'VISSER : la console et le doigt s\'éloignent de la poulie, les deux fils se TENDENT (un tour = 0,45 mm).   DÉVISSER : ils se détendent.', ha='center', fontsize=12)
fig.subplots_adjust(left=0, right=1, top=0.93, bottom=0.1, wspace=0)
fig.savefig(B.OUT / 'apercu_console_tendeur.png', dpi=100); print('ok')
