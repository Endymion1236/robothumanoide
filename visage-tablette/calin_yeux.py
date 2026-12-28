"""Câlin v2, étape 1 : les yeux.

L'œil peint de la v1 est découpé (trou dans la peau à l'intérieur d'une ellipse
relevée sur une vue de face de l'œil), et un GLOBE sphérique, logé derrière le
trou, le remplace. Le globe porte sa propre texture (blanc, iris, pupille,
reflet) et tourne avec un os `oeil.G` / `oeil.D` placé en son centre.
"""
import bpy, bmesh, math, numpy as np, mathutils
from mathutils import Vector

# Ellipses de l'ouverture des yeux, relevées sur la vue de face de chaque œil
# (repère de la vue : centre = milieu de la zone peinte, u vers la droite de
# l'image, v vers le haut ; en mètres). Voir sortie/v2_ellipses.png.
ELLIPSES = {
    'G': dict(u=-0.0060, v=-0.0110, a=0.0505, b=0.0345),
    'D': dict(u=-0.0025, v=-0.0085, a=0.0490, b=0.0320),
}
IRIS_ANGLE = 38.0      # demi-angle de l'iris sur le globe (degrés)
PUPILLE_ANGLE = 18.0
BAS_EN_PLUS = 0.3      # la paupière fermée descend plus bas que l'élargissement général (fente sous l'œil)
JEU_BORD = 0.0015      # jeu laissé entre le bord du trou et le globe (m)
SUITE_BORD = (0.6, 0.3)  # part du déplacement suivie par les rangées de peau voisines
VERS_AVANT = 0.45      # 0 = regard le long de la normale de l'œil peint, 1 = droit devant (-Y)

def repere_oeil(me, cote):
    """Centre et normale de la zone peinte (faces claires / iris), comme pour la vue de relevé."""
    sx = 1 if cote == 'G' else -1
    co = np.zeros((len(me.polygons), 3)); me.polygons.foreach_get('center', co.ravel())
    no = np.zeros_like(co); me.polygons.foreach_get('normal', no.ravel())
    img = [i for i in bpy.data.images if 'basecolor' in i.name][0]
    W, H = img.size; px = np.array(img.pixels[:]).reshape(H, W, 4)[:, :, :3]
    uv = np.zeros((len(me.loops), 2)); me.uv_layers[0].data.foreach_get('uv', uv.ravel())
    ls = np.zeros(len(me.polygons), int); me.polygons.foreach_get('loop_start', ls)
    U = (uv[ls] + uv[ls+1] + uv[ls+2]) / 3
    fc = px[np.clip((U[:, 1]*H).astype(int), 0, H-1), np.clip((U[:, 0]*W).astype(int), 0, W-1)]
    fur = np.array([0.529, 0.204, 0.074])
    boite = (co[:, 0]*sx > 0.07) & (co[:, 0]*sx < 0.21) & (co[:, 1] < -0.15) & (co[:, 2] > 0.5) & (co[:, 2] < 0.64)
    m = boite & (np.linalg.norm(fc-fur, axis=1) >= 0.2) & (fc.max(1) > 0.18)
    c0 = co[m].mean(0); n = no[m].mean(0); n /= np.linalg.norm(n)
    q = (-Vector(n)).to_track_quat('-Z', 'Y')
    ux = q @ Vector((1, 0, 0)); vy = q @ Vector((0, 1, 0))
    return Vector(c0), Vector(n), ux, vy

def dans_ellipse(p, c0, ux, vy, e, k=1.0):
    d = p - c0; u = d.dot(ux) - e['u']; v = d.dot(vy) - e['v']
    return (u/(e['a']*k))**2 + (v/(e['b']*k))**2

