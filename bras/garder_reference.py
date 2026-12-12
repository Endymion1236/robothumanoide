"""Garde une COPIE datée des réglages et de la visée d'un bras quand ils marchent bien (conseil de l'audit du 12/12/2026) :
si un essai les abîme, on les retrouve dans bras/references/. Rien ne bouge, aucun servo n'est touché.
Lancer : python garder_reference.py --bras 2 [mot pour s'en souvenir]"""
import argparse, shutil, subprocess, time
from pathlib import Path
ICI = Path(__file__).resolve().parent; CAM = ICI.parent / 'camera'
FICHIERS = {1: [ICI / 'mes_reglages.txt', ICI / 'correction_point.json', ICI / 'largeur_pince.json', CAM / 'table.json'],
            2: [ICI / 'mes_reglages_bras2.txt', ICI / 'correction_point_bras2.json', ICI / 'largeur_pince_bras2.json', CAM / 'table_bras2.json']}
def garder(bras, mot='', racine=None, maintenant=None):
    dossier = (racine or ICI / 'references') / (time.strftime('%Y-%m-%d_%Hh%M', maintenant or time.localtime()) + f'_bras{bras}' + (f'_{mot}' if mot else ''))
    dossier.mkdir(parents=True, exist_ok=True); copies, absents = [], []
    for f in FICHIERS[bras]:
        if f.exists(): shutil.copy2(f, dossier / f.name); copies.append(f.name)
        else: absents.append(f.name)
    try: version = subprocess.run(['git', 'log', '-1', '--format=%h %s'], cwd=ICI, capture_output=True, text=True, timeout=5).stdout.strip() or 'inconnue'
    except Exception: version = 'inconnue'
    (dossier / 'version_du_programme.txt').write_text(f'Programme : {version}\nFichiers gardés : {", ".join(copies) or "aucun"}\n', encoding='utf-8')
    return dossier, copies, absents
if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--bras', type=int, choices=(1, 2), default=2); a.add_argument('mot', nargs='*'); o = a.parse_args()
    d, c, m = garder(o.bras, '_'.join(o.mot))
    print(f'Copie faite dans : {d}'); [print(f'   gardé : {n}') for n in c]; [print(f'   PAS TROUVÉ (pas grave s\'il n\'existe pas encore) : {n}') for n in m]
    print('Pour revenir à ces réglages : recopie ces fichiers à leur place (bras\\ et camera\\table*.json), programme fermé.')
