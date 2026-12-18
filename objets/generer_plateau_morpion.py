"""Plateau de morpion à DÉCOUPER et GRAVER au laser (xTool S1 de Nicolas, contreplaqué de 3 mm) : un fichier SVG en millimètres.
Le plateau se pose sur la table, son bord « côté robot » CONTRE le bord avant de la planche des bras, son encoche du milieu en
face d'un trait de crayon tracé au milieu des deux bras. La grille gravée tombe alors là où le programme la place
(PLATEAU_Y dans mes_reglages : centre de la grille à cette distance de la ligne des socles ; bord de la planche à 95 mm de
cette ligne, mesuré par Nicolas le 12/12/2026).
    python generer_plateau_morpion.py                 # cases de 70 mm, PLATEAU_Y = 230 (réglages actuels)
    python generer_plateau_morpion.py --case 90 --plateau-y 240
Couleurs : ROUGE = à découper (contour et encoche), BLEU = à graver en trait fin (grille, croix, numéros, repères).
PROTOTYPE : jamais découpé ; la surface utile de la machine et la taille des planches de Nicolas ne sont pas connues."""
import argparse, pathlib

BORD_PLANCHE = 95.0          # mm, de la ligne des socles au bord avant de la planche (Nicolas, 12/12/2026)
MARGE = 20.0                 # mm de bois autour de la grille (côtés et fond)
ENCOCHE = 4.0                # mm, profondeur de l'encoche en V du milieu
CHIFFRES = {                 # tracés au trait, sur une grille de 4 × 7
    '1': [[(1, 5.5), (2, 7), (2, 0)]], '2': [[(0, 6), (1, 7), (3, 7), (4, 6), (4, 4.5), (0, 0), (4, 0)]],
    '3': [[(0, 7), (4, 7), (2, 4), (3.2, 4), (4, 3), (4, 1), (3, 0), (1, 0), (0, 1)]], '4': [[(3, 0), (3, 7), (0, 2.3), (4, 2.3)]],
    '5': [[(4, 7), (0, 7), (0, 4), (3, 4), (4, 3), (4, 1), (3, 0), (0, 0)]],
    '6': [[(4, 7), (1.5, 7), (0, 5), (0, 1), (1, 0), (3, 0), (4, 1), (4, 3), (3, 4), (0, 4)]], '7': [[(0, 7), (4, 7), (1.5, 0)]],
    '8': [[(1, 4), (0, 5), (0, 6), (1, 7), (3, 7), (4, 6), (4, 5), (3, 4), (1, 4), (0, 3), (0, 1), (1, 0), (3, 0), (4, 1), (4, 3), (3, 4)]],
    '9': [[(4, 3), (1, 3), (0, 4), (0, 6), (1, 7), (3, 7), (4, 6), (4, 2), (2.5, 0), (0, 0)]]}

def plateau(case, plateau_y):
    """Renvoie (largeur, profondeur, coupes, gravures) ; repère du dessin : x vers la droite VU DE DERRIÈRE LES BRAS, y = distance
    au bord de la planche (0 = bord côté robot). Chaque tracé est une liste de points."""
    g = 3 * case
    recul = plateau_y - g / 2 - BORD_PLANCHE                     # du bord de la planche à la rangée proche
    if recul < 5: raise SystemExit(f'La rangée proche tomberait à {recul:.0f} mm de la planche : PLATEAU_Y trop petit pour ces cases.')
    L, P = g + 2 * MARGE, recul + g + MARGE; x0, y0 = MARGE, recul
    m = L / 2
    coupes = [[(0, 0), (m - ENCOCHE, 0), (m, ENCOCHE), (m + ENCOCHE, 0), (L, 0), (L, P), (0, P), (0, 0)]]
    grav = [[(x0, y0), (x0 + g, y0), (x0 + g, y0 + g), (x0, y0 + g), (x0, y0)]]
    for k in (1, 2):
        grav += [[(x0 + k * case, y0), (x0 + k * case, y0 + g)], [(x0, y0 + k * case), (x0 + g, y0 + k * case)]]
    centres = {}
    for k in range(9):                                           # case 1 = au fond à gauche vu du robot (morpion.centre_case)
        col, rang = k % 3, k // 3
        cx, cy = x0 + (col + 0.5) * case, y0 + g - (rang + 0.5) * case; centres[k + 1] = (cx, cy)
        grav += [[(cx - 4, cy), (cx + 4, cy)], [(cx, cy - 4), (cx, cy + 4)]]
        # numéro dans le coin de la case, lisible par le joueur assis EN FACE du robot (donc tourné d'un demi-tour ici)
        ox, oy, e = cx + case / 2 - 5, cy + case / 2 - 5, 1.0
        for trait in CHIFFRES[str(k + 1)]: grav.append([(ox - px * e, oy - py * e) for px, py in trait])
    if recul >= 12:                                              # flèche « ce bord contre la planche », de part et d'autre de l'encoche
        for s in (-1, 1): grav.append([(m + s * 14, recul / 2 + 3), (m + s * 20, recul / 2 - 3), (m + s * 26, recul / 2 + 3)])
    return L, P, coupes, grav, centres, (x0, y0, g)

