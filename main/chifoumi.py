"""Pierre-feuille-ciseaux contre la main de Câlin (idée retenue par Nicolas le 18/12/2026). PROTOTYPE.

Câlin serre le poing, dit « Pierre… feuille… ciseaux ! », fait son geste (poing = pierre, main ouverte = feuille,
V = ciseaux), puis regarde TA main posée à plat sur la table, sous la caméra, et annonce qui gagne. Il tient le score.
Son choix est tiré au hasard AVANT de regarder ta main : il ne triche pas.

La main est reconnue SUR LE PC, par le calcul (OpenCV) : aucune image ne part sur internet. Méthode : la table vide
est photographiée (touche B), ta main est ce qui a changé ; on compte les creux profonds entre les doigts écartés :
aucun creux = pierre, 1 creux = ciseaux, 3 ou 4 = feuille. Si la caméra hésite : touches 1 / 2 / 3.

Lancer : chifoumi.bat      Sans matériel, pour voir : chifoumi.bat --essai      Sans caméra : --sans-camera
Touches (dans la fenêtre de l'image) : ESPACE = une manche · B = photo de la table VIDE · 1 pierre · 2 feuille ·
3 ciseaux (si la caméra s'est trompée ou n'a rien vu) · Z = score à zéro · R = relâcher la main · Q = quitter."""
import math, random, sys, time
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'bras'))
COUPS = ['pierre', 'feuille', 'ciseaux']
GESTE = {'pierre': 'poing', 'feuille': 'ouvre', 'ciseaux': 'v'}      # gestes de piloter_main.GESTES
BAT = {'pierre': 'ciseaux', 'feuille': 'pierre', 'ciseaux': 'feuille'}   # clé bat valeur
SEUIL_DIFF = 28          # écart de couleur (0-255) avec la table vide pour dire « ça a changé »
SURFACE_MIN = 0.012      # la main couvre au moins cette part de l'image (sinon : rien, ou un petit objet)
SURFACE_MAX = 0.60       # au-delà : la lumière ou la caméra a bougé, refaire B
TENUE = 2.5              # s : Câlin garde son geste, puis rouvre et relâche (les petits servos ne forcent pas longtemps)

PHRASES = {
    'gagne': ['{moi} bat {toi} : un point pour moi !', 'Ha ! {moi} contre {toi}, c\'est pour moi.', '{moi} ! Et toc.', 'Point pour Câlin. {moi} bat {toi}.'],
    'perdu': ['{toi} bat {moi}… bien joué !', 'Aïe, {toi}. Tu m\'as eu.', 'Bon, {toi} contre {moi} : c\'est pour toi.', 'Je m\'incline. Enfin, mes doigts s\'inclinent.'],
    'egal': ['{moi} tous les deux : on recommence !', 'Égalité ! Les grands esprits se rencontrent.', 'Pareil que toi. On remet ça ?'],
    'rien': ['Je n\'ai pas bien vu ta main. C\'était quoi ?', 'Tu as joué quoi ? Je n\'ai pas vu.'],
}

def verdict(moi, toi):
    return 'egal' if moi == toi else ('gagne' if BAT[moi] == toi else 'perdu')

