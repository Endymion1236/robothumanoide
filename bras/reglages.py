"""Les réglages de la pince et des pions, dans un fichier texte que Nicolas modifie au Bloc-notes : bras/mes_reglages.txt
(double-clic pour l'ouvrir). Lu par trier.py et jouer_morpion.py quand ils sont lancés avec --reglages (trier_pions.bat,
morpion_pions.bat). Le fichier est créé au premier lancement et n'est pas dans le dépôt : une mise à jour ne l'écrase pas.
Avant le 28/11/2026 c'était un fichier .bat ouvert par REGLAGES.bat : l'antivirus de Nicolas (Avast) l'a mis en quarantaine
(fausse alerte « IDP.Generic » sur un .bat qui en copie un autre et lance le Bloc-notes). Un .txt lu par Python n'alerte rien."""
from pathlib import Path

FICHIER = Path(__file__).with_name('mes_reglages.txt')
ANCIEN = Path(__file__).with_name('mes_reglages.bat')
# nom dans le fichier → (option du programme, valeur de départ, explication)
REGLAGES = [
    ('HAUTEUR', 'hauteur', 40.0, ['Hauteur des pions, en mm (60 pour les objets d\'essai, 40 pour les pions raccourcis).']),
    ('HAUTEUR_ADVERSE', 'hauteur_adverse', 60.0, ['Morpion : hauteur, en mm, de la PLUS HAUTE des pièces de Nicolas. Le bras passe au-dessus d\'elles.']),
    ('MACHOIRE_FIXE', 'machoire_fixe', 32.0, ['Distance, en mm, entre la mâchoire FIXE (celle de droite, tapis compris) et le milieu de l\'avant-bras.',
                                             'À la prise : la mâchoire de DROITE passe trop près du pion -> baisse de 3. Celle de GAUCHE trop près -> monte de 3.']),
    ('DECALE', 'decale', 6.0, ['Après avoir lâché un pion, la pince s\'écarte de ce nombre de mm vers la droite avant de remonter.',
                               'Le pion accroche encore à droite en remontant -> monte à 10. Il est bousculé -> baisse à 3 ou 0.']),
    ('APPUI', 'appui', 12.0, ['Avant de lâcher un pion, la pince descend encore de ce nombre de mm au plus pour l\'appuyer sur la table.',
                              'Le pion est posé trop près ou trop loin dans sa case, ou il est écrasé -> essaie 6, puis 0 (aucun appui).']),
    ('AVANCE', 'avance', 0.0, ['La pince va ce nombre de mm PLUS LOIN, à la prise comme à la pose (négatif = moins loin).',
                              'Le pion est pris du BOUT des mâchoires et finit par glisser -> mets 10, puis 15. Il bute au fond de la pince -> baisse de 5.']),
    ('LEVER', 'lever', 0.0, ['La pince travaille ce nombre de mm PLUS HAUT au-dessus de la table (prise et pose).',
                            'Le bout des mâchoires touche ou frotte la table quand la pince descend -> mets 5, puis 8. Le pion est pris trop haut -> reviens vers 0.']),
    ('VISEE_COTE', 'visee_cote', 0.0, ['0 = l\'apprentissage (touche A) ne corrige que la distance. 1 = il corrige aussi le CÔTÉ (gauche / droite).',
                                      'À mettre à 1 quand les pions arrivent toujours du même côté de leur case ; à remettre à 0 si la visée se dégrade.']),
    ('PRISE_DISTANCE', 'prise_distance', 1.0, ['1 = pour SAISIR un pion, la pince utilise la distance apprise par la touche A (comme avant).',
                                              '0 = elle ne l\'utilise que pour POSER. À mettre à 0 si, après A, les pions sont pris par le bord bas des mâchoires et lâchés.']),
    ('POSE_HAUTE', 'pose_haute', 15.0, ['Morpion : quand la pince passerait trop bas au-dessus d\'une de tes pièces, le pion est lâché ce nombre de mm PLUS HAUT.',
                                       'Le dessous des mâchoires touche encore ta pièce en posant derrière elle -> mets 25. Le pion lâché se couche -> baisse de 5.']),
    ('REHAUSSE', 'rehausse', 0.0, ['Le SOCLE du bras est posé ce nombre de mm PLUS HAUT que la table où sont les pions (0 = socle posé sur la table).',
                                  'Socle vissé sur une planche de 20 mm posée sur la table, plateau resté sur la table -> mets 20. Puis refais la visée (touche A).']),
    ('ECART', 'ecart', 55.0, ['La pince s\'ouvre de ce nombre de mm DE PLUS que l\'objet, pour le prendre et pour le lâcher (20 à 55).',
                             'Elle s\'écarte trop (elle touche ce qu\'il y a à côté) -> essaie 40, puis 30. Elle accroche le pion en descendant ou en remontant -> remonte de 10.']),
    ('PLATEAU_X', 'plateau_x', 0.0, ['Morpion : centre du plateau (case du milieu), en mm À DROITE de l\'axe du socle, vu de derrière le bras (négatif = à gauche).',
                                    '0 = plateau droit devant le bras. Plateau commun aux deux bras : 225 pour le bras 2 (à gauche), -225 pour le bras 1 (à droite).']),
    ('PLATEAU_Y', 'plateau_y', 350.0, ['Morpion : centre du plateau, en mm DEVANT l\'axe du socle. 350 = un bras seul ; 230 = plateau commun aux deux bras.',
                                      'Après un changement : relance, regarde que la grille bleue tombe entre les marqueurs, puis refais la visée (touche A).']),
    ('CASE', 'case', 70.0, ['Morpion : taille d\'une case en mm (60 à 100). 70 = plateau de 21 cm ; 90 = plateau de 27 cm, plus de place entre les pièces.',
                           'Plateau commun aux deux bras avec des cases de 90 : mets aussi PLATEAU_Y=240. Puis refais la visée (touche A).']),
    ('RESERVE_LOIN', 'reserve_loin', 0.0, ['Morpion : les ronds de réserve (où attendent les pions de Câlin) sont tenus ce nombre de mm PLUS LOIN du plateau (0 à 60).',
                                         'Réserve trop proche des cases -> essaie 20, puis 30. Trop grand : il reste moins de ronds (le programme dit combien). À deux bras : celui du bras 2 vaut pour les deux.']),
    ('VITESSE', 'vitesse', 300.0, ['Morpion : vitesse des grands mouvements du bras (150 à 600). 300 = comme avant.',
                                  'Pour aller plus vite : 400, puis 500, un palier à la fois. Les pions arrivent moins juste ou glissent, le bras tremble à l\'arrivée -> reviens au palier d\'avant.']),
    ('DECALE_PRISE', 'decale_prise', 0.0, ['Retouche de la visée de prise, en mm vers la droite (négatif = vers la gauche). Laisse 0 en temps normal.']),
]

