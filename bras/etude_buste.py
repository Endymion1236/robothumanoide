"""ÉTUDE (calcul seulement, rien ne bouge) : portée des deux bras montés sur un BUSTE (Câlin V4), avec le modèle exact du bras
(geometrie.py, celui du morpion). Demande de Nicolas du 30/12/2026.

Montage étudié : le module « socle tournant + bâti d'épaule » actuel, RETOURNÉ (accroché sous une barre du haut du buste), axe du
socle vertical. Retourné, la course de l'épaule passe de « −30° à +90° » (bâti dessous) à « −90° à +30° » (bras pendant jusqu'à 30°
au-dessus de l'horizontale), sans redessiner le bâti. Le plan du bras change de côté (module retourné autour de l'axe avant-arrière).
Autre montage comparé : modules POSÉS sur une console de chaque côté (course −30° à +80° comme aujourd'hui). Variantes : épaules
au milieu de la profondeur du buste ou au ras de sa face avant (AVANT_BUSTE), bras gauche identique au droit ou EN MIROIR.
Comparaison : la planche actuelle (socles posés, épaule à 199 mm, 450 mm entre les socles).

Buste : 200 mm de large × 150 mm de profondeur (ossature V4), centré entre les deux socles ; aucun point du bras (segments de
28 mm de rayon, mâchoires) ne doit y entrer, à 10 mm près. Pince V5 sur les deux bras (AVANCE 5), pion de 40 mm, cases de 90 mm.
Une case compte si elle ET quatre points à 15 mm autour sont saisissables, avec la prise et son approche hors du buste.
Lancer : python etude_buste.py"""
import math
import piloter_bras as B, geometrie as G, test_epaule as E, obstacles as OB
B.regler_longueurs([1, 2, 3, 4, 5, 6])
LARGEUR, PROFONDEUR, MARGE = 200.0, 150.0, 10.0
AVANT_BUSTE = 75.0        # mm : face avant du buste devant la ligne des épaules (75 = épaules au milieu de la profondeur)
CASE, AVANCE = 90.0, 5.0
EMPILEMENT = 179.0        # du dessous du socle à l'axe de l'épaule (78 socle + 6 pied + 95 bâti, notes du projet ; jamais mesuré monté)
PLANS = {'g': -61.5, 'd': -53.5}     # plan du bras par rapport à l'axe de son socle, socle POSÉ (bras 2 à gauche, bras 1 à droite)

def regler(montage):
    if montage == 'retourne': E.BAS, G.EPAULE_MAX = -90, 30
    else: E.BAS, G.EPAULE_MAX = -30, 80

def dans_buste(pts, sx, buste):
    if not buste: return False
    for x, y, z, r in pts:
        if abs(x + sx) < LARGEUR / 2 + r + MARGE and AVANT_BUSTE - PROFONDEUR - r - MARGE < y < AVANT_BUSTE + r + MARGE: return True
    return False

def saisit(x, y, sx, plan, H, buste):
    """Le bras dont le socle est en (sx, 0) saisit-il un pion en (x, y) ? x à droite, y vers l'avant, mm."""
    G.DECALAGE_BRAS = plan; lx, ly = x - sx, y; r = math.hypot(lx, ly)
    if r < 1: return False
    for i in (G.inclinaisons_pour(40.0) or G.INCLINAISONS):
        try: prise, haut = G.prise_et_approche(lx * (r + AVANCE) / r, ly * (r + AVANCE) / r, H, i)
        except G.HorsDePortee: continue
        if any(dans_buste(OB.points_du_bras(a['socle'], a['epaule'], a['coude'], a['flexion'], H), sx, buste) for a in (prise, haut)): continue
        return True
    return False

def bras_du_buste(ecart, montage, miroir=False):
    """miroir : le bras gauche est imprimé en miroir du droit (son plan passe de l'autre côté de l'axe de son socle)."""
    s = -1 if montage == 'retourne' else 1          # retourné : le plan du bras passe de l'autre côté de l'axe du socle
    return {'g': (-ecart / 2, s * PLANS['g'] * (-1 if miroir else 1)), 'd': (ecart / 2, s * PLANS['d'])}

def case(x, y, H, bras, buste):
    pts = ((0, 0), (15, 0), (-15, 0), (0, 15), (0, -15))
    return ''.join(k for k, (sx, p) in bras.items() if all(saisit(x + dx, y + dy, sx, p, H, buste) for dx, dy in pts))

def plateau(yc, H, bras, buste):
    g = []
    for lig in (1, 0, -1):
        for col in (-1, 0, 1):
            k = case(col * CASE, yc + lig * CASE, H, bras, buste); g.append('B' if len(k) == 2 else 'G' if k == 'g' else 'D' if k == 'd' else '.')
    return ' / '.join(''.join(g[i:i + 3]) for i in (0, 3, 6))

def surface(H, bras, buste, pas=20):
    """Surface de table (cm²) où au moins un bras saisit un pion, devant le buste."""
    n = 0
    for x in range(-400, 401, pas):
        for y in range(int(AVANT_BUSTE + 20), 501, pas):
            if any(saisit(x, y, sx, p, H, buste) for sx, p in bras.values()): n += 1
    return n * pas * pas / 100

def meilleur(H, bras, buste):
    """Centre du plateau (Y, mm) qui donne le plus de cases ; rangée proche au moins à 20 mm devant le buste."""
    best = None
    for yc in range(int(AVANT_BUSTE + 20 + CASE * 1.5), 451, 10):
        s = plateau(yc, H, bras, buste); n = 9 - s.count('.')
        if best is None or n > best[0]: best = (n, yc, s)
    return best

if __name__ == '__main__':
    import sys
    print('Repère : x à droite, y vers l\'avant (mm), depuis la ligne des épaules. G = bras gauche, D = bras droit, B = les deux.')
    print('Plateau lu « fond / milieu / près », vu de derrière le robot. Surface : table saisissable devant le buste.\n')
    regler('pose'); bras = bras_du_buste(450, 'pose')
    n, yc, s_ = meilleur(199, bras, False)
    print(f'RÉFÉRENCE, planche actuelle (socles posés, épaule à 199 mm, 450 mm, pas de buste) : {n}/9, centre Y = {yc} : {s_} ; '
          f'{surface(199, bras, False):.0f} cm²\n')
    for montage in ('retourne', 'pose'):
        regler(montage)
        print('=== Modules', 'RETOURNÉS sous la barre du haut (épaule de −90° à +30°)' if montage == 'retourne' else
              'POSÉS sur une console de chaque côté, comme sur la planche (épaule de −30° à +80°)', '===')
        for avant in (75.0, 0.0):
            AVANT_BUSTE = avant
            for miroir in (False, True):
                print(f'  -- épaules {"au milieu de la profondeur du buste" if avant else "au ras de la face avant du buste"}, '
                      f'bras gauche {"EN MIROIR" if miroir else "identique au droit"} --')
                for ecart in (350, 450):
                    for H in (250, 300, 345, 400):
                        bras = bras_du_buste(ecart, montage, miroir); n, yc, s_ = meilleur(H, bras, True)
                        print(f'     {ecart} mm, épaule à {H} : {n}/9, centre Y = {yc} : {s_} ; {surface(H, bras, True):.0f} cm²')
