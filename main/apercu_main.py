"""Aperçu de la future main à 5 doigts de Câlin (demande de Nicolas, 29/11/2026) : MAQUETTE EN FORMES SIMPLES pour juger de
l'allure, RIEN n'est dessiné en pièces ni calculé (pas de mécanisme, pas de moteurs, pas de visserie). Idées reprises de la
discussion du 28/11/2026 : main un peu plus petite qu'une main d'adulte, index et pouce indépendants, les trois autres doigts
couplés, mécanisme caché dans les doigts et la paume. Les phalanges sont celles du doigt d'essai (generer_doigt.py), mises à
l'échelle. Lancer : python apercu_main.py → sortie/apercu_main_5_doigts.png"""
import sys, os, math
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); sys.path.insert(0, os.path.join(ICI, '..', 'epaule'))
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import manifold3d as mf
import plan_montage_epaule_outils as PM
import generer_doigt as D

PAS = 17.5                                   # entraxe des doigts
DOIGTS = [('index', 1.5 * PAS, 0.98, 0.0), ('majeur', 0.5 * PAS, 1.06, 2.0), ('annulaire', -0.5 * PAS, 0.98, 0.0), ('auriculaire', -1.5 * PAS, 0.82, -4.0)]   # nom, y, échelle, recul
ROBE, CLAIR, SABOT, GANT = '#d9a441', '#f0d9a0', '#5a4632', '#8a6a3a'

def chaine(phalanges, longueurs, angles, ech=1.0):
    """Une suite de phalanges pliées (angles en degrés, > 0 = vers la paume), l'axe de la première à l'origine."""
    out, transf = [], []
    for ph, L, a in zip(phalanges, longueurs, angles):
        p = ph.scale((ech, 1, 1)).rotate((0, a, 0))
        for (a2, L2) in reversed(transf): p = p.translate((L2, 0, 0)).rotate((0, a2, 0))
        out.append(p); transf.append((a, L * ech))
    return out

def paume():
    coins = [(-78, -30), (-78, 26), (-6, -34), (-6, 35), (-40, -37), (-40, 37)]
    m = mf.Manifold()
    for x, y in coins: m += mf.Manifold.cylinder(22, 7, 7, 32).translate((x, y, -11))
    m = m.hull()
    poignet = mf.Manifold.cylinder(26, 21, 24, 48).rotate((0, 90, 0)).translate((-104, -2, 0)).scale((1, 1, 0.62))
    return m, poignet

def main_(angles_doigts, angles_pouce):
    """angles_doigts : {nom: (a1, a2, a3)} ; angles_pouce : (écartement, a1, a2)."""
    p, poignet = paume(); pcs = [(poignet, GANT), (p, ROBE)]
    for nom, y, ech, recul in DOIGTS:
        for k, m in enumerate(chaine(D.PHALANGES, D.LONGUEURS, angles_doigts[nom], ech)):
            pcs.append((m.translate((recul, y, 0)), CLAIR if k < 2 else SABOT))
    ec, a1, a2 = angles_pouce                                                  # pouce : 2 phalanges, sur le côté de l'index, opposé aux autres
    for k, m in enumerate(chaine(D.PHALANGES[1:], D.LONGUEURS[1:], (a1, a2), 1.25)):
        m = m.rotate((-75, 0, 0)).rotate((0, 0, ec)).translate((-48, 38, -4))
        pcs.append((m, CLAIR if k == 0 else SABOT))
    return pcs

OUVERTE = {n: (4, 6, 6) for n, *_ in DOIGTS}
POSES = [('Main ouverte, vue du dos', OUVERTE, (55, 8, 8), (38, 125)),
         ('Main ouverte, côté paume', OUVERTE, (55, 8, 8), (-32, -60)),
         ('Montrer du doigt', {'index': (2, 3, 3), 'majeur': (80, 85, 60), 'annulaire': (80, 85, 60), 'auriculaire': (80, 85, 60)}, (20, 45, 55), (30, 122)),
         ('Pincer entre le pouce et l\'index', {'index': (48, 40, 28), 'majeur': (14, 12, 10), 'annulaire': (14, 12, 10), 'auriculaire': (14, 12, 10)}, (12, 38, 42), (26, 118)),
         ('Tenir (les quatre doigts se referment)', {n: (48, 52, 40) for n, *_ in DOIGTS}, (22, 34, 40), (22, 124)),
         ('Saluer', {'index': (0, 2, 2), 'majeur': (0, 2, 2), 'annulaire': (0, 2, 2), 'auriculaire': (0, 2, 2)}, (70, 4, 4), (62, -90))]

if __name__ == '__main__':
    fig = plt.figure(figsize=(16.5, 10.6)); fig.patch.set_facecolor('white')
    fig.suptitle('Main de Câlin à 5 doigts : MAQUETTE en formes simples, pour juger de l\'allure (rien n\'est encore dessiné en pièces)', fontsize=17, weight='bold', y=0.985)
    for k, (titre, doigts, pouce, vue) in enumerate(POSES):
        ax = fig.add_subplot(2, 3, k + 1, projection='3d'); PM.dessiner(ax, main_(doigts, pouce), vue=vue, marge=0.62, cadre=(-118, 78, -70, 78, -70, 60))
        ax.set_title(titre, fontsize=14, weight='bold')
    fig.text(0.03, 0.03, 'Paume ≈ 75 × 70 × 22 mm, doigts de 58 à 74 mm : une main d\'enfant de 8-10 ans, à l\'échelle du bras de Câlin. Index et pouce indépendants ; majeur, annulaire et auriculaire bougent ensemble.\n'
             'Couleurs : la robe palomino de Câlin, bouts de doigts foncés. Le mécanisme (biellettes ou fils) et les moteurs seraient cachés dans les doigts et la paume ; l\'habillage en tissu viendrait par-dessus.', fontsize=12.5)
    fig.subplots_adjust(left=0.0, right=1.0, top=0.93, bottom=0.09, hspace=0.08, wspace=0.0)
    fig.savefig(D.OUT / 'apercu_main_5_doigts.png', dpi=95); print('ok')
