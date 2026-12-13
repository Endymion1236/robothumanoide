"""Piloter la main ENTIÈRE (tous les doigts ensemble) et lui faire faire des gestes.

Chaque doigt doit d'abord avoir appris sa course, UN PAR UN, avec tester_doigt.bat (« b » puis « e ») : ce programme lit
doigts.json et ne fait bouger que les doigts qui y sont. Numéros : pouce 21, index 22, majeur 23, annulaire 24, auriculaire 25.

Lancer : piloter_main.bat (FD fermé ; carte de la main branchée en USB et alimentée en 5-6 V).
Commandes :
  i                 état de chaque doigt
  ouvre / poing     main ouverte / poing fermé
  index p           un doigt plié (p), tendu (t), ou à 50 % (index 50)  ;  noms : pouce index majeur annulaire auriculaire
  montre            montrer du doigt (index tendu, les autres pliés)
  pouce             pouce levé (le pouce tendu, les autres pliés)
  v                 V de la victoire (index et majeur tendus)
  compte 3          compter de 0 à 5 sur les doigts
  coucou            faire coucou (les doigts se plient et se tendent en vague, 3 fois)
  honneur           le doigt d'honneur : il demande une confirmation (robot de club, des enfants autour)
  r                 relâcher tous les doigts            q   quitter
Sécurité : tous les doigts bougent ensemble ; un doigt qui force trop (bloqué, fil coincé) s'arrête et tient sa place,
les autres continuent."""
import json, sys, time
from pathlib import Path
import doigt_servo as S
from doigt_servo import ErreurDoigt

REGLAGES = Path(__file__).with_name('doigts.json')
ORDRE = ['pouce', 'index', 'majeur', 'annulaire', 'auriculaire']
TOLERANCE = 6                     # pas : cible atteinte
CHARGE_ARRET = S.CHARGE_ARRET     # au-delà pendant 0,4 s : doigt bloqué, il tient sa place

P, T = 100, 0                     # plié, tendu (en % de la course apprise)
GESTES = {
    'ouvre':  dict(pouce=T, index=T, majeur=T, annulaire=T, auriculaire=T),
    'poing':  dict(pouce=P, index=P, majeur=P, annulaire=P, auriculaire=P),
    'montre': dict(pouce=P, index=T, majeur=P, annulaire=P, auriculaire=P),
    'pouce':  dict(pouce=T, index=P, majeur=P, annulaire=P, auriculaire=P),
    'v':      dict(pouce=P, index=T, majeur=T, annulaire=P, auriculaire=P),
    'honneur': dict(pouce=P, index=P, majeur=T, annulaire=P, auriculaire=P),
}
COMPTE = ['index', 'majeur', 'annulaire', 'auriculaire', 'pouce']   # ordre des doigts levés pour compter

def lire_reglages():
    try: return {int(k): v for k, v in json.loads(REGLAGES.read_text(encoding='utf-8')).items()}
    except Exception: return {}

