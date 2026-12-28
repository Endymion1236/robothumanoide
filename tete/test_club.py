"""Essais de club.py SANS réseau (faux site) : python test_club.py → « N essais passés », code 1 si échec."""
import io, json, sys, urllib.error
import club as C

essais = []
def essai(f):
    essais.append(f); return f

CARTES = [
    {'titre': 'Cours débutants', 'debut': '14:00', 'fin': '15:00', 'moniteur': 'Emma', 'etat': 'a_venir',
     'cavaliers': [{'prenom': 'Léa', 'poney': 'Caramel'}, {'prenom': 'Hugo', 'poney': ''}]},
    {'titre': 'Pony Games', 'debut': '10:30', 'fin': '12:00', 'moniteur': '', 'etat': 'en_cours',
     'cavaliers': [{'prenom': 'Zoé', 'poney': 'Tornade'}]},
]

@essai
def tableau_avec_prenom():
    assert C.phrase_tableau(CARTES, 'lea') == 'lea, tu as Cours débutants à 14 h avec Emma, et tu montes Caramel.'
    assert 'en ce moment' in C.phrase_tableau(CARTES, 'Zoé') and 'Tornade' in C.phrase_tableau(CARTES, 'Zoé')
    assert "pas encore noté" in C.phrase_tableau(CARTES, 'Hugo')
    assert 'ne trouve pas' in C.phrase_tableau(CARTES, 'Paul')

@essai
def tableau_sans_prenom_ne_nomme_aucun_enfant():
    t = C.phrase_tableau(CARTES, '')
    assert 'Cours débutants à 14 h' in t and 'Pony Games en ce moment' in t
    for nom in ('Léa', 'Hugo', 'Zoé', 'Caramel'):
        assert nom not in t
    assert 'plus de cours' in C.phrase_tableau([], '')
    beaucoup = [dict(CARTES[0], titre=f'Cours {i}') for i in range(6)]
    assert '2 autres ensuite' in C.phrase_tableau(beaucoup)

@essai
def ecran_du_tableau():
    t = C.tableau_a_montrer(CARTES, '')
    assert t['titre'] == "Les cours d'aujourd'hui" and len(t['lignes']) == 2
    assert all('Léa' not in str(l) and 'Caramel' not in str(l) for l in t['lignes'])
    t = C.tableau_a_montrer(CARTES, 'Léa')
    assert t['lignes'] == [{'heure': '14 h', 'titre': 'Cours débutants', 'detail': 'poney : Caramel · avec Emma'}]
    assert C.tableau_a_montrer(CARTES, 'Paul') is None and C.tableau_a_montrer([], '') is None
    vu = []
    C.executer(FauxClub(), 'tableau_du_jour', {'prenom': 'Zoé'}, montrer=lambda **m: vu.append(m))
    assert vu and vu[0]['tableau']['lignes'][0]['heure'] == 'en cours'

@essai
def homonymes_au_tableau():
    deux = CARTES + [{'titre': 'Galop 2', 'debut': '16:30', 'etat': 'a_venir', 'cavaliers': [{'prenom': 'Léa', 'poney': 'Iris'}]}]
    t = C.phrase_tableau(deux, 'Léa')
    assert 'plusieurs' in t and '14 h' in t and '16 h 30' in t

@essai
def heures():
    assert C.heure_dite('09:30') == '9 h 30' and C.heure_dite('14:00') == '14 h' and C.heure_dite('?') == '?'

@essai
def personnalite_remplacee():
    base = "Règles :\n- Une phrase.\n- Tu ne connais ni les tarifs, ni le planning, ni les familles du club : pour ça, renvoie vers l'accueil ou la borne.\n- Fin."
    avec = C.personnalite_avec_club(base, True)
    assert 'Tu ne connais ni' not in avec and 'renseignement_club' in avec and '- Fin.' in avec
    sans = C.personnalite_avec_club(base, False)
    assert 'renseignement_club' not in sans and 'site du club' in sans and 'la borne' not in sans

@essai
def historique_propre():
    msgs = [{'role': 'assistant', 'content': 'Bonjour'},
            {'role': 'user', 'content': [{'type': 'text', 'text': '[je vois : une personne]'}, {'type': 'text', 'text': 'Combien coûte un stage ?'}]},
            {'role': 'assistant', 'content': 'Je regarde. 180 euros la semaine. [renseignement_club : prix stage]'},
            {'role': 'user', 'content': [{'type': 'text', 'text': 'Et le samedi ?'}]}]
    h = C.historique_depuis(msgs)
    assert [m['role'] for m in h] == ['user', 'assistant', 'user']
    assert h[0]['content'] == 'Combien coûte un stage ?' and '[' not in h[1]['content']

@essai
def message_verifie_avant_envoi():
    assert not C.message_valide('', 'bonjour') and not C.message_valide('Paul', '') and C.message_valide('Paul', 'rappel svp')

