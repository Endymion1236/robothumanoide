"""La main dans une FENÊTRE : un bouton par geste, une réglette par doigt (demande de Nicolas du 12/12/2026).

C'est piloter_main.py avec des boutons : mêmes gestes, mêmes sécurités (un doigt bloqué s'arrête seul et tient sa place).
À droite, « Régler un doigt » (demande de Nicolas du 13/12/2026) : c'est tester_doigt.py avec des boutons, pour chaque doigt
branché, sans quitter la fenêtre : tendre, plier, 10 allers-retours, plier 5° de plus ou de moins, tout réapprendre (b puis e).
Lancer : controle_main.bat (FD fermé, carte de la main en USB et en 5-6 V).   Sans matériel, pour voir : --essai
Les ordres partent l'un après l'autre (un seul fil parle à la carte) ; « Relâcher » passe devant tout le reste."""
import queue, sys, threading, time
import doigt_servo as S, piloter_main as PM, tester_doigt as TD
from doigt_servo import ErreurDoigt

NOMS_GESTES = [('ouvre', 'Main ouverte'), ('poing', 'Poing'), ('montre', 'Montre du doigt'), ('pouce', 'Pouce levé'), ('v', 'V')]

class Pilote:
    """Fait les gestes dans un fil à part, pour que la fenêtre reste vivante. `messages` : ce que la main a à dire."""
    def __init__(self, main_entiere):
        self.h, self.ordres, self.messages, self.occupe, self.vivant = main_entiere, queue.Queue(), queue.Queue(), False, True
        self.h.dire = self.messages.put
        self.stop, poser = False, main_entiere.poser
        def poser_sauf_arret(voulu, delai=4.0):            # un geste long (coucou) s'interrompt entre deux mouvements
            if self.stop: raise ErreurDoigt('geste interrompu')
            return poser(voulu, delai)
        self.h.poser = poser_sauf_arret
        self.etats = {}                                   # numéro du servo → (texte de lecture, trop chaud ?), rafraîchi quand la main ne fait rien
        self.questions = queue.Queue()                    # (question, file de la réponse) : c'est la FENÊTRE qui demande à Nicolas
        self.essai = TD.Essai(self.h.m, demander=self.demander, dire=self.messages.put)
        aller = self.h.m.aller
        def aller_sauf_arret(*a, **k):                    # « Relâcher tout » interrompt aussi un apprentissage ou des allers-retours
            if self.stop: raise ErreurDoigt('interrompu par « Relâcher tout »')
            return aller(*a, **k)
        self.h.m.aller = aller_sauf_arret
        threading.Thread(target=self._tourner, daemon=True).start()

    def faire(self, quoi, *a):
        """Ajoute un ordre. Refusé (False) s'il y en a déjà 3 en attente : on ne veut pas d'une file de gestes qui dure."""
        if self.ordres.qsize() >= 3: return False
        self.ordres.put((quoi, a)); return True

    def relacher(self):
        """Urgent : on vide la file, le geste en cours s'arrête à la fin du mouvement commencé (4 s au plus), puis tout se relâche."""
        self.stop = True
        try:
            while True: self.ordres.get_nowait()
        except queue.Empty: pass
        self.ordres.put((self._tout_relacher, ()))

    def _tout_relacher(self):
        for i in self.h.m.ids: self.h.m.relacher(i)        # tous les servos de la carte, même ceux dont la course n'est pas apprise
        self.stop = False; self.messages.put('Tous les doigts sont relâchés.')

    def demander(self, question):
        """Appelé par le fil des gestes : la question s'affiche dans la fenêtre, on attend la réponse (2 minutes au plus)."""
        rep = queue.Queue(); self.questions.put((question.strip(), rep))
        try: return rep.get(timeout=120)
        except queue.Empty: return 'n'

    def regler(self, i, action, *a):
        """Une action de réglage sur le servo n° i (tester_doigt, sans le clavier), puis les gestes relisent les courses."""
        e = self.essai
        if e.id != i: e.id, e.pct = i, 0.0
        self.messages.put(f'— {e.nom(i)} : {action} —')
        self.h.m.verifier(i); self.h.m.tenir(i)
        try:
            if action == 'tendre': e.aller_pct(0)
            elif action == 'plier': e.aller_pct(100)
            elif action == 'allers-retours': e.endurance(*a)
            elif action == 'plié retouché': e.retoucher_plie(*a)
            elif action == 'bout de course': e.bout_de_course()
            elif action == 'apprendre': e.apprendre_elastique(*a)
        finally: self.h.recharger()

    def _tourner(self):
        while self.vivant:
            try: quoi, a = self.ordres.get(timeout=0.4)
            except queue.Empty:
                self._lire(); continue
            self.occupe = True
            try: quoi(*a)
            except ErreurDoigt as e: self.messages.put(f'Refusé : {e}')
            except Exception as e: self.messages.put(f'Erreur : {e}')
            self.occupe = False

    def _lire(self):
        try:
            prets = {i: (t, p) for i, t, p in self.h.doigts.values()}
            for i in self.h.m.ids:
                e = self.h.m.etat(i); chaud = e['temperature'] >= 55
                if i in prets:
                    t, p = prets[i]
                    self.etats[i] = (f'{max(0.0, min(100.0, 100 * (e["position"] - t) / (p - t))):3.0f} % plié · force {abs(e["charge"]) / 10:.0f} % · {e["temperature"]} °C', chaud)
                else: self.etats[i] = (f'course PAS apprise · position {e["position"]}', chaud)
        except Exception as e: self.messages.put(f'Lecture impossible : {e}')

    def arreter(self):
        self.vivant = False

