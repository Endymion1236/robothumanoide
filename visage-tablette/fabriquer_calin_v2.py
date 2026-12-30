"""Fabrique Câlin version 2 (visage-tablette/calin_v2.glb) à partir de la v1 du club.

Lancer avec Blender en module Python (pip install bpy) ou dans Blender :
    python fabriquer_calin_v2.py
Cahier des charges : CAHIER-CALIN-3D-V2.md. PROTOTYPE : à valider par Nicolas sur la
planche des poses (sortie/calin_v2_poses.png, faite par planche_calin_v2.js).
"""
import bpy, math, os, sys, json
from mathutils import Vector, Quaternion, Euler
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import calin_yeux as Y, calin_visage as V, glb_paupieres as GP

SOURCE = os.path.join(ICI, 'source', 'calin_v1.glb')
SORTIE = os.path.join(ICI, 'calin_v2.glb')
IPS = 24                                   # images par seconde : celles de la v1 (ne pas changer, sinon ses durées changent)

FORMES = ['bouche_O', 'bouche_M', 'sourire', 'triste', 'sourcils_haut', 'sourcils_bas',
          'sourcils_triste', 'naseaux']

def charger():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=SOURCE)
    for o in list(bpy.data.objects):
        if o.name.startswith('Icosphere'): bpy.data.objects.remove(o)   # objet égaré de la v1
    rig = bpy.data.objects['Calin_Rig']; tete = bpy.data.objects['Calin']
    ad = rig.animation_data
    for t in list(ad.nla_tracks): ad.nla_tracks.remove(t)
    ad.action = None
    assert bpy.context.scene.render.fps == IPS, 'la v1 est importée à 24 images/s'
    return rig, tete

# ------------------------------------------------------------------ animations
def q_euler(x=0, y=0, z=0):
    return Euler((math.radians(x), math.radians(y), math.radians(z))).to_quaternion()

class Anim:
    """Petit outil pour poser des clés : os (rotation en degrés) et formes clés."""
    def __init__(self, nom, rig, tete, base=None):
        self.rig, self.tete = rig, tete
        if base:
            self.act = bpy.data.actions[base].copy(); self.act.name = nom
        else:
            self.act = bpy.data.actions.get(nom) or bpy.data.actions.new(nom)
        rig.animation_data.action = self.act
        if rig.animation_data.action_slot is None:
            rig.animation_data.action_slot = self.act.slots.new('OBJECT', rig.name) if not len(self.act.slots) else self.act.slots[0]
        k = tete.data.shape_keys; k.animation_data_create(); k.animation_data.action = self.act
        if k.animation_data.action_slot is None:
            s = [s for s in self.act.slots if s.target_id_type == 'KEY']
            k.animation_data.action_slot = s[0] if s else self.act.slots.new('KEY', k.name)
        self.kb = k.key_blocks
    def os(self, nom, t, x=0, y=0, z=0):
        pb = self.rig.pose.bones[nom]; pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = q_euler(x, y, z)
        pb.keyframe_insert('rotation_quaternion', frame=1 + t*IPS)
    def forme(self, nom, t, v):
        self.kb[nom].value = v; self.kb[nom].keyframe_insert('value', frame=1 + t*IPS)
    def formes(self, t, **v):
        for nom in FORMES: self.forme(nom, t, v.get(nom, 0.0))
    def paupieres(self, t, fermeture):
        """fermeture 0 = ouvert (0,03 comme la v1), 1 = fermé."""
        for c in 'GD':
            pb = self.rig.pose.bones['paupiere.' + c]
            pb.scale = (1, 0.03 + 0.97*fermeture, 1); pb.keyframe_insert('scale', frame=1 + t*IPS)
    def yeux(self, t, cote=0, haut=0):
        for c in 'GD': self.os('oeil.' + c, t, x=haut, z=cote)
    def fin(self):
        self.act.use_fake_user = True
        return self.act

def fcurves(act):
    for cb in act.layers[0].strips[0].channelbags:
        yield from cb.fcurves

def adoucir(act):
    for fc in fcurves(act):
        for k in fc.keyframe_points: k.interpolation = 'BEZIER'; k.easing = 'AUTO'

OUVERTURE_PAUPIERE = 135.0   # degrés dont la paupière tourne vers le haut, grande ouverte
FERMETURE_EN_PLUS = 18.0     # degrés de plus vers le bas, fermée : le bord couvre tout le bas du globe

