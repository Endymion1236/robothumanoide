"""MORPION À DEUX BRAS, côté BRAS 1 : ce programme n'a pas de caméra ; il attend les ordres du programme du bras 2
(morpion_deux_bras.py), qui a la caméra et mène la partie. Voir deux_bras.py pour l'organisation.

Lancer EN PREMIER : bras1_assistant.bat (12 V et USB des DEUX cartes branchés), attendre « J'attends le bras 2 », puis
morpion_deux_bras.bat. Le bras 1 garde SES réglages (mes_reglages.txt : AVANCE, LEVER, REHAUSSE=20…) et SA visée
(correction_point.json, apprise SEUL avec morpion_pions.bat, touche A). Le centre du plateau, lui, vient du bras 2.
Ce que le bras 2 peut demander : bonjour (réglages communs), peux (ce coup est-il possible pour moi ?), jouer (le faire),
repos, stop (arrêt immédiat, le bras reste tenu), au_revoir.
PROTOTYPE : essayé avec un faux bras et une fausse caméra seulement."""
import sys, time, threading
import jouer_morpion as J, morpion as M, deux_bras as D, aller_point as A, geometrie as G, correction as C
from servos import ErreurServo

class Assistant(J.Joueur):
    """Un joueur du morpion qui voit par les yeux du bras 2 et ne décide pas du coup."""
    liaison = None; eviter = (); autre_socle = None

    def dire(self, texte):
        super().dire(texte)
        if self.liaison:
            try: self.liaison.envoyer(dire=str(texte))
            except OSError: pass
    def parler(self, texte):                              # la voix est celle du programme du bras 2
        if self.liaison:
            try: self.liaison.envoyer(parler=str(texte))
            except OSError: pass

    def spots(self):
        if getattr(self, '_spots', None) is None:
            r = self.reglage; m = J.O.MARGE
            self._spots = J.emplacements(self.p.c.hauteur, self.corrections, self.hauteur, list(J.T.coins_table(r).values()),
                                         (r['x0'] - m, r['x0'] + r['largeur'] + m, r['y0'] + 5, r['y0'] + r['profondeur'] + m), autres=self.eviter)
        return self._spots

    def obstacles(self, objets, sauf=None):
        obs = super().obstacles(objets, sauf)
        if self.autre_socle: obs.append(D.obstacle_au_repos(*self.autre_socle, 'le bras 2'))
        return obs

    def regarder(self, delai=8.0):
        """Comme d'habitude, socle ramené droit devant ; mais ce sont les yeux du bras 2 qui regardent."""
        c = self.p.c
        try:
            if abs(A.degres(c.bus.etat(c.socle)['position'] - A.MILIEU)) > 3 and self.p.angles()[0] > 55:
                c._bouger([(c.socle, A.MILIEU)], 'Socle droit devant'); self.p.vider()
        except ErreurServo: pass
        self.au_repos = True
        self.liaison.envoyer(q='regarde')
        self.objets = self.attendre_reponse('objets', 30)['objets']
        return list(self.objets)

    def attendre_reponse(self, cle, delai):       # PAS « attendre » : Poste garde déjà un réglage de ce nom (vrai / faux)
        while True:
            m = self.liaison.recevoir(delai)
            if m is None: raise ErreurServo('le programme du bras 2 s\'est arrêté : le bras 1 reste tenu')
            if cle in m: return m

    def apres_mon_coup(self, case):
        self.grille[case] = M.CALIN; self.coup_prevu = None; self.fait = True     # la suite (à Nicolas de jouer) : c'est le bras 2 qui la dit

    # ---- les ordres ----
    def bonjour(self, m):
        M.CENTRE = tuple(m['centre']); J.regler_case(m['case'], m.get('reserve', 0.0))
        self.eviter, self.autre_socle, self._spots = [tuple(p) for p in m['eviter']], tuple(m['autre_socle']), None; self._zones = None
        if m.get('port') and m['port'] == getattr(self, 'port', None):
            return {'pret': False, 'message': f'les deux programmes ont pris la même carte ({self.port})'}
        try: self.p.repos(); self.redresser()
        except ErreurServo as err: return {'pret': False, 'message': f'bras 1 pas au repos : {err}'}
        servies = [len(J.cases_servies(sp, self.p.c.hauteur, self.corrections, self.hauteur)) for sp in self.spots()]
        return {'pret': True, 'spots': [list(s) for s in self.spots()], 'zones': [[list(c) for c in z] for z in self.zones()], 'servies': servies,
                'hors': J.verifier_plateau(self.p.c.hauteur, self.corrections), 'port': getattr(self, 'port', None)}

    def peux(self, m):
        self.grille, objets = list(m['grille']), m['objets']
        _, reserve = M.lire_plateau(objets, spots=self.spots(), zones=self.zones())
        plan = self.plan_du_coup(reserve, objets, M.centre_case(m['case']))
        if plan is None and m.get('reprise') and self.peut_reprendre(reserve, objets, M.centre_case(m['case'])): plan = True   # possible en déplaçant d'abord le pion
        return {'peux': plan is not None, 'blocage': getattr(self, 'blocage', None), 'reserve': len(reserve),
                'raison': None if plan is not None else self.raison_du_refus(m['case'], reserve)}

    def jouer(self, m):
        self.grille, self.coup_prevu, self.fait = list(m['grille']), m['case'], False
        self.p.c.arret.clear()
        try: self.jouer_un_coup()
        except G.HorsDePortee as err: return {'fini': 'aide', 'message': f'je ne peux pas faire ce geste ({err})', 'repos': self.au_repos_vraiment()}
        except ErreurServo as err: return {'fini': 'erreur', 'message': str(err), 'repos': self.p.prise is None}   # prise = None : il n'a rien en main, rien de déplacé
        except Exception as err:                    # erreur imprévue : on répond quand même, sinon le bras 2 attendrait pour rien
            return {'fini': 'erreur', 'message': f'erreur du programme ({type(err).__name__} : {err})', 'repos': False}
        return {'fini': 'fait' if self.fait else 'aide', 'repos': True}

    def au_repos_vraiment(self):
        try: self.p.repos(); self.redresser(); return True
        except ErreurServo: return False

    def servir(self):
        """La boucle des ordres. Renvoie quand le bras 2 dit au revoir ou s'en va."""
        while True:
            m = self.liaison.recevoir()
            if m is None: print('Le programme du bras 2 est parti.'); return
            q = m.get('q')
            try:
                if q == 'bonjour': self.liaison.envoyer(**self.bonjour(m))
                elif q == 'peux': self.liaison.envoyer(**self.peux(m))
                elif q == 'jouer': self.liaison.envoyer(**self.jouer(m))
                elif q == 'repos': self.liaison.envoyer(repos=self.au_repos_vraiment())
                elif q == 'au_revoir': return
            except OSError: print('Liaison coupée avec le bras 2.'); return
            except Exception as err:                # une question mal comprise ne doit pas laisser le bras 2 attendre
                print(f'Erreur ({type(err).__name__} : {err})')
                cle = {'bonjour': 'pret', 'peux': 'peux', 'repos': 'repos'}.get(q)
                if cle: self.liaison.envoyer(**{cle: False, 'message': f'erreur du programme du bras 1 ({type(err).__name__} : {err})', 'reserve': 0})

