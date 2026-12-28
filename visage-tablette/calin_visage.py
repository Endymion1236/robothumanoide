"""Câlin v2, étape 2 : formes clés du visage (bouche, sourcils, naseaux).

Les sourcils peints de la v1 sont gardés : sourcils_haut, sourcils_bas, sourcils_triste
déplacent la peau qui les porte. bouche_O, bouche_M, sourire, triste, naseaux : déplacements
doux autour de repères (coins de la bouche, naseaux). `bouche` (v1) est gardée telle quelle.
"""
import bpy, bmesh, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import calin_yeux as Y

# Sourcils : la v1 a déjà des sourcils PEINTS (arcs foncés au-dessus des yeux). Les formes
# sourcils_* déplacent la peau qui les porte ; relevés sur la vue de face (x du bout
# intérieur, du milieu, du bout extérieur ; z du milieu), côté +X, l'autre en miroir.
SOURCIL = dict(x_int=0.115, x_mil=0.155, x_ext=0.195, z=0.675)
Z_PAUPIERE = (0.615, 0.645)   # sous 0,615 la peau ne bouge pas (bord de l'œil et paupière)

def bvh_de(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.transform(ob.matrix_world)
    t = BVHTree.FromBMesh(bm); bm.free(); return t

def poids_sourcil(B, s, partie):
    """Poids de 0 à 1 autour du sourcil du côté s ; partie : 'tout', 'int' ou 'ext'."""
    S = SOURCIL
    x = B[:, 0]*s
    if partie == 'int': cx, sx = S['x_int'], 0.022
    elif partie == 'ext': cx, sx = S['x_ext'], 0.022
    else: cx, sx = S['x_mil'], 0.040
    w = np.exp(-((x - cx)/sx)**2/2) * np.exp(-((B[:, 2] - S['z'])/0.028)**2/2)
    z0, z1 = Z_PAUPIERE
    w *= np.clip((B[:, 2] - z0)/(z1 - z0), 0, 1)       # rien ne bouge sur l'œil
    w *= (B[:, 1] < -0.12) & (x > 0.05)
    return w

# ---------------------------------------------------------------- visage
def repere_bouche(tete):
    kb = tete.data.shape_keys.key_blocks
    B = np.array([v.co[:] for v in kb['Basis'].data]); K = np.array([v.co[:] for v in kb['bouche'].data])
    d = np.linalg.norm(K - B, axis=1); fort = d > d.max()*0.5
    coins = {}
    for s in (1, -1):
        m = fort & (B[:, 0]*s > 0) & (B[:, 1] < -0.3)
        p = B[m]; ext = p[p[:, 0]*s >= np.percentile(p[:, 0]*s, 90)]
        coins[s] = ext.mean(0)
    milieu = B[fort & (np.abs(B[:, 0]) < 0.015)]
    bas = milieu[milieu[:, 1] < np.percentile(milieu[:, 1], 30)].mean(0)   # lèvre du bas, devant
    return B, K, coins, bas

def gauss(B, c, sigma):
    return np.exp(-((B - c)**2).sum(1) / (2*sigma*sigma))

def coins_visibles(bvh):
    """Coins du sourire, bouts du trait peint de la bouche (x ±0,084, z 0,29), relevés sur la vue de face et posés sur la peau."""
    coins = {}
    for s in (1, -1):
        h = bvh.find_nearest(Vector((0.084*s, -0.40, 0.29)))   # bout du trait peint de la bouche
        coins[s] = np.array(h[0][:])
    return coins

def faire_formes_visage(tete, bvh):
    B, K, _, bas = repere_bouche(tete)
    coins = coins_visibles(bvh)
    devant = (B[:, 1] < -0.25)
    def ajoute(nom, D):
        k = tete.shape_key_add(name=nom, from_mix=False)
        arr = (B + D*devant[:, None]).astype(np.float32)
        k.data.foreach_set('co', arr.ravel())
    # sourire : coins relevés, écartés et tirés en arrière, joues gonflées
    D = np.zeros_like(B)
    for s, c in coins.items():
        w = gauss(B, c, 0.030)[:, None]
        D += w*np.array([0.012*s, 0.012, 0.036])
        jc = c + np.array([0.015*s, 0.02, 0.045]); wj = gauss(B, jc, 0.028)[:, None]
        D += wj*np.array([0.006*s, -0.004, 0.006])
    ajoute('sourire', D)
    D = np.zeros_like(B)
    for s, c in coins.items():
        w = gauss(B, c, 0.024)[:, None]; D += w*np.array([0.002*s, -0.003, -0.018])
    ajoute('triste', D)
    # bouche_O : coins rapprochés, lèvres avancées (à mêler avec `bouche` pour un « o » ouvert)
    D = np.zeros_like(B)
    for s, c in coins.items():
        w = gauss(B, c, 0.026)[:, None]; D += w*np.array([-0.022*s, -0.006, 0.002])
    w = gauss(B, bas, 0.035)[:, None]; D += w*np.array([0, -0.010, 0])
    ajoute('bouche_O', D)
    # bouche_M : lèvres serrées (mâchoire légèrement remontée, l'inverse d'un peu de `bouche`)
    ajoute('bouche_M', (B - K)*0.10)
    for nom, mouv in (('sourcils_haut', {'tout': (0, 0, 0.030)}),
                      ('sourcils_bas', {'tout': (0, 0, -0.012), 'int': (-0.008, 0, -0.022)}),
                      ('sourcils_triste', {'int': (0, 0, 0.036), 'ext': (0, 0, -0.012)})):
        D = np.zeros_like(B)
        for s in (1, -1):
            for partie, (dx, dy, dz) in mouv.items():
                D += poids_sourcil(B, s, partie)[:, None]*np.array([dx*s, dy, dz])
        ajoute(nom, D)
    # naseaux : bords écartés autour de l'axe de chaque naseau
    D = np.zeros_like(B)
    for s in (1, -1):
        h = bvh.ray_cast(Vector((0.072*s, -0.8, 0.42)), Vector((0, 1, 0)), 1.0)
        if h[0] is None: continue
        c = np.array(h[0][:]); axe = np.array(h[1][:])
        r = B - c; r -= np.outer(r @ axe, axe); dist = np.linalg.norm(r, axis=1) + 1e-9
        w = np.exp(-((B - c)**2).sum(1)/(2*0.022**2))
        D += (r/dist[:, None])*(0.006*w)[:, None]
    ajoute('naseaux', D)
    return dict(coins={int(s): [round(float(x), 3) for x in c] for s, c in coins.items()},
                levre_bas=[round(float(x), 3) for x in bas])

# ---------------------------------------------------------------- sourcils en relief
COULEUR_SOURCILS = (0.07, 0.022, 0.008)

def faire_sourcils(tete, bvh, N=24):
    """Ajoute à la tête deux rubans foncés posés sur les sourcils peints (trop pâles pour
    lire une expression). Ils font partie du maillage de la tête : chaque forme clé les
    déplace comme la peau qui est dessous (moyenne des sommets de peau les plus proches)."""
    me = tete.data
    vg = tete.vertex_groups['tete'].index
    noms = [k.name for k in me.shape_keys.key_blocks]
    B = np.array([v.co[:] for v in me.shape_keys.key_blocks['Basis'].data])
    depl = {n: np.array([v.co[:] for v in me.shape_keys.key_blocks[n].data]) - B for n in noms}
    mat = bpy.data.materials.new('Sourcils'); mat.use_nodes = True
    p = mat.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*COULEUR_SOURCILS, 1); p.inputs['Roughness'].default_value = 1.0
    p.inputs['Specular IOR Level'].default_value = 0.0
    me.materials.append(mat); imat = len(me.materials) - 1
    S = SOURCIL
    bm = bmesh.new(); bm.from_mesh(me)
    dl = bm.verts.layers.deform.verify()
    couches = {n: bm.verts.layers.shape[n] for n in noms}
    for s in (1, -1):
        rangs = []
        for k in range(N):
            t = k/(N-1)                                    # 0 intérieur … 1 extérieur
            x = (S['x_int'] + (S['x_ext'] - S['x_int'])*t)*s
            z = S['z'] - 0.018 + 0.012*math.sin(math.pi*min(1, t*1.15))   # arc, bout intérieur plus bas
            larg = 0.016*(0.25 + 0.75*math.sin(math.pi*(0.15 + 0.85*t))**0.7)
            rang = []
            for dz in (-larg/2, larg/2):
                h = bvh.ray_cast(Vector((x, -0.8, z + dz)), Vector((0, 1, 0)), 1.0)
                q = h[0] + h[1].normalized()*0.0022
                rang.append(q)
            rangs.append(rang)
        # lissage le long du ruban (la peau du front a de petites bosses)
        for c in (0, 1):
            pts = [r[c] for r in rangs]
            for _ in range(3):
                pts = [pts[0]] + [(pts[i-1] + pts[i]*2 + pts[i+1])/4 for i in range(1, N-1)] + [pts[-1]]
            for r, q in zip(rangs, pts): r[c] = q
        vs = [[bm.verts.new(q) for q in r] for r in rangs]
        for r in vs:
            for v in r:
                v[dl][vg] = 1.0
                P = np.array(v.co[:]); d2 = ((B - P)**2).sum(1); idx = np.argsort(d2)[:8]
                w = 1/(np.sqrt(d2[idx]) + 0.002); w /= w.sum()
                for nom in noms:
                    v[couches[nom]] = Vector((P + (depl[nom][idx]*w[:, None]).sum(0)).tolist())
        for i in range(N-1):
            f = bm.faces.new((vs[i][0], vs[i+1][0], vs[i+1][1], vs[i][1]) if s == 1 else
                             (vs[i][0], vs[i][1], vs[i+1][1], vs[i+1][0]))
            f.material_index = imat; f.smooth = True
    bm.normal_update()
    bm.to_mesh(me); bm.free()
