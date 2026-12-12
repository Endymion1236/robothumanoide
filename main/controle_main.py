"""La main dans une FENÊTRE : un bouton par geste, une réglette par doigt (demande de Nicolas du 12/12/2026).

C'est piloter_main.py avec des boutons : mêmes gestes, mêmes sécurités (un doigt bloqué s'arrête seul et tient sa place).
Chaque doigt doit d'abord avoir appris sa course, UN PAR UN, avec tester_doigt.bat (« b » puis « e »).
Lancer : controle_main.bat (FD fermé, carte de la main en USB et en 5-6 V).   Sans matériel, pour voir : --essai
Les ordres partent l'un après l'autre (un seul fil parle à la carte) ; « Relâcher » passe devant tout le reste."""
import queue, sys, threading, time
import doigt_servo as S, piloter_main as PM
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
        self.etats = {}                                   # nom → (% plié, charge %, °C), rafraîchi quand la main ne fait rien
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
        self.h.relacher(); self.stop = False; self.messages.put('Tous les doigts sont relâchés.')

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
            for nom, (i, t, p) in self.h.doigts.items():
                e = self.h.m.etat(i)
                self.etats[nom] = (max(0.0, min(100.0, 100 * (e['position'] - t) / (p - t))), e['charge'] / 10, e['temperature'])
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
    from servo_doigt_simule import DoigtSimule
    ids = [22, 23, 24, 25]
    PM.lire_reglages = lambda: {i: {'tendu': 70, 'plie': 880} for i in ids}
    return S.Main(paquets=PlusieursFaux([DoigtSimule(i, position=70, butees_doigt=(60, 900), tension=5.1) for i in ids]))

# ---------- la fenêtre ----------
def fenetre(pilote):
    import tkinter as tk
    from tkinter import ttk, messagebox
    h = pilote.h
    r = tk.Tk(); r.title('Câlin : la main'); r.geometry('560x620')
    gros = ('Segoe UI', 13)
    def ordre(quoi, *a):
        if not pilote.faire(quoi, *a): pilote.messages.put('Doucement : j\'ai déjà 3 gestes en attente.')

    tk.Label(r, text='Gestes', font=('Segoe UI', 14, 'bold')).pack(pady=(10, 2))
    g = tk.Frame(r); g.pack()
    for k, (cle, titre) in enumerate(NOMS_GESTES):
        tk.Button(g, text=titre, font=gros, width=16, height=2, command=lambda c=cle: ordre(h.poser, PM.GESTES[c])).grid(row=k // 3, column=k % 3, padx=4, pady=4)
    tk.Button(g, text='Coucou', font=gros, width=16, height=2, command=lambda: ordre(h.coucou)).grid(row=1, column=2, padx=4, pady=4)

    c = tk.Frame(r); c.pack(pady=6)
    tk.Label(c, text='Compter :', font=gros).pack(side='left')
    for n in range(6):
        tk.Button(c, text=str(n), font=gros, width=3, command=lambda n=n: ordre(h.compter, n)).pack(side='left', padx=2)

    tk.Label(r, text='Un doigt à la fois (0 = tendu, 100 = plié)', font=('Segoe UI', 14, 'bold')).pack(pady=(12, 2))
    d = tk.Frame(r); d.pack()
    reglettes, lectures = {}, {}
    for k, nom in enumerate(PM.ORDRE):
        pret = nom in h.doigts
        tk.Label(d, text=nom.capitalize(), font=gros, width=11, anchor='w').grid(row=k, column=0)
        s = tk.Scale(d, from_=0, to=100, orient='horizontal', length=260, state='normal' if pret else 'disabled')
        s.grid(row=k, column=1)
        if pret: s.bind('<ButtonRelease-1>', lambda e, n=nom, s=s: ordre(h.poser, {n: float(s.get())}))   # l'ordre part quand on LÂCHE la réglette
        lectures[nom] = tk.Label(d, text='' if pret else 'pas prêt', font=('Segoe UI', 10), width=22, anchor='w')
        lectures[nom].grid(row=k, column=2); reglettes[nom] = s

    b = tk.Frame(r); b.pack(pady=10)
    tk.Button(b, text='RELÂCHER TOUT', font=('Segoe UI', 14, 'bold'), bg='#c0392b', fg='white', width=18, height=2, command=pilote.relacher).pack(side='left', padx=6)
    def honneur():
        if messagebox.askyesno('Le doigt d\'honneur', 'Aucun enfant ne regarde ?'): ordre(h.poser, PM.GESTES['honneur'])
    tk.Button(b, text='…', font=gros, width=3, height=2, command=honneur).pack(side='left', padx=6)

    journal = tk.Text(r, height=6, font=('Consolas', 10), state='disabled'); journal.pack(fill='both', expand=True, padx=8, pady=(0, 8))
    def battre():
        try:
            while True:
                m = pilote.messages.get_nowait()
                journal.config(state='normal'); journal.insert('end', str(m).strip() + '\n'); journal.see('end'); journal.config(state='disabled')
        except queue.Empty: pass
        for nom, (pct, charge, temp) in list(pilote.etats.items()):
            lectures[nom].config(text=f'{pct:3.0f} % plié · force {abs(charge):.0f} % · {temp} °C', fg='#c0392b' if temp >= 55 else 'black')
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
    try: h = PM.MainEntiere(m)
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
