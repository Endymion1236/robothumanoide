"""Correction de visée : le bras n'arrive pas exactement où le calcul le dit (il penche, il fléchit, le socle n'est pas
parfaitement aligné avec les marqueurs). Plutôt que de chercher chaque défaut, on APPREND l'écart : sur quelques points de la
table, Nicolas amène la pince pile sur le point visé (touches de décalage de viser_camera) et enregistre. Pour un nouveau point,
on vise à côté de ce qu'il faut, d'après les écarts appris aux points voisins.

Un écart est gardé en « tourner le socle de tant » et « allonger de tant » (et non en millimètres à droite et en avant) : c'est
ainsi que le bras se trompe, donc un seul point appris corrige déjà correctement toute la table.
Calcul seul, sans servo ni caméra. Fichier : correction_point.json, à côté des programmes (reste sur le PC de Nicolas)."""
import json, math
from pathlib import Path

FICHIER = Path(__file__).with_name('correction_point.json')
# AVANCE (mm, réglage de Nicolas dans mes_reglages.txt) : la pince va ce nombre de mm PLUS LOIN, à la prise comme à la pose.
# Pourquoi un réglage à la main : l'apprentissage « poser puis regarder » ne voit pas si le pion est tenu au milieu des mâchoires
# ou à leur bout. Tenu au bout, il est aussi posé depuis le bout : il arrive pile, et rien ne signale que la prise est trop
# courte (Nicolas, 30/11/2026 : « elle prend le pion avec le haut des mâchoires, donc au bout d'un moment ça sort »).
AVANCE = 0.0
# Réglage PRISE_DISTANCE (12/12/2026, bras 1 sur le plateau commun) : à 0, la PRISE n'utilise plus la distance apprise par la touche A
# (elle garde AVANCE et le côté appris). L'écart de distance vu à la pose n'est pas forcément vrai à la prise : appliqué aux
# deux, il a reculé la prise de 30 à 38 mm ; pince inclinée, le pion n'était plus tenu que par le bord bas des mâchoires.
DISTANCE_A_LA_PRISE = True
PORTEE = 60.0      # mm : en dessous de cette distance, un point appris compte presque seul ; plus loin, on fait la moyenne des voisins

def polaire(X, Y): return math.hypot(X, Y), math.atan2(X, Y)                 # distance au socle, angle (0 = droit devant, + = à droite)
def cartesien(r, a): return r * math.sin(a), r * math.cos(a)

def ecart(cible, visee):
    """L'écart appris en un point : de combien il a fallu allonger (mm) et tourner (radians) pour que la pince tombe sur la cible."""
    (rc, ac), (rv, av) = polaire(*cible), polaire(*visee)
    return rv - rc, av - ac

def corriger(X, Y, points):
    """Où viser pour que la pince arrive en (X, Y). points : liste de {'X', 'Y', 'dr', 'da'} appris. Sans point : (X, Y) tel quel."""
    if not points:
        if not AVANCE: return X, Y
        r, a = polaire(X, Y); return cartesien(r + AVANCE, a)
    poids = [1.0 / ((p['X'] - X) ** 2 + (p['Y'] - Y) ** 2 + PORTEE ** 2) for p in points]; total = sum(poids)
    dr = sum(w * p['dr'] for w, p in zip(poids, points)) / total; da = sum(w * p['da'] for w, p in zip(poids, points)) / total
    r, a = polaire(X, Y); return cartesien(r + dr + AVANCE, a + da)

def corriger_prise(X, Y, points):
    """Comme corriger, pour SAISIR un objet vu en (X, Y) : sans la distance apprise si DISTANCE_A_LA_PRISE est faux."""
    if DISTANCE_A_LA_PRISE or not points: return corriger(X, Y, points)
    return corriger(X, Y, [dict(p, dr=0.0) for p in points])

def charger():
    try: pts = json.loads(FICHIER.read_text(encoding='utf-8'))
    except Exception: return []
    return [p for p in pts if isinstance(p, dict) and all(k in p for k in ('X', 'Y', 'dr', 'da'))] if isinstance(pts, list) else []

def enregistrer(points): FICHIER.write_text(json.dumps(points, indent=1), encoding='utf-8')

def apprendre(points, cible, visee, rayon=25.0):
    """Ajoute l'écart appris en `cible` (la pince y est quand on vise `visee`). Un point appris au même endroit (à `rayon` près) est remplacé."""
    dr, da = ecart(cible, visee); dr -= AVANCE             # l'avance réglée à la main n'est pas un écart appris : corriger() la rajoute
    garde = [p for p in points if math.hypot(p['X'] - cible[0], p['Y'] - cible[1]) > rayon]
    return garde + [{'X': round(cible[0], 1), 'Y': round(cible[1], 1), 'dr': round(dr, 2), 'da': round(da, 5)}]

def en_clair(cible, visee):
    """L'écart dit comme Nicolas le voit : « 38 mm à droite, 45 mm plus près »."""
    dx, dy = visee[0] - cible[0], visee[1] - cible[1]; mots = []
    if abs(dx) >= 1: mots.append(f"{abs(dx):.0f} mm à {'droite' if dx > 0 else 'gauche'}")
    if abs(dy) >= 1: mots.append(f"{abs(dy):.0f} mm plus {'loin' if dy > 0 else 'près'}")
    return ', '.join(mots) if mots else 'aucun décalage'
