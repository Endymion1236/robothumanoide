"""Câlin robot d'accueil : la voix de la borne fait faire quelques GESTES à UN bras (demande de Nicolas, 28/12/2026).

La borne du club (page /borne?robot=1, ouverte sur CE PC) entend « Câlin, fais coucou » et envoie le nom du geste ici.
Choix A de Nicolas : le bras ne bouge que si quelqu'un du club l'a AUTORISÉ, dans cette fenêtre noire :
  A = autoriser les gestes pendant 10 minutes     B = bloquer     ESPACE = ARRÊT (marche même si la borne est devant)     Q = quitter
Après un arrêt ou un blocage, les gestes sont de nouveau interdits : il faut refaire A.
Liste FERMÉE de gestes, un seul à la fois : repos, coucou (bras en haut, la pince pivote), montrer (devant, gauche, droite).
Gauche et droite sont celles du VISITEUR, en face du robot. Du côté de l'autre bras, le geste s'arrête à 20°.
« stop » est toujours accepté. Le programme n'écoute que ce PC et n'obéit qu'à la page du club.
Sécurités des mouvements : celles de controle_bras (butées, chaleur, blocage, garde de la table). En quittant, le bras reste TENU.
Lancer : lancer_calin_accueil_bras1.bat ou _bras2.bat (dossier tete). PROTOTYPE : essayé sur des servos simulés seulement."""
import ctypes, json, sys, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = 8771
ORIGINES = ('https://www.centreequestreagon.com', 'https://centreequestreagon.com')
DUREE = 600                       # s : durée d'une autorisation
VITESSE = 300                     # pas/s au plus (26°/s), quel que soit le réglage de la fenêtre de commande
EXTERIEUR, INTERIEUR = 45, 20     # degrés du socle : côté libre, côté de l'autre bras (à 450 mm)
MONTRER = (60.0, -30.0)           # épaule, coude : pince à ≈ 37 cm devant l'épaule et ≈ 48 cm de haut
SALUT = 30                        # degrés : la pince pivote de part et d'autre
GESTES, DIRECTIONS = ('repos', 'coucou', 'montrer'), ('devant', 'gauche', 'droite')

def angle_socle(direction, bras):
    """Angle du socle (+ = droite du ROBOT). Le bras 1 est à la droite du robot, le bras 2 à sa gauche."""
    if direction == 'devant': return 0
    signe = 1 if direction == 'gauche' else -1            # la gauche du visiteur est la droite du robot
    return signe * (EXTERIEUR if signe == (1 if bras == 1 else -1) else INTERIEUR)

class Gestes:
    """Autorisation, liste fermée, un geste à la fois. `ctrl` : un Controleur de controle_bras."""
    def __init__(self, ctrl, bras):
        self.c, self.bras, self.fin, self.occupe, self.verrou = ctrl, bras, 0.0, False, threading.Lock()
        ctrl.reglages['vitesse'] = min(ctrl.reglages['vitesse'], VITESSE)
        ctrl._accueil = self._jouer                        # joué dans le fil du contrôleur, le seul qui parle aux servos

    def autorise(self): return time.time() < self.fin
    def autoriser(self): self.fin = time.time() + DUREE
    def bloquer(self): self.fin = 0.0
    def stop(self):
        with self.verrou: self.bloquer(); self.c.stop()
        return True, 'Bras arrêté. Les gestes sont bloqués : une personne du club doit les autoriser de nouveau.'

    def demander(self, geste, direction=None):
        if geste == 'stop': return self.stop()
        if geste not in GESTES: return False, 'Geste inconnu : rien n\'a bougé.'
        if geste == 'montrer' and direction not in DIRECTIONS: return False, 'Direction inconnue : rien n\'a bougé.'
        with self.verrou:
            if not self.autorise(): return False, 'Gestes bloqués : une personne du club doit d\'abord les autoriser sur l\'ordinateur du robot.'
            if self.occupe or self.c.occupe: return False, 'Le bras fait déjà un geste : attendre qu\'il ait fini.'
            self.occupe = True; self.c.demander('accueil', geste, direction)
        return True, 'Le geste commence maintenant.'

    # ---- mouvements (dans le fil du contrôleur) ----
    def _continuer(self, fait=True):
        if not fait or self.c.arret.is_set(): raise InterruptedError      # autorisation finie en plein geste : il se termine, bras en haut
    def _aller(self, cibles, nom): self._continuer(); self._continuer(self.c._bouger(cibles, nom))
    def _attendre(self, s):
        t = time.time() + s
        while time.time() < t: self._continuer(); time.sleep(0.05)

    def _repos(self):
        import controle_bras as C
        c, E = self.c, C.E
        self._aller([(c.epaule, E.position(E.REPOS, c.haut)), (c.coude, C.MILIEU)], 'Bras en haut')
        droits = [(i, C.MILIEU) for i in (c.flexion, c.poignet) if i]
        if droits: self._aller(droits, 'Poignet droit')
        self._aller([(c.socle, C.MILIEU)], 'Bras en face')

    def _jouer(self, geste, direction):
        import controle_bras as C
        c = self.c
        try:
            if not c.socle or not c.poignet: raise C.ErreurServo('il faut le socle et la rotation du poignet')
            self._repos()                                  # tout geste part du bras en haut, et y revient
            if geste == 'coucou':
                for a in (SALUT, -SALUT, SALUT, -SALUT, 0): self._aller([(c.poignet, C.MILIEU + C.pas(a))], 'Coucou')
            elif geste == 'montrer':
                ae, ac = MONTRER; c._verifier(ae, ac, 0.0)
                self._aller([(c.socle, C.MILIEU + C.pas(angle_socle(direction, self.bras)))], f'Je me tourne ({direction})')
                self._aller([(c.epaule, C.E.position(ae, c.haut)), (c.coude, C.MILIEU + c.sc * C.pas(ac))], 'Je montre')
                self._attendre(2.0); self._repos()
            c.dire(f'Geste « {geste} » terminé.')
        except InterruptedError:
            self.bloquer(); c.dire('Geste interrompu, bras tenu sur place. Gestes BLOQUÉS : regarde le bras, puis A pour autoriser.')
        except Exception: self.bloquer(); raise            # le contrôleur écrit le refus
        finally: self.occupe = False

