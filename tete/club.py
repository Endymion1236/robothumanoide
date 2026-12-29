"""Câlin renseigne sur le CLUB : il passe par le site, comme la borne d'accueil.

Décision de Nicolas (28/12/2026) : il n'y aura plus de borne, le robot sera la borne. Le savoir du club
(tarifs, planning, places restantes, règles de sécurité) reste écrit UNE seule fois, sur le site : le robot
pose ses questions aux mêmes portes que la borne (routes du site, en lecture seule), avec le compte de la borne.

Trois choses :
  - une question sur le club     → /api/borne           (le Câlin du site répond, avec le planning en direct)
  - laisser un message au club   → /api/borne/message   (la seule écriture permise, enregistrée et envoyée par email)
  - le tableau du jour           → /api/borne/tableau   (cours du jour, prénoms des cavaliers et poneys)

Identifiants (dans le fichier des clés, sur le PC, jamais dans le dépôt) :
  CALIN_BORNE_EMAIL=...            adresse du compte de la borne
  CALIN_BORNE_MOT_DE_PASSE=...     son mot de passe
  FIREBASE_WEB_KEY=...             clé « web » du site (publique, la même que celle des pages du site)
  CALIN_SITE=https://...           facultatif : adresse du site (par défaut, celle du club)

Les fonctions « pures » (phrases, vérifications) sont essayées par test_club.py, sans réseau.
"""
import json, re, time, urllib.error, urllib.request

SITE = 'https://www.centreequestreagon.com'
DELAI = 25                      # secondes au plus pour une réponse du site (la borne en met 3 à 8)
NOMS_CLES = ('CALIN_BORNE_EMAIL', 'CALIN_BORNE_MOT_DE_PASSE', 'FIREBASE_WEB_KEY', 'CALIN_SITE')

# --- Ce que Claude sait faire avec le club ------------------------------------------------------
CONSIGNES_CLUB = """Le club : tu es aussi l'accueil du centre équestre (le robot remplace la borne d'accueil).
- Pour TOUTE question sur le club (tarifs, cours, stages, balades, anniversaires, places restantes, horaires, \
âge minimum, sécurité, inscription), utilise l'outil renseignement_club avec la question complète et claire \
(reformule-la si la reconnaissance vocale l'a abîmée, garde les dates dites). N'invente JAMAIS un prix, un horaire \
ni une place : c'est l'outil qui répond. Avant l'outil, dis seulement « Je regarde » ou une phrase aussi courte.
- Pour qu'un visiteur laisse un message à l'équipe : demande son nom, son message, et un téléphone s'il veut être \
rappelé (facultatif). Relis-lui le tout en une phrase et attends son accord clair (« oui ») AVANT d'utiliser \
l'outil laisser_message. Jamais de message sans accord, jamais deux fois le même.
- Tableau du jour : si un enfant demande quel poney il monte ou à quelle heure est son cours, utilise \
tableau_du_jour avec SON prénom. Pour « quels cours aujourd'hui », utilise-le avec un prénom vide : tu ne \
donnes alors que les cours, jamais la liste des enfants.
- L'inscription réelle se fait sur le site du club (espace cavalier) ou à l'accueil, jamais par toi."""

SANS_CLUB = ('Tu ne connais ni les tarifs, ni le planning, ni les familles du club : pour ça, renvoie vers '
             'l\'accueil ou le site du club.')

OUTILS_CLUB = [
    {'name': 'renseignement_club',
     'description': 'Poser au club une question sur ses activités, tarifs, horaires, places restantes, règles. '
                    'La réponse du club est dite telle quelle au visiteur.',
     'input_schema': {'type': 'object', 'properties': {
         'question': {'type': 'string', 'description': 'la question, complète et en bon français'}},
         'required': ['question'], 'additionalProperties': False}},
    {'name': 'laisser_message',
     'description': 'Transmettre à l\'équipe du club le message d\'un visiteur, APRÈS l\'avoir relu et obtenu son accord.',
     'input_schema': {'type': 'object', 'properties': {
         'nom': {'type': 'string', 'description': 'nom ou prénom du visiteur'},
         'telephone': {'type': 'string', 'description': 'téléphone pour le rappeler, ou chaîne vide'},
         'contenu': {'type': 'string', 'description': 'le message, tel que le visiteur l\'a validé'}},
         'required': ['nom', 'telephone', 'contenu'], 'additionalProperties': False}},
    {'name': 'tableau_du_jour',
     'description': 'Cours du jour au club. Avec un prénom : le cours et le poney de cet enfant. Sans prénom : '
                    'les cours de la journée, sans les noms des cavaliers.',
     'input_schema': {'type': 'object', 'properties': {
         'prenom': {'type': 'string', 'description': 'prénom de l\'enfant qui demande, ou chaîne vide'}},
         'required': ['prenom'], 'additionalProperties': False}},
]
for o in OUTILS_CLUB:                  # réponses en flux : entrées vérifiées par le programme (Cerveau)
    o['strict'] = True; o['eager_input_streaming'] = True