def svg(L, P, coupes, grav):
    def chemin(pts): return 'M ' + ' L '.join(f'{x:.2f},{P - y:.2f}' for x, y in pts)      # y du dessin vers le haut
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{L:.1f}mm" height="{P:.1f}mm" viewBox="0 0 {L:.1f} {P:.1f}">\n'
            + ''.join(f'<path d="{chemin(c)}" fill="none" stroke="#ff0000" stroke-width="0.1"/>\n' for c in coupes)
            + ''.join(f'<path d="{chemin(c)}" fill="none" stroke="#0000ff" stroke-width="0.1"/>\n' for c in grav) + '</svg>\n')

def controler(case, plateau_y, L, P, centres, grille):
    """La grille gravée est-elle bien celle du programme ? Centre de la case 5 à PLATEAU_Y de la ligne des socles, au milieu du plateau."""
    import sys; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / 'bras'))
    import morpion as M
    M.CASE, M.CENTRE = case, (0.0, plateau_y)
    for k in range(9):
        X, Y = M.centre_case(k); cx, cy = centres[k + 1]
        assert abs((cx - L / 2) - X) < 1e-6 and abs((cy + BORD_PLANCHE) - Y) < 1e-6, (k, X, Y, cx, cy)
    x0, y0, g = grille; assert x0 >= MARGE - 1e-6 and y0 + g <= P - MARGE + 1e-6

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--case', type=float, default=70.0); ap.add_argument('--plateau-y', type=float, default=230.0)
    a = ap.parse_args()
    L, P, coupes, grav, centres, grille = plateau(a.case, a.plateau_y); controler(a.case, a.plateau_y, L, P, centres, grille)
    sortie = pathlib.Path(__file__).parent / 'sortie'; nom = f'plateau_morpion_cases{a.case:.0f}'
    (sortie / f'{nom}.svg').write_text(svg(L, P, coupes, grav), encoding='utf-8')
    try:
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(7, 7 * (P + 40) / (L + 20)))
        for c in coupes: ax.plot(*zip(*c), color='red', lw=1.6)
        for c in grav: ax.plot(*zip(*c), color='#1f4fd8', lw=0.9)
        ax.axhspan(-30, 0, color='#d9c7a3'); ax.text(L / 2, -17, 'planche des bras (bord avant)', ha='center', va='center', fontsize=9)
        ax.annotate('encoche : en face du trait\nau milieu des deux bras', (L / 2, ENCOCHE), (L * 0.72, grille[1] / 2 + 14 if grille[1] > 25 else 30), fontsize=8, arrowprops={'arrowstyle': '->'})
        ax.text(L / 2, P + 6, f'{L:.0f} mm', ha='center', fontsize=9); ax.text(-4, P / 2, f'{P:.0f} mm', rotation=90, va='center', ha='right', fontsize=9)
        ax.set_title(f'Plateau de morpion, cases de {a.case:.0f} mm : rouge = découper, bleu = graver\n(vu de dessus, le robot est en bas ; numéros lisibles par le joueur en face)', fontsize=9)
        ax.set_aspect('equal'); ax.set_xlim(-14, L + 6); ax.set_ylim(-30, P + 14); ax.axis('off'); fig.savefig(sortie / f'{nom}.png', dpi=130, bbox_inches='tight')
    except ImportError: pass
    print(f'{nom}.svg : {L:.0f} × {P:.0f} mm, grille de {3 * a.case:.0f} mm, rangée proche à {grille[1]:.0f} mm du bord côté robot. Contrôle des 9 centres : bon.')

if __name__ == '__main__': main()
