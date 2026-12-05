"""Jeu d'échecs « spécial Câlin », dessiné POUR la petite pince à engrenages du bras 2 (décision de Nicolas, 05/12/2026).
Lancer : python generer_echecs.py → sortie/echecs_*.stl (6 pièces) + sortie/apercu_echecs.png

Tailles de départ, données par Nicolas : roi de 95 mm (pied Ø 38), pion de 52 mm (pied Ø 28), cases de 50 mm.
Règles communes à TOUTES les pièces (c'est ce qui rend la pince simple et sûre) :
  - un COL de Ø 14 sur 8 mm de haut : c'est là que la pince serre, la même largeur pour toutes les pièces ;
  - au-dessus du col, la TÊTE ne dépasse jamais Ø 22 : elle passe entre les mâchoires ouvertes quand la pince descend ;
  - sous la tête, une pente à 45° : quand la pince remonte, la pièce se centre toute seule dans les mâchoires et ne peut
    pas glisser vers le bas (la tête est plus large que le col) ;
  - rien ne dépasse le pied : deux rois voisins gardent 12 mm entre eux (cases de 50 mm) ;
  - toutes les pentes vers le bas font au plus 45° : s'imprime DEBOUT, SANS SUPPORT (sauf les bras de la croix du roi,
    taillés en pointe pour la même raison).
La hauteur du col change d'une pièce à l'autre (près du haut de chaque pièce) : le programme la connaît (`COL`).
Objet libre : aucune pièce du robot n'est concernée, rien à mesurer avant (cotes choisies ici)."""
from pathlib import Path
import math, json
import manifold3d as mf, numpy as np, trimesh as tm

OUT = Path(__file__).parent / 'sortie'; OUT.mkdir(exist_ok=True)
R_COL, H_COL = 7.0, 8.0          # col de Ø 14 sur 8 mm : la zone où serre la pince
R_TETE = 11.0                    # tête : Ø 22 au plus
R_LEVRE = 9.0                    # petite collerette sous le col (décor, et repère pour la pince)

# nom : (hauteur totale, Ø du pied, hauteur du milieu du col) ; la tête occupe ce qui reste au-dessus du col
PIECES = {'pion': (52.0, 28.0, 35.0), 'tour': (55.0, 32.0, 37.0), 'cavalier': (62.0, 32.0, 37.0),
          'fou': (72.0, 32.0, 45.5), 'dame': (85.0, 36.0, 63.0), 'roi': (95.0, 38.0, 67.0)}
NOMBRE = {'pion': 8, 'tour': 2, 'cavalier': 2, 'fou': 2, 'dame': 1, 'roi': 1}   # par camp

def tour_de(profil):
    """Pièce de révolution : profil = liste de (rayon, hauteur), de l'axe en bas à l'axe en haut."""
    return mf.Manifold.revolve(mf.CrossSection([[(max(r, 0.0), z) for r, z in profil]]), 96)

def corps(h, pied, zc):
    """Pied, fût, collerette et col : commun à toutes les pièces. Rend le profil jusqu'au haut du col."""
    R = pied / 2; rb = max(7.5, 0.55 * R)
    return [(0, 0), (R - 0.5, 0), (R, 0.5), (R, 3.5), (R - 1.5, 5.0), (R - 1.5, 6.5), (rb + 2.5, 7.5), (rb, 11.0),
            (7.5, zc - 8.0), (R_LEVRE, zc - 6.0), (R_LEVRE, zc - 5.0), (R_COL, zc - H_COL / 2),
            (R_COL, zc + H_COL / 2)]

def boite(x0, y0, z0, x1, y1, z1): return mf.Manifold.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))

