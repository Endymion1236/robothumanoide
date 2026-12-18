"""Essais du morpion à deux bras SANS matériel : calcul des repères, liaison entre les deux programmes, choix du bras, arrêt.
Lancer : python test_deux_bras.py   (affiche OK ou l'essai qui échoue). Faux bras, fausse caméra : rien ne bouge."""
import math, socket, sys, threading, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'camera'))
import deux_bras as D, jouer_morpion as J, morpion as M, bras1_assistant as B1, morpion_deux_bras as MD, geometrie as G
from servos import ErreurServo

def proche(a, b, tol=0.01): return all(abs(x - y) <= tol for x, y in zip(a, b))

def essai_reperes():
    # Le bras 1 est à 450 mm à droite du bras 2 et tourné de 2° : les marqueurs vus de chacun.
    vrai = {'angle': 2.0, 'tx': 450.0, 'ty': 5.0}
    coins2 = {0: (25.0, 145.0), 1: (425.0, 145.0), 2: (413.0, 445.0), 3: (24.0, 435.0)}
    inv = D.inverse(vrai); coins1 = {k: D.point(inv, *v) for k, v in coins2.items()}
    t12 = D.depuis_tables(coins1, coins2)
    assert abs(t12['angle'] - 2.0) < 1e-6 and t12['ecart'] < 1e-6, t12
    assert proche(D.point(t12, 0, 0), (450.0, 5.0))
    assert proche(D.point(D.inverse(t12), *D.point(t12, 123.0, -45.0)), (123.0, -45.0))
    # Un marqueur mal mesuré d'un côté : l'écart le montre.
    coins1[2] = (coins1[2][0] + 30, coins1[2][1]); assert D.depuis_tables(coins1, coins2)['ecart'] > D.ECART_TABLES
    # Un objet passe d'un repère à l'autre avec son contour et son orientation.
    o = {'X': 300.0, 'Y': 230.0, 'largeur': 30.0, 'axe_court': 10.0, 'contour': [[290.0, 220.0], [310.0, 240.0]]}
    r = D.objet_vers(D.inverse(vrai), o)
    assert proche(D.point(vrai, r['X'], r['Y']), (300, 230)) and abs(r['axe_court'] - 8.0) < 1e-9 and len(r['contour']) == 2
    assert D.ordre_des_bras((300, 230), {'bras 2': (0, 0), 'bras 1': (450, 0)}) == ['bras 1', 'bras 2']
    assert D.ordre_des_bras((150, 230), {'bras 2': (0, 0), 'bras 1': (450, 0)}) == ['bras 2', 'bras 1']

def essai_ronds():
    """Les ronds du bras 1 restent loin de ceux du bras 2 (ils tombaient à 56 mm les uns des autres sans la règle `autres`)."""
    import piloter_bras as B
    B.regler_longueurs([1, 2, 3, 4, 5, 6]); garde = (M.CENTRE, G.DECALAGE_BRAS)
    try:
        G.DECALAGE_BRAS = -61.5; M.CENTRE = (225.0, 230.0)
        vue2 = (-275.0, 525.0, 150.0, 535.0); marq2 = [(25, 145), (425, 145), (413, 445), (24, 435)]
        s2 = J.emplacements(199.0, {}, 40.0, marq2, vue2)
        G.DECALAGE_BRAS = -53.5; M.CENTRE = (-225.0, 230.0)
        vue1 = (-525.0, 75.0, 150.0, 535.0); marq1 = [(x - 450, y) for x, y in marq2]
        s1 = J.emplacements(199.0, {}, 40.0, marq1, vue1, autres=[(x - 450, y) for x, y in s2])
        assert s1 and s2
        pire = min(math.hypot(a[0] + 450 - b[0], a[1] - b[1]) for a in s1 for b in s2)
        assert pire >= J.ECART_RESERVE, pire
        return len(s2), len(s1), pire
    finally: M.CENTRE, G.DECALAGE_BRAS = garde

# ---------- faux bras pour la liaison ----------
class FauxPointeur:
    def __init__(self, nom):
        self.nom, self.prise, self.haut, self.journal = nom, None, None, []
        self.c = type('c', (), {})(); self.c.hauteur = 199.0; self.c.arret = threading.Event(); self.c.socle = 1
        self.c.bus = type('bus', (), {'etat': lambda _, i: {'position': 2048}})()
    def angles(self): return (80.0, 0.0, 0.0)
    def repos(self): self.journal.append('repos'); self.prise = None
    def vider(self): pass

def faux_joueur(classe, nom, objets):
    t = classe.__new__(classe)
    t.p, t.messages, t.hauteur, t.corrections, t.niveau = FauxPointeur(nom), [], 40.0, {}, 'normal'
    t.grille, t.objets, t.au_repos, t.occupe, t.coup_prevu = [M.VIDE] * 9, list(objets), True, None, None
    t.reglage = {'x0': -200.0, 'y0': 150.0, 'largeur': 400.0, 'profondeur': 290.0}   # comme le vrai : la table des marqueurs (rectangles de réserve)
    t.attendre = False                    # comme le vrai constructeur (Poste) : a déjà masqué une méthode du même nom
    t.redresser = lambda: None; t.parole = None; t.dits = []; t.parler = t.dits.append
    return t