# ---------- pour voir la fenêtre sans matériel ----------
class PlusieursFaux:
    """Plusieurs faux servos derrière une seule fausse carte."""
    def __init__(self, faux): self.f = {x.ident: x for x in faux}
    def ping(self, i): return self.f[i].ping(i) if i in self.f else (0, -1, 0)
    def getTxRxResult(self, r): return 'pas de réponse (simulé)'
    def __getattr__(self, nom):
        return lambda i, *a: getattr(self.f[i], nom)(i, *a)

def carte_d_essai():
    """4 faux doigts. Leurs courses vont dans un fichier provisoire : le vrai doigts.json n'est ni lu ni modifié.
    L'auriculaire n'a pas de course apprise, pour essayer « bout de course » puis « apprendre »."""
    import json, tempfile
    from pathlib import Path
    from servo_doigt_simule import DoigtSimule
    ids = [22, 23, 24, 25]
    PM.REGLAGES = TD.REGLAGES = Path(tempfile.mkdtemp()) / 'doigts_essai.json'
    TD.RAPPORTS = PM.REGLAGES.parent
    PM.REGLAGES.write_text(json.dumps({i: {'tendu': 70, 'plie': 840, 'elastique': True} for i in ids[:3]}), encoding='utf-8')
    return S.Main(paquets=PlusieursFaux([DoigtSimule(i, position=70, butees_doigt=(60, 900), tension=5.1) for i in ids]))

