"""Tête de Câlin : MAQUETTE d'implantation, avec les cotes MESURÉES par Nicolas (webcam UGREEN, anneaux de LED,
micro-servos MF90, plateau de tête du cou). Deux vues à l'échelle : de face et de profil. Aucune pièce n'est dessinée :
ce schéma sert à valider où va chaque élément avant de dessiner le crâne.   python apercu_implantation.py"""
from pathlib import Path
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch, Polygon

# ---- cotes mesurées (mm), voir CLAUDE.md ----
CRANE = (160.0, 120.0, 150.0)            # largeur, profondeur, hauteur : validé par Nicolas le 14/12/2026
WEBCAM = (81.5, 23.6, 25.8)              # corps : longueur, épaisseur, hauteur
WEBCAM_H_TOTALE, PINCE = 45.8, 42.4      # corps + rotule + pince repliée ; largeur de la pince
ANNEAU = (49.6, 35.9, 2.8)               # Ø extérieur, Ø du trou, épaisseur
MF90 = (22.4, 11.9, 22.1)                # boîtier ; pattes 32,1 ; dessus de la croix à 15,2 des pattes
MF90_PATTES, MF90_H = 32.1, 15.4 + 15.2  # hauteur du dessous du boîtier au dessus de la croix : 30,6
PLATEAU = (70.0, 60.0, 6.0)              # plateau de tête du cou : largeur (Y), avant-arrière (X), épaisseur
# ---- implantation PROPOSÉE (rien de mesuré : c'est le choix à valider) ----
Z_YEUX, ECART_YEUX = 64.0, 92.0          # hauteur du centre des yeux, distance entre leurs centres
Z_CAM = 97.0                             # dessous du corps de la webcam (elle pend sous sa pince, vissée à un toit)
OREILLE_Y, Z_OREILLE = 52.0, CRANE[2] - MF90_H - 2
Z_MACHOIRE = 14.0
assert Z_CAM + WEBCAM_H_TOTALE <= CRANE[2] - 4, 'la webcam et sa pince dépassent du crâne'
assert Z_YEUX + ANNEAU[0] / 2 <= Z_CAM - 3, 'les yeux touchent la webcam'
COUL = {'crane': '#f3e3b6', 'cam': '#e0602a', 'oeil': '#3fa7d6', 'servo': '#5b6fd6', 'plateau': '#e8c020', 'machoire': '#9b6fd0', 'esp': '#7fb069'}

def boite(ax, x, y, l, h, c, nom=None, **k):
    ax.add_patch(Rectangle((x, y), l, h, fc=c, ec='#222', lw=1.2, alpha=0.9, **k))
    if nom: ax.text(x + l / 2, y + h / 2, nom, ha='center', va='center', fontsize=8.5, weight='bold')
def cote(ax, x0, y0, x1, y1, txt, dec=(0, 0)):
    ax.annotate('', (x0, y0), (x1, y1), arrowprops=dict(arrowstyle='<->', color='#555', lw=1))
    ax.text((x0 + x1) / 2 + dec[0], (y0 + y1) / 2 + dec[1], txt, ha='center', va='center', fontsize=8.5, color='#333', bbox=dict(fc='white', ec='none', pad=1))

def face(ax):
    L, P, H = CRANE
    ax.add_patch(FancyBboxPatch((-L / 2, 0), L, H, boxstyle='round,pad=0,rounding_size=38', fc=COUL['crane'], ec='#8a6a20', lw=2))
    boite(ax, -PLATEAU[0] / 2, -PLATEAU[2], PLATEAU[0], PLATEAU[2], COUL['plateau'])
    ax.text(0, -PLATEAU[2] - 7, 'plateau de tête du cou (70 × 60)', ha='center', fontsize=8.5)
    for s in (1, -1):                                                         # yeux
        ax.add_patch(Circle((s * ECART_YEUX / 2, Z_YEUX), ANNEAU[0] / 2, fc=COUL['oeil'], ec='#222', lw=1.2))
        ax.add_patch(Circle((s * ECART_YEUX / 2, Z_YEUX), ANNEAU[1] / 2, fc='#1d1d1d', ec='#222'))
        boite(ax, s * OREILLE_Y - MF90[1] / 2, Z_OREILLE, MF90[1], MF90[2], COUL['servo'])       # servo d'oreille, vu de bout
        ax.add_patch(Polygon([(s * OREILLE_Y - 16, H - 2), (s * OREILLE_Y + 16, H - 2), (s * (OREILLE_Y + 6), H + 62)], fc='#e9cf8f', ec='#8a6a20', lw=1.5))
    ax.text(ECART_YEUX / 2 + 2, Z_YEUX - 36, 'anneau de LED\nØ 49,6 (trou 35,9)', ha='center', fontsize=8.5)
    boite(ax, -WEBCAM[0] / 2, Z_CAM, WEBCAM[0], WEBCAM[2], COUL['cam'])
    ax.text(-26, Z_CAM + 5, 'webcam', fontsize=8.5, weight='bold', ha='center'); ax.text(24, Z_CAM + 5, '81,5 × 25,8', fontsize=8.5, ha='center')
    boite(ax, -PINCE / 2, Z_CAM + WEBCAM[2], PINCE, WEBCAM_H_TOTALE - WEBCAM[2], '#f0a27e')
    ax.add_patch(Circle((0, Z_CAM + WEBCAM[2] / 2 - 0), 5, fc='#111'))
    boite(ax, -MF90_PATTES / 2, Z_MACHOIRE, MF90_PATTES, MF90[1], COUL['machoire'], 'servo de mâchoire')
    ax.text(OREILLE_Y + 30, H + 30, 'oreille\nmobile', fontsize=8.5, ha='left')
    cote(ax, -L / 2, -22, L / 2, -22, '160'); cote(ax, L / 2 + 14, 0, L / 2 + 14, H, '150', (9, 0))
    cote(ax, -ECART_YEUX / 2, Z_YEUX, ECART_YEUX / 2, Z_YEUX, f'{ECART_YEUX:.0f}')
    ax.set_title('Vue de FACE', fontsize=13, weight='bold')

