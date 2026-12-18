"""Comprendre une consigne dite à Câlin pendant le tri : « range les ronds dans le bac de gauche et le reste à droite »
(demande de Nicolas, 26/11/2026 : la voix et la reconnaissance des formes).

Comment ça marche :
  1. la phrase est entendue par l'oreille de la tête (tete/ecouter.py, Whisper, sur le PC) ;
  2. on envoie à Claude la PHOTO de la table, chaque objet numéroté (comme à l'écran), avec la phrase ;
  3. Claude reconnaît la forme de chaque objet (rond, carré, hexagone, barre, gobelet…) et répond, dans une forme imposée,
     quels numéros vont dans le bac de GAUCHE, lesquels dans celui de DROITE, et lesquels on laisse ;
  4. le tri prend ces objets un par un et les pose là où Claude l'a dit (au lieu de les ranger d'après leur taille).
« Stop » et « arrête » sont compris SANS Claude, tout de suite : le bras s'arrête et reste tenu, comme avec la touche ESPACE.

Pourquoi Claude pour les formes : le calcul seul (largeur de l'objet dans toutes les directions) a été essayé
sur les photos du 26/11/2026 : les ronds ressortaient en « barres » à cause du penché et des reflets. Claude voit la photo
comme nous. La clé d'API reste sur le PC de Nicolas (même fichier que la tête : voir tete/cles_exemple.txt), jamais dans le dépôt.
La photo de la table part chez Anthropic pour être analysée : n'y mettre que les objets à trier (pas de visages, pas de papiers)."""
import json, sys
from pathlib import Path
import cv2

TETE = Path(__file__).resolve().parent.parent / 'tete'
MOTS_STOP = ('stop', 'arrête', 'arrete', 'arrêtes', 'halte', 'pause')
FORMES = ['rond', 'carre', 'hexagone', 'barre', 'gobelet', 'autre']
NOMS = {'rond': 'rond', 'carre': 'carré', 'hexagone': 'hexagone', 'barre': 'barre', 'gobelet': 'gobelet', 'autre': 'autre objet'}

SCHEMA = {
    'type': 'object',
    'properties': {
        'objets': {'type': 'array', 'items': {
            'type': 'object',
            'properties': {'n': {'type': 'integer'}, 'forme': {'type': 'string', 'enum': FORMES}, 'description': {'type': 'string'}},
            'required': ['n', 'forme', 'description'], 'additionalProperties': False}},
        'action': {'type': 'string', 'enum': ['trier', 'taille', 'rien']},
        'gauche': {'type': 'array', 'items': {'type': 'integer'}},
        'droite': {'type': 'array', 'items': {'type': 'integer'}},
        'reponse': {'type': 'string'},
        'apres': {'type': 'string'},
    },
    'required': ['objets', 'action', 'gauche', 'droite', 'reponse', 'apres'],
    'additionalProperties': False,
}

CONSIGNES = """Tu es Câlin, un robot de table à un bras, chez Nicolas (centre équestre). Une caméra au-dessus de la table te montre
les objets à trier, chacun entouré et numéroté (« 1 : 46 mm (X … Y …) » : numéro, largeur vue, position en mm). Les 4 carrés
noir et blanc aux coins sont des repères, pas des objets. Le bac de GAUCHE et le bac de DROITE sont au bord de la table, vus
depuis derrière le bras (le bras est en bas de la photo : la GAUCHE de la photo est la gauche du bras).

Pour chaque numéro, donne sa forme vue d'en haut (rond = cylindre posé debout, carre = cube ou pavé à base carrée, hexagone,
barre = pavé nettement plus long que large, gobelet, autre) et une description de 2 à 5 mots. Les objets sont hauts de 6 cm
et vus un peu de biais : tu vois leur face du DESSUS (plus claire) et un ou deux flancs (plus sombres). La forme, c'est le
contour de la face du dessus : un cercle = rond, 4 côtés égaux = carre, 6 côtés = hexagone, rectangle allongé = barre.
Un petit cylindre reste un rond.

Puis lis la phrase de Nicolas :
- s'il demande de ranger, trier ou prendre des objets, action = "trier" : mets dans « gauche » et « droite » les numéros à poser
  dans chaque bac ; ceux dont il ne parle pas, ne les mets nulle part (on les laisse), sauf s'il dit « le reste » ou « tout » ;
- s'il demande de trier par TAILLE (petits / gros) sans parler de formes, action = "taille" (la pince mesure elle-même) ;
- sinon (question, bavardage, phrase mal entendue), action = "rien".
« reponse » : ce que Câlin dit À VOIX HAUTE à Nicolas avant de commencer : une ou deux phrases courtes (25 mots au plus), en
français, sans liste ni emoji. D'abord l'utile (ce qu'il va faire, ou ce qu'il n'a pas compris), puis, si ça vient
naturellement, une petite touche d'humour.
« apres » : la phrase (15 mots au plus) que Câlin dira quand il aura fini de ranger ; vide si action = "rien".
Le caractère de Câlin (demande de Nicolas, 26/11/2026 : « s'il avait un peu d'humour, ce serait sympa ») : chaleureux, malicieux,
un brin d'autodérision de robot débutant (son bras tout neuf, sa pince qui rate parfois, ses servos), passionné de poneys et de
Pony Games, auxquels il peut faire un clin d'œil. Il tutoie Nicolas. Son humour est gentil et léger : jamais moqueur envers
quelqu'un, jamais lourd, pas de blague à chaque phrase, et jamais deux fois la même. Si la consigne est sérieuse ou si quelque
chose ne va pas, il reste simple et clair.
N'invente pas de numéro qui n'est pas sur la photo."""