class FauxClub:
    def __init__(self, erreur=None): self.appels, self.erreur = [], erreur
    def demander(self, q, h=None):
        self.appels.append(('demander', q, h))
        if self.erreur: raise C.ClubIndisponible(self.erreur)
        return 'Le stage coûte 180 euros.'
    def laisser_message(self, n, t, c): self.appels.append(('message', n, t, c)); return {'ok': True}
    def tableau(self): return CARTES

@essai
def outils_du_club():
    f = FauxClub()
    assert C.executer(f, 'renseignement_club', {'question': 'prix stage'}, [{'role': 'user', 'content': 'x'}]) == 'Le stage coûte 180 euros.'
    assert C.executer(f, 'laisser_message', {'nom': 'Paul', 'telephone': '', 'contenu': 'Rappelez-moi'}).startswith('C\'est transmis')
    assert 'nom' in C.executer(f, 'laisser_message', {'nom': '', 'telephone': '', 'contenu': 'x'})
    assert len([a for a in f.appels if a[0] == 'message']) == 1
    assert 'Caramel' in C.executer(f, 'tableau_du_jour', {'prenom': 'Léa'})
    assert C.executer(f, 'retenir', {'fait': 'x'}) is None           # pas un outil du club
    assert 'joindre le club' in C.executer(None, 'renseignement_club', {'question': 'x'})
    assert 'joindre le club' in C.executer(FauxClub('site injoignable'), 'renseignement_club', {'question': 'x'})
    assert 'souffler' in C.executer(FauxClub('HTTP 429 trop'), 'renseignement_club', {'question': 'x'})

class Reponse(io.BytesIO):
    def __enter__(self): return self
    def __exit__(self, *a): self.close()

def faux_site(journal, refuser=None):
    def ouvrir(req, timeout=None):
        url = req.full_url; corps = json.loads(req.data) if req.data else None
        journal.append((req.get_method(), url.split('?')[0], corps, req.headers.get('Authorization')))
        if refuser and refuser in url:
            raise urllib.error.HTTPError(url, 403, 'non', {}, io.BytesIO(b'{"error":"Acces borne refuse"}'))
        if 'signInWithPassword' in url:
            return Reponse(json.dumps({'idToken': 'JETON1', 'refreshToken': 'R1', 'expiresIn': '3600'}).encode())
        if url.endswith('/api/borne/tableau'):
            return Reponse(json.dumps({'cartes': CARTES}).encode())
        if url.endswith('/api/borne/message'):
            return Reponse(b'{"ok": true}')
        if url.endswith('/api/borne'):
            return Reponse(json.dumps({'text': 'Oui, il reste 2 places.', 'action': None}).encode())
        raise AssertionError(url)
    return ouvrir

@essai
def acces_au_site():
    j = []
    club = C.Club('borne@club.fr', 'mdp', 'CLEWEB', 'https://exemple.fr/', ouvrir=faux_site(j))
    assert club.demander('il reste de la place samedi ?', [{'role': 'user', 'content': 'bonjour'}]) == 'Oui, il reste 2 places.'
    assert len(club.tableau()) == 2 and club.laisser_message('Paul', '06', 'Rappel').get('ok')
    connexions = [x for x in j if 'signInWithPassword' in x[1]]
    assert len(connexions) == 1, 'le jeton doit être gardé entre deux questions'
    assert connexions[0][2] == {'email': 'borne@club.fr', 'password': 'mdp', 'returnSecureToken': True}
    appels = [x for x in j if x[1].startswith('https://exemple.fr')]
    assert all(x[3] == 'Bearer JETON1' for x in appels)
    assert appels[0][2] == {'question': 'il reste de la place samedi ?', 'history': [{'role': 'user', 'content': 'bonjour'}]}

@essai
def acces_refuse_dit_proprement():
    j = []
    club = C.Club('b', 'm', 'k', ouvrir=faux_site(j, refuser='/api/borne'))
    try:
        club.demander('x'); assert False
    except C.ClubIndisponible as e:
        assert 'HTTP 403' in str(e) and 'refuse' in str(e)
    assert 'joindre le club' in C.executer(club, 'renseignement_club', {'question': 'x'})

@essai
def identifiants_manquants():
    club, raison = C.Club.depuis_cles({'CALIN_BORNE_EMAIL': 'a'})
    assert club is None and 'CALIN_BORNE_MOT_DE_PASSE' in raison and 'FIREBASE_WEB_KEY' in raison
    c, msg = C.brancher({})
    assert c is None and 'NON branché' in msg

@essai
def outils_bien_formes():
    noms = [o['name'] for o in C.OUTILS_CLUB]
    assert noms == ['renseignement_club', 'laisser_message', 'tableau_du_jour']
    for o in C.OUTILS_CLUB:
        assert o['strict'] and set(o['input_schema']['required']) == set(o['input_schema']['properties'])

if __name__ == '__main__':
    echecs = 0
    for f in essais:
        try:
            f()
        except Exception as e:
            echecs += 1; print(f'❌ {f.__name__} : {e!r}')
    if echecs:
        sys.exit(f'{echecs} essai(s) en échec')
    print(f'✅ {len(essais)} essais passés')