# ---------- la fenêtre ----------
def fenetre(pilote):
    import tkinter as tk
    from tkinter import messagebox, simpledialog
    h, m = pilote.h, pilote.h.m
    r = tk.Tk(); r.title('Câlin : la main'); r.geometry('1090x680')
    gros, moyen, titre = ('Segoe UI', 13), ('Segoe UI', 11), ('Segoe UI', 14, 'bold')
    def ordre(quoi, *a):
        if not pilote.faire(quoi, *a): pilote.messages.put('Doucement : j\'ai déjà 3 ordres en attente.')

    haut = tk.Frame(r); haut.pack(fill='x')
    gauche = tk.Frame(haut); gauche.pack(side='left', anchor='n', padx=(8, 4))
    droite = tk.LabelFrame(haut, text=' Régler un doigt ', font=titre, padx=8, pady=4); droite.pack(side='left', anchor='n', padx=(4, 8), pady=(8, 0), fill='y')

    # ----- à gauche : les gestes et une réglette par doigt -----
    tk.Label(gauche, text='Gestes', font=titre).pack(pady=(10, 2))
    g = tk.Frame(gauche); g.pack()
    for k, (cle, nom_geste) in enumerate(NOMS_GESTES):
        tk.Button(g, text=nom_geste, font=gros, width=14, height=2, command=lambda c=cle: ordre(h.poser, PM.GESTES[c])).grid(row=k // 3, column=k % 3, padx=4, pady=4)
    tk.Button(g, text='Coucou', font=gros, width=14, height=2, command=lambda: ordre(h.coucou)).grid(row=1, column=2, padx=4, pady=4)

    c = tk.Frame(gauche); c.pack(pady=6)
    tk.Label(c, text='Compter :', font=gros).pack(side='left')
    for n in range(6):
        tk.Button(c, text=str(n), font=gros, width=3, command=lambda n=n: ordre(h.compter, n)).pack(side='left', padx=2)

    tk.Label(gauche, text='Un doigt à la fois (0 = tendu, 100 = plié)', font=titre).pack(pady=(12, 2))
    d = tk.Frame(gauche); d.pack()
    reglettes, lectures = {}, {}
    def glisser(nom):
        if nom in h.doigts: ordre(h.poser, {nom: float(reglettes[nom].get())})
    for k, nom in enumerate(PM.ORDRE):
        tk.Label(d, text=nom.capitalize(), font=gros, width=10, anchor='w').grid(row=k, column=0)
        s = tk.Scale(d, from_=0, to=100, orient='horizontal', length=190); s.grid(row=k, column=1)
        s.bind('<ButtonRelease-1>', lambda e, n=nom: glisser(n))       # l'ordre part quand on LÂCHE la réglette
        lectures[nom] = tk.Label(d, text='', font=('Segoe UI', 10), width=30, anchor='w')
        lectures[nom].grid(row=k, column=2); reglettes[nom] = s

    b = tk.Frame(gauche); b.pack(pady=10)
    tk.Button(b, text='RELÂCHER TOUT', font=titre, bg='#c0392b', fg='white', width=18, height=2, command=pilote.relacher).pack(side='left', padx=6)
    def honneur():
        if messagebox.askyesno('Le doigt d\'honneur', 'Aucun enfant ne regarde ?'): ordre(h.poser, PM.GESTES['honneur'])
    tk.Button(b, text='…', font=gros, width=3, height=2, command=honneur).pack(side='left', padx=6)

    # ----- à droite : régler UN doigt (tester_doigt avec des boutons) -----
    choisi = tk.IntVar(value=m.ids[0])
    tk.Label(droite, text='1. Quel doigt ?', font=gros).pack(anchor='w')
    ch = tk.Frame(droite); ch.pack(anchor='w')
    for k, i in enumerate(m.ids):
        tk.Radiobutton(ch, text=pilote.essai.nom(i), variable=choisi, value=i, font=moyen).grid(row=k // 2, column=k % 2, sticky='w', padx=4)
    etat_choisi = tk.Label(droite, text='', font=('Segoe UI', 10), fg='#1a5276', anchor='w', justify='left'); etat_choisi.pack(anchor='w', pady=(2, 6))
    def reglage(action, *a): ordre(pilote.regler, choisi.get(), action, *a)
    def rangee(texte, boutons):
        tk.Label(droite, text=texte, font=gros).pack(anchor='w', pady=(6, 0))
        f = tk.Frame(droite); f.pack(anchor='w')
        for nom_bouton, action, a in boutons:
            tk.Button(f, text=nom_bouton, font=moyen, width=17, height=2, command=lambda action=action, a=a: reglage(action, *a)).pack(side='left', padx=3, pady=3)
    rangee('2. L\'essayer', [('Tendre', 'tendre', ()), ('Plier', 'plier', ()), ('10 allers-retours', 'allers-retours', (10,))])
    rangee('3. Il ne plie pas à fond ? (ou il force)', [('Plier 5° de PLUS', 'plié retouché', (5,)), ('Plier 5° de MOINS', 'plié retouché', (-5,))])
    rangee('4. Tout réapprendre (vis du fil desserrée avant « Bout de course »)',
           [('Bout de course', 'bout de course', ()), ('Apprendre', 'apprendre', ()), ('Apprendre plus fort', 'apprendre', (50,))])
    tk.Label(droite, justify='left', font=('Segoe UI', 10), fg='#444', text=
             'Ordre pour réapprendre : desserre la vis du fil → « Bout de course » →\nfil retendu doigt DROIT, vis serrée → « Apprendre ».\n'
             '« Plus fort » : le servo pousse jusqu\'à 50 % au lieu de 35 % avant de dire\n« butée » (élastique très tendu, frottement).').pack(anchor='w', pady=(4, 0))

    journal = tk.Text(r, height=9, font=('Consolas', 10), state='disabled'); journal.pack(fill='both', expand=True, padx=8, pady=8)
    def battre():
        try:
            while True:
                msg = pilote.messages.get_nowait()
                journal.config(state='normal'); journal.insert('end', str(msg).strip() + '\n'); journal.see('end'); journal.config(state='disabled')
        except queue.Empty: pass
        try:                                              # une question du réglage (« le doigt est droit ? ») : une seule à la fois
            question, rep = pilote.questions.get_nowait()
            if '(o/n)' in question: rep.put('o' if messagebox.askyesno('Réglage du doigt', question.replace('(o/n)', '').strip()) else 'n')
            else: rep.put(simpledialog.askstring('Réglage du doigt', question) or '')
        except queue.Empty: pass
        for nom in PM.ORDRE:
            i = S.NUMEROS_DOIGTS[nom]; pret = nom in h.doigts
            texte, chaud = pilote.etats.get(i, ('pas branché' if i not in m.ids else '', False))
            lectures[nom].config(text=texte, fg='#c0392b' if chaud else 'black')
            reglettes[nom].config(state='normal' if pret else 'disabled')
        i = choisi.get(); course = pilote.essai.reglages.get(i)
        etat_choisi.config(text=(f'Course apprise : {abs(S.degres(course["plie"] - course["tendu"])):.0f}° (tendu {course["tendu"]}, plié {course["plie"]}) ; '
                                 f'le calcul en prévoit {TD.COURSE_ATTENDUE:.0f}.' if course else 'Course PAS apprise : fais l\'étape 4.')
                           + '\n' + pilote.etats.get(i, ('', False))[0])
        r.after(200, battre)
    battre()
    def fermer():
        pilote.relacher(); time.sleep(0.3); pilote.arreter(); r.destroy()
    r.protocol('WM_DELETE_WINDOW', fermer)
    r.mainloop()

def main():
    essai = '--essai' in sys.argv
    port = sys.argv[sys.argv.index('--port') + 1] if '--port' in sys.argv else None
    try: m = carte_d_essai() if essai else S.Main(port)
    except ErreurDoigt as e: print('Impossible de commencer :', e); return 1
    print('ESSAI : 4 faux doigts, rien ne bouge en vrai.' if essai else f'Carte de la main sur {m.port_nom}, servos {m.ids}.')
    try: h = PM.MainEntiere(m, vide_admis=True)       # aucun doigt appris : la fenêtre s'ouvre quand même, pour les régler
    except ErreurDoigt as e: print('Arrêt :', e); m.fermer(); return 1
    p = Pilote(h)
    try: fenetre(p)
    finally:
        p.arreter()
        try:
            for i in m.ids: m.relacher(i)
        except ErreurDoigt: pass
        m.fermer()
    print('Au revoir.'); return 0

if __name__ == '__main__': sys.exit(main())