def texture_oeil(nom, taille=512):
    """Texture du globe : la rangée donne l'angle au regard (0 en bas = centre de la pupille,
    1 en haut = arrière du globe), la colonne l'azimut autour du regard (0 = haut, sens horaire vu de face).
    Les UV du globe sont calculées pour correspondre (uv_globe)."""
    H = W = taille
    j, i = np.mgrid[0:H, 0:W]
    ang = (j + 0.5) / H * 180.0
    az = (i + 0.5) / W * 360.0
    col = np.ones((H, W, 3)) * np.array([0.97, 0.96, 0.93])
    col = col * (1 - 0.15*np.clip((ang - 45) / 45, 0, 1))[..., None]
    t = np.clip(ang / IRIS_ANGLE, 0, 1)[..., None]
    iris_clair = np.array([0.60, 0.33, 0.15]); iris_fonce = np.array([0.26, 0.12, 0.05])
    iris = iris_fonce + (iris_clair - iris_fonce) * np.clip((t - 0.40) / 0.50, 0, 1)
    iris = iris * (1 + 0.10*np.sin(np.radians(az)*22)[..., None]*(t > 0.55))
    iris = np.where((ang > IRIS_ANGLE - 2.2)[..., None], np.array([0.13, 0.06, 0.03]), iris)
    col = np.where((ang < IRIS_ANGLE)[..., None], np.clip(iris, 0, 1), col)
    col = np.where((ang < PUPILLE_ANGLE)[..., None], np.array([0.05, 0.025, 0.02]), col)
    # reflets : position en (angle, azimut) -> petit disque
    for a0, z0, r in ((15.0, 315.0, 6.0), (11.0, 140.0, 2.6)):
        x = ang*np.sin(np.radians(az)); y = ang*np.cos(np.radians(az))
        x0 = a0*np.sin(np.radians(z0)); y0 = a0*np.cos(np.radians(z0))
        col = np.where((((x-x0)**2 + (y-y0)**2) < r*r)[..., None], np.array([1.0, 1.0, 1.0]), col)
    img = bpy.data.images.new(nom, W, H, alpha=False)
    rgba = np.concatenate([col, np.ones((H, W, 1))], 2).astype(np.float32)
    img.pixels.foreach_set(rgba.ravel())
    img.file_format = 'PNG'
    img.pack()
    return img

def uv_globe(bm, verts, centre, regard, haut):
    """UV de chaque coin de face d'après la direction du point vu du centre du globe."""
    droite = regard.cross(haut).normalized(); haut = droite.cross(regard).normalized()
    uvl = bm.loops.layers.uv.verify()
    vs = set(verts)
    for f in {f for v in verts for f in v.link_faces}:
        uvs = []
        for l in f.loops:
            d = (l.vert.co - centre).normalized()
            ang = math.degrees(math.acos(max(-1, min(1, d.dot(regard)))))
            az = math.degrees(math.atan2(d.dot(droite), d.dot(haut))) % 360
            uvs.append([az/360, ang/180])
        # pas de couture : on ramène les azimuts d'une même face du même côté
        if max(u[0] for u in uvs) - min(u[0] for u in uvs) > 0.5:
            for u in uvs:
                if u[0] < 0.5: u[0] += 1
        for l, u in zip(f.loops, uvs):
            l[uvl].uv = (u[0], u[1])

def materiau_oeil(img):
    m = bpy.data.materials.new('Oeil'); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = img
    nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.25
    return m