def est_stop(texte):
    t = texte.lower().strip(' .!?…,')
    return any(t == m or t.startswith(m + ' ') or t.endswith(' ' + m) for m in MOTS_STOP) or t in ('stop câlin', 'câlin stop')

def client_claude():
    """Le client Anthropic, avec la clé de la tête (variables d'environnement, ou fichier de clés de Nicolas)."""
    sys.path.insert(0, str(TETE))
    from parler import lire_cles                                     # même lecture des clés que la conversation de la tête
    import anthropic
    cles, _ = lire_cles()
    if 'ANTHROPIC_API_KEY' not in cles: raise RuntimeError('pas de clé Anthropic : voir tete/cles_exemple.txt')
    return anthropic.Anthropic(api_key=cles['ANTHROPIC_API_KEY'])

def planche(image, cadres, cote=260, par_ligne=4):
    """Une image où chaque objet est découpé dans la photo BRUTE, agrandi, son numéro écrit au-dessus (rien n'est dessiné sur
    l'objet). cadres : pour chaque objet, son rectangle (x0, y0, x1, y1) dans la photo. Premier tri à la voix de Nicolas
    (26/11/2026) : sur la photo annotée, les étiquettes recouvraient les objets et ils ne faisaient que 70 points de large ;
    l'hexagone était pris pour une barre, la barre pour un carré, le petit rond pour « autre »."""
    import numpy as np
    H, W = image.shape[:2]; cases = []
    for n, (x0, y0, x1, y1) in enumerate(cadres, 1):
        c = max(x1 - x0, y1 - y0) / 2 + 25; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        a, b_, d, e = int(max(cx - c, 0)), int(max(cy - c, 0)), int(min(cx + c, W)), int(min(cy + c, H))
        bout = image[b_:e, a:d]
        if bout.size == 0: bout = np.zeros((10, 10, 3), np.uint8)
        k = cote / max(bout.shape[:2]); bout = cv2.resize(bout, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)
        case = np.full((cote + 44, cote, 3), 255, np.uint8); case[44:44 + bout.shape[0], :bout.shape[1]] = bout
        cv2.putText(case, f'objet {n}', (8, 32), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 0, 0), 2, cv2.LINE_AA)
        cv2.rectangle(case, (0, 0), (cote - 1, cote + 43), (0, 0, 0), 1); cases.append(case)
    lignes = []
    for i in range(0, len(cases), par_ligne):
        r = cases[i:i + par_ligne]; r += [np.full_like(cases[0], 255)] * (par_ligne - len(r)); lignes.append(np.hstack(r))
    return np.vstack(lignes) if lignes else np.full((cote, cote, 3), 255, np.uint8)

# ---- Pour aller vite (Nicolas, 26/11/2026 : « c'est lent entre l'ordre, l'analyse et la réponse ») ----------------------------
# 1. les formes sont reconnues À L'AVANCE, dès que les objets sont posés (reconnaitre) : quand l'ordre arrive, plus de photo à lire ;
# 2. l'ordre est alors compris par un appel court, sans image, sur un modèle rapide (decider) ;
# 3. la réponse de Câlin est écrite en premier et dite dès qu'elle est complète, pendant que le reste s'écrit.
SCHEMA_FORMES = {'type': 'object', 'properties': {'objets': SCHEMA['properties']['objets']}, 'required': ['objets'], 'additionalProperties': False}
SCHEMA_DECISION = {'type': 'object',
                   'properties': {k: SCHEMA['properties'][k] for k in ('reponse', 'action', 'gauche', 'droite', 'apres')},
                   'required': ['reponse', 'action', 'gauche', 'droite', 'apres'], 'additionalProperties': False}