def lire_main(image, fond):
    """Renvoie (coup ou None, contour ou None, nombre de creux). image, fond : images BGR de même taille."""
    import cv2
    d = cv2.absdiff(cv2.GaussianBlur(image, (7, 7), 0), cv2.GaussianBlur(fond, (7, 7), 0)).max(axis=2)
    masque = (d > SEUIL_DIFF).astype(np.uint8) * 255
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    masque = cv2.morphologyEx(cv2.morphologyEx(masque, cv2.MORPH_OPEN, k), cv2.MORPH_CLOSE, k)
    contours, _ = cv2.findContours(masque, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours: return None, None, 0
    c = max(contours, key=cv2.contourArea); aire = cv2.contourArea(c); total = image.shape[0] * image.shape[1]
    if not SURFACE_MIN * total < aire < SURFACE_MAX * total: return None, None, 0
    c = cv2.approxPolyDP(c, 0.004 * cv2.arcLength(c, True), True)
    coque = cv2.convexHull(c, returnPoints=False)
    try: defauts = cv2.convexityDefects(c, coque)
    except cv2.error: defauts = None
    creux, mini = 0, 0.22 * math.sqrt(aire)                  # un creux entre deux doigts est PROFOND par rapport à la main
    for a, b, f, prof in (defauts.reshape(-1, 4) if defauts is not None else []):
        if prof / 256.0 < mini: continue
        pts = c.reshape(-1, 2).astype(float); pa, pb, pf = pts[a], pts[b], pts[f]
        u, v = pa - pf, pb - pf
        angle = math.degrees(math.acos(max(-1.0, min(1.0, float(u @ v) / (np.linalg.norm(u) * np.linalg.norm(v) + 1e-9)))))
        if angle < 80: creux += 1                            # deux doigts voisins font un angle fermé ; le poignet, non
    coup = {0: 'pierre', 1: 'ciseaux', 3: 'feuille', 4: 'feuille'}.get(creux)      # 2 creux (3 doigts) : on ne devine pas
    return coup, c, creux

class Partie:
    def __init__(self, main=None, parole=None, dire=print, hasard=random):
        self.main, self.parole, self.ecrire, self.hasard = main, parole, dire, hasard
        self.score = {'calin': 0, 'toi': 0, 'egal': 0}; self.dernier = None; self.deja = {}

    def dire(self, texte):
        self.ecrire('Câlin : ' + texte)
        if self.parole: self.parole.dire(texte)

    def phrase(self, cle, **k):
        """Une tournure qu'on n'a pas dite récemment (on fait le tour avant de se répéter)."""
        vues = self.deja.setdefault(cle, [])
        libres = [p for p in PHRASES[cle] if p not in vues] or (vues.clear() or PHRASES[cle])
        p = self.hasard.choice(libres); vues.append(p)
        return p.format(**{n: v.capitalize() if p.startswith('{' + n) else v for n, v in k.items()})

    def attendre_voix(self, maxi=6.0):
        t = time.time()
        while self.parole and self.parole.en_cours and time.time() - t < maxi: time.sleep(0.05)

    def geste(self, nom):
        if self.main is None: return
        try: self.main.poser(__import__('piloter_main').GESTES[nom])
        except Exception as err: self.ecrire(f'   (main : {err})')

    def annoncer(self):
        """Poing serré, décompte, puis le geste tiré au hasard. Renvoie le coup de Câlin."""
        moi = self.hasard.choice(COUPS)                      # choisi AVANT de regarder la main du joueur
        self.geste('poing'); self.dire('Pierre… feuille… ciseaux !'); self.attendre_voix()
        self.geste(GESTE[moi]); self.dernier = moi; self.quand = time.time()
        self.ecrire(f'   Câlin joue : {moi}')
        return moi

    def conclure(self, toi):
        """toi : le coup du joueur (ou None si pas vu). Renvoie 'gagne', 'perdu', 'egal' ou None."""
        moi = self.dernier
        if moi is None: return None
        if toi is None: self.dire(self.phrase('rien')); return None
        v = verdict(moi, toi); self.score[{'gagne': 'calin', 'perdu': 'toi', 'egal': 'egal'}[v]] += 1
        self.dire(self.phrase(v, moi=moi, toi=toi)); self.ecrire(f'   Toi : {toi}. Score : Câlin {self.score["calin"]} - toi {self.score["toi"]}')
        self.dernier = None
        return v

    def ranger(self):
        if self.main is None: return
        try: self.geste('ouvre'); self.main.relacher()
        except Exception as err: self.ecrire(f'   (main : {err})')

def ouvrir_main(a):
    """La main de Câlin (ou 4 faux doigts avec --essai). None si elle n'est pas là : on joue quand même, sans geste."""
    import piloter_main as PM, doigt_servo as S
    try:
        if a.essai:
            import controle_main; carte = controle_main.carte_d_essai()
        else: carte = S.Main(a.port)
        return PM.MainEntiere(carte, dire=lambda t: None), carte
    except Exception as err:
        print(f'Main de Câlin absente ({err}) : je joue quand même, mais sans faire les gestes.'); return None, None

def main():
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument('--camera', type=int, default=1); ap.add_argument('--port', default=None)
    ap.add_argument('--essai', action='store_true', help='4 faux doigts : rien ne bouge en vrai')
    ap.add_argument('--sans-camera', action='store_true', help='tu tapes ton coup dans la fenêtre noire (p, f, c)')
    ap.add_argument('--muet', action='store_true'); ap.add_argument('--voix-pc', action='store_true'); a = ap.parse_args()
    h, carte = ouvrir_main(a); parole = None
    if not a.muet:
        try: import consigne_vocale; parole = consigne_vocale.Parole(voix_pc=a.voix_pc)
        except Exception as err: print(f'(voix indisponible : {err})')
    p = Partie(h, parole)
    try:
        if a.sans_camera: boucle_clavier(p)
        else: boucle_camera(p, a)
    except KeyboardInterrupt: print('\nInterrompu.')
    p.ranger()
    if carte: carte.fermer()
    print(f'Score final : Câlin {p.score["calin"]} - toi {p.score["toi"]} ({p.score["egal"]} égalités). Au revoir.'); return 0

def boucle_clavier(p):
    print('Entrée = une manche, puis tape ton coup : p (pierre), f (feuille), c (ciseaux). q = quitter.')
    while input('> ').strip().lower() != 'q':
        p.annoncer(); r = input('   Ton coup (p / f / c) : ').strip().lower()[:1]
        p.conclure({'p': 'pierre', 'f': 'feuille', 'c': 'ciseaux'}.get(r)); time.sleep(1.0); p.ranger()

def boucle_camera(p, a):
    import cv2
    cam = cv2.VideoCapture(a.camera, cv2.CAP_DSHOW) if sys.platform == 'win32' else cv2.VideoCapture(a.camera)
    if not cam.isOpened(): print(f'Caméra n° {a.camera} introuvable : essaie --camera 0, ou --sans-camera.'); return
    print('Touches : ESPACE manche · B table vide · 1 pierre · 2 feuille · 3 ciseaux · Z score à zéro · R relâcher · Q quitter')
    fond, etat, vus, rendu = None, 'attente', [], ''
    while True:
        ok, im = cam.read()
        if not ok: time.sleep(0.05); continue
        coup, contour, creux = lire_main(im, fond) if fond is not None else (None, None, 0)
        if etat == 'lecture':                                # Câlin a joué : on lit la main du joueur, 4 s au plus
            vus = (vus + [coup])[-6:]
            stable = coup if coup and vus.count(coup) >= 5 else None
            if stable or time.time() - p.quand > 4.0:
                v = p.conclure(stable); rendu = f'toi : {stable}' if stable else 'pas vu : 1 pierre, 2 feuille, 3 ciseaux'
                etat = 'tenue' if v else 'question'; fin = time.time() + TENUE
        elif etat == 'tenue' and time.time() > fin: p.ranger(); etat = 'attente'
        vue = im.copy()
        if contour is not None: cv2.drawContours(vue, [contour], -1, (0, 200, 0), 2)
        lignes = [f'Calin {p.score["calin"]} - toi {p.score["toi"]}', 'B : photo de la table VIDE' if fond is None else (f'je vois : {coup or "?"} ({creux} creux)' if contour is not None else 'ESPACE : jouer'), rendu]
        for n, t in enumerate(lignes): cv2.putText(vue, t, (12, 34 + 34 * n), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 5); cv2.putText(vue, t, (12, 34 + 34 * n), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (30, 30, 30), 2)
        cv2.imshow('Pierre-feuille-ciseaux', vue); k = cv2.waitKey(30) & 0xFF
        if k in (ord('q'), 27): break
        elif k == ord('b'): fond = im.copy(); rendu = 'table vide notee'; print('Photo de la table vide prise.')
        elif k == ord('z'): p.score = {'calin': 0, 'toi': 0, 'egal': 0}
        elif k == ord('r'): p.ranger(); etat = 'attente'
        elif k == ord(' ') and etat in ('attente', 'tenue'):
            if fond is None: p.dire('Montre-moi d\'abord la table vide : touche B.'); continue
            rendu = ''; p.annoncer(); etat, vus = 'lecture', []
        elif k in (ord('1'), ord('2'), ord('3')) and etat == 'question':
            p.conclure(COUPS[k - ord('1')]); etat = 'tenue'; fin = time.time() + TENUE; rendu = ''
    cam.release(); cv2.destroyAllWindows()

if __name__ == '__main__': sys.exit(main())
