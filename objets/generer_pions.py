"""Pions carrés de Nicolas pour le morpion contre Câlin : 36 × 36 mm, 40 mm de haut (demande de Nicolas, 30/11/2026).
Lancer : python generer_pions.py → sortie/pion_carre_36x40.stl

Pourquoi ces cotes :
  - 40 mm de HAUT, comme les pions ronds de Câlin (Ø 28 × 40) : la caméra place une pièce en supposant cette hauteur, et le bras
    passe plus facilement au-dessus de pièces basses que des objets d'essai de 60 mm ;
  - 36 mm de CÔTÉ : nettement plus large que les ronds de Câlin (28), et il reste 34 mm de vide entre deux pièces voisines
    dans des cases de 70 mm.
Dans mes_reglages.txt, mettre HAUTEUR_ADVERSE=40 quand on joue avec ces pions. Il en faut 5 pour une partie.
Objet libre : aucune pièce du robot n'est concernée, rien à mesurer avant."""
from pathlib import Path
import manifold3d as mf, numpy as np, trimesh as tm

OUT = Path(__file__).parent / 'sortie'; OUT.mkdir(exist_ok=True)
COTE, H, CHANFREIN = 36.0, 40.0, 1.0

def pion():
    """Un carré monté sur 40 mm, avec un petit chanfrein en bas (première couche) et en haut : enveloppe de quatre anneaux."""
    c = COTE / 2; grand = [(-c, -c), (c, -c), (c, c), (-c, c)]; p = c - CHANFREIN; petit = [(-p, -p), (p, -p), (p, p), (-p, p)]
    return mf.Manifold.hull_points([(x, y, z) for anneau, z in ((petit, 0.0), (grand, CHANFREIN), (grand, H - CHANFREIN), (petit, H)) for x, y in anneau])

if __name__ == '__main__':
    m = pion(); me = m.to_mesh(); t = tm.Trimesh(vertices=np.asarray(me.vert_properties)[:, :3], faces=np.asarray(me.tri_verts), process=True)
    bb = t.bounds; assert t.is_watertight and abs(bb[0][2]) < 1e-6
    assert np.allclose(bb[1] - bb[0], (COTE, COTE, H), atol=1e-6), bb
    t.export(OUT / 'pion_carre_36x40.stl')
    print(f'pion_carre_36x40.stl : {COTE:.0f} × {COTE:.0f} × {H:.0f} mm, {m.volume() / 1000:.1f} cm³ plein '
          f'(≈ {m.volume() * 1.25e-3 * 0.25:.0f} g à 15 % de remplissage). En imprimer 5.')
