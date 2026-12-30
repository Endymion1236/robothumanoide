"""Essais de devoirs.py et du mode tablette de visage.py, sans micro, sans clé ni caméra : python test_devoirs.py."""
import sys, urllib.request
import devoirs as D

essais = []
def essai(f):
    essais.append(f); return f

@essai
def fichier_des_enfants():
    e = D.lire_enfants("# commentaire\nAmbre = CE2\n\nEliot=CP\nligne sans egal\n= rien\n")
    assert e == {'Ambre': 'CE2', 'Eliot': 'CP'}
    assert D.lire_enfants(D.MODELE_FICHIER) == {}

@essai
def qui_fait_ses_devoirs():
    e = {'Ambre': 'CE2', 'Eliot': 'CP'}
    assert D.reconnaitre_enfant("c'est Éliot", e) == 'Eliot'
    assert D.reconnaitre_enfant('moi ambre', e) == 'Ambre'
    assert D.reconnaitre_enfant('je sais pas', e) is None
    assert D.reconnaitre_enfant('Ambre et Eliot', e) is None        # deux prénoms : on redemande

@essai
def classe_comprise():
    for p, c in (('je suis en CM1', 'CM1'), ('en cm un', 'CM1'), ('CE deux', 'CE2'), ('en sixième', '6e'),
                 ('je suis en 6ème', '6e'), ('je sais pas', '')):
        assert D.classe_dite(p) == c, (p, D.classe_dite(p))

@essai
def consignes_qui_guident():
    c = D.consignes('Ambre', 'CE2')
    assert 'Ambre est en CE2' in c and 'JAMAIS directement la réponse' in c and 'réciter' in c
    assert 'demande-la' in D.consignes('Eliot', '')

@essai
def photo_quand_il_montre():
    for p in ('regarde mon cahier', 'tu peux lire l\'exercice', 'et là ?'):
        assert D.VEUT_MONTRER.search(p), p
    assert not D.VEUT_MONTRER.search('trois fois sept vingt et un')

@essai
def visage_pour_la_tablette():
    from visage import Visage, adresse_wifi
    v = Visage(port=0, tablette=True)
    port = v.serveur.server_address[1]
    assert v.serveur.server_address[0] == '0.0.0.0'
    ip = adresse_wifi() or '127.0.0.1'
    page = urllib.request.urlopen(f'http://{ip}:{port}/', timeout=5).read()
    assert b'<title>' in page
    v.serveur.shutdown()
    local = Visage(port=0, ouvrir=False)
    assert local.serveur.server_address[0] == '127.0.0.1'
    local.serveur.shutdown()

if __name__ == '__main__':
    echecs = 0
    for f in essais:
        try: f()
        except Exception as e:
            echecs += 1; print(f'❌ {f.__name__} : {e!r}')
    if echecs: sys.exit(f'{echecs} essai(s) en échec')
    print(f'✅ {len(essais)} essais passés')
