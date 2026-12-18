"""MORPION À DEUX BRAS, côté BRAS 2 : la caméra, la partie, et le choix du bras qui joue chaque coup.
Voir deux_bras.py pour l'organisation. Lancé par bras2.py (mode « morpion2 ») : le bras 2 a ses fichiers et ses numéros de servo.

Pour chaque coup de Câlin : le bras dont le socle est le plus proche de la case essaie d'abord ; s'il ne peut pas (case hors de
portée, pas de pion attrapable dans SA réserve), l'autre essaie ; sinon Câlin demande de l'aide. Chaque bras a ses ronds bleus
(sa réserve) : bleus pour le bras 2, verts pour le bras 1. Le bras qui ne joue pas reste AU REPOS ; si le bras 1 s'arrête sur
une erreur, le bras 2 ne bouge plus tant que R (les deux bras au repos) n'a pas réussi.
Touches : celles du morpion habituel ; ESPACE arrête AUSSI le bras 1 ; R ramène les deux bras au repos ; A n'apprend que la
visée du BRAS 2 (celle du bras 1 s'apprend seul, morpion_pions.bat, bras 2 hors tension).
PROTOTYPE : essayé avec de faux bras et une fausse caméra seulement."""
import json, math, sys, time
from pathlib import Path
import cv2
import jouer_morpion as J, morpion as M, deux_bras as D, viser_camera as VC
from servos import ErreurServo
T, V, TR = J.T, J.V, J.TR

FICHIER_TABLE_BRAS1 = Path(__file__).resolve().parent.parent / 'camera' / 'table.json'

