"""Aperçu de la paume dessinée (generer_paume.py) : la main à 4 doigts montée, vue du dos et côté paume, et le jeu d'essai à un doigt.
Lancer : python apercu_paume_pieces.py → sortie/apercu_paume_pieces.png"""
import sys, os
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); sys.path.insert(0, os.path.join(ICI, '..', 'epaule'))
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import plan_montage_epaule_outils as PM
import generer_doigt as D, generer_paume as G

def pieces(M, angles, capot=True, adapt=True):
    p = [(M.cadre(), '#d9a441'), (M.bloc_doigts(), '#e8c46a')]
    if capot: p.append((M.capot(), '#8a6a3a'))
    if adapt and M.poignet: p.append((M.adaptateur(), '#5a4632'))
    p += [(s, '#3a3a3a') for s in M.servos()] + [(q, '#c0392b') for q in M.poulies()]
    for dg in M.doigts(angles): p += [(ph, '#f0d9a0') for ph in dg]
    return p + [(f, '#1f5fbf') for f in M.fils(0.8)]

if __name__ == '__main__':
    main = G.Main(G.Y_MAIN, [0, 1, 0, 1]); essai = G.Main([G.Y_MAIN[0]], [0], poignet=False)
    fig = plt.figure(figsize=(17, 11)); fig.patch.set_facecolor('white')
    fig.suptitle('Paume de la main, étape 1 : 4 doigts et 4 servos (PROTOTYPE, jamais imprimé)', fontsize=17, weight='bold', y=0.985)
    cadre = (-112, 72, -92, 92, -60, 70)
    vues = [('Vue du dos, capot posé', main, (0, 0, 0), True, (30, 130)), ('Vue du dos, sans le capot : les 4 servos debout', main, (0, 0, 0), False, (38, 130)),
            ('Côté paume : poulies, fils (bleu), doigts à demi pliés', main, (45, 40, 30), True, (-35, -125)), ('De profil', main, (0, 0, 0), True, (2, -90)),
            ('Jeu d\'ESSAI à un doigt, vu du dos', essai, (0, 0, 0), True, (30, 130)), ('Jeu d\'essai, côté paume', essai, (45, 40, 30), True, (-35, -125))]
    for k, (titre, M, ang, cap, vue) in enumerate(vues):
        ax = fig.add_subplot(2, 3, k + 1, projection='3d'); PM.dessiner(ax, pieces(M, ang, cap), vue=vue, marge=0.62, cadre=cadre); ax.set_title(titre, fontsize=13, weight='bold')
    fig.savefig(os.path.join(D.OUT, 'apercu_paume_pieces.png'), dpi=80); print('image écrite')
