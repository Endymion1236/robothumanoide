"""Essai des gestes d'accueil SANS matériel : 6 faux servos. Lancer : python test_gestes_accueil.py [bras2]"""
import http.client, json, sys, tempfile, time
from pathlib import Path
from servo_simule import ServoSimule
import servos
BRAS = 2 if 'bras2' in sys.argv else 1
if BRAS == 2:
    import bras2; bras2.installer()
import controle_bras as C, gestes_accueil as A
DEC = 10 if BRAS == 2 else 0
d = Path(tempfile.mkdtemp())                              # étalonnages fabriqués : ceux de Nicolas ne sont pas lus
import test_flexion as TF
haut = -1 if BRAS == 2 else 1
for objet, nom, v in ((C.E, 'SENS', {'haut': haut}), (C.B, 'SENS_COUDE', {'haut': 1}), (TF, 'SENS', {'haut': 1}), (C.B, 'FICHIER_POIGNET', {}), (C.P, 'SENS', {'ouvert': C.P.BUTEES_PINCE[0]})):
    f = d / f'{objet.__name__}_{nom}.json'; f.write_text(json.dumps(v)); setattr(objet, nom, f)

class Servos6:
    """Six faux servos sur le même câble ; vitesse x6 pour ne pas attendre."""
    def __init__(self):
        b = {1: C.B.BUTEES_SOCLE, 2: C.E.butees(haut), 3: C.B.BUTEES_COUDE, 4: C.P.BUTEES_PINCE, 5: C.B.BUTEES_POIGNET, 6: C.B.BUTEES_FLEXION}
        dep = {2: C.E.position(20, haut), 3: 2048 - C.pas(20)}
        self.s = {i + DEC: ServoSimule(dep.get(i, 2048), b[i], ident=i + DEC) for i in b}
    def ping(self, i): return self.s[i].ping(i) if i in self.s else (0, -1, 0)
    def __getattr__(self, nom):
        un = next(iter(self.s.values()))
        if nom in ('getTxRxResult', 'getRxPacketError', 'scs_tohost', 'scs_toscs'): return getattr(un, nom)
        if nom == 'WritePosEx': return lambda i, p, v, a: self.s[i].WritePosEx(i, p, v * 6, a)
        return lambda i, *a: getattr(self.s[i], nom)(i, *a)

f = Servos6(); c = C.Controleur(bus=C.Bus(paquets=f)); g = A.Gestes(c, BRAS)
ORIG = A.ORIGINES[0]; srv = A.serveur(g, port=0); port = srv.server_address[1]
def http_(methode, chemin, corps=None, origine=ORIG, hote=None):
    h = http.client.HTTPConnection('127.0.0.1', port, timeout=5)
    e = {'Origin': origine, 'Content-Type': 'application/json'}
    if hote: e['Host'] = hote
    h.request(methode, chemin, json.dumps(corps) if corps is not None else None, e); r = h.getresponse(); t = r.read()
    return r.status, json.loads(t), dict(r.getheaders())
def geste(*a): return http_('POST', '/geste', dict(zip(('geste', 'direction'), a)))[1]
def ordres(i): return [o[1] for o in f.s[i + DEC].ordres if o[0] == 'aller']
def finir(max_=25):
    t = time.time()
    while g.occupe:
        assert time.time() - t < max_, 'geste trop long'; time.sleep(0.02)
def total(): return sum(len(ordres(i)) for i in range(1, 7))
def texte():
    r = []
    while not c.journal.empty(): r.append(c.journal.get())
    return '\n'.join(r)

# 1. bloqué au départ, refus de tout ce qui n'est pas dans la liste, autres sites refusés
n = total(); assert not geste('coucou')['ok'] and http_('GET', '/etat')[1]['autorise'] is False
assert http_('POST', '/geste', {'geste': 'coucou'}, origine='https://autre.example')[0] == 403
assert http_('POST', '/geste', {'geste': 'coucou'}, hote='autre.example')[0] == 403
g.autoriser()
assert not geste('frapper')['ok'] and not geste('montrer')['ok'] and not geste('montrer', 'haut')['ok']
assert http_('POST', '/geste', {'geste': ['repos']})[0] == 400
s, _, e = http_('OPTIONS', '/geste'); assert s == 200 and e['Access-Control-Allow-Origin'] == ORIG
assert total() == n, 'rien ne devait bouger'
# 2. coucou : part du repos, la pince pivote ; un seul geste à la fois ; la pince elle-même ne bouge pas
k = {i: len(ordres(i)) for i in range(1, 7)}
assert geste('coucou')['ok'] and not geste('repos')['ok']; finir(); t = texte(); assert 'terminé' in t, t
neufs = {i: ordres(i)[k[i]:] for i in k}
assert neufs[2] == [C.E.position(C.E.REPOS, haut)] and neufs[4] == [] and neufs[1] == [2048], neufs
assert neufs[5] == [2048] + [2048 + C.pas(a) for a in (30, -30, 30, -30, 0)], neufs
# 3. montrer : bon côté, angle réduit vers l'autre bras, retour au repos
for direction in A.DIRECTIONS:
    k = len(ordres(1)); assert geste('montrer', direction)['ok']; finir(); t = texte(); assert 'terminé' in t, t
    voulu = 2048 + C.pas(A.angle_socle(direction, BRAS)); assert voulu in ordres(1)[k:] and ordres(1)[-1] == 2048
assert [A.angle_socle(x, 1) for x in A.DIRECTIONS] == [0, 45, -20] and [A.angle_socle(x, 2) for x in A.DIRECTIONS] == [0, 20, -45]
# 4. arrêt en plein geste : plus aucun ordre après, gestes bloqués, bras tenu
g.autoriser(); assert geste('montrer', 'gauche')['ok']; time.sleep(0.5); assert geste('stop')['ok']; finir(3)
n = total(); time.sleep(0.5); assert total() == n and not g.autorise() and not geste('repos')['ok']
assert all(f.s[i + DEC].force for i in (1, 2, 3, 5, 6)); assert 'interrompu' in texte()
# 4 bis. les 10 minutes finissent pendant le geste : il se termine quand même, bras en haut, puis tout est bloqué
g.autoriser(); assert geste('montrer', 'devant')['ok']; time.sleep(0.3); g.fin = 0; finir(); assert 'terminé' in texte()
assert abs(f.s[2 + DEC].pos - C.E.position(C.E.REPOS, haut)) < 5 and not geste('coucou')['ok']
# 5. bras coincé (obstacle) : il s'arrête et les gestes se bloquent
g.autoriser(); assert geste('repos')['ok']; finir(); texte()
f.s[5 + DEC].obstacle = 2048 + C.pas(10); assert geste('coucou')['ok']; finir(); assert not g.autorise(); print(texte().splitlines()[-2][:150])
srv.shutdown(); print(f'OK bras {BRAS}')