def _lire(chemin):
    vals = {}
    for ligne in chemin.read_text(encoding='utf-8', errors='replace').splitlines():
        ligne = ligne.strip()
        if ligne.lower().startswith('set '): ligne = ligne[4:]                 # ancien fichier .bat : « set NOM=valeur »
        if not ligne or ligne[0] in '#;' or ligne.lower().startswith(('rem', '@')) or '=' not in ligne: continue
        nom, _, val = ligne.partition('=')
        try: vals[nom.strip().upper()] = float(val.strip().replace(',', '.'))
        except ValueError: pass
    return vals

def _ecrire(vals):
    lignes = ['# RÉGLAGES DE LA PINCE ET DES PIONS (tri et morpion)', '# Change seulement le NOMBRE après le signe =. Enregistre (Ctrl+S), ferme, puis relance.', '']
    for nom, _, defaut, aide in REGLAGES:
        v = vals.get(nom, defaut)
        lignes += [f'# {a}' for a in aide] + [f'{nom}={v:g}', '']
    FICHIER.write_text('\n'.join(lignes), encoding='utf-8')

def charger():
    """Renvoie ({option: valeur}, texte à afficher). Crée le fichier s'il manque (en reprenant l'ancien .bat s'il existe) et le
    complète quand un nouveau réglage est apparu, sans toucher aux valeurs de Nicolas."""
    vals = _lire(FICHIER) if FICHIER.exists() else (_lire(ANCIEN) if ANCIEN.exists() else {})
    if not FICHIER.exists() or any(nom not in vals for nom, *_ in REGLAGES): _ecrire(vals)
    options = {opt: vals.get(nom, defaut) for nom, opt, defaut, _ in REGLAGES}
    texte = 'Réglages (mes_reglages.txt) : ' + ', '.join(f'{nom} = {vals.get(nom, defaut):g}' for nom, _, defaut, _ in REGLAGES)
    return options, texte