def tourner_paupieres(rig):
    """La v1 animait ses paupières par l'échelle Y de l'os (0,03 = ouverte, 1 = fermée) : écrasée contre
    le front, la paupière sortait de la peau en plaque au-dessus de l'œil, mi-close comme ouverte
    (« clignement dans le haut de l'œil », Nicolas, 28/12/2026 ; déjà vrai, plus petit, sur la v1).
    Chaque clé d'échelle de TOUTES les animations devient une rotation autour du centre du globe
    (`calin_yeux.pivoter_paupieres`) : même instant, même fermeture, échelle laissée à 1."""
    n = 0
    for act in bpy.data.actions:
        for cb in act.layers[0].strips[0].channelbags if act.layers else []:
            for c in 'GD':
                os_ = f'pose.bones["paupiere.{c}"]'
                y = cb.fcurves.find(os_ + '.scale', index=1)
                if y is None: continue
                cles = [(k.co[0], k.co[1]) for k in y.keyframe_points]
                for i in range(3):
                    f = cb.fcurves.find(os_ + '.scale', index=i)
                    if f is not None: cb.fcurves.remove(f)
                for i in range(4):
                    f = cb.fcurves.find(os_ + '.rotation_quaternion', index=i)
                    if f is not None: cb.fcurves.remove(f)
                rot = [cb.fcurves.new(os_ + '.rotation_quaternion', index=i, group_name='paupiere.' + c) for i in range(4)]
                for f in rot: f.keyframe_points.add(len(cles))
                for j, (t, h) in enumerate(cles):
                    fermeture = min(1.0, max(0.0, (h - 0.03) / 0.97))
                    q = Euler((math.radians(-OUVERTURE_PAUPIERE * (1 - fermeture) + FERMETURE_EN_PLUS * fermeture), 0, 0)).to_quaternion()
                    for i, f in enumerate(rot):
                        k = f.keyframe_points[j]; k.co = (t, q[i]); k.interpolation = 'BEZIER'
                        k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
                for f in rot: f.update()
                n += 1
    for c in 'GD':
        pb = rig.pose.bones['paupiere.' + c]; pb.rotation_mode = 'QUATERNION'; pb.scale = (1, 1, 1)
    return n

def faire_animations(rig, tete):
    rep = {}
    # actions de la v1 complétées : formes du visage et regard (jamais `bouche` : la borne la pilote)
    def completer(nom, duree, cles, yeux=None):
        a = Anim(nom, rig, tete)
        for t, v in cles: a.formes(t, **v)
        if yeux:
            for t, c, h in yeux: a.yeux(t, c, h)
        rep[nom] = a.fin()
    d = {n: bpy.data.actions[n].frame_range[1]/IPS for n in ('joie', 'rire', 'etonne', 'desole', 'clin', 'reflexion', 'ecoute')}
    completer('joie', d['joie'], [(0, {}), (0.25, dict(sourire=1, sourcils_haut=0.6, naseaux=0.3)),
                                  (d['joie']-0.3, dict(sourire=1, sourcils_haut=0.5)), (d['joie'], {})])
    completer('rire', d['rire'], [(0, {}), (0.2, dict(sourire=1, sourcils_haut=0.5, naseaux=1)),
                                  (0.45, dict(sourire=1, sourcils_haut=0.7, naseaux=0.2)),
                                  (0.7, dict(sourire=1, sourcils_haut=0.5, naseaux=1)),
                                  (d['rire']-0.3, dict(sourire=0.9, sourcils_haut=0.4)), (d['rire'], {})])
    completer('etonne', d['etonne'], [(0, {}), (0.15, dict(sourcils_haut=1, bouche_O=1, naseaux=0.6)),
                                      (d['etonne']-0.25, dict(sourcils_haut=0.9, bouche_O=0.8)), (d['etonne'], {})])
    completer('desole', d['desole'], [(0, {}), (0.4, dict(triste=1, sourcils_triste=1)),
                                      (d['desole']-0.3, dict(triste=0.9, sourcils_triste=0.9)), (d['desole'], {})],
              yeux=[(0, 0, 0), (0.4, 0, -15), (d['desole']-0.3, 0, -15), (d['desole'], 0, 0)])
    completer('clin', d['clin'], [(0, {}), (0.25, dict(sourire=0.7)), (d['clin']-0.2, dict(sourire=0.6)), (d['clin'], {})])
    completer('reflexion', d['reflexion'], [(0, {}), (0.5, dict(bouche_M=1, sourcils_bas=0.4, triste=0.2)),
                                            (d['reflexion']-0.5, dict(bouche_M=1, sourcils_bas=0.4, triste=0.2)), (d['reflexion'], {})],
                yeux=[(0, 0, 0), (0.5, 20, 14), (d['reflexion']-0.5, 20, 14), (d['reflexion'], 0, 0)])
    completer('ecoute', d['ecoute'], [(0, {}), (0.5, dict(sourcils_haut=0.35)), (d['ecoute']-0.5, dict(sourcils_haut=0.35)), (d['ecoute'], {})])
    # nouvelles : boude (2 s), content_de_lui (2 s), dodo (boucle 4 s)
    a = Anim('boude', rig, tete)
    for t, v, tete_z, cou_x in ((0, {}, 0, 0), (0.35, dict(sourcils_bas=1, bouche_M=1, triste=0.5), 22, 6),
                                (1.6, dict(sourcils_bas=1, bouche_M=1, triste=0.5), 22, 6), (2.0, {}, 0, 0)):
        a.formes(t, **v); a.os('tete', t, x=-cou_x, z=tete_z); a.os('cou', t)
        a.yeux(t, -18 if v else 0, -6 if v else 0)
        a.paupieres(t, 0.35 if v else 0.0)   # sans clé, les paupières restaient fermées (repos du squelette)
    rep['boude'] = a.fin()
    a = Anim('content_de_lui', rig, tete)
    for t, v, f, tx, ty in ((0, {}, 0, 0, 0), (0.35, dict(sourire=0.9, sourcils_haut=0.5), 0.45, 12, -10),
                            (1.6, dict(sourire=0.9, sourcils_haut=0.5), 0.45, 12, -10), (2.0, {}, 0, 0, 0)):
        a.formes(t, **v); a.paupieres(t, f); a.os('tete', t, x=tx, y=ty); a.os('cou', t)
    rep['content_de_lui'] = a.fin()
    a = Anim('dodo', rig, tete)
    for t, cou_x, n, oz in ((0, 10, 0, 0), (2.0, 13, 0.8, 4), (4.0, 10, 0, 0)):
        a.formes(t, naseaux=n, sourire=0.25); a.paupieres(t, 1.0)
        a.os('cou', t, x=cou_x); a.os('tete', t, x=6)
        for c in 'GD': a.os('oreille.' + c, t, x=-oz)
    rep['dodo'] = a.fin()
    for act in rep.values(): adoucir(act)
    return rep