def piece(nom):
    h, pied, zc = PIECES[nom]; c = corps(h, pied, zc); t = zc + H_COL / 2     # t : haut du col
    if nom == 'pion':                     # boule : pente à 45° puis quart de cercle
        arc = [(9.0 * math.cos(a), t + 4.0 + 9.0 * math.sin(a)) for a in np.linspace(0, math.pi / 2, 16)]
        return tour_de(c + [(R_COL + 2, t + 2.0), (9.0, t + 4.0)] + arc[1:])
    if nom == 'tour':                     # tonneau crénelé
        m = tour_de(c + [(R_TETE, t + R_TETE - R_COL), (R_TETE, h), (0, h)])
        m -= mf.Manifold.cylinder(4.0, 6.5, 6.5, 48).translate((0, 0, h - 3.0))
        for a in (0, 90):
            m -= boite(-R_TETE - 1, -2.0, h - 4.0, R_TETE + 1, 2.0, h + 1).rotate((0, 0, a))
        return m
    if nom == 'fou':                      # mitre en ogive + petite boule, entaille en biais
        ogive = [(10.0 * math.cos(a), t + 7.0 + 15.0 * math.sin(a)) for a in np.linspace(0, math.pi / 2, 16)]
        m = tour_de(c + [(10.0, t + 3.0), (10.0, t + 7.0)] + ogive[1:])
        m += mf.Manifold.sphere(2.5, 32).translate((0, 0, h - 2.5))
        m -= boite(-1.0, -12, t + 12.0, 1.0, 12, t + 30).rotate((30, 0, 0)).translate((0, 0, -3.0)) ^ boite(-1, -12, t + 9.0, 1, 12, h - 6.0)
        return m
    if nom == 'dame':                     # couronne à 8 pointes, dôme, boule
        m = tour_de(c + [(R_TETE, t + R_TETE - R_COL), (R_TETE, t + 11.0), (8.5, t + 11.0), (8.5, t + 12.0), (0, t + 12.0)])
        for k in range(8):                # 8 dents en pointe (côtés à 45°)
            a = math.radians(45 * k)
            m += mf.Manifold.cylinder(4.0, 1.9, 0.3, 16).translate((9.0 * math.cos(a), 9.0 * math.sin(a), t + 11.0))
        m += tour_de([(0, t + 11.0), (6.0, t + 11.0), (0, t + 17.0)]) + mf.Manifold.sphere(3.0, 32).translate((0, 0, h - 3.0))
        return m
    if nom == 'roi':                      # couronne lisse, dôme, croix (bras en pointe : pas de support)
        m = tour_de(c + [(10.5, t + 10.5 - R_COL), (10.5, t + 10.0), (0, t + 10.0)])
        m += tour_de([(0, t + 9.9), (8.0, t + 9.9), (3.0, t + 15.0), (0, t + 15.0)])
        m += boite(-1.75, -1.75, t + 14.9, 1.75, 1.75, h)                          # montant de la croix
        bras = mf.Manifold.hull_points([(x, y, z) for x in (-5.5, 5.5) for y in (-1.75, 1.75) for z in (h - 6.0, h - 3.0)]
                                       + [(x, y, h - 6.0 - 3.75) for x in (-1.75, 1.75) for y in (-1.75, 1.75)])
        return m + bras
    if nom == 'cavalier':                 # tête de cheval stylisée, extrudée sur 12 mm, gardée dans le cylindre de Ø 22
        prof = [(-3.5, 0.0), (3.5, 0.0), (9.0, 5.5), (11.0, 7.5), (11.0, 11.0), (9.5, 13.5), (4.0, 15.5), (3.0, 21.0),
                (1.5, 21.0), (0.5, 18.5), (-1.5, 21.0), (-3.0, 21.0), (-5.5, 17.5), (-9.0, 13.0), (-9.5, 6.5)]
        tete = mf.Manifold.extrude(mf.CrossSection([prof]), 12.0).rotate((90, 0, 0)).translate((0, 6.0, t - 0.01))
        tete ^= mf.Manifold.cylinder(30, R_TETE, R_TETE, 96).translate((0, 0, t - 1))
        return tour_de(c + [(0, t)]) + tete
    raise KeyError(nom)

def maillage(m):
    me = m.to_mesh(); return tm.Trimesh(vertices=np.asarray(me.vert_properties)[:, :3], faces=np.asarray(me.tri_verts), process=True)