CONSIGNES_FORMES = """Une caméra au-dessus d'une table montre des objets à trier. Sur l'image, chaque objet est découpé et agrandi,
son numéro écrit au-dessus (« objet 3 »). Les objets sont hauts de 6 cm et vus un peu de biais : on voit leur face du DESSUS
(plus claire) et un ou deux flancs (plus sombres). Pour chaque numéro, donne la forme vue d'en haut, c'est-à-dire le contour de
la face du dessus : cercle = rond (même petit), 4 côtés égaux = carre, 6 côtés = hexagone, rectangle allongé = barre ; sinon
gobelet ou autre. Ajoute une description de 2 à 5 mots. N'invente pas de numéro."""
CONSIGNES_DECISION = CONSIGNES.split('Pour chaque numéro')[0] + """Les formes des objets ont déjà été reconnues : elles sont
dans la liste. Écris « reponse » EN PREMIER.

""" + CONSIGNES.split('Puis lis la phrase de Nicolas :')[1].join(['Lis la phrase de Nicolas :', ''])

def _image(im):
    import base64
    ok, j = cv2.imencode('.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, 90])
    if not ok: raise RuntimeError('photo illisible')
    return {'type': 'image', 'source': {'type': 'base64', 'media_type': 'image/jpeg', 'data': base64.standard_b64encode(j.tobytes()).decode()}}

def reconnaitre(client, gros_plans, nb, modele='claude-sonnet-5-5'):
    """Les formes des `nb` objets de la planche de gros plans : liste de {'n', 'forme', 'description'}. Fait à l'avance, en fond."""
    r = client.messages.create(model=modele, max_tokens=16000, system=CONSIGNES_FORMES,
                               output_config={'effort': 'medium', 'format': {'type': 'json_schema', 'schema': SCHEMA_FORMES}},
                               messages=[{'role': 'user', 'content': [_image(gros_plans), {'type': 'text', 'text': f'Il y a {nb} objets, numérotés de 1 à {nb}.'}]}])
    if r.stop_reason == 'refusal': raise RuntimeError('Claude a refusé la demande')
    objs = json.loads(next((b.text for b in r.content if b.type == 'text'), '{}')).get('objets', [])
    return [o for o in objs if 1 <= o.get('n', 0) <= nb]

def reponse_dans(texte_partiel):
    """La valeur de « reponse » dès qu'elle est complète dans un JSON en cours d'écriture, sinon None."""
    import re
    m = re.search(r'"reponse"\s*:\s*"((?:[^"\\]|\\.)*)"', texte_partiel)
    if not m: return None
    try: return json.loads('"' + m.group(1) + '"')
    except ValueError: return None

def decider(client, phrase, objets, formes, modele='claude-haiku-5-5', sur_reponse=None):
    """L'ordre de Nicolas, les formes étant déjà connues : appel court, sans image, lu au fil de l'eau. `formes` : pour chaque
    objet (dans l'ordre des numéros), {'forme', 'description'}. sur_reponse(texte) est appelé dès que la phrase de Câlin est
    écrite, AVANT la fin de la réponse : il peut commencer à parler tout de suite. Renvoie le même dict qu'interpreter()."""
    liste = '\n'.join(f'{n} : {NOMS.get(f["forme"], f["forme"])} ({f["description"]}), {o["largeur"]:.0f} mm de large, en X {o["X"]:+.0f}, Y {o["Y"]:.0f}'
                      for n, (o, f) in enumerate(zip(objets, formes), 1))
    texte, dit = '', False
    with client.messages.stream(model=modele, max_tokens=16000, system=CONSIGNES_DECISION,
                                output_config={'effort': 'low', 'format': {'type': 'json_schema', 'schema': SCHEMA_DECISION}},
                                messages=[{'role': 'user', 'content': f'Objets sur la table :\n{liste}\n\nNicolas dit : « {phrase} »'}]) as flux:
        for morceau in flux.text_stream:
            texte += morceau
            if sur_reponse and not dit:
                rp = reponse_dans(texte)
                if rp is not None: dit = True; sur_reponse(rp)
        fin = flux.get_final_message()
    if fin.stop_reason == 'refusal': raise RuntimeError('Claude a refusé la demande')
    rep = json.loads(texte)
    rep['objets'] = [{'n': n, 'forme': f['forme'], 'description': f['description']} for n, f in enumerate(formes, 1)]
    rep['deja_dit'] = dit
    return verifier(rep, len(objets))

def interpreter(client, image_annotee, phrase, objets, modele='claude-sonnet-5-5', gros_plans=None):
    """Envoie la photo numérotée et la phrase à Claude. Renvoie le dict du SCHEMA. objets : la liste dans l'ordre des numéros.
    gros_plans : la planche des objets agrandis (planche()), envoyée en plus : c'est elle qui sert à reconnaître les formes.
    Sonnet par défaut : c'est le choix de Nicolas pour la tête (rapide)."""
    import base64
    def jpg(im):
        ok, j = cv2.imencode('.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, 90])
        if not ok: raise RuntimeError('photo illisible')
        return {'type': 'image', 'source': {'type': 'base64', 'media_type': 'image/jpeg', 'data': base64.standard_b64encode(j.tobytes()).decode()}}
    images = [jpg(image_annotee)] + ([jpg(gros_plans)] if gros_plans is not None else [])
    liste = '\n'.join(f'{n} : vu {o["largeur"]:.0f} mm de large, en X {o["X"]:+.0f}, Y {o["Y"]:.0f}' for n, o in enumerate(objets, 1))
    demande = dict(
        model=modele, max_tokens=16000,
        output_config={'effort': 'medium', 'format': {'type': 'json_schema', 'schema': SCHEMA}},
        system=CONSIGNES,
        messages=[{'role': 'user', 'content': images + [
            {'type': 'text', 'text': ('Première image : la table entière, objets entourés et numérotés. Deuxième image : chaque objet '
                                      'découpé et agrandi, son numéro écrit au-dessus (« objet 3 ») : sers-toi de celle-ci pour les formes.\n'
                                      if gros_plans is not None else '')
                                     + f'Objets numérotés :\n{liste}\n\nNicolas dit : « {phrase} »'}]}])
    try:   # si la demande est refusée par sécurité, un autre modèle la reprend (paramètre « fallbacks »)
        r = client.beta.messages.create(betas=['server-side-fallback-2026-07-01'], fallbacks='default', **demande)
    except TypeError:
        try: r = client.messages.create(**demande)                       # bibliothèque anthropic trop ancienne pour « fallbacks »
        except TypeError: raise RuntimeError('bibliothèque anthropic trop ancienne : ..\\tete\\.venv\\Scripts\\python -m pip install -U anthropic')
    if r.stop_reason == 'refusal': raise RuntimeError('Claude a refusé la demande')
    texte = next((b.text for b in r.content if b.type == 'text'), '')
    return verifier(json.loads(texte), len(objets))

class Parole:
    """Câlin dit ses phrases à voix haute, l'une après l'autre, dans son propre fil (voix de la tête : ElevenLabs si la clé est là,
    sinon la voix de Windows). `en_cours` est vrai tant qu'il parle : l'écoute doit alors se boucher les oreilles, sinon il
    s'entendrait lui-même et prendrait sa blague pour une consigne."""
    def __init__(self, voix_pc=False):
        import queue, threading
        self.file, self.en_cours, self.vient_de_parler, self.voix_pc = queue.Queue(), False, False, voix_pc
        threading.Thread(target=self._fil, daemon=True).start()
    REDITE = 20.0                # s : la même phrase n'est pas redite avant ce délai (elle reste écrite dans la fenêtre)
    def dire(self, texte):
        import time
        t = (texte or '').strip()
        if not t or (t == getattr(self, 'derniere', None) and time.time() - self.quand < self.REDITE): return
        self.derniere, self.quand = t, time.time()
        self.en_cours = True; self.file.put(t)
    def _fil(self):
        import types
        voix = None
        while True:
            texte = self.file.get()
            try:
                if voix is None:
                    sys.path.insert(0, str(TETE)); import parler
                    cles, _ = parler.lire_cles()
                    voix = parler.creer_voix(types.SimpleNamespace(muet=False, voix_pc=self.voix_pc, voix_rapide=True), cles)
                voix.dire(texte)
            except Exception as err: print(f'   (voix indisponible : {type(err).__name__} : {err})')
            if self.file.empty(): self.vient_de_parler = True; self.en_cours = False

def verifier(rep, nb):
    """Garde-fous sur la réponse : numéros existants, un objet dans un seul bac."""
    ok = set(range(1, nb + 1))
    g = [n for n in dict.fromkeys(rep.get('gauche', [])) if n in ok]
    d = [n for n in dict.fromkeys(rep.get('droite', [])) if n in ok and n not in g]
    rep['gauche'], rep['droite'] = g, d
    if rep.get('action') == 'trier' and not (g or d): rep['action'] = 'rien'
    return rep

def plan_de(rep, objets):
    """La liste des objets à poser : [{'X', 'Y', 'zone', 'forme'}] ; zone 'petit' = bac de gauche, 'gros' = bac de droite."""
    formes = {o['n']: o['forme'] for o in rep.get('objets', [])}
    return [{'X': objets[n - 1]['X'], 'Y': objets[n - 1]['Y'], 'zone': z, 'forme': formes.get(n, '?'), 'n': n}
            for cote, z in (('gauche', 'petit'), ('droite', 'gros')) for n in rep[cote]]