# ------------------------------------------------------------------ caméra
def faire_camera(tete):
    """camera_tablette : de face, tête seule sur 85 % de la hauteur, format 16/10."""
    import numpy as np
    co = np.array([v.co[:] for v in tete.data.vertices])
    tetez = co[co[:, 2] > 0.24]
    zmin, zmax = 0.225, tetez[:, 2].max()
    h = (zmax - zmin)/0.85
    cam = bpy.data.cameras.new('camera_tablette'); cam.lens_unit = 'FOV'
    cam.sensor_fit = 'VERTICAL'; fov = math.radians(28); cam.angle_y = fov
    d = h/2/math.tan(fov/2)
    ob = bpy.data.objects.new('camera_tablette', cam); bpy.context.scene.collection.objects.link(ob)
    ob.location = (0, -0.30 - d, (zmin + zmax)/2)       # distance comptée au milieu de la tête (y = -0,30)
    ob.rotation_euler = (math.radians(90), 0, 0)
    sc = bpy.context.scene; sc.render.resolution_x, sc.render.resolution_y = 1600, 1000; sc.camera = ob
    return dict(distance=round(d, 3), haut=round(zmax, 3), bas=zmin)

def exporter():
    rig = bpy.data.objects['Calin_Rig']; ad = rig.animation_data
    for k in bpy.data.objects['Calin'].data.shape_keys.key_blocks: k.value = 0.0 if k.name != 'Basis' else k.value
    ad.action = None
    bpy.data.objects['Calin'].data.shape_keys.animation_data.action = None
    for p in rig.pose.bones:
        p.rotation_quaternion = (1, 0, 0, 0); p.location = (0, 0, 0); p.scale = (1, 1, 1)
    bpy.ops.export_scene.gltf(filepath=SORTIE, export_format='GLB', export_animation_mode='ACTIONS',
                              export_cameras=True, export_draco_mesh_compression_enable=False,
                              export_image_format='AUTO', export_apply=False)

def main():
    rig, tete = charger()
    bvh = V.bvh_de(tete)
    rapport = {'visage': V.faire_formes_visage(tete, bvh)}
    V.faire_sourcils(tete, bvh)
    rapport['yeux'] = Y.faire_yeux(rig, tete)
    Y.agrandir_paupieres(rapport['yeux'])
    Y.pivoter_paupieres(rig, rapport['yeux'])
    rapport['animations'] = sorted(faire_animations(rig, tete))
    rapport['paupieres_tournees'] = tourner_paupieres(rig)
    rapport['camera'] = faire_camera(tete)
    exporter()
    rapport['paupieres_repos'] = GP.ouvrir_au_repos(SORTIE)  # pose de repos = paupières ouvertes
    rapport['octets'] = os.path.getsize(SORTIE)
    print(json.dumps(rapport, indent=1, default=str))
    if '--blend' in sys.argv:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ICI, 'sortie', 'calin_v2.blend'))

if __name__ == '__main__':
    main()