class JoueurADeux(J.Joueur):
    liaison = None; t12 = None; t21 = None; spots1 = (); zones1 = (); bras1_au_repos = True

    # ---- les deux repères ----
    def relier(self, reglage_bras1):
        """t12 : repère du bras 1 → repère du bras 2 (celui de la caméra), d'après les deux regler_table."""
        self.t12 = D.depuis_tables(T.coins_table(reglage_bras1), T.coins_table(self.reglage)); self.t21 = D.inverse(self.t12)
        return self.t12

    def socles(self):
        return {'bras 2': (0.0, 0.0), 'bras 1': D.point(self.t12, 0.0, 0.0)}

    def vers1(self, objets): return [D.objet_vers(self.t21, o) for o in objets]

    def connecter(self, liaison):
        self.liaison = liaison
        rep = self.demander_bras1('pret', 90, q='bonjour', centre=list(D.point(self.t21, *M.CENTRE)), case=M.CASE, reserve=J.RESERVE_LOIN,
                                  eviter=[list(D.point(self.t21, *s)) for s in self.spots()], autre_socle=list(D.point(self.t21, 0.0, 0.0)),
                                  port=getattr(self, 'port', None))
        if not rep['pret']: raise ErreurServo(f'bras 1 : {rep.get("message")}')
        self.spots1 = [D.point(self.t12, *s) for s in rep['spots']]
        self.zones1 = [[D.point(self.t12, *c) for c in z] for z in rep.get('zones', [])]
        return rep

    def demander_bras1(self, cle, delai, **ordre):
        """Envoie un ordre au bras 1 et attend la réponse qui contient `cle`. Entre-temps : ses messages sont affichés, sa voix
        passe par ici, et quand il demande à regarder, on regarde pour lui (le bras 2 est au repos)."""
        self.liaison.envoyer(**ordre)
        while True:
            m = self.liaison.recevoir(delai)
            if m is None: self.bras1_au_repos = False; raise ErreurServo('le programme du bras 1 s\'est arrêté')
            if 'dire' in m: self.dire('bras 1 · ' + m['dire']); continue
            if 'parler' in m: self.parler(m['parler']); continue
            if m.get('q') == 'regarde': self.liaison.envoyer(objets=self.vers1(self.regarder())); continue
            if cle in m: return m

    # ---- ce qui change par rapport au joueur seul ----
    def obstacles(self, objets, sauf=None):
        obs = super().obstacles(objets, sauf)
        if self.t12: obs.append(D.obstacle_au_repos(*self.socles()['bras 1'], 'le bras 1'))
        return obs

    def nouvelle_partie(self, calin_commence):
        """Comme le joueur seul, mais la réserve compte les pions des DEUX bras (ronds bleus et verts)."""
        if self.occupe: self.dire('Un bras est occupé : attends, ou ESPACE.'); return
        if self.fond is None: self.dire('Il faut d\'abord la photo du fond : table VIDE (sans pion), les deux bras au repos, touche F.'); return
        g, r2 = M.lire_plateau(self.objets, spots=self.spots(), zones=self.zones()); r1 = M.lire_plateau(self.objets, spots=self.spots1, zones=self.zones1)[1]
        if any(g): self.dire('Il reste des pions sur le plateau : vide les 9 cases, puis N.'); return
        if not (r1 or r2): self.dire('Il me faut des pions dans le rectangle bleu (bras 2) et dans le vert (bras 1) : chaque bras ne prend que les siens.'); return
        if not (r1 and r2): self.dire(f'Attention : aucun pion dans le rectangle {"vert (bras 1)" if not r1 else "bleu (bras 2)"} : ce bras-là ne pourra pas jouer.')
        self.grille, self.en_jeu, self.stable, self.averti = [M.VIDE] * 9, True, None, None; self.coup_prevu = None
        M.VIRTUELS.clear(); self.debut_tour, self.hesite_dit = time.time(), False
        self.dire(f'Nouvelle partie à deux bras, niveau {self.niveau}.')
        if calin_commence: self.parler_et_dire(M.phrase('debut_calin')); self.tour = M.CALIN; self.lancer_coup()
        else: self.parler_et_dire(M.phrase('debut_nicolas')); self.tour = M.NICOLAS

    def jouer_un_coup(self):
        if not self.bras1_au_repos:
            raise ErreurServo('le bras 1 n\'est pas revenu au repos après son arrêt : vérifie-le, puis R (les deux bras au repos), puis J.')
        case = getattr(self, 'coup_prevu', None)
        if case is not None and self.grille[case]: case = None
        if case is None:                                                       # même annonce que le joueur seul
            case = self.coup_prevu = M.choisir_coup(self.grille, self.niveau)
            bloque = M.gagnant(self.grille[:case] + [M.NICOLAS] + self.grille[case + 1:]) == M.NICOLAS
            gagne = M.gagnant(self.grille[:case] + [M.CALIN] + self.grille[case + 1:]) == M.CALIN
            self.parler_et_dire(M.phrase('gagne' if gagne else 'bloque' if bloque else 'coup', c=M.nom_case(case)))
        self.p.repos(); self.redresser(); objets = self.regarder()
        if M.lire_plateau(objets, connue=self.grille)[0][case]:
            self.parler_et_dire(M.phrase('merci_aide', c=M.nom_case(case))); return self.apres_mon_coup(case)
        cible = M.centre_case(case); reserves = 0; loin = []
        # Deux tours : d'abord le bras qui peut poser DIRECTEMENT ; sinon celui qui y arrive en déplaçant d'abord son pion
        # (reprise sous un autre angle, demande de Nicolas du 18/12/2026). Les raisons de refus ne sont écrites qu'au 1er tour.
        for bras in [*D.ordre_des_bras(cible, self.socles()), *('reprise ' + b for b in D.ordre_des_bras(cible, self.socles()))]:
            if bras == 'reprise bras 2':
                reserve = M.lire_plateau(objets, spots=self.spots(), zones=self.zones())[1]
                if self.peut_reprendre(reserve, objets, cible):
                    self.dire(f'   Le bras 2 (à gauche) joue en case {M.nom_case(case)}, en reprenant son pion.'); return J.Joueur.jouer_un_coup(self)
            elif bras == 'reprise bras 1':
                r = self.demander_bras1('peux', 60, q='peux', case=case, grille=self.grille, objets=self.vers1(objets), reprise=True)
                if r['peux']:
                    self.dire(f'   Le bras 1 (à droite) joue en case {M.nom_case(case)}, en reprenant son pion.'); return self.faire_jouer_bras1(case)
            elif bras == 'bras 2':
                reserve = M.lire_plateau(objets, spots=self.spots(), zones=self.zones())[1]; reserves += len(reserve)
                if self.plan_du_coup(reserve, objets, cible) is not None:
                    self.dire(f'   Le bras 2 (à gauche) joue en case {M.nom_case(case)}.'); return J.Joueur.jouer_un_coup(self)
                self.dire('   bras 2 · ' + self.raison_du_refus(case, reserve)); loin.append(getattr(self, 'blocage', None) == 'loin')
            else:
                r = self.demander_bras1('peux', 30, q='peux', case=case, grille=self.grille, objets=self.vers1(objets)); reserves += r['reserve']
                if r['peux']:
                    self.dire(f'   Le bras 1 (à droite) joue en case {M.nom_case(case)}.'); return self.faire_jouer_bras1(case)
                self.dire('   bras 1 · ' + str(r.get('raison') or 'coup refusé (raison non donnée)').replace('rectangle bleu', 'rectangle vert')); loin.append(r.get('blocage') == 'loin')
        self.parler_et_dire(M.phrase('plus_de_pion' if not reserves else 'aide_loin' if loin and all(loin) else 'aide', c=M.nom_case(case))); self.dire('Quand c\'est fait, appuie sur J.')

    def faire_jouer_bras1(self, case):
        self.au_repos = True                                                   # le bras 2 vient d'aller au repos et n'en bougera pas
        r = self.demander_bras1('fini', 240, q='jouer', case=case, grille=self.grille)
        self.bras1_au_repos = bool(r.get('repos'))
        if r['fini'] == 'fait': return self.apres_mon_coup(case)
        if r['fini'] == 'aide': self.dire('Quand c\'est fait, appuie sur J.'); return
        raise ErreurServo(f'bras 1 : {r.get("message")}' + ('' if self.bras1_au_repos else ' (il n\'est peut-être pas au repos : regarde-le, puis R)'))

    def tout_au_repos(self):
        self.p.repos(); self.redresser(); self.au_repos = True
        self.bras1_au_repos = bool(self.demander_bras1('repos', 60, q='repos')['repos'])
        self.dire('Les deux bras sont au repos.' if self.bras1_au_repos else 'Le bras 1 n\'a pas pu aller au repos : regarde sa fenêtre.')

    def touche(self, k):
        kk = chr(k).lower() if 0 < k < 128 else ''
        if k == 32 and self.liaison:
            try: self.liaison.envoyer(q='stop')
            except OSError: pass
        if kk == 'r': self._lancer('les deux bras au repos', self.tout_au_repos); return True
        if kk == 'q' and self.liaison:
            try: self.liaison.envoyer(q='au_revoir')
            except OSError: pass
        return super().touche(k)

    def dessiner(self, image, centres, contours):
        super().dessiner(image, centres, contours)
        if self.h is None: return
        vert = (60, 200, 60)
        for z in self.zones1:
            coins = [T.vers_image(self.h, x, y) for x, y in z]
            for q1, q2 in zip(coins, [*coins[1:], coins[0]]): cv2.line(image, q1, q2, vert, 2)
            V.ecrire(image, 'pions du bras 1', (min(q[0] for q in coins) + 6, min(q[1] for q in coins) + 16), vert, 0.45)
        for x, y in self.spots1:
            q = T.vers_image(self.h, x, y)
            if self.zones1: cv2.circle(image, q, 4, vert, -1)
            else: cv2.circle(image, q, 26, vert, 2); V.ecrire(image, 'pion (bras 1)', (q[0] - 40, q[1] - 34), vert, 0.45)