def faire_yeux(rig, tete):
    me = tete.data
    bm = bmesh.new(); bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    globes = {}
    img = texture_oeil('oeil_texture')
    mat = materiau_oeil(img)
    rapport = {}
    for cote in ('G', 'D'):
        c0, n, ux, vy = repere_oeil(me, cote)
        e = ELLIPSES[cote]
        # 1) faces à l'intérieur de l'ellipse : à enlever
        faces = [f for f in bm.faces if Vector(f.calc_center_median()).dot(n) > c0.dot(n) - 0.04
                 and dans_ellipse(f.calc_center_median(), c0, ux, vy, e) < 1.0]
        dedans = {v for f in faces for v in f.verts}
        bord = {v for f in faces for v in f.verts if any(g not in faces for g in v.link_faces)}
        interieur = [v.co.copy() for v in dedans - bord]
        # bord du trou ramené sur l'ellipse (plus d'escalier) : chaque sommet du bord glisse
        # dans le plan de la vue jusqu'à l'ellipse, sa profondeur (le long de n) est gardée
        for v in bord:
            d = v.co - c0; u = d.dot(ux) - e['u']; w = d.dot(vy) - e['v']
            k = math.sqrt((u/e['a'])**2 + (w/e['b'])**2)
            if k > 1e-6:
                v.co = v.co + ux*(u/k - u) + vy*(w/k - w)
        # 2) sphère ajustée sur la surface peinte enlevée
        P = np.array([p[:] for p in interieur])
        A = np.c_[2*P, np.ones(len(P))]; s = np.linalg.lstsq(A, (P**2).sum(1), rcond=None)[0]
        c = Vector(s[:3]); R = math.sqrt(s[3] + c.dot(c))
        d_int = np.linalg.norm(P - np.array(c[:]), axis=1)
        d_bord = np.array([(v.co - c).length for v in bord])
        Rg = min(R, d_bord.min()) - 0.0008       # le globe reste derrière tout le bord du trou
        rapport[cote] = dict(centre=[round(x, 4) for x in c], R_ajuste=round(R, 4), R_globe=round(Rg, 4),
                             ecart_interieur=[round(float((d_int - Rg).min()), 4), round(float((d_int - Rg).max()), 4)],
                             bord_au_globe=[round(float((d_bord - Rg).min()), 4), round(float((d_bord - Rg).max()), 4)],
                             faces_enlevees=len(faces))
        # 2 bis) la peau serre le globe : là où le bord du trou est loin du globe (jusqu'à 15 mm en bas),
        # on voyait l'intérieur de la tête (« du marron dans le blanc », Nicolas, 28/12/2026). Le bord est
        # ramené vers le centre à JEU_BORD du globe, les deux rangées de peau voisines suivent en partie.
        rapport[cote]['bord_au_globe_avant_serrage'] = rapport[cote].pop('bord_au_globe')
        depl = {}
        for v in bord:
            d = v.co - c; L = d.length
            if L > Rg + JEU_BORD: depl[v] = d.normalized() * (Rg + JEU_BORD - L)
        rangee = set(depl)
        for k in SUITE_BORD:
            suivante = {}
            for v in rangee:
                for e in v.link_edges:
                    w = e.other_vert(v)
                    if w in dedans or w in depl or w in suivante: continue
                    suivante[w] = depl[v] * k
            depl.update(suivante); rangee = set(suivante)
        for v, dv in depl.items(): v.co = v.co + dv
        rapport[cote]['bord_au_globe'] = round(float(max((v.co - c).length for v in bord) - Rg), 4)
        bmesh.ops.delete(bm, geom=faces, context='FACES_ONLY')
        # 3) regard au repos : entre la normale de l'œil et le droit devant
        regard = (n * (1-VERS_AVANT) + Vector((0, -1, 0)) * VERS_AVANT).normalized()
        globes[cote] = (c, Rg, regard)
    bm.to_mesh(me); bm.free()
    # os des yeux
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')
    eb = rig.data.edit_bones
    for cote, (c, Rg, regard) in globes.items():
        b = eb.new('oeil.' + cote); b.head = c; b.tail = c + regard * 0.03
        b.align_roll(Vector((0, 0, 1))); b.parent = eb['tete']; b.use_deform = True
    bpy.ops.object.mode_set(mode='OBJECT')
    # globes : un seul maillage « Yeux », chaque globe pesé à 100 % sur son os
    bm = bmesh.new()
    poids = {}
    for cote, (c, Rg, regard) in globes.items():
        g = bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=20, radius=Rg, calc_uvs=True)
        vs = g['verts']
        # le pôle « regard » du globe UV est -Y local : on tourne -Y vers le regard
        q = Vector((0, -1, 0)).rotation_difference(regard)
        bmesh.ops.rotate(bm, verts=vs, cent=Vector(), matrix=q.to_matrix())
        bmesh.ops.translate(bm, verts=vs, vec=c)
        poids[cote] = vs
    for cote, vs in poids.items():
        c, Rg, regard = globes[cote]
        uv_globe(bm, vs, c, regard, Vector((0, 0, 1)))
    for f in bm.faces: f.smooth = True
    me2 = bpy.data.meshes.new('Yeux'); 
    idx = {cote: [v.index for v in vs] for cote, vs in poids.items()}
    bm.to_mesh(me2); bm.free()
    me2.materials.append(mat)
    ob = bpy.data.objects.new('Yeux', me2); bpy.context.scene.collection.objects.link(ob)
    ob.parent = rig
    for cote, l in idx.items():
        vg = ob.vertex_groups.new(name='oeil.' + cote); vg.add(l, 1.0, 'REPLACE')
    mod = ob.modifiers.new('Armature', 'ARMATURE'); mod.object = rig
    return rapport

