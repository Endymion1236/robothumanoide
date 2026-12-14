"""Aperçu de la tête « cheval » de Câlin avec ses pièces (PROTOTYPES).   python apercu_tete_cheval.py"""
import sys, os
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); sys.path.insert(0, os.path.join(ICI, '..', 'epaule'))
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import plan_montage_epaule_outils as PM
import generer_crane as G
import generer_museau_oreilles as M
import generer_crane_cheval as K
import apercu_crane as A
C = dict(A.C, museau='#d9a441', machoire='#b5651d', oreille='#8d5a2b', webcam='#3a3a3a', bride='#2e86c1', dos='#b8c4cc')
def yeux(): return [(K.coupelle(s), '#f2f2f2') for s in (1, -1)] + [(K.pupille(s), '#222222') for s in (1, -1)]
def tete(angle=0):
    p = [(K.CRANE, C['coque']), (M.MUSEAU, C['museau']), (M.ouvrir(M.MACHOIRE, angle), C['machoire'])] + yeux()
    return p + [(K.oreille(s), C['oreille']) for s in (1, -1)] + [(K.servo_oreille(s), C['servo']) for s in (1, -1)]
if __name__ == '__main__':
    fig = plt.figure(figsize=(17, 7.6)); fig.patch.set_facecolor('white')
    fig.suptitle('Tête « cheval » de Câlin : webcam debout, yeux tournés de 45°. PROTOTYPES jamais imprimés', fontsize=15, weight='bold')
    a = fig.add_subplot(1, 4, 1, projection='3d'); PM.dessiner(a, tete(), vue=(12, -40), marge=0.62); a.set_title('De trois quarts', fontsize=13, weight='bold')
    PM.etiquette(a, (K.XF, 0, 125), 'fente de la webcam', (70, 70)); PM.etiquette(a, K.centre_oeil(-1), 'œil (anneau de LED)', (-10, -150))
    a = fig.add_subplot(1, 4, 2, projection='3d'); PM.dessiner(a, tete(), vue=(4, 0), marge=0.62); a.set_title('De face', fontsize=13, weight='bold')
    a = fig.add_subplot(1, 4, 3, projection='3d'); PM.dessiner(a, tete(20), vue=(2, -90), marge=0.62); a.set_title('De profil, bouche ouverte', fontsize=13, weight='bold')
    a = fig.add_subplot(1, 4, 4, projection='3d')
    PM.dessiner(a, [(K.CRANE, C['coque']), (K.webcam(), C['webcam'])] + [(b, C['bride']) for b in K.BRIDES] + [(K.coupelle(s), '#f2f2f2') for s in (1, -1)] + [(K.servo_oreille(s), C['servo']) for s in (1, -1)], vue=(8, 172), marge=0.62)
    a.set_title('De derrière, dos retiré', fontsize=13, weight='bold')
    PM.etiquette(a, (K.XI - 30, 25, K.Z_CAM), 'webcam DEBOUT\n(pince sur le côté)', (-90, 120)); PM.etiquette(a, (K.XI - 27, -20, K.Z_BRIDES[0]), 'barrette\n2 vis M3 × 25', (60, -110))
    fig.text(0.03, 0.03, 'Crâne : 156 de large × 120 × 150 mm, imprimé LA FACE SUR LE PLATEAU, sans support (c\'est ce qui limite les yeux à 45°). Museau, mâchoire, oreilles, coupelles et pupilles : inchangés.\n'
             'Visserie du crâne : 4 vis M3 × 10 (plateau de tête, par le toit) · 8 inserts M3 · 4 vis M3 × 25 (2 barrettes de webcam) · 4 vis M3 × 8 (dos) · 4 vis M3 × 10 + écrous frein (yeux) · 2 vis Ø 1,6 par servo d\'oreille.\n'
             'La carte ESP32 n\'est PAS dans la tête : au pied du cou. Non vérifié : ce que voit la webcam par sa fente de 22 mm (et le micro du bas est caché derrière la face).', fontsize=11.5)
    fig.subplots_adjust(left=0.0, right=1.0, top=0.88, bottom=0.16, wspace=0.0)
    fig.savefig(os.path.join(ICI, 'sortie', 'apercu_tete_cheval.png'), dpi=95); print('ok')