def profil(ax):
    L, P, H = CRANE                                                            # avant = à droite
    ax.add_patch(FancyBboxPatch((-P / 2, 0), P, H, boxstyle='round,pad=0,rounding_size=34', fc=COUL['crane'], ec='#8a6a20', lw=2))
    ax.add_patch(FancyBboxPatch((P / 2 - 20, 4), 78, 66, boxstyle='round,pad=0,rounding_size=26', fc=COUL['crane'], ec='#8a6a20', lw=2))    # museau
    ax.text(P / 2 + 30, 50, 'museau', ha='center', fontsize=9)
    boite(ax, -PLATEAU[1] / 2 - 8, -PLATEAU[2], PLATEAU[1], PLATEAU[2], COUL['plateau'])
    xf = P / 2 - 6                                                             # face avant intérieure
    boite(ax, xf - WEBCAM[1], Z_CAM, WEBCAM[1], WEBCAM[2], COUL['cam'], 'webcam')
    boite(ax, xf - WEBCAM[1] - 18, Z_CAM + WEBCAM[2], PINCE, WEBCAM_H_TOTALE - WEBCAM[2], '#f0a27e')
    ax.text(xf - 30, Z_CAM + WEBCAM_H_TOTALE + 4, 'pince vissée sous un toit', ha='center', fontsize=8)
    boite(ax, xf - ANNEAU[2] - 1, Z_YEUX - ANNEAU[0] / 2, ANNEAU[2] + 1, ANNEAU[0], COUL['oeil'])
    ax.text(xf - 26, Z_YEUX, 'œil : anneau\nà plat derrière\nun dôme', ha='center', va='center', fontsize=8)
    boite(ax, -30, Z_OREILLE, MF90[0], MF90[2], COUL['servo'], 'oreille')
    ax.add_patch(Polygon([(-34, H - 2), (-2, H - 2), (-12, H + 62)], fc='#e9cf8f', ec='#8a6a20', lw=1.5))
    boite(ax, P / 2 - 8, Z_MACHOIRE, MF90[0], MF90[2], COUL['machoire'], 'mâchoire')
    boite(ax, -P / 2 + 8, 30, 12, 52, COUL['esp'])
    ax.text(-P / 2 + 14, 88, 'ESP32\n+ borniers', ha='center', fontsize=8)
    ax.text(-P / 2 - 6, 60, 'ARRIÈRE', rotation=90, va='center', ha='right', fontsize=9, color='#777')
    ax.text(P / 2 + 66, 100, 'AVANT →', fontsize=9, color='#777')
    cote(ax, -P / 2, -22, P / 2, -22, '120')
    ax.set_title('Vue de PROFIL (l\'avant à droite)', fontsize=13, weight='bold')

if __name__ == '__main__':
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(16, 9.5)); fig.patch.set_facecolor('white')
    fig.suptitle('Tête de Câlin : où va chaque élément (MAQUETTE à l\'échelle, cotes mesurées ; rien n\'est encore dessiné en pièces)', fontsize=15, weight='bold')
    face(a1); profil(a2)
    for ax in (a1, a2): ax.set_aspect('equal'); ax.set_xlim(-125, 150); ax.set_ylim(-45, 225); ax.axis('off')
    poids = 88 + 4 * 12
    fig.text(0.03, 0.03, f'Mesuré : webcam 88 g, micro-servo MF90 12 g → {poids} g pour la webcam et 4 servos (le cou est calculé pour ≈ 500 g de tête en tout).\n'
             'Proposé : 2 servos pour les oreilles, 1 pour la mâchoire, 1 en réserve. Les yeux clignent par leurs LED (pas de paupières).\n'
             'Places, écart des yeux et museau : PROPOSITION à valider, pas des mesures.', fontsize=11.5)
    out = Path(__file__).parent / 'sortie' / 'apercu_implantation.png'; fig.savefig(out, dpi=95); print('ok', out)