def serveur(gestes, port=PORT, origines=ORIGINES):
    class Guichet(BaseHTTPRequestHandler):
        def log_message(self, *a): pass
        def _permis(self):
            hote = self.headers.get('Host', ''); vrai = self.server.server_address[1]
            return self.headers.get('Origin') in origines and hote in (f'127.0.0.1:{vrai}', f'localhost:{vrai}')
        def _repondre(self, code, **corps):
            brut = json.dumps(corps, ensure_ascii=False).encode('utf-8'); self.send_response(code)
            if self._permis():
                self.send_header('Access-Control-Allow-Origin', self.headers['Origin']); self.send_header('Vary', 'Origin')
                self.send_header('Access-Control-Allow-Headers', 'Content-Type'); self.send_header('Access-Control-Allow-Methods', 'GET, POST')
                self.send_header('Access-Control-Allow-Private-Network', 'true')
            self.send_header('Content-Type', 'application/json; charset=utf-8'); self.send_header('Content-Length', str(len(brut)))
            self.end_headers(); self.wfile.write(brut)
        def do_OPTIONS(self): self._repondre(200 if self._permis() else 403)
        def do_GET(self):
            if not self._permis() or self.path != '/etat': return self._repondre(403, ok=False)
            self._repondre(200, ok=True, bras=gestes.bras, autorise=gestes.autorise(), occupe=gestes.occupe)
        def do_POST(self):
            n = int(self.headers.get('Content-Length') or 0)
            brut = self.rfile.read(n) if 0 < n < 2000 else b''
            if not self._permis() or self.path != '/geste' or not brut or 'application/json' not in self.headers.get('Content-Type', ''):
                return self._repondre(403, ok=False)
            try:
                d = json.loads(brut); geste, direction = d.get('geste'), d.get('direction')
                if not isinstance(geste, str) or not isinstance(direction, (str, type(None))): raise ValueError
            except (ValueError, AttributeError): return self._repondre(400, ok=False, message='Demande illisible.')
            ok, message = gestes.demander(geste, direction)
            gestes.c.dire(f"Voix : {geste}{' ' + direction if direction else ''} -> {message}")
            self._repondre(200, ok=ok, message=message)
    s = ThreadingHTTPServer(('127.0.0.1', port), Guichet); s.daemon_threads = True
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s

def boucle(gestes):
    import msvcrt
    espace = ctypes.windll.user32.GetAsyncKeyState; espace.restype = ctypes.c_short
    avant, etait = False, False
    while True:
        while not gestes.c.journal.empty(): print('  ', gestes.c.journal.get())
        appui = bool(espace(0x20) & 0x8000)
        if appui and not avant: print('>>> ARRÊT :', gestes.stop()[1])
        avant = appui
        if etait and not gestes.autorise(): print('>>> Gestes BLOQUÉS. A = autoriser.')
        etait = gestes.autorise()
        if msvcrt.kbhit():
            k = msvcrt.getwch().lower()
            if k == 'a': gestes.autoriser(); print(f'>>> Gestes AUTORISÉS pendant {DUREE // 60} minutes. Personne à moins de 50 cm du bras. ESPACE = arrêt.')
            elif k == 'b': gestes.stop()
            elif k == 'q': gestes.stop(); time.sleep(0.6); return
        time.sleep(0.03)

def main():
    bras = 2 if 'bras2' in sys.argv[1:] else 1
    if bras == 2:
        import bras2; bras2.installer()
    import controle_bras as C
    print(f'=== Câlin robot d\'accueil : gestes du BRAS {bras} ===')
    print('AVANT de commencer : l\'autre bras HORS TENSION et posé loin de celui-ci, 50 cm libres tout autour, quelqu\'un près du bouton du bloc 12 V.')
    try: ctrl = C.Controleur()
    except C.ErreurServo as err: sys.exit(bras2.pour_bras2(str(err)) if bras == 2 else str(err))
    g = Gestes(ctrl, bras)
    try: serveur(g)
    except OSError: sys.exit('Ce programme tourne déjà dans une autre fenêtre : ferme-la d\'abord.')
    print('\nGestes BLOQUÉS. A = autoriser 10 minutes · B = bloquer · ESPACE = ARRÊT · Q = quitter')
    try: boucle(g)
    except KeyboardInterrupt: g.stop(); time.sleep(0.6)
    print('\nLe bras reste TENU par ses servos. TIENS-LE avant de couper le 12 V, sinon il tombe.')

if __name__ == '__main__': main()
