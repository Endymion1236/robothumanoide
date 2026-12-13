"""Essai du doigt motorisé (banc d'essai, servo SCS0009 sur la deuxième carte Waveshare, en 6 V).

Lancer : tester_doigt.bat (FD fermé ; carte de la main branchée en USB et alimentée en 6 V, ou 5 V pour un premier essai).
Commandes :
  d        la liste des doigts branchés ; « d majeur » (ou « d 23 ») : régler un AUTRE doigt, sans rien débrancher ni quitter
  i        état du servo : position, charge, tension, température
  n 22     donner un autre numéro au servo (les doigts : pouce 21, index 22, majeur 23, annulaire 24, auriculaire 25)
  v        petit mouvement d'essai, SANS fil monté : ± 20° autour de la position actuelle
  m        mettre le servo au milieu de sa course (pour monter les fils, doigt à moitié plié)
  c        apprendre la course du doigt, fils montés : le servo tourne doucement d'un côté jusqu'à sentir la butée du doigt,
           puis de l'autre ; tu dis de quel côté le doigt est plié
  b        doigt à élastique, AVANT d'accrocher le fil : le servo va au bout de sa course, puis tourne de 30° et revient pour
           te montrer dans quel sens il enroulera le fil (il lui faut ≈ 220° d'un seul côté : le milieu ne suffit pas)
  e        apprendre la course du doigt À ÉLASTIQUE (un seul fil, qui plie ; l'élastique rouvre) : monte le fil doigt TENDU,
           juste tendu sans tirer ; le servo cherche le côté où le doigt se plie, jusqu'à sa butée. « e 50 » : butée cherchée plus fort
  x 100    essai d'endurance : 100 fois plié puis tendu, avec un compte rendu (rapports/endurance_doigt_….txt). Ctrl+C l'arrête.
           Le servo ne VOIT pas si le doigt revient droit (le fil est détendu) : c'est toi qui comptes les retours ratés.
  pp / pm  il ne plie pas à fond : « pp » déplace la position plié de 5° de plus, « pm » de 5° de moins (gardé s'il y arrive)
  t / p    doigt tendu / plié          a 50   aller à 50 % (0 = tendu, 100 = plié)       + / -   10 % de plus ou de moins
  r        relâcher (le doigt ne porte rien : il ne tombe pas)                                q   quitter
La course apprise est gardée dans doigts.json (sur ton PC)."""
import json, sys, time
from pathlib import Path
import doigt_servo as S
from doigt_servo import ErreurDoigt, pas, degres

REGLAGES = Path(__file__).with_name('doigts.json')
RAPPORTS = Path(__file__).with_name('rapports')   # comptes rendus des essais d'endurance (sur ton PC)
PAUSE_RETOUR = 0.6                         # secondes laissées à l'élastique pour rouvrir le doigt, entre deux pliages
RECUL = 3.0                                # degrés : on s'arrête un peu avant chaque butée trouvée
CHARGE_CONTACT = 350                       # sur 1000 : en apprenant la course, au-delà c'est la butée du doigt
DEPART_ELASTIQUE = 70                      # pas : près d'un bout de course (≈ 20°), il reste ≈ 280° pour enrouler le fil
ESSAI_MOU = 30.0                           # degrés : doigt à élastique, côté où le fil se détend, on ne va pas plus loin sans demander
MARGE_BOUT = 12.0                          # degrés : un arrêt plus près que ça du bout de course du servo n'est pas la butée du doigt (essai du 10/12/2026)
COURSE_ATTENDUE = 221.0                    # degrés, par le calcul (generer_banc_doigt.py, doigt et poulie du 29/11/2026) ; jamais plus de 260 accepté

def lire_reglages():
    try: return {int(k): v for k, v in json.loads(REGLAGES.read_text(encoding='utf-8')).items()}
    except Exception: return {}
def ecrire_reglages(r): REGLAGES.write_text(json.dumps(r, indent=1), encoding='utf-8')