class MainEntiere:
    def __init__(self, carte, dire=print, demander=input, vide_admis=False):
        self.m, self.dire, self.demander = carte, dire, demander
        self.recharger()
        absents = [f'{n} ({S.NUMEROS_DOIGTS[n]})' for n in ORDRE if n not in self.doigts]
        sans_course = [n for n in ORDRE if S.NUMEROS_DOIGTS[n] in carte.ids and n not in self.doigts]
        self.dire('Doigts prêts : ' + (', '.join(f'{n} ({v[0]})' for n, v in self.doigts.items()) or 'AUCUN'))
        if sans_course: self.dire('Servos vus mais course pas apprise (« b » puis « e ») : ' + ', '.join(sans_course))
        if absents: self.dire('Absents ou pas prêts : ' + ', '.join(absents) + ' : ils ne bougeront pas.')
        if not self.doigts and not vide_admis: raise ErreurDoigt('aucun doigt prêt : apprends d\'abord la course de chaque doigt avec tester_doigt.bat')

    def recharger(self):
        """Relit doigts.json : à refaire quand une course vient d'être apprise ou retouchée (fenêtre de réglage)."""
        r = lire_reglages()
        self.doigts = {}                          # nom → (numéro, tendu, plié)
        for nom in ORDRE:
            i = S.NUMEROS_DOIGTS[nom]
            if i in self.m.ids and i in r: self.doigts[nom] = (i, r[i]['tendu'], r[i]['plie'])

    def cible(self, nom, pct):
        i, t, p = self.doigts[nom]; pct = max(0.0, min(100.0, pct))
        return i, round(t + (p - t) * pct / 100)

    def poser(self, voulu, delai=4.0):
        """voulu : {nom: %}. Tous les doigts partent ensemble ; on attend que chacun soit arrivé ou bloqué."""
        cibles = {}
        for nom, pct in voulu.items():
            if nom not in self.doigts: continue
            i, c = self.cible(nom, pct); self.m.verifier(i); cibles[i] = (nom, c)
        for i, (nom, c) in cibles.items():
            self.m.tenir(i)                               # après « relâcher », le servo doit reprendre sa force avant de recevoir un ordre
            res, _ = self.m.p.WritePos(i, c, 0, S.VITESSE); self.m._ok(res, f'ordre au {nom}')
        restants, trop, bloques, debut = dict(cibles), {}, [], time.time()
        while restants and time.time() - debut < delai:
            time.sleep(0.05)
            for i, (nom, c) in list(restants.items()):
                pos = self.m.position(i)
                if abs(pos - c) <= TOLERANCE: del restants[i]; continue
                if abs(self.m.charge(i)) > CHARGE_ARRET:
                    trop.setdefault(i, time.time())
                    if time.time() - trop[i] > 0.4:
                        res, _ = self.m.p.WritePos(i, pos, 0, S.VITESSE); self.m._ok(res, 'arrêt')
                        bloques.append(nom); del restants[i]
                else: trop.pop(i, None)
        if bloques: self.dire('   Bloqué (il tient sa place) : ' + ', '.join(bloques))
        if restants: self.dire('   Pas arrivé à temps : ' + ', '.join(n for n, _ in restants.values()))

    def geste(self, nom):
        if nom == 'honneur':
            if self.demander('   Le doigt d\'honneur ? Tape « oui » si aucun enfant ne regarde : ').strip().lower() != 'oui':
                self.dire('   Pas fait.'); return
        self.poser(GESTES[nom]); self.dire(f'   {nom} : fait.')

    def compter(self, n):
        n = max(0, min(5, n)); leves = COMPTE[:n]
        self.poser({d: (T if d in leves else P) for d in ORDRE}); self.dire(f'   {n}.')

    def coucou(self, fois=3):
        self.poser(GESTES['ouvre'])
        noms = [n for n in ['auriculaire', 'annulaire', 'majeur', 'index'] if n in self.doigts]
        for _ in range(fois):
            for k, n in enumerate(noms):                 # vague : chaque doigt plie un peu après le précédent
                self.poser({n: 70, **({noms[k - 1]: T} if k else {})}, delai=1.5)
            self.poser({noms[-1]: T}, delai=1.5)
        self.dire('   Coucou !')

    def info(self):
        for nom, (i, t, p) in self.doigts.items():
            e = self.m.etat(i); pct = max(0.0, 100 * (e['position'] - t) / (p - t))
            self.dire(f'   {nom:<12} n° {i} : {pct:3.0f} % plié, charge {e["charge"] / 10:.0f} %, {e["tension"]:.1f} V, {e["temperature"]} °C')

    def relacher(self):
        for i, _, _ in self.doigts.values(): self.m.relacher(i)

    def boucle(self):
        self.dire('Commandes : i · ouvre · poing · index p / t / 50 · montre · pouce · v · compte 3 · coucou · honneur · r · q')
        while True:
            mots = self.demander('> ').strip().lower().replace(',', '.').split()
            if not mots: continue
            c = mots[0]
            try:
                if c == 'q': break
                elif c == 'i': self.info()
                elif c in GESTES and len(mots) == 1: self.geste(c)
                elif c == 'compte' and len(mots) == 2: self.compter(int(mots[1]))
                elif c == 'coucou': self.coucou()
                elif c == 'r': self.relacher(); self.dire('   Tous relâchés.')
                elif c in ORDRE and len(mots) == 2:
                    if c not in self.doigts: self.dire(f'   le {c} n\'est pas prêt'); continue
                    pct = {'p': P, 't': T}.get(mots[1])
                    self.poser({c: float(mots[1]) if pct is None else pct})
                else: self.dire('   commande inconnue (rien n\'a bougé)')
            except ValueError: self.dire('   il faut un nombre, par exemple : index 50 ou compte 3')
            except ErreurDoigt as e: self.dire(f'   Refusé : {e}')

def main():
    port = sys.argv[sys.argv.index('--port') + 1] if '--port' in sys.argv else None
    try: m = S.Main(port)
    except ErreurDoigt as e: print('Impossible de commencer :', e); return 1
    print(f'Carte de la main sur {m.port_nom}, servos {m.ids}.')
    try:
        h = MainEntiere(m); h.boucle()
    except ErreurDoigt as err: print('Arrêt :', err)
    except KeyboardInterrupt: print('\nInterrompu.')
    try:
        for i in m.ids: m.relacher(i)
    except ErreurDoigt: pass
    m.fermer(); print('Au revoir.'); return 0

if __name__ == '__main__': sys.exit(main())