def personnalite_avec_club(personnalite, club_branche):
    """Remplace la règle « tu ne connais pas le club » par les consignes du club (ou la laisse si pas d'accès)."""
    ancienne = re.compile(r'^- Tu ne connais ni les tarifs.*$', re.M)
    if club_branche:
        texte = ancienne.sub('- Les questions sur le club passent par tes outils (voir « Le club » plus bas).', personnalite)
        return texte + '\n\n' + CONSIGNES_CLUB
    return ancienne.sub('- ' + SANS_CLUB, personnalite)

# --- Phrases (pures, testées) ------------------------------------------------------------------
def _sans_accent(s):
    tr = str.maketrans('àâäéèêëîïôöùûüçÀÂÄÉÈÊËÎÏÔÖÙÛÜÇ', 'aaaeeeeiioouuucAAAEEEEIIOOUUUC')
    return (s or '').translate(tr).lower().strip()

def heure_dite(hhmm):
    """« 14:00 » → « 14 h » ; « 09:30 » → « 9 h 30 »."""
    m = re.match(r'^(\d{1,2}):(\d{2})$', str(hhmm or '').strip())
    if not m:
        return str(hhmm or '')
    h, mn = int(m.group(1)), m.group(2)
    return f'{h} h' if mn == '00' else f'{h} h {mn}'

def phrase_tableau(cartes, prenom=''):
    """Ce que Câlin dit du tableau du jour. Sans prénom : les cours seulement (jamais les enfants)."""
    cartes = [c for c in (cartes or []) if isinstance(c, dict)]
    if not cartes:
        return 'Je ne vois plus de cours au tableau pour aujourd\'hui.'
    p = _sans_accent(prenom)
    if p:
        trouves = [(c, cav) for c in cartes for cav in c.get('cavaliers') or []
                   if _sans_accent(cav.get('prenom')) == p]
        if not trouves:
            return (f'Je ne trouve pas {prenom.strip()} au tableau d\'aujourd\'hui. '
                    'Demande à l\'accueil, ton cours est peut-être noté autrement.')
        if len({id(c) for c, _ in trouves}) > 1 and len(trouves) > 1:
            heures = ', '.join(heure_dite(c.get('debut')) for c, _ in trouves)
            return f'Il y a plusieurs {prenom.strip()} au tableau aujourd\'hui : à {heures}. Demande à l\'accueil lequel est le tien.'
        c, cav = trouves[0]
        poney = (cav.get('poney') or '').strip()
        moment = 'en ce moment' if c.get('etat') == 'en_cours' else f'à {heure_dite(c.get("debut"))}'
        cours = c.get('titre') or 'ton cours'
        moniteur = f' avec {c["moniteur"]}' if c.get('moniteur') else ''
        if poney:
            return f'{prenom.strip()}, tu as {cours} {moment}{moniteur}, et tu montes {poney}.'
        return f'{prenom.strip()}, tu as {cours} {moment}{moniteur}. Ton poney n\'est pas encore noté au tableau.'
    morceaux = []
    for c in cartes[:4]:
        quand = 'en ce moment' if c.get('etat') == 'en_cours' else f'à {heure_dite(c.get("debut"))}'
        morceaux.append(f'{c.get("titre") or "un cours"} {quand}')
    reste = len(cartes) - len(morceaux)
    fin = f', et {reste} autre{"s" if reste > 1 else ""} ensuite' if reste > 0 else ''
    return 'Aujourd\'hui au tableau : ' + ', '.join(morceaux) + fin + '.'

