"""DEUX BRAS, une caméra : ce que les deux programmes partagent (calcul et liaison, aucun mouvement ici).

Organisation (demande de Nicolas du 08/12/2026 : les deux bras jouent ENSEMBLE contre lui au morpion) :
  - le programme du BRAS 1 (bras1_assistant.py, lanceur bras1_assistant.bat) tourne seul, SANS caméra ; il attend les ordres ;
  - le programme du BRAS 2 (morpion_deux_bras.py, lanceur morpion_deux_bras.bat) a la caméra, mène la partie, et choisit pour
    chaque coup le bras qui le joue ; quand c'est le bras 1, il lui envoie l'ordre et lui prête ses yeux (les objets vus,
    traduits dans le repère du bras 1).
  - UN SEUL BRAS BOUGE À LA FOIS : l'autre attend AU REPOS (il est compté comme un obstacle haut autour de son socle).
Les deux programmes se parlent sur le PC lui-même (adresse 127.0.0.1), une ligne de texte JSON par message.

Repères : chaque bras a le sien (origine sur l'axe de SON socle, X à droite vu de derrière, Y vers l'avant), donné par SON
regler_table (camera/table.json pour le bras 1, camera/table_bras2.json pour le bras 2). Les 4 marqueurs sont les mêmes : on en
déduit où est un bras par rapport à l'autre, sans rien mesurer entre les deux bras (décision du 12/12/2026).
PROTOTYPE : essayé avec de faux bras (sans servos ni caméra) seulement."""
import json, math, queue, socket, threading, time

ADRESSE = ('127.0.0.1', 50707)
ECART_TABLES = 15.0              # mm : au-delà, les deux regler_table ne décrivent pas les mêmes marqueurs (l'un des deux est faux)
RAYON_AU_REPOS = 120.0           # mm autour de l'axe du socle de l'autre bras, quand il est au repos (bras levé, socle, câbles)
HAUT_AU_REPOS = 450.0            # mm : hauteur de cet obstacle (le bras levé dépasse de loin tout ce que la pince transporte)

# ---------- passage d'un repère à l'autre ----------
def ajuster(a, b):
    """Le déplacement (rotation + translation, sans changer les longueurs) qui amène les points a sur les points b, au mieux.
    a, b : listes de (x, y) dans le même ordre. Renvoie {'angle' (degrés), 'tx', 'ty', 'ecart' (mm, le pire des points)}."""
    n = len(a)
    ax, ay = sum(p[0] for p in a) / n, sum(p[1] for p in a) / n
    bx, by = sum(p[0] for p in b) / n, sum(p[1] for p in b) / n
    s = sum((p[0] - ax) * (q[1] - by) - (p[1] - ay) * (q[0] - bx) for p, q in zip(a, b))
    c = sum((p[0] - ax) * (q[0] - bx) + (p[1] - ay) * (q[1] - by) for p, q in zip(a, b))
    th = math.atan2(s, c); co, si = math.cos(th), math.sin(th)
    t = {'angle': math.degrees(th), 'tx': bx - (co * ax - si * ay), 'ty': by - (si * ax + co * ay)}
    t['ecart'] = max(math.hypot(*(qq - pp for qq, pp in zip(q, point(t, *p)))) for p, q in zip(a, b))
    return t

def point(t, x, y):
    th = math.radians(t['angle'])
    return (math.cos(th) * x - math.sin(th) * y + t['tx'], math.sin(th) * x + math.cos(th) * y + t['ty'])

def inverse(t):
    th = math.radians(t['angle']); co, si = math.cos(th), math.sin(th)
    return {'angle': -t['angle'], 'tx': -(co * t['tx'] + si * t['ty']), 'ty': -(-si * t['tx'] + co * t['ty']), 'ecart': t.get('ecart', 0.0)}

def depuis_tables(coins_a, coins_b):
    """coins_a, coins_b : {numéro de marqueur: (x, y)} vus de deux socles. Le passage du repère a au repère b."""
    ids = sorted(set(coins_a) & set(coins_b))
    if len(ids) < 2: raise ValueError('il faut au moins 2 marqueurs communs')
    return ajuster([coins_a[i] for i in ids], [coins_b[i] for i in ids])

def objet_vers(t, o):
    """Un objet vu par la caméra (dict de objets.trouver) dans l'autre repère, prêt à partir en JSON."""
    r = {}
    for k, v in o.items():
        if k == 'contour': r[k] = [list(point(t, float(p[0]), float(p[1]))) for p in v]
        elif hasattr(v, 'item'): r[k] = v.item()          # nombre numpy -> nombre ordinaire
        else: r[k] = v
    r['X'], r['Y'] = point(t, float(o['X']), float(o['Y']))
    if 'axe_court' in o: r['axe_court'] = float(o['axe_court']) + t['angle']
    return r

