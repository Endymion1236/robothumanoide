"""Étude d'IMPLANTATION de la paume (10/12/2026) : MAQUETTE pour choisir où vont les servos, RIEN n'est dessiné en pièces.
Choix de Nicolas : servos SCS0009 dans la paume, 4 doigts identiques au doigt d'essai, main droite.
Implantation étudiée : un servo DEBOUT derrière chaque doigt (axe perpendiculaire à la paume, corps du côté du DOS de la main),
la poulie du banc telle quelle (trous traversants) ; le fil du bas file tout droit du doigt à sa poulie, sans renvoi.
Les poulies (Ø 20,9 à la base) sont plus larges que l'entraxe des doigts : deux rangées décalées.
Lancer : python apercu_paume.py → sortie/apercu_paume_servos_debout.png"""
import sys, os, math
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); sys.path.insert(0, os.path.join(ICI, '..', 'epaule'))
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np, manifold3d as mf
import plan_montage_epaule_outils as PM
import generer_doigt as D, generer_banc_doigt as B

PAS = 17.5                                            # entraxe des doigts (maquette du 29/11)
Y_DOIGTS = [1.5 * PAS, 0.5 * PAS, -0.5 * PAS, -1.5 * PAS]   # index, majeur, annulaire, auriculaire
X_ARRIERE = -D.L_BASE - D.BLOC_L                      # arrière du talon de la base : −41
H_FIL = (B.GORGES[0][0] + B.GORGES[0][1]) / 2         # hauteur de la gorge « ferme » dans le repère du servo : 35,65
H_HAUT_POULIE = B.H_P0 + 19.1                         # dessus de la poulie (hauteur 19,1, notée le 30/11)
X_RANG = [X_ARRIERE - B.R_BASE - 1.5, X_ARRIERE - B.R_BASE - 1.5 - 13.5]   # deux rangées de poulies
assert math.hypot(PAS, X_RANG[0] - X_RANG[1]) > 2 * B.R_BASE + 0.8, 'deux poulies voisines se touchent'

def vers_main(m, x, y):                               # repère du servo (u, w, h) → main : h vers le bas, la gorge du fil à z = −Z_FIL
    return m.rotate((180, 0, 0)).translate((x, y, -D.Z_FIL + H_FIL))
def base_simple(y):                                   # la base du doigt sans ses pattes de banc (elle sera prise dans la paume)
    return (D.box(X_ARRIERE, -7, -7, -10, 7, 7) + D.box(X_ARRIERE, -7, -7, -D.L_BASE, D.BLOC_Y1, D.Z_BLOC)).translate((0, y, 0))

def pieces(angles):
    out, servos = [], []
    for k, y in enumerate(Y_DOIGTS):
        for p in D.doigt(angles)[1:]: out.append((p.translate((0, y, 0)), '#f0d9a0'))
        out.append((base_simple(y), '#d9a441'))
        x = X_RANG[k % 2]; yc = y + B.R_FOND          # le fil arrive tangent à la gorge, dans le plan de son doigt
        s = vers_main(B.servo().rotate((0, 0, 180)), x, yc); servos.append(s)
        out += [(s, '#3a3a3a'), (vers_main(B.palonnier(), x, yc), 'white'), (vers_main(B.POULIE, x, yc), '#c0392b')]
        out.append((D.cyl_x(x, X_ARRIERE, y, -D.Z_FIL, 0.8), '#1f5fbf'))
    return out, servos

if __name__ == '__main__':
    tout, servos = pieces((0, 0, 0))
    for a in range(len(servos)):
        for b in range(a + 1, len(servos)): assert (servos[a] ^ servos[b]).volume() < 1e-6, 'deux servos se touchent'
    plie = [p for p, _ in pieces((85, 85, 85))[0][:3]]                     # un doigt plié à fond : où revient-il ?
    xmin_plie = min(np.asarray(p.to_mesh().vert_properties)[:, 0].min() for p in plie)
    pts = np.vstack([np.asarray(p.to_mesh().vert_properties)[:, :3] for p, c in tout if c != '#f0d9a0'])
    lo, hi = pts.min(axis=0), pts.max(axis=0)
    print('bloc paume (sans parois) : x %.1f → %.1f, y %.1f → %.1f, z %.1f → %.1f' % (lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))
    print('soit %.0f de long derrière l\'axe des doigts, %.0f de large, %.0f d\'épais ; dos à +%.0f, dessous à %.0f' % (-lo[0], hi[1] - lo[1], hi[2] - lo[2], hi[2], lo[2]))
    print('doigt plié à fond : revient jusqu\'à x = %.1f ; poulie la plus en avant : x = %.1f' % (xmin_plie, X_RANG[0] + B.R_BASE))
    fig = plt.figure(figsize=(16, 7.6)); fig.patch.set_facecolor('white')
    fig.suptitle('Paume : un servo debout derrière chaque doigt (MAQUETTE d\'implantation, rien n\'est dessiné en pièces)', fontsize=15, weight='bold')
    cadre = (-95, 75, -75, 75, -45, 60)
    for k, (titre, vue, ang) in enumerate([('Vue du dos de la main', (32, 128), (0, 0, 0)), ('De profil, doigts tendus', (2, -90), (0, 0, 0)), ('Côté paume, doigts à demi pliés', (-28, -120), (40, 40, 30))]):
        ax = fig.add_subplot(1, 3, k + 1, projection='3d'); PM.dessiner(ax, pieces(ang)[0], vue=vue, marge=0.6, cadre=cadre); ax.set_title(titre, fontsize=13, weight='bold')
    fig.text(0.5, 0.03, 'Noir : servos   ·   rouge : poulies   ·   bleu : fil qui plie   ·   jaune : doigts et leurs bases', ha='center', fontsize=12)
    fig.savefig(os.path.join(D.OUT, 'apercu_paume_servos_debout.png'), dpi=95); print('image écrite')