def tableau_a_montrer(cartes, prenom=''):
    """Ce que l'écran du visage affiche (25 s) : la carte de l'enfant qui a dit son prénom, sinon les cours du
    jour SANS les enfants (même règle qu'à voix haute)."""
    cartes = [c for c in (cartes or []) if isinstance(c, dict)]
    p = _sans_accent(prenom)
    lignes = []
    for c in cartes:
        quand = 'en cours' if c.get('etat') == 'en_cours' else heure_dite(c.get('debut'))
        if p:
            for cav in c.get('cavaliers') or []:
                if _sans_accent(cav.get('prenom')) == p:
                    detail = ' · '.join(x for x in ((('poney : ' + cav['poney']) if cav.get('poney') else ''),
                                                     (('avec ' + c['moniteur']) if c.get('moniteur') else '')) if x)
                    lignes.append({'heure': quand, 'titre': c.get('titre') or 'Cours', 'detail': detail})
        else:
            lignes.append({'heure': quand, 'titre': c.get('titre') or 'Cours',
                           'detail': ('avec ' + c['moniteur']) if c.get('moniteur') else ''})
    if not lignes:
        return None
    return {'titre': f'Le cours de {prenom.strip()}' if p else 'Les cours d\'aujourd\'hui', 'lignes': lignes[:8]}

def message_valide(nom, contenu):
    """Le site refuse un message sans nom ou sans contenu : on le dit avant d'appeler."""
    return bool((nom or '').strip()) and len((contenu or '').strip()) >= 3

# --- Accès au site -------------------------------------------------------------------------------
class ClubIndisponible(Exception):
    pass

class Club:
    """Parle au site avec le compte de la borne. Le jeton Firebase est renouvelé tout seul (il dure 1 h)."""
    def __init__(self, email, mot_de_passe, cle_web, site=SITE, ouvrir=None):
        self.email, self.mot_de_passe, self.cle_web = email, mot_de_passe, cle_web
        self.site = (site or SITE).rstrip('/')
        self._ouvrir = ouvrir or urllib.request.urlopen
        self._jeton, self._rafraichir, self._expire = None, None, 0.0

    @classmethod
    def depuis_cles(cls, cles):
        """Club prêt, ou (None, raison) s'il manque un identifiant."""
        manquent = [n for n in NOMS_CLES[:3] if not cles.get(n)]
        if manquent:
            return None, 'il manque ' + ', '.join(manquent) + ' dans le fichier des clés'
        return cls(cles['CALIN_BORNE_EMAIL'], cles['CALIN_BORNE_MOT_DE_PASSE'], cles['FIREBASE_WEB_KEY'],
                   cles.get('CALIN_SITE') or SITE), None

    def _json(self, url, donnees=None, entetes=None, methode=None):
        corps = json.dumps(donnees).encode() if donnees is not None else None
        req = urllib.request.Request(url, data=corps, method=methode or ('POST' if corps else 'GET'),
                                     headers={'Content-Type': 'application/json', **(entetes or {})})
        try:
            with self._ouvrir(req, timeout=DELAI) as r:
                return json.loads(r.read().decode('utf-8') or '{}')
        except urllib.error.HTTPError as e:
            try:
                detail = json.loads(e.read().decode('utf-8') or '{}')
            except Exception:
                detail = {}
            raison = detail.get('error')
            raison = raison.get('message') if isinstance(raison, dict) else raison
            raise ClubIndisponible(f'HTTP {e.code} {raison or ""}'.strip())
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            raise ClubIndisponible(f'site injoignable ({e})')

    def jeton(self):
        if self._jeton and time.time() < self._expire - 120:
            return self._jeton
        if self._rafraichir:
            try:
                r = self._json(f'https://securetoken.googleapis.com/v1/token?key={self.cle_web}',
                               {'grant_type': 'refresh_token', 'refresh_token': self._rafraichir})
                self._jeton, self._rafraichir = r['id_token'], r['refresh_token']
                self._expire = time.time() + int(r.get('expires_in', 3600))
                return self._jeton
            except (ClubIndisponible, KeyError):
                self._rafraichir = None
        r = self._json(f'https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key={self.cle_web}',
                       {'email': self.email, 'password': self.mot_de_passe, 'returnSecureToken': True})
        if 'idToken' not in r:
            raise ClubIndisponible('connexion au compte de la borne refusée')
        self._jeton, self._rafraichir = r['idToken'], r.get('refreshToken')
        self._expire = time.time() + int(r.get('expiresIn', 3600))
        return self._jeton

    def _appel(self, chemin, donnees=None):
        entetes = {'Authorization': 'Bearer ' + self.jeton()}
        return self._json(self.site + chemin, donnees, entetes)

    def verifier(self):
        """Connexion au compte et lecture du tableau : dit tout de suite si l'accès marche."""
        self.jeton()
        return self._appel('/api/borne/tableau')

    def demander(self, question, historique=None):
        r = self._appel('/api/borne', {'question': question, 'history': historique or []})
        return (r.get('text') or '').strip()

    def laisser_message(self, nom, telephone, contenu):
        return self._appel('/api/borne/message', {'nom': nom, 'telephone': telephone, 'contenu': contenu})

    def tableau(self):
        return self._appel('/api/borne/tableau').get('cartes') or []