def obstacle_au_repos(x, y, nom='l\'autre bras'):
    """L'autre bras, au repos : un obstacle haut autour de son socle (même forme que les objets pour obstacles.geste_libre)."""
    return {'X': float(x), 'Y': float(y), 'rayon': RAYON_AU_REPOS, 'hauteur': HAUT_AU_REPOS, 'nom': nom}

def ordre_des_bras(case_xy, socles):
    """Les bras à essayer pour une case, le plus proche d'abord. socles : {nom: (x, y)} dans le même repère que la case."""
    return sorted(socles, key=lambda n: math.hypot(case_xy[0] - socles[n][0], case_xy[1] - socles[n][1]))

# ---------- quelle carte de servos est celle de quel bras ----------
SERVOS_CONNUS = (1, 2, 3, 4, 5, 6, 11, 12, 13, 14, 15, 16)
PRESENTS = {}        # port -> numéros des servos qui répondent sur une carte où le socle cherché est muet

def etat_des_cartes(ident):
    """Pour chaque port qui ressemble à une carte de servos : (port, état), état = 'repond', 'muette' (port ouvert, le servo
    `ident` ne répond pas) ou 'occupee' (port déjà pris par un autre programme). Rien ne bouge : simple « es-tu là ? »."""
    import serial.tools.list_ports
    from scservo_sdk import PortHandler, sms_sts, COMM_SUCCESS
    etats = []
    for p in serial.tools.list_ports.comports():
        if not ('CH34' in (p.description or '') or p.vid == 0x1A86 or 'USB' in (p.description or '').upper()): continue
        ph = PortHandler(p.device)
        try:
            if not ph.openPort(): etats.append((p.device, 'occupee')); continue
        except Exception: etats.append((p.device, 'occupee')); continue
        etat = 'muette'
        try:
            if ph.setBaudRate(1_000_000):
                bus = sms_sts(ph)
                for _ in range(3):                       # 16/12/2026 : par un hub, le premier « es-tu là ? » peut se perdre
                    if bus.ping(ident)[1] == COMM_SUCCESS: etat = 'repond'; break
                    time.sleep(0.05)
                if etat == 'muette':                     # qui d'autre répond sur cette carte ? (12 V coupé, ou carte de l'autre bras)
                    PRESENTS[p.device] = [i for i in SERVOS_CONNUS if i != ident and bus.ping(i)[1] == COMM_SUCCESS]
        except Exception: pass
        finally: ph.closePort()
        etats.append((p.device, etat))
    return etats

def cartes_qui_repondent(ident):
    """Les ports COM où un servo de numéro `ident` répond (1 = socle du bras 1, 11 = socle du bras 2)."""
    return [port for port, etat in etat_des_cartes(ident) if etat == 'repond']

def message_aucune_carte(ident_socle, nom, etats):
    """Ce qu'on dit à Nicolas quand le socle d'un bras ne répond nulle part : ce que Windows voit, et où chercher."""
    if not etats:
        return (f'Windows ne voit AUCUNE carte de servos : ce n\'est pas le 12 V, c\'est l\'USB (hub, câble). Branche la carte du '
                f'{nom} directement sur une prise du PC, sans le hub, et relance.')
    def dit(port, e):
        if e == 'occupee': return 'déjà ouverte par un autre programme'
        la = PRESENTS.get(port)
        if la is None: return 'ouverte, mais le servo ne répond pas'
        if not la: return 'ouverte, AUCUN servo n\'y répond : 12 V absent sur cette carte, ou cavalier jaune pas sur B'
        return 'ouverte, servos n° ' + ', '.join(map(str, la)) + ' présents, mais pas le n° ' + str(ident_socle)
    vu = ', '.join(f'{port} ({dit(port, e)})' for port, e in etats)
    suite = []
    if all(e == 'occupee' for _, e in etats):
        # 16/12/2026 : à deux bras, la carte de l'AUTRE bras est tenue par son programme, c'est normal. Si c'est la seule vue, celle de ce bras manque.
        return (f'Aucune carte ne répond pour le {nom} (servo n° {ident_socle}). Windows ne voit que {vu} : si c\'est la carte de '
                f'l\'autre bras, tenue par sa fenêtre, c\'est normal, ne la ferme pas. La carte du {nom}, elle, n\'est PAS vue par '
                f'Windows : c\'est son USB (câble mal enfoncé ou câble de charge seule, prise du hub, bloc secteur du hub). Change sa '
                f'prise ou son câble, puis relance. Si aucune autre fenêtre de bras n\'est ouverte : ferme FD et les fenêtres noires.')
    if any(e == 'occupee' for _, e in etats): suite.append('ferme les autres fenêtres noires et FD')
    if any(e == 'muette' for _, e in etats):
        suite.append(f'vérifie le 12 V du {nom} et le câble du servo n° {ident_socle} sur sa carte ; si le 12 V est bon, '
                     f'branche cette carte directement sur le PC, sans le hub')
    return (f'Aucune carte ne répond pour le {nom} (servo n° {ident_socle}). Cartes vues par Windows : {vu}. À faire : '
            + ' ; '.join(suite) + '.')