def essai_liaison():
    vrai = {'angle': 0.0, 'tx': 450.0, 'ty': 0.0}
    M.CENTRE = (225.0, 230.0); J.regler_case(70)
    pion1 = {'X': 400.0, 'Y': 300.0, 'largeur': 28.0, 'etroit': 22.0}          # sur un rond vert (repère du bras 2)
    pion_nicolas = {'X': 225.0, 'Y': 230.0, 'largeur': 40.0, 'etroit': 36.0}     # case 5
    vus = [pion1, pion_nicolas]
    # --- le bras 1 (assistant), avec un faux geste qui regarde, « pose » et contrôle ---
    a = faux_joueur(B1.Assistant, 'bras 1', [])
    a.spots = lambda: [D.point(D.inverse(vrai), 400.0, 300.0)]
    # (les deux « programmes » partagent ici le même M.CENTRE, celui du bras 2 : le faux plan reconnaît la case 1 à son centre)
    a.plan_du_coup = lambda reserve, objets, cible: ('plan',) if reserve and cible != M.centre_case(0) else None
    gestes = []
    def faux_geste():
        objs = a.regarder(); gestes.append((a.coup_prevu, len(objs)))
        if a.coup_prevu == 8: a.p.prise = 'pion en main'; raise ErreurServo('pose impossible (pion en main : le bras reste tenu)')
        a.p.prise = None; a.apres_mon_coup(a.coup_prevu)
    a.jouer_un_coup = faux_geste
    a.port = 'COM5'; recu = {}; a.bonjour = lambda m: (recu.update(m), {'pret': True, 'spots': [list(s) for s in a.spots()], 'hors': [], 'port': 'COM5'})[1]
    adr = ('127.0.0.1', 50000 + (int(time.time() * 1000) % 9000))
    pret = threading.Event(); fini = {}
    def cote_bras1():
        srv = socket.socket(); srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); srv.bind(adr); srv.listen(1); pret.set()
        s, _ = srv.accept(); srv.close()
        a.liaison = D.Liaison(s, lambda m: m.get('q') == 'stop' and a.p.c.arret.set())
        a.servir(); fini['ok'] = True
    th = threading.Thread(target=cote_bras1, daemon=True); th.start(); pret.wait(5)
    # --- le bras 2 (maître) ---
    t = faux_joueur(MD.JoueurADeux, 'bras 2', vus); t.t12, t.t21 = vrai, D.inverse(vrai); t.port = 'COM7'
    t.spots = lambda: [(-30.0, 330.0)]
    t.regarder = lambda delai=8.0: list(vus)
    t.plan_du_coup = lambda reserve, objets, cible: None                        # le bras 2 n'a pas de pion attrapable
    joues2 = []; MD.J.Joueur.jouer_un_coup = lambda self: joues2.append(self.coup_prevu)
    t.parler_et_dire = lambda texte: t.dits.append(texte)
    t.connecter(D.joindre_assistant(adr))
    assert proche(t.spots1[0], (400.0, 300.0)), t.spots1
    assert proche(recu['centre'], (-225.0, 230.0)) and proche(recu['autre_socle'], (-450.0, 0.0)) and proche(recu['eviter'][0], (-480.0, 330.0)), recu
    # Coup en case 6 (à droite) : le bras 1 est le plus proche et peut → il joue, en regardant par la caméra du bras 2.
    t.grille = [M.VIDE] * 9; t.grille[4] = M.NICOLAS; t.coup_prevu = 5; t.tour = M.CALIN; t.en_jeu = True
    t.apres_mon_coup = lambda case: t.grille.__setitem__(case, M.CALIN)
    t.jouer_un_coup()
    assert gestes == [(5, 2)] and t.grille[5] == M.CALIN and t.bras1_au_repos, (gestes, t.grille)
    assert any('bras 1 (à droite) joue' in m for m in t.messages), t.messages
    # Coup en case 9 : le bras 1 échoue avec le pion en main → le bras 2 refuse ensuite de bouger.
    t.coup_prevu = 8
    try: t.jouer_un_coup(); raise AssertionError('l\'erreur du bras 1 aurait dû remonter')
    except ErreurServo as err: assert 'bras 1' in str(err)
    assert not t.bras1_au_repos
    try: t.jouer_un_coup(); raise AssertionError('le bras 2 aurait dû refuser de bouger')
    except ErreurServo as err: assert 'R' in str(err)
    # R : les deux bras au repos → on peut rejouer.
    t.tout_au_repos(); assert t.bras1_au_repos and a.p.journal[-1] == 'repos'
    # Coup en case 1 (à gauche) : bras 2 essayé d'abord (pas de pion), puis bras 1 qui ne peut pas (case trop loin pour lui) → aide.
    t.coup_prevu = 0; t.jouer_un_coup(); assert t.grille[0] == M.VIDE and any('J' in m for m in t.messages[-2:])
    # Case 1, le bras 2 a maintenant un pion attrapable : il joue lui-même (il est le plus proche), le bras 1 n'est pas dérangé.
    t.plan_du_coup = lambda reserve, objets, cible: ('plan',); t.coup_prevu = 0; n = len(gestes); t.jouer_un_coup()
    assert joues2 == [0] and len(gestes) == n, (joues2, gestes)
    # ESPACE : l'arrêt arrive tout de suite chez le bras 1.
    t.occupe = None; t.fil = None; t.touche(32); time.sleep(0.3); assert a.p.c.arret.is_set()
    t.liaison.envoyer(q='au_revoir'); th.join(5); assert fini.get('ok')

if __name__ == '__main__':
    essai_reperes(); print('repères : OK')
    n2, n1, d = essai_ronds(); print(f'ronds : OK ({n2} bleus pour le bras 2, {n1} verts pour le bras 1, {d:.0f} mm au plus près)')
    essai_liaison(); print('liaison, choix du bras, erreur, repos, arrêt : OK')
