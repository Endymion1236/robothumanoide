"""Enregistre où sont collés les 4 marqueurs (table.json). À refaire seulement si on déplace les marqueurs ou le bras.
Toutes les mesures se prennent à la règle, en millimètres, de CENTRE de marqueur à centre de marqueur."""
import json
import table as T

def nombre(q):
    while True:
        try: return float(input(q).replace(',', '.'))
        except ValueError: print('   un nombre en millimètres, par exemple 400')

print(__doc__)
print('Place-toi DERRIÈRE le bras. Les marqueurs : 0 près à gauche, 1 près à droite, 2 au fond à droite, 3 au fond à gauche.')
r = {'largeur': nombre('Largeur : distance entre les centres des marqueurs 0 et 1 (mm) : '),
     'profondeur': nombre('Profondeur : distance entre les centres des marqueurs 0 et 3 (mm) : ')}
print('\nPosition du marqueur 0 par rapport à l\'AXE du socle (le centre du plateau tournant) :')
g = nombre('  de combien le centre du marqueur 0 est-il À GAUCHE de l\'axe du socle (mm ; s\'il est à droite, mets un nombre négatif) : ')
print('  Maintenant dans l\'autre sens : en partant du centre du plateau tournant et en allant TOUT DROIT devant le bras (vers le fond')
print('  de la table), de combien de mm faut-il avancer pour arriver à la hauteur du marqueur 0 ? (règle posée dans l\'axe du bras au repos)')
r['x0'] = -g; r['y0'] = nombre('  de combien est-il EN AVANT de l\'axe du socle (mm) : ')
# Contrôle des DEUX AUTRES marqueurs (demande de Nicolas, 10/12/2026 : « ça ne me demande pas les mesures avec les autres marqueurs »).
# Jusque-là le programme supposait un rectangle parfait : si le marqueur 1 ou 2 est collé 2 cm de travers, tout le côté droit est faux.
print('\nContrôle des autres marqueurs (4 mesures de plus, de centre à centre). Entrée seule à la première = passer ce contrôle.')
rep = input('  Côté droit : distance entre les marqueurs 1 et 2 (mm) : ').strip().replace(',', '.')
if rep:
    try:
        cd = float(rep); fond = nombre('  Fond : distance entre les marqueurs 3 et 2 (mm) : ')
        d02 = nombre('  Diagonale : distance entre les marqueurs 0 (près à gauche) et 2 (au fond à droite) (mm) : ')
        d13 = nombre('  Autre diagonale : distance entre les marqueurs 1 (près à droite) et 3 (au fond à gauche) (mm) : ')
        c2, c3 = T.coins_mesures(r['largeur'], r['profondeur'], cd, d02, d13)
        ecart_fond = abs(((c2[0] - c3[0]) ** 2 + (c2[1] - c3[1]) ** 2) ** 0.5 - fond)
        travers = max(abs(c2[0] - r['largeur']), abs(c2[1] - r['profondeur']), abs(c3[0]), abs(c3[1] - r['profondeur']))
        if ecart_fond > 6: print(f'  ATTENTION : ces mesures ne vont pas ensemble (le fond ferait {fond + ecart_fond:.0f} ou {fond - ecart_fond:.0f} mm au lieu de {fond:.0f}). Je garde le rectangle ; reprends les mesures.')
        else:
            r['coins'] = {'2': [round(c2[0], 1), round(c2[1], 1)], '3': [round(c3[0], 1), round(c3[1], 1)]}
            print(f'  Les marqueurs sont à {travers:.0f} mm au plus d\'un rectangle parfait' + (' : j\'en tiens compte.' if travers >= 3 else ' : c\'est bon.'))
    except ValueError as e: print('  Mesures impossibles (' + str(e) + ') : je garde le rectangle ; reprends-les.')
T.FICHIER.write_text(json.dumps(r, indent=1), encoding='utf-8')
print('\nEnregistré. Les 4 centres, dans le repère du bras (X à droite, Y en avant) :')
for i, (x, y) in T.coins_table(r).items(): print(f'   marqueur {i} : X = {x:+.0f} mm, Y = {y:+.0f} mm')