def main():
    a = J.appliquer_reglages(J.options([*sys.argv[1:], '--reglages', '--muet']))
    reglage = J.T.charger()
    if not reglage: print('Les marqueurs ne sont pas repérés par rapport au socle du BRAS 1 : lance d\'abord camera\\regler_table.bat'); return 1
    try: port = a.port or D.port_du_bras(1, 'bras 1')
    except RuntimeError as err: print('Impossible de commencer :', err); return 1
    try: p = A.Pointeur(port=port)
    except ErreurServo as err: print('Impossible de commencer :', err); return 1
    t = J.creer_joueur(a, p, reglage, Assistant); t.port = port
    print(f'=== BRAS 1 (assistant, sans caméra) === carte sur {port}. J\'attends le bras 2 : lance maintenant morpion_deux_bras.bat.')
    print('Ctrl+C ici = arrêt (le bras reste tenu).')
    def recu(m):
        if m.get('q') == 'stop': p.c.arret.set(); print('ARRÊT demandé par le bras 2 : le bras 1 reste tenu.')
    try:
        t.liaison = D.attendre_maitre(recu)
        print('Le bras 2 est là.'); t.servir()
    except KeyboardInterrupt: p.c.arret.set(); print('\nInterrompu : le bras reste tenu.')
    finally:
        if t.liaison: t.liaison.fermer()
    return A.terminer(p)

if __name__ == '__main__': sys.exit(main())
