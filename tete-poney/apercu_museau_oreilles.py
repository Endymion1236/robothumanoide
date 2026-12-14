"""Aperçu du museau, de la mâchoire et des oreilles de Câlin sur son crâne (PROTOTYPES).   python apercu_museau_oreilles.py"""
import sys, os
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); sys.path.insert(0, os.path.join(ICI, '..', 'epaule'))
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import plan_montage_epaule_outils as PM
import generer_crane as G
import generer_museau_oreilles as M
import apercu_crane as A
C = dict(A.C, museau='#d9a441', machoire='#b5651d', oreille='#8d5a2b', croix='#f2f2f2')
def tete(angle):
    p = [(G.COQUE, C['coque']), (M.MUSEAU, C['museau']), (M.ouvrir(M.MACHOIRE, angle), C['machoire'])] + A.oeil(1) + A.oeil(-1)
    return p + [(M.oreille_en_place(s, 0), C['oreille']) for s in (1, -1)] + [(G.servo_oreille(s), C['servo']) for s in (1, -1)]
if __name__ == '__main__':
    fig = plt.figure(figsize=(16.5, 9.5)); fig.patch.set_facecolor('white')
    fig.suptitle('Tête de Câlin : museau, mâchoire et oreilles. PROTOTYPES jamais imprimés', fontsize=15, weight='bold')
    a1 = fig.add_subplot(1, 3, 1, projection='3d'); PM.dessiner(a1, tete(0), vue=(16, -40), marge=1.05); a1.set_title('Bouche fermée', fontsize=13, weight='bold')
    PM.etiquette(a1, (M.X_NEZ, 0, 45), 'museau (3 vis M3 × 8)', (50, 80)); PM.etiquette(a1, (M.X_MENTON, 0, 12), 'mâchoire', (60, -60))
    PM.etiquette(a1, (G.X_SERVO, -G.Y_SERVO, G.HAUT + 50), 'oreille, vissée sur la croix\ndu micro-servo', (60, 90))
    a2 = fig.add_subplot(1, 3, 2, projection='3d'); PM.dessiner(a2, tete(20), vue=(8, -75), marge=1.05); a2.set_title('Bouche ouverte de 20° (butée conseillée)', fontsize=13, weight='bold')
    a3 = fig.add_subplot(1, 3, 3, projection='3d')
    PM.dessiner(a3, [(M.MUSEAU, C['museau']), (M.servo_machoire(), C['servo']), (M.croix(0), C['croix']), (M.ouvrir(M.MACHOIRE, 0).translate((0, 0, -38)), C['machoire'])], vue=(-28, -60), marge=1.0)
    a3.set_title('Vu de dessous, mâchoire descendue :\nle micro-servo est vissé sur une cloison du museau', fontsize=13, weight='bold')
    fig.text(0.03, 0.03, 'Impression sans support : museau debout (la face qui touche le crâne sur le plateau), mâchoire sur son fond, oreilles sur leur disque.\n'
             'Visserie : 3 inserts M3 + 3 vis M3 × 8 (museau) · 2 vis Ø 1,6 du sachet (servo sur la cloison) · 2 vis Ø 1,6 (joue droite sur la croix) · 1 vis M3 × 12 + écrou frein (pivot de gauche) · 2 vis Ø 1,6 par oreille.\n'
             'Pas encore mesuré : largeur des bras de la croix et place de ses trous (fentes prévues), tête des vis Ø 1,6.', fontsize=11.5)
    fig.subplots_adjust(left=0.0, right=1.0, top=0.9, bottom=0.14, wspace=0.0)
    fig.savefig(os.path.join(ICI, 'sortie', 'apercu_museau_oreilles.png'), dpi=95); print('ok')