class Essai:
    def __init__(self, main, demander=input, dire=print):
        self.m, self.demander, self.dire = main, demander, dire
        self.reglages = lire_reglages(); self.id = None

    def nom(self, i):
        noms = {v: k for k, v in S.NUMEROS_DOIGTS.items()}
        return f'{noms[i]} (n° {i})' if i in noms else f'servo n° {i}'

    def liste(self):
        """Les servos branchés sur la carte, avec leur doigt et ce qui est déjà appris."""
        for i in self.m.ids:
            r = self.reglages.get(i)
            self.dire(f'   {"→" if i == self.id else " "} {self.nom(i):<22} ' + (f'course apprise ({abs(degres(r["plie"] - r["tendu"])):.0f}°)' if r else 'course PAS apprise'))

    def trouver(self, texte):
        """Un doigt donné par son nom (« majeur », ou le début : « maj ») ou par son numéro. None si rien ne correspond."""
        texte = texte.strip().lower()
        if texte.isdigit(): return int(texte) if int(texte) in self.m.ids else None
        for nom, i in S.NUMEROS_DOIGTS.items():
            if texte and nom.startswith(texte) and i in self.m.ids: return i
        return None

    def prendre(self, i):
        """Passe au doigt n° i SANS rien débrancher : les autres doigts restent où ils sont."""
        self.id, self.pct = i, 0.0
        e = self.m.etat(i)
        if i in self.reglages:                             # « + » et « - » repartent de là où le doigt est vraiment
            t, p = self.reglages[i]['tendu'], self.reglages[i]['plie']
            self.pct = max(0.0, min(100.0, 100 * (e['position'] - t) / (p - t)))
        self.dire(f'Je règle maintenant : {self.nom(i)}, position {e["position"]} ({degres(e["position"]):.0f}°), {e["tension"]:.1f} V, {e["temperature"]} °C.')
        self.m.verifier(i)
        if i not in self.reglages: self.dire('   Course pas encore apprise : « b » (le servo va au bout de sa course), monte le fil doigt droit, puis « e ».')

    def choisir(self):
        ids = self.m.ids
        if not ids: raise ErreurDoigt('aucun servo ne répond sur la carte de la main')
        if len(ids) == 1: return self.prendre(ids[0])
        self.dire('Doigts branchés :'); self.liste()
        while True:
            i = self.trouver(self.demander('Lequel régler ? (son nom ou son numéro) '))
            if i is not None: return self.prendre(i)
            self.dire('   Je ne le trouve pas sur la carte. Exemples : index, majeur, 24.')

    def course(self):
        r = self.reglages.get(self.id)
        if not r: raise ErreurDoigt('course pas encore apprise : « b » (bout de course), fil monté doigt droit, puis « e » (apprendre)')
        return r['tendu'], r['plie']

    def aller_pct(self, pct):
        t, p = self.course(); pct = max(0.0, min(100.0, pct))
        pos, etat = self.m.aller(self.id, t + (p - t) * pct / 100)
        fait = max(0.0, 100 * (pos - t) / (p - t))
        self.dire(f'   {pct:.0f} % demandé → {fait:.0f} % ({etat})' + ('  : le doigt est bloqué, il tient sa place' if etat == 'bloqué' else ''))
        self.pct = fait

    def retoucher_plie(self, d):
        """Doigt qui ne plie pas à fond (ou qui force en bout de pliage) : déplace la position « plié » de d degrés (+ = plie
        plus). Le doigt y va D'ABORD ; la nouvelle position n'est gardée que s'il y arrive sans se bloquer."""
        t, p = self.course(); sens = 1 if p > t else -1
        n = p + sens * pas(d)
        if min(n, S.PAS_MAX - n) < pas(MARGE_BOUT):
            raise ErreurDoigt('le servo est au bout de sa propre course : il ne peut pas enrouler plus. Desserre la vis du fil, « b », retends le fil doigt droit, puis « e ».')
        if not pas(60) <= abs(n - t) <= pas(260): raise ErreurDoigt(f'la course ferait {degres(abs(n - t)):.0f}° : hors de 60 à 260°, je ne touche à rien')
        pos, etat = self.m.aller(self.id, n)
        if etat != 'arrivé':
            self.m.aller(self.id, p)
            raise ErreurDoigt(f'le doigt force avant d\'y arriver ({etat} à {degres(abs(n - pos)):.0f}° de la cible) : il est à sa vraie butée, ou quelque chose '
                              'le gêne. Je garde l\'ancienne position « plié » et j\'y reviens.')
        self.reglages[self.id] = dict(self.reglages[self.id], plie=int(n)); ecrire_reglages(self.reglages); self.pct = 100.0
        self.dire(f'   Position « plié » déplacée de {d:+.0f}° et gardée : course de {degres(abs(n - t)):.0f}° (tendu {t}, plié {n}).')

    def petit_essai(self):
        p0 = self.m.position(self.id)
        for d in (20, -20, 0):
            pos, etat = self.m.aller(self.id, p0 + pas(d)); self.dire(f'   {d:+d}° → position {pos} ({etat})')

    def milieu(self):
        pos, etat = self.m.aller(self.id, 512); self.dire(f'   milieu : position {pos} ({etat}). Monte les fils doigt à MOITIÉ plié (environ 45° par charnière).')

    def apprendre(self, force=None):
        """Tourne par petits pas d'un côté jusqu'à la butée du doigt (la force monte ou le servo n'avance plus), puis de l'autre."""
        # force : seuil de la butée en % (35 par défaut). Premier essai réel (Nicolas, 29/11/2026) : en 5 V, le frottement des fils
        # dépassait déjà 35 % avant la fin du pli, et la course « plié » s'arrêtait trop tôt (« pas assez enroulé »). « c 50 » ou
        # « c 60 » laissent le servo pousser davantage avant de conclure à une butée ; jamais plus de 80 %.
        seuil = CHARGE_CONTACT if force is None else int(10 * max(20.0, min(80.0, force)))
        self.dire(f'   Recherche des butées : je m\'arrête quand la force dépasse {seuil / 10:.0f} %.')
        if not self.demander('   Les deux fils sont montés et tendus, le doigt dans le vide ? (o/n) ').strip().lower().startswith('o'): return
        p0 = self.m.position(self.id); bouts = []
        for sens in (1, -1):
            pos, trouve = p0, False
            while True:
                cible = pos + sens * pas(6)
                if not 0 <= cible <= S.PAS_MAX:
                    self.dire('   Bout de course du servo atteint sans trouver la butée du doigt : un fil est sans doute détendu.'); break
                if abs(degres(cible - p0)) > 200:
                    self.dire('   Plus de 200° sans butée : je m\'arrête (fil détendu ou glissé ?).'); break
                pos, etat = self.m.aller(self.id, cible, vitesse=120, arret_charge=seuil)
                if etat != 'arrivé': trouve = True; break
            self.m.aller(self.id, p0)
            if not trouve: raise ErreurDoigt('butée du doigt pas trouvée de ce côté : le servo est revenu au départ. Retends les fils, puis recommence « c ».')
            bouts.append(pos); self.dire(f'   Butée trouvée à la position {pos} ({degres(pos - p0):+.0f}° depuis le départ).')
        a, b = bouts
        etendue = degres(abs(a - b))
        if etendue < 60: raise ErreurDoigt(f'course de seulement {etendue:.0f}° : les fils sont-ils accrochés à la poulie ?')
        if etendue > 260: raise ErreurDoigt(f'course de {etendue:.0f}° : trop, un fil a dû glisser')
        self.m.aller(self.id, a)
        rep = self.demander('   Regarde le doigt maintenant : est-il PLIÉ (p) ou TENDU (t) ? ').strip().lower()
        plie, tendu = (a, b) if rep.startswith('p') else (b, a)
        s = 1 if plie > tendu else -1
        tendu, plie = tendu + s * pas(RECUL), plie - s * pas(RECUL)
        self.reglages[self.id] = {'tendu': int(tendu), 'plie': int(plie)}; ecrire_reglages(self.reglages)
        self.dire(f'   Course apprise : tendu {tendu}, plié {plie}, soit {degres(abs(plie - tendu)):.0f}° (le calcul en prévoyait {COURSE_ATTENDUE:.0f}).')
        self.aller_pct(0)

    def bout_de_course(self):
        """Doigt à élastique : un seul fil, enroulé d'un seul côté sur ≈ 220°. Depuis le milieu (« m »), il ne reste que 150° de
        chaque côté : on part donc d'un bout, et on montre le sens dans lequel le servo enroulera."""
        pos, etat = self.m.aller(self.id, DEPART_ELASTIQUE)
        self.dire(f'   Servo au bout de sa course : position {pos} ({etat}). Regarde la poulie : je tourne de 30° dans le sens qui')
        self.dire('   ENROULERA le fil, puis je reviens.')
        self.m.aller(self.id, pos + pas(30)); self.m.aller(self.id, pos)
        self.dire('   Accroche le fil du bas pour que ce sens-là l\'enroule, doigt DROIT, fil juste tendu ; puis « e ».')

    def apprendre_elastique(self, force=None):
        """Doigt à un seul fil + élastique de rappel (décision du 05/12/2026). Pas de butée côté « tendu » : c'est l'élastique qui
        rouvre le doigt, le fil se détend simplement. Le départ (fil juste tendu, doigt droit) est donc la position « tendu ».
        Le servo essaie un petit côté puis l'autre : du côté où le fil se détend, rien ne force (on s'arrête à ESSAI_MOU degrés
        pour ne pas dérouler le fil de la poulie) ; du côté où il tire, le doigt se plie jusqu'à sa butée."""
        seuil = CHARGE_CONTACT if force is None else int(10 * max(20.0, min(80.0, force)))
        self.dire(f'   Doigt à élastique : je cherche la butée « plié », je m\'arrête quand la force dépasse {seuil / 10:.0f} %.')
        if not self.demander('   Le fil du bas est monté, le doigt est DROIT et le fil juste tendu (sans tirer), le doigt dans le vide ? (o/n) ').strip().lower().startswith('o'): return
        p0 = self.m.position(self.id); trouve = None
        for sens in (1, -1):
            pos, demande = p0, sens == -1        # le 2e côté n'est essayé que si le 1er est écarté : pas de question
            while True:
                cible = pos + sens * pas(6)
                if not 0 <= cible <= S.PAS_MAX: self.dire('   Bout de course du servo atteint de ce côté.'); break
                ecart = abs(degres(cible - p0))
                if ecart > 260: self.dire('   Plus de 260° sans butée : le fil a sans doute glissé.'); break
                pos, etat = self.m.aller(self.id, cible, vitesse=120, arret_charge=seuil)
                if etat != 'arrivé': trouve = (sens, pos); break
                if ecart >= ESSAI_MOU and not demande and (demande := True) and self.demander(f'   {ecart:.0f}° de ce côté : le doigt commence-t-il à se PLIER ? (o/n) ').strip().lower().startswith('n'):
                    self.dire('   Pas de ce côté (le fil se détend) : je reviens au départ et j\'essaie l\'autre.'); break
            self.m.aller(self.id, p0)
            if trouve: break
        if not trouve: raise ErreurDoigt('butée « plié » pas trouvée : le fil est-il bien accroché à la poulie et au doigt ? Le servo est revenu au départ.')
        sens, butee = trouve
        etendue = degres(abs(butee - p0))
        self.dire(f'   Butée « plié » trouvée à la position {butee} ({degres(butee - p0):+.0f}° depuis le départ).')
        if min(butee, S.PAS_MAX - butee) < pas(MARGE_BOUT):
            raise ErreurDoigt(f'arrêt à {degres(min(butee, S.PAS_MAX - butee)):.0f}° du bout de course du SERVO, après {etendue:.0f}° : ce n\'est pas la butée '
                              f'du doigt, le servo n\'a plus de place pour enrouler (il lui faut ≈ {COURSE_ATTENDUE:.0f}°). Rien n\'est enregistré. Desserre '
                              'la vis du fil sur la poulie, tape « b » (le servo va à son bout de course), retends le fil doigt droit, puis « e ».')
        if etendue < 60: raise ErreurDoigt(f'course de seulement {etendue:.0f}° : le doigt s\'arrête-t-il contre quelque chose ? (ou « e 50 » si l\'élastique force beaucoup)')
        plie = butee - sens * pas(RECUL)
        self.reglages[self.id] = {'tendu': int(p0), 'plie': int(plie), 'elastique': True}; ecrire_reglages(self.reglages)
        self.dire(f'   Course apprise : tendu {p0}, plié {plie}, soit {degres(abs(plie - p0)):.0f}° (le calcul en prévoyait {COURSE_ATTENDUE:.0f}).')
        self.aller_pct(0)

    def endurance(self, n=100):
        """n cycles plié → tendu sur la course apprise. Note à chaque cycle la position atteinte, la force de tenue doigt plié, la
        tension et la température ; s'arrête après 3 pliages bloqués de suite ou si le servo chauffe (verifier le refuse)."""
        n = max(1, min(500, int(n))); t0, p0 = self.course(); e0 = self.m.etat(self.id); debut = time.time()
        self.dire(f'   Endurance : {n} fois plié puis tendu ({degres(abs(p0 - t0)):.0f}° de course). Regarde le doigt et COMPTE les fois où il ne')
        self.dire('   revient pas droit tout seul. Ctrl+C pour arrêter.')
        lignes, bloques, suite, arret, fait = [], 0, 0, 'terminé', 0
        try:
            for k in range(1, n + 1):
                pos, etat = self.m.aller(self.id, p0); time.sleep(0.3); e = self.m.etat(self.id)
                manque = degres(abs(p0 - pos))
                if etat != 'arrivé': bloques += 1; suite += 1
                else: suite = 0
                self.m.aller(self.id, t0); time.sleep(PAUSE_RETOUR); fait = k
                lignes.append(f'{k:4d}  plié {etat:9s} à {manque:4.0f}° de la cible   tenue {abs(e["charge"]) / 10:3.0f} %   {e["tension"]:.1f} V   {e["temperature"]} °C')
                if k % 10 == 0 or etat != 'arrivé': self.dire('   ' + lignes[-1])
                if suite >= 3: arret = '3 pliages bloqués de suite'; break
        except KeyboardInterrupt: arret = 'arrêté au clavier'
        except ErreurDoigt as err: arret = f'arrêt de sécurité : {err}'
        try: self.m.aller(self.id, t0)
        except ErreurDoigt: pass
        e1 = self.m.etat(self.id); duree = time.time() - debut
        rates = self.demander(f'   {fait} cycles faits ({arret}). Combien de fois le doigt n\'est PAS revenu droit tout seul ? ').strip() or 'pas dit'
        bilan = [f'Endurance du doigt, servo n° {self.id}, {time.strftime("%d/%m/%Y %H:%M")}', f'Course : tendu {t0}, plié {p0} ({degres(abs(p0 - t0)):.0f}°)',
                 f'Cycles : {fait} sur {n} ({arret}), en {duree:.0f} s', f'Pliages bloqués avant la cible : {bloques}',
                 f'Retours ratés comptés par Nicolas (le servo ne les voit pas) : {rates}',
                 f'Température : {e0["temperature"]} → {e1["temperature"]} °C ; tension : {e0["tension"]:.1f} → {e1["tension"]:.1f} V', '']
        RAPPORTS.mkdir(exist_ok=True); f = RAPPORTS / f'endurance_doigt_{time.strftime("%Y%m%d_%H%M%S")}.txt'
        f.write_text('\n'.join(bilan + lignes) + '\n', encoding='utf-8')
        for l in bilan[2:6]: self.dire('   ' + l)
        self.dire(f'   Compte rendu : {f}')

    def info(self):
        e = self.m.etat(self.id); txt = f'   position {e["position"]} ({degres(e["position"]):.0f}°)'
        if self.id in self.reglages:
            t, p = self.course(); txt += f' = {max(0.0, 100 * (e["position"] - t) / (p - t)):.0f} % plié'
        self.dire(txt + f', charge {e["charge"] / 10:.0f} %, {e["tension"]:.1f} V, {e["temperature"]} °C')

    def boucle(self):
        self.pct = 0.0; self.choisir()
        self.dire('Commandes : d (liste des doigts) · d majeur (changer de doigt) · i · n 22 · v · m · c (ou c 50 : butées cherchées plus fort) · b puis e (doigt à élastique) · t · p · a 50 · x 100 (endurance) · + · - · r · q')
        while True:
            mots = self.demander('> ').strip().lower().replace(',', '.').split()
            if not mots: continue
            try:
                c = mots[0]
                if c == 'q': break
                elif c == 'i': self.info()
                elif c == 'd' and len(mots) == 1: self.liste()
                elif c == 'd':
                    i = self.trouver(mots[1])
                    if i is None: self.dire('   Je ne le trouve pas sur la carte. Tape « d » pour voir la liste.')
                    else: self.prendre(i)
                elif c == 'n' and len(mots) == 2:
                    ancien = self.id; self.m.changer_numero(ancien, int(mots[1])); self.id = int(mots[1])
                    if ancien in self.reglages: self.reglages[self.id] = self.reglages.pop(ancien); ecrire_reglages(self.reglages)
                    self.dire(f'   Le servo porte maintenant le n° {self.id}. Note-le sur une étiquette.')
                elif c == 'v': self.petit_essai()
                elif c == 'm': self.milieu()
                elif c == 'c': self.apprendre(float(mots[1]) if len(mots) == 2 else None)
                elif c == 'b': self.bout_de_course()
                elif c == 'e': self.apprendre_elastique(float(mots[1]) if len(mots) == 2 else None)
                elif c == 'x': self.endurance(int(float(mots[1])) if len(mots) == 2 else 100)
                elif c in ('pp', 'pm'): self.retoucher_plie(5 if c == 'pp' else -5)
                elif c == 't': self.aller_pct(0)
                elif c == 'p': self.aller_pct(100)
                elif c == 'a' and len(mots) == 2: self.aller_pct(float(mots[1]))
                elif c in ('+', '-'): self.aller_pct(self.pct + (10 if c == '+' else -10))
                elif c == 'r': self.m.relacher(self.id); self.dire('   Relâché.')
                else: self.dire('   commande inconnue (rien n\'a bougé)')
            except ValueError: self.dire('   il faut un nombre, par exemple : a 50')
            except ErreurDoigt as e: self.dire(f'   Refusé : {e}')

def main():
    port = sys.argv[sys.argv.index('--port') + 1] if '--port' in sys.argv else None
    try: m = S.Main(port)
    except ErreurDoigt as e: print('Impossible de commencer :', e); return 1
    print(f'Carte de la main sur {m.port_nom}, servos {m.ids}.')
    e = Essai(m)
    try: e.boucle()
    except ErreurDoigt as err: print('Arrêt :', err)
    except KeyboardInterrupt: print('\nInterrompu.')
    try:
        for i in m.ids: m.relacher(i)                    # tous les doigts, pas seulement le dernier réglé
    except ErreurDoigt: pass
    m.fermer(); print('Au revoir.'); return 0

if __name__ == '__main__': sys.exit(main())
