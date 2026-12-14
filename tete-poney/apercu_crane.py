"""Aperçu du crâne de Câlin (PROTOTYPE) : vue de trois quarts avant, vue arrière ouverte, et l'œil éclaté.   python apercu_crane.py"""
import sys, os
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); sys.path.insert(0, os.path.join(ICI, '..', 'epaule'))
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import manifold3d as mf
import plan_montage_epaule_outils as PM
import generer_crane as G
C = {'coque': '#e9cf8f', 'dos': '#c9a35a', 'coupelle': '#5b8bd6', 'pupille': '#222222', 'servo': '#5b6fd6', 'cam': '#e0602a', 'anneau': '#3fa7d6', 'plateau': '#e8c020'}
def oeil(s, dx=0.0):
    cp = G.en_place(G.COUPELLE, s).translate((-G.EP_FOND_OEIL + dx, 0, 0))
    an = G.en_place((mf.Manifold.cylinder(G.ANNEAU_EP, G.ANNEAU_DE / 2, G.ANNEAU_DE / 2, 64) - mf.Manifold.cylinder(9, G.ANNEAU_DI / 2, G.ANNEAU_DI / 2, 64).translate((0, 0, -1))), s).translate((dx * 1.6, 0, 0))
    pu = G.en_place(G.PUPILLE, s).translate((G.ANNEAU_EP - 1.0 + dx * 2.2, 0, 0))
    return [(cp, C['coupelle']), (an, C['anneau']), (pu, C['pupille'])]
if __name__ == '__main__':
    fig = plt.figure(figsize=(16.5, 9.5)); fig.patch.set_facecolor('white')
    fig.suptitle('Crâne de Câlin, V1 : PROTOTYPE jamais imprimé (museau, oreilles et ESP32 : pas encore dessinés)', fontsize=15, weight='bold')
    plateau = G.box(-30, -35, -6, 30, 35, 0)
    equipe = [(G.servo_oreille(s), C['servo']) for s in (1, -1)]
    a1 = fig.add_subplot(1, 3, 1, projection='3d'); PM.dessiner(a1, [(G.COQUE, C['coque']), (plateau, C['plateau'])] + oeil(1) + oeil(-1) + equipe, vue=(18, -35), marge=1.05)
    a1.set_title('De trois quarts avant', fontsize=13, weight='bold')
    PM.etiquette(a1, (G.XF, 0, G.FENETRE[2]), 'fenêtre de la webcam', (40, 95)); PM.etiquette(a1, (G.X_SERVO, -G.Y_SERVO, G.HAUT + 12), 'micro-servo d\'oreille\n(descend par le toit)', (-140, 40))
    PM.etiquette(a1, (G.XF, -G.Y_OEIL, G.Z_OEIL), 'œil : anneau de LED\n+ pupille', (-150, -70)); PM.etiquette(a1, (G.XF, 0, 22), 'trous du futur museau', (60, -70))
    a2 = fig.add_subplot(1, 3, 2, projection='3d'); PM.dessiner(a2, [(G.COQUE, C['coque']), (G.DOS.translate((-70, 0, 0)), C['dos']), (G.webcam(), C['cam']), (G.BRIDE_CAM, '#7fb069'), (plateau, C['plateau'])] + equipe, vue=(22, 150), marge=1.15)
    a2.set_title('De l\'arrière, dos retiré', fontsize=13, weight='bold')
    PM.etiquette(a2, (G.XI - 15, 0, 120), 'webcam (tête en bas)\net sa bride verte', (-20, 110)); PM.etiquette(a2, (G.XB - 70, 0, 8), 'dos : 4 vis M3 × 8,\nencoche des câbles', (-80, -90))
    a3 = fig.add_subplot(1, 3, 3, projection='3d'); PM.dessiner(a3, oeil(1, 14.0), vue=(15, -50), marge=1.0)
    a3.set_title('L\'œil, éclaté : coupelle, anneau, pupille', fontsize=13, weight='bold')
    fig.text(0.03, 0.03, 'Impression : la coque LA FACE SUR LE PLATEAU, sans support ; dos, coupelles et pupilles à plat. Pupilles en noir.\n'
             'Visserie : 4 vis M3 × 10 (crâne sur le plateau de tête) · 8 inserts M3 (4 pour le dos, 4 pour la webcam) · 4 vis M3 × 8 (dos) · 2 vis M3 × 25 (bride de la webcam) · 6 vis M3 × 10 + 6 écrous frein (yeux) · 4 vis Ø 1,6 des sachets (servos).', fontsize=11.5)
    fig.subplots_adjust(left=0.0, right=1.0, top=0.9, bottom=0.12, wspace=0.0)
    fig.savefig(os.path.join(ICI, 'sortie', 'apercu_crane.png'), dpi=95); print('ok')