def main():
    a = J.appliquer_reglages(J.options())
    reglage = T.charger()
    if not reglage: print('Les marqueurs ne sont pas repérés par rapport au socle du BRAS 2 : lance d\'abord regler_table_bras2.bat'); return 1
    try: reglage1 = json.loads(FICHIER_TABLE_BRAS1.read_text(encoding='utf-8'))
    except Exception: print('Les marqueurs ne sont pas repérés par rapport au socle du BRAS 1 : lance camera\\regler_table.bat (bras 1).'); return 1
    try: liaison = D.joindre_ou_lancer()                                    # le programme du bras 1 est ouvert tout seul s'il ne tourne pas
    except RuntimeError as err: print('Impossible de commencer :', err); return 1
    try: port = a.port or D.port_du_bras(11, 'bras 2')
    except RuntimeError as err: print('Impossible de commencer :', err); liaison.fermer(); return 1
    cam = cv2.VideoCapture(a.camera, cv2.CAP_DSHOW) if sys.platform == 'win32' else cv2.VideoCapture(a.camera)
    if not cam.isOpened(): print(f'Caméra n° {a.camera} introuvable : essaie --camera 0.'); liaison.fermer(); return 1
    cam.set(cv2.CAP_PROP_FRAME_WIDTH, 1280); cam.set(cv2.CAP_PROP_FRAME_HEIGHT, 960)
    try: p = J.A.Pointeur(port=port)
    except ErreurServo as err: print('Impossible de commencer :', err); cam.release(); liaison.fermer(); return 1
    t = J.creer_joueur(a, p, reglage, JoueurADeux); t.port = port
    t12 = t.relier(reglage1); x1, y1 = t.socles()['bras 1']
    t.dire(f'Carte du bras 2 : {port}. Le bras 1 est vu à {x1:.0f} mm à droite et {y1:+.0f} mm devant le socle du bras 2 '
           f'(tourné de {t12["angle"]:+.1f}°), d\'après les deux réglages de la table.')
    if t12['ecart'] > D.ECART_TABLES:
        t.dire(f'ATTENTION : les deux réglages de la table ne vont pas ensemble ({t12["ecart"]:.0f} mm d\'écart sur un marqueur) : '
               'refais regler_table pour les DEUX bras (mêmes marqueurs, pas bougés entre les deux).')
    try:
        rep = t.connecter(liaison)
    except (ErreurServo, TimeoutError) as err: print('Impossible de commencer :', err); cam.release(); liaison.fermer(); return J.A.terminer(p)
    s2 = [len(J.cases_servies(sp, p.c.hauteur, t.corrections, a.hauteur)) for sp in t.spots()]
    t.dire(f'Ronds bleus du bras 2 : {len(s2)} ; ronds verts du bras 1 : {len(t.spots1)}.')
    hors2 = set(J.verifier_plateau(p.c.hauteur, t.corrections)); hors1 = set(rep.get('hors', []))
    if hors2 & hors1: t.dire(f'ATTENTION : cases {", ".join(sorted(hors2 & hors1))} hors de portée des DEUX bras : rapproche le plateau (PLATEAU_Y).')
    if not a.muet: t.parole = J.CV.Parole(a.voix_pc)
    J.lancer_ecoute(t, a)
    cv2.namedWindow('Calin joue au morpion (deux bras)')
    t.dire('Table VIDE, les deux bras au repos : F. Puis des pions de Câlin dans le rectangle bleu ET dans le vert (espacés de 6 cm au moins), et N.' if t.fond is None else 'Pions de Câlin dans les rectangles bleu et vert, puis N.')
    try:
        while True:
            ok, image = cam.read()
            if not ok: print('La caméra ne répond plus.'); break
            centres, contours = t.voir(image); t.surveiller(); t.dessiner(image, centres, contours)
            ech = V.ech_fenetre(image.shape[0], a.fenetre)
            cv2.imshow('Calin joue au morpion (deux bras)', image if ech == 1.0 else cv2.resize(image, None, fx=ech, fy=ech, interpolation=cv2.INTER_AREA))
            k = cv2.waitKeyEx(1); k = k if k in VC.FLECHES else (k & 0xFF if k != -1 else 255)
            if k != 255 and not t.touche(k): break
    except KeyboardInterrupt:
        print('\nInterrompu : les bras restent tenus.')
        try: liaison.envoyer(q='stop')
        except OSError: pass
    cam.release(); cv2.destroyAllWindows(); liaison.fermer()
    return J.A.terminer(p)

if __name__ == '__main__': sys.exit(main())