def agrandir_paupieres(yeux, largeur=1.10, hauteur=1.30, descente=0.007, avance=0.002, jeu=0.001, aplatir=0.05, ouverture=1.40):
    """Les paupières de la v1 (fermées au repos du squelette) étaient taillées pour l'œil peint :
    fermées, elles laissaient voir un liseré du nouveau globe (clignotement blanc, essai de Nicolas
    du 28/12/2026 sur « réflexion »). On les agrandit autour de leur centre, on les descend un peu
    et on les avance vers l'extérieur."""
    import numpy as np
    ob = bpy.data.objects['Paupieres']; me = ob.data
    co = np.array([v.co[:] for v in me.vertices])
    for s in (1, -1):
        m = co[:, 0]*s > 0
        c = co[m].mean(0)
        d = co[m] - c
        d[:, 0] *= largeur; d[:, 2] *= hauteur   # peu en largeur : ouverte, la paupière reste une fine visière
        n = np.array([0.66*s, -0.75, 0.0]); n /= np.linalg.norm(n)
        co[m] = c + d + np.array([0, 0, -descente]) + n*avance
        # coque resserrée sur le globe : la paupière de la v1 était une coque bien plus grosse que l'œil
        # (75 à 105 mm du centre pour un globe de 69-72). Ouverte ou mi-close, aplatie contre le front,
        # elle sortait de la peau en plaque au-dessus de l'œil (« clignement dans le haut de l'œil »,
        # Nicolas, 28/12/2026 ; déjà là, plus petit, sur la v1). Chaque sommet garde sa direction vue du
        # centre du globe ; sa distance devient globe + `jeu`, plus `aplatir` × son écart d'origine.
        info = yeux['G' if s == 1 else 'D']
        cg = np.array(info['centre']); rg = float(info['R_globe'])
        dv = co[m] - cg; r = np.linalg.norm(dv, axis=1); u = dv / r[:, None]
        # coque élargie tout autour de son axe (angles × `ouverture`) : fermée, elle couvre le trou
        # jusqu'au bord, en haut comme en bas (liseré blanc du globe sinon)
        axe = u.mean(0); axe /= np.linalg.norm(axe)
        cos = np.clip(u @ axe, -1, 1); th = np.arccos(cos)
        perp = u - cos[:, None] * axe; pn = np.linalg.norm(perp, axis=1); pn[pn < 1e-9] = 1
        bas = np.clip(-(perp[:, 2] / pn), 0, 1)          # 1 = vers le bas de l'œil
        th2 = np.minimum(th * (ouverture + bas * BAS_EN_PLUS), np.radians(88))
        u = np.cos(th2)[:, None] * axe + np.sin(th2)[:, None] * perp / pn[:, None]
        co[m] = cg + u * (rg + jeu + (r - r.min()) * aplatir)[:, None]
    me.vertices.foreach_set('co', co.astype(np.float32).ravel())
    me.update()
    for mat in me.materials:
        mat.use_backface_culling = False   # coque étirée : vue des deux faces, pas de trou si une face se retourne


def pivoter_paupieres(rig, yeux):
    """L'os de chaque paupière passe au CENTRE du globe, axe X = gauche-droite du visage : la paupière
    (coque collée au globe) se ferme en TOURNANT autour de l'œil, comme une vraie, au lieu d'être
    écrasée de haut en bas (voir `fabriquer_calin_v2.tourner_paupieres`). Le maillage, fermé au repos
    du squelette, ne bouge pas."""
    import numpy as np
    co = np.array([v.co[:] for v in bpy.data.objects['Paupieres'].data.vertices])
    avant = {}
    for cote, s in (('G', 1), ('D', -1)):
        c = np.array(yeux[cote]['centre']); d = co[co[:, 0]*s > 0] - c
        d /= np.linalg.norm(d, axis=1)[:, None]; a = d.mean(0); a[2] = 0
        avant[cote] = Vector(a).normalized()      # face de la paupière, à l'horizontale
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')
    for cote in ('G', 'D'):
        b = rig.data.edit_bones['paupiere.' + cote]
        c = Vector(yeux[cote]['centre'])
        b.head = c; b.tail = c + Vector((0, 0, 0.03))
        b.align_roll(avant[cote])   # axe Z de l'os vers l'avant de l'œil : X = axe gauche-droite DE L'ŒIL
    bpy.ops.object.mode_set(mode='OBJECT')