def verifier(nom, t):
    """Les règles de la pince, contrôlées sur le maillage lui-même."""
    h, pied, zc = PIECES[nom]; v = t.vertices; r = np.hypot(v[:, 0], v[:, 1])
    assert t.is_watertight, nom
    assert abs(t.bounds[0][2]) < 1e-6 and abs(t.bounds[1][2] - h) < 0.05, (nom, t.bounds)
    assert r.max() <= pied / 2 + 1e-6, (nom, 'dépasse le pied')
    haut = v[:, 2] > zc + H_COL / 2 + 1e-6
    assert r[haut].max() <= R_TETE + 1e-6, (nom, 'tête trop large', r[haut].max())
    col = (v[:, 2] > zc - H_COL / 2 + 0.01) & (v[:, 2] < zc + H_COL / 2 - 0.01)
    assert not col.any() or abs(r[col].max() - R_COL) < 0.05, (nom, 'col')
    # pentes vers le bas : normale des faces qui regardent vers le bas, hors première couche
    n = t.face_normals; zf = t.triangles_center[:, 2]
    dessous = (n[:, 2] < -math.cos(math.radians(45)) - 1e-3) & (zf > 0.3)
    surplomb = float(t.area_faces[dessous].sum())
    return {'hauteur': round(h, 1), 'pied': pied, 'col_milieu': zc, 'col_haut': zc + H_COL / 2,
            'tete_au_dessus_du_col': round(h - zc, 1), 'tete_rayon_max': round(float(r[haut].max()), 2),
            'surplomb_plus_de_45_mm2': round(surplomb, 1), 'volume_cm3': round(t.volume / 1000, 1)}

def apercu(maillages):
    """Vue de face, à plat (projection sur le plan X-Z, faces ombrées et peintes de l'arrière vers l'avant)."""
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection
    fig, ax = plt.subplots(figsize=(14, 5.5)); lum = np.array([-0.4, -0.8, 0.45]); lum /= np.linalg.norm(lum)
    for k, (nom, t) in enumerate(maillages.items()):
        tri = t.vertices[t.faces]; n = t.face_normals; vis = n[:, 1] < 0
        tri, n = tri[vis], n[vis]; ordre = np.argsort(-tri[:, :, 1].mean(axis=1))
        base = 0.97 if k % 2 == 0 else 0.80
        g = np.clip(0.35 + 0.65 * np.clip(n @ lum, 0, 1), 0, 1)[ordre] * base
        ax.add_collection(PolyCollection(tri[ordre][:, :, [0, 2]] + np.array([k * 50.0, 0]), facecolors=np.c_[g, g, g], edgecolors='none'))
        h, pied, z = PIECES[nom]
        ax.plot([k * 50 - 14, k * 50 + 14], [z, z], color='#d22', lw=2)
        ax.text(k * 50.0, -9, f'{nom}\n{h:.0f} mm · pied Ø {pied:.0f}', ha='center', va='top', fontsize=10)
    ax.set_xlim(-28, 280); ax.set_ylim(-22, 102); ax.set_aspect('equal'); ax.axis('off')
    ax.set_title("Jeu d'échecs « spécial Câlin » (prototype) — trait rouge = milieu du col Ø 14, où serre la pince ; têtes Ø 22 au plus", fontsize=11)
    fig.savefig(OUT / 'apercu_echecs.png', dpi=110, bbox_inches='tight'); plt.close(fig)

if __name__ == '__main__':
    rapport, mailles = {}, {}
    for nom in PIECES:
        t = maillage(piece(nom)); rapport[nom] = verifier(nom, t); mailles[nom] = t
        t.export(OUT / f'echecs_{nom}.stl')
        print(f"echecs_{nom}.stl : {rapport[nom]['hauteur']:.0f} mm, pied Ø {PIECES[nom][1]:.0f}, col à {PIECES[nom][2]:.1f} mm, "
              f"tête Ø {2 * rapport[nom]['tete_rayon_max']:.1f}, {rapport[nom]['volume_cm3']} cm³, "
              f"surplomb > 45° : {rapport[nom]['surplomb_plus_de_45_mm2']} mm²  → en imprimer {NOMBRE[nom]} par camp")
    (OUT / 'verification_echecs.json').write_text(json.dumps(rapport, indent=1, ensure_ascii=False), encoding='utf-8')
    apercu(mailles)