def port_du_bras(ident_socle, nom):
    """Le port de la carte d'un bras, reconnu au numéro de son socle. Message clair si zéro ou plusieurs cartes répondent."""
    etats = etat_des_cartes(ident_socle)
    t = [port for port, e in etats if e == 'repond']
    if len(t) == 1: return t[0]
    if not t: raise RuntimeError(message_aucune_carte(ident_socle, nom, etats))
    raise RuntimeError(f'Plusieurs cartes ont un servo n° {ident_socle} ({", ".join(t)}) : un servo neuf (n° 1) est-il branché sur la '
                       f'carte de l\'autre bras ? Débranche-le (12 V coupé) avant de relancer.')

# ---------- la liaison entre les deux programmes ----------
class Liaison:
    """Une ligne JSON par message, dans les deux sens. Un fil lit en continu et range les messages dans une boîte ; `si_recu`
    (facultatif) est appelé AUSSITÔT à l'arrivée de chaque message (sert à l'arrêt d'urgence, qui ne doit pas attendre)."""
    def __init__(self, sock, si_recu=None):
        self.s, self.si_recu, self.boite, self.verrou, self.ouverte = sock, si_recu, queue.Queue(), threading.Lock(), True
        threading.Thread(target=self._lire, daemon=True).start()

    def _lire(self):
        f = self.s.makefile('r', encoding='utf-8')
        try:
            for ligne in f:
                try: m = json.loads(ligne)
                except ValueError: continue
                if self.si_recu: self.si_recu(m)
                self.boite.put(m)
        except OSError: pass
        self.ouverte = False; self.boite.put(None)

    def envoyer(self, **m):
        with self.verrou: self.s.sendall((json.dumps(m, ensure_ascii=False) + '\n').encode('utf-8'))

    def recevoir(self, delai=None):
        """Le message suivant ; None si la liaison est coupée ; TimeoutError si rien n'arrive à temps."""
        try: m = self.boite.get(timeout=delai)
        except queue.Empty: raise TimeoutError('l\'autre programme ne répond pas')
        if m is None: self.boite.put(None)          # la coupure reste visible pour les appels suivants
        return m

    def fermer(self):
        try: self.s.close()
        except OSError: pass

def attendre_maitre(si_recu=None, adresse=ADRESSE):
    srv = socket.socket(); srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); srv.bind(adresse); srv.listen(1)
    s, _ = srv.accept(); srv.close(); return Liaison(s, si_recu)

def joindre_assistant(adresse=ADRESSE, delai=3.0):
    try: s = socket.create_connection(adresse, timeout=delai)
    except OSError: raise RuntimeError('le programme du bras 1 ne répond pas : lance d\'abord bras1_assistant.bat et attends « J\'attends le bras 2 ».')
    s.settimeout(None); return Liaison(s)


def joindre_ou_lancer(adresse=ADRESSE, attente=60.0, commande=None, dire=print):
    """UN SEUL lanceur pour les deux bras (demande de Nicolas, 18/12/2026) : si le programme du bras 1 ne tourne pas encore,
    on l'ouvre nous-mêmes dans une DEUXIÈME fenêtre noire, puis on attend qu'il soit prêt. Il reste un programme à part (ses
    réglages, sa visée, sa carte) : seule la manœuvre change. commande : pour les essais."""
    import subprocess, sys, time
    from pathlib import Path
    try: return joindre_assistant(adresse, 1.0)
    except RuntimeError: pass
    ici = Path(__file__).resolve().parent
    dire('J\'ouvre le programme du bras 1 dans une deuxième fenêtre (laisse-la ouverte)...')
    if commande: proc = subprocess.Popen(commande, cwd=ici)
    elif sys.platform == 'win32':                              # fenêtre à part, qui reste ouverte si le programme s'arrête (pour lire son message)
        proc = subprocess.Popen(f'cmd /c ""{sys.executable}" bras1_assistant.py & pause"', cwd=ici, creationflags=subprocess.CREATE_NEW_CONSOLE)
    else: proc = subprocess.Popen([sys.executable, 'bras1_assistant.py'], cwd=ici)
    fin = time.time() + attente
    while time.time() < fin:
        try: return joindre_assistant(adresse, 1.0)
        except RuntimeError: pass
        if proc.poll() is not None: break
        time.sleep(1.0)
    raise RuntimeError('le programme du bras 1 n\'a pas démarré : lis le message dans SA fenêtre (12 V du bras 1 ? carte USB ? '
                       'regler_table du bras 1 ?), ferme-la, puis relance.')
