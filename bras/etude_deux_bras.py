"""ÉTUDE (calcul seulement, rien ne bouge) : où poser le plateau du morpion pour que DEUX bras se le partagent.
Bras 2 à gauche (origine), bras 1 à droite à D mm (vu de derrière les bras), tous deux sur la planche (épaule à 199 mm).
Pour chaque case : 2 = le bras 2 l'atteint, 1 = le bras 1, B = les deux, . = aucun. Une case compte si elle ET quatre points
à 15 mm autour sont atteignables (marge). Réglages comptés : AVANCE 5 pour le bras 2 (V5), 30 pour le bras 1 (V4).
Lancer : python etude_deux_bras.py [D] ...   ou, pour d'autres cases que 70 mm : python etude_deux_bras.py 450 --case 90"""
import math, sys
import piloter_bras as B, geometrie as G
B.regler_longueurs([1, 2, 3, 4, 5, 6]); H, CASE = 199.0, 70.0
BRAS = {2: (-61.5, 5.0), 1: (-53.5, 30.0)}             # plan du bras (mm), AVANCE (mm)
def un_point(x, y, plan, avance):
    G.DECALAGE_BRAS = plan; r = math.hypot(x, y)
    if r < 1: return False
    for i in (G.inclinaisons_pour(40.0) or G.INCLINAISONS):
        try: G.prise_et_approche(x * (r + avance) / r, y * (r + avance) / r, H, i); return True
        except G.HorsDePortee: pass
    return False
def atteint(x, y, bras): return all(un_point(x + dx, y + dy, *BRAS[bras]) for dx, dy in ((0, 0), (15, 0), (-15, 0), (0, 15), (0, -15)))
def plateau(D, yc):
    g = []
    for lig in (1, 0, -1):
        for col in (-1, 0, 1):
            x, y = D / 2 + col * CASE, yc + lig * CASE; a, b = atteint(x, y, 2), atteint(x - D, y, 1)
            g.append('B' if a and b else '2' if a else '1' if b else '.')
    return ' / '.join(''.join(g[i:i + 3]) for i in (0, 3, 6))
if __name__ == '__main__':
    args = sys.argv[1:]
    if '--case' in args: k = args.index('--case'); CASE = float(args[k + 1]); del args[k:k + 2]; print(f'Cases de {CASE:.0f} mm')
    for D in [float(a) for a in args] or [400.0, 450.0, 500.0]:
        print(f'--- {D:.0f} mm entre les axes des deux socles (fond / milieu / près) ---')
        for yc in range(200, 341, 10):
            s = plateau(D, yc); print(f'  centre du plateau à Y = {yc} mm : {s}' + ('' if '.' not in s else f'   ← {s.count(".")} case(s) hors de portée'))