def executer(club, nom, entree, historique=None, montrer=None):
    """Exécute un outil du club et renvoie la phrase que Câlin doit dire (None si l'outil n'est pas du club).
    montrer(tableau=…) : affichage sur l'écran du visage, s'il y en a un."""
    if nom not in ('renseignement_club', 'laisser_message', 'tableau_du_jour'):
        return None
    if club is None:
        return 'Je n\'arrive pas à joindre le club pour l\'instant. L\'équipe de l\'accueil pourra vous renseigner.'
    try:
        if nom == 'renseignement_club':
            texte = club.demander(entree.get('question', ''), historique)
            return texte or 'Je n\'ai pas trouvé la réponse. L\'équipe de l\'accueil pourra vous renseigner.'
        if nom == 'laisser_message':
            if not message_valide(entree.get('nom'), entree.get('contenu')):
                return 'Il me faut votre nom et votre message pour le transmettre.'
            r = club.laisser_message(entree.get('nom', ''), entree.get('telephone', ''), entree.get('contenu', ''))
            if r.get('ok') is False:
                return 'Je n\'ai pas réussi à transmettre le message. Pouvez-vous le laisser à l\'accueil ?'
            return 'C\'est transmis à l\'équipe du club, merci !'
        if nom == 'tableau_du_jour':
            cartes = club.tableau()
            if montrer and (t := tableau_a_montrer(cartes, entree.get('prenom', ''))):
                montrer(tableau=t)
            return phrase_tableau(cartes, entree.get('prenom', ''))
    except ClubIndisponible as e:
        print(f'   (club : {e})')
        if 'HTTP 429' in str(e):
            return 'Beaucoup de questions d\'un coup : laissez-moi souffler une minute.'
        return 'Je n\'arrive pas à joindre le club pour l\'instant. L\'équipe de l\'accueil pourra vous renseigner.'
    return None

def historique_depuis(messages, garder=6):
    """Les derniers échanges, en texte seul et en alternance stricte, pour que le site comprenne la suite
    d'une conversation (« et le samedi ? »). Les lignes entre crochets (caméra, outils) sont retirées."""
    sortie = []
    for m in (messages or [])[-garder:]:
        c = m.get('content')
        if isinstance(c, list):
            c = ' '.join(b.get('text', '') for b in c if isinstance(b, dict) and b.get('type') == 'text')
        c = re.sub(r'\[[^\]]*\]', '', str(c or '')).strip()
        if not c or m.get('role') not in ('user', 'assistant'):
            continue
        if sortie and sortie[-1]['role'] == m['role']:
            sortie[-1]['content'] += ' ' + c
        else:
            sortie.append({'role': m['role'], 'content': c})
    while sortie and sortie[0]['role'] != 'user':
        sortie.pop(0)
    return sortie

def brancher(cles):
    """Club prêt à l'emploi pour parler.py et robot.py : (club ou None, message à afficher au démarrage)."""
    club, raison = Club.depuis_cles(cles)
    if club is None:
        return None, f'Club NON branché ({raison}) : Câlin renverra vers l\'accueil pour les questions sur le club.'
    try:
        n = len(club.verifier().get('cartes') or [])
        return club, f'Club branché sur {club.site} (compte de la borne) : {n} cours au tableau du jour.'
    except ClubIndisponible as e:
        conseil = ''
        if any(m in str(e) for m in ('INVALID_LOGIN_CREDENTIALS', 'INVALID_PASSWORD', 'EMAIL_NOT_FOUND', 'refusée')):
            conseil = (' Adresse ou mot de passe refusé. Un compte qui se connecte par Google n\'a pas de mot de passe :'
                       ' il faut un compte du robot créé avec adresse + mot de passe (voir tete/LISEZ-MOI.md).')
        elif 'HTTP 403' in str(e):
            conseil = ' Le compte se connecte, mais le site le refuse : l\'ajouter dans Paramètres → Borne d\'accueil.'
        return club, f'Club : accès en échec au démarrage ({e}).{conseil} Câlin réessaiera à chaque question.'
