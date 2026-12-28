"""Visage 3D de Câlin (visage-tablette/calin_v2.glb) affiché dans le navigateur pendant la conversation.

Lancé par « parler.py --visage » (lancer_calin_visage.bat). Un petit serveur web, ouvert à CE PC seulement (127.0.0.1),
donne la page visage-tablette/visage.html et lui envoie au fur et à mesure ce que fait Câlin (écoute, réflexion, parole) et
l'ouverture de sa bouche. Le son, lui, sort toujours du PC (parler.py) : la page ne reçoit ni le son, ni les phrases, ni les clés.
"""
import json, queue, threading, time, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import numpy as np

DOSSIER = Path(__file__).resolve().parent.parent / 'visage-tablette'
FICHIERS = {'/': ('visage.html', 'text/html; charset=utf-8'), '/calin_v2.glb': ('calin_v2.glb', 'model/gltf-binary')}
PORT = 8765
PAS = 0.02            # une ouverture de bouche toutes les 20 ms
GAIN = 4              # volume → ouverture 0..1 (6 sur la page d'essai : bouche à fond 35 % du temps avec la voix de Câlin)

def ouvertures(pcm, freq):
    """Son brut (16 bits, mono) → ouvertures de bouche 0..1, une toutes les PAS secondes."""
    x = np.frombuffer(pcm[:len(pcm) - len(pcm) % 2], '<i2').astype(np.float32) / 32768
    n = int(freq * PAS)
    return [round(min(1.0, float(np.sqrt(np.mean(x[i:i + n] ** 2))) * GAIN), 3) for i in range(0, len(x), n)]

class SortieSuivie:
    """Enveloppe la sortie son : tout ce qui part au haut-parleur est aussi annoncé au visage, avec le moment où on
    l'ENTENDRA (le son attend dans la réserve de la carte son : sans ce calcul la bouche serait en avance)."""
    def __init__(self, sortie, freq, visage):
        self.sortie, self.freq, self.visage, self.fin = sortie, freq, visage, 0.0

    def start(self): self.sortie.start()
    def stop(self): self.sortie.stop()
    def close(self): self.sortie.close()

    def write(self, pcm):
        maintenant = time.monotonic()
        debut = max(self.fin, maintenant + float(self.sortie.latency))
        self.fin = debut + len(pcm) / 2 / self.freq
        if len(pcm) >= 2:
            self.visage.envoyer(bouche=ouvertures(pcm, self.freq), dans=round(debut - maintenant, 3), pas=PAS)
        self.sortie.write(pcm)

class Visage:
    def __init__(self, port=PORT, ouvrir=True):
        self.clients, self.verrou, self.dernier_etat = [], threading.Lock(), 'repos'
        visage = self
        class Reponse(BaseHTTPRequestHandler):
            def log_message(self, *a): pass
            def do_GET(self):
                chemin = self.path.split('?')[0]
                if chemin == '/evenements': return visage._servir(self)
                if chemin not in FICHIERS: return self.send_error(404)
                nom, genre = FICHIERS[chemin]
                donnees = (DOSSIER / nom).read_bytes()
                self.send_response(200)
                self.send_header('Content-Type', genre); self.send_header('Content-Length', str(len(donnees)))
                self.send_header('Cache-Control', 'no-cache'); self.end_headers()
                # par morceaux : envoyé d'un bloc, le modèle (2,8 Mo) restait coincé à 99 % sur le PC de Nicolas (28/12/2026)
                try:
                    for i in range(0, len(donnees), 65536): self.wfile.write(donnees[i:i + 65536])
                except OSError: pass                       # page fermée pendant le chargement
        class Serveur(ThreadingHTTPServer):
            daemon_threads = True
            allow_reuse_address = False                    # sous Windows, True laisserait deux programmes sur le même port
        try: self.serveur = Serveur(('127.0.0.1', port), Reponse)
        except OSError: self.serveur = Serveur(('127.0.0.1', 0), Reponse)      # port déjà pris : Windows en choisit un autre
        self.adresse = f'http://127.0.0.1:{self.serveur.server_address[1]}/'
        threading.Thread(target=self.serveur.serve_forever, daemon=True).start()
        print('Visage de Câlin :', self.adresse, ' (F11 : plein écran)')
        if ouvrir: webbrowser.open(self.adresse)

    def _servir(self, h):
        """Liaison permanente avec une page ouverte (« server-sent events »)."""
        file = queue.Queue()
        with self.verrou:
            self.clients.append(file); file.put({'etat': self.dernier_etat})
        try:
            h.send_response(200)
            h.send_header('Content-Type', 'text/event-stream'); h.send_header('Cache-Control', 'no-cache'); h.end_headers()
            while True:
                try: m = 'data: ' + json.dumps(file.get(timeout=10)) + '\n\n'
                except queue.Empty: m = ': toujours là\n\n'
                h.wfile.write(m.encode()); h.wfile.flush()
        except OSError: pass                               # page fermée
        finally:
            with self.verrou: self.clients.remove(file)

    def envoyer(self, **message):
        with self.verrou:
            if 'etat' in message: self.dernier_etat = message['etat']
            for f in self.clients: f.put(message)

    def attendre_page(self, delai=15):
        """Attend que la page soit ouverte, pour que Câlin ne dise pas bonjour avant d'avoir un visage."""
        t = time.time()
        while not self.clients and time.time() - t < delai: time.sleep(0.1)
        return bool(self.clients)

    def suivre(self, sortie, freq): return SortieSuivie(sortie, freq, self)
