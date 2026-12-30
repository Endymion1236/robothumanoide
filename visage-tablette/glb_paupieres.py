"""Paupières ouvertes dans la pose de repos du fichier calin_v2.glb (sans Blender : le JSON du .glb est retouché).

Pourquoi (capture de Nicolas, 30/12/2026, « ça c'est pas encore parfait ») : dans le fichier, la pose de repos des os
`paupiere.G/D` est celle de la v1, paupière presque fermée. Tant qu'une animation tourne à plein, rien ne se voit ;
mais three.js mélange avec cette pose de repos dès que les animations ne font pas 100 % à elles toutes (au début d'un
fondu, quand la même expression est rejouée, avant la première animation) : la peau marron couvre alors le globe et
il ne reste qu'un croissant blanc en bas. On recopie donc dans la pose de repos la rotation « grande ouverte » de
l'animation `repos` : rien d'autre ne change (le maillage suit les matrices de liaison, pas cette valeur).
"""
import json, struct, sys

def lire(chemin):
    b = open(chemin, 'rb').read()
    lj = struct.unpack_from('<I', b, 12)[0]
    js = json.loads(b[20:20 + lj])
    reste = b[20 + lj:]
    lb = struct.unpack_from('<I', reste, 0)[0]
    return js, reste[8:8 + lb]

def ecrire(chemin, js, bin_):
    j = json.dumps(js, separators=(',', ':')).encode()
    j += b' ' * (-len(j) % 4)
    bin_ += b'\0' * (-len(bin_) % 4)
    tout = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(j) + 8 + len(bin_))
    tout += struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(bin_), 0x004E4942) + bin_
    open(chemin, 'wb').write(tout)

def premiere_cle(js, bin_, acc):
    a = js['accessors'][acc]; v = js['bufferViews'][a['bufferView']]
    return list(struct.unpack_from('<4f', bin_, v.get('byteOffset', 0) + a.get('byteOffset', 0)))

def ouvrir_au_repos(chemin, anim='repos'):
    js, bin_ = lire(chemin)
    noms = {i: n.get('name') for i, n in enumerate(js['nodes'])}
    an = next(a for a in js['animations'] if a['name'] == anim)
    fait = {}
    for c in an['channels']:
        n = c['target'].get('node'); nom = noms.get(n, '')
        if nom.startswith('paupiere.') and c['target']['path'] == 'rotation':
            q = premiere_cle(js, bin_, an['samplers'][c['sampler']]['output'])
            js['nodes'][n]['rotation'] = q
            js['nodes'][n].pop('scale', None)
            fait[nom] = [round(x, 4) for x in q]
    if len(fait) != 2:
        raise SystemExit(f'paupières introuvables dans « {anim} » : {fait}')
    ecrire(chemin, js, bin_)
    return fait

if __name__ == '__main__':
    print(ouvrir_au_repos(sys.argv[1] if len(sys.argv) > 1 else 'calin_v2.glb'))
