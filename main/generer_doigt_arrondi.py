"""Phalanges ARRONDIES (demande de Nicolas, 19/12/2026 : « plus ronde, rayon 5 mm », forme validée sur apercu_doigt_arrondi.png).
PROTOTYPE jamais imprimé. Ce sont les phalanges validées le 10/12/2026 (tranchée, gorge profonde) auxquelles on ENLÈVE de la
matière : arêtes longues au rayon de 5 mm, bout en dôme. Charnières, canaux, gorges, puits : identiques.
La base (doigt_base_serre_elastique, main_bloc_doigts) ne change pas.

Lancer : python generer_doigt_arrondi.py → sortie/doigt_phalange_{1,2,3}_arrondie.stl, sortie/verification_doigt_arrondi.json"""
import json, numpy as np
import generer_doigt as D, apercu_doigt_arrondi as A

def surplomb(m):
    """Aire (mm²) des faces tournées vers le plateau à plus de 45°, hors première couche, pièce couchée sur le flanc."""
    t = D.mesh(m.transform(R_IMPR)); n, c = t.face_normals, t.triangles_center
    return float(t.area_faces[(n[:, 2] < -0.72) & (c[:, 2] > 0.1)].sum())

R_IMPR = [[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, D.LARGEUR / 2]]      # couché sur le flanc, comme les phalanges actuelles
if __name__ == '__main__':
    r = {'rayon des arêtes (mm)': A.R_ARETE, 'phalanges': []}
    for k, (ph, avant_) in enumerate(zip(A.ARRONDIES, D.PHALANGES)):
        L = D.LONGUEURS[k]; nom = f'doigt_phalange_{k + 1}_arrondie'
        assert len(ph.decompose()) == 1, f'{nom} en plusieurs morceaux'
        assert (ph - avant_).volume() < 1e-6, f'{nom} : de la matière a été ajoutée'
        enleve = avant_ - ph                                           # rien d'enlevé autour des canaux, des gorges et du puits
        bande = D.box(-20, -1.9, -20, (L - D.R * 0.6 if k == 2 else L + 20), 1.9, 20)
        assert (enleve ^ bande).volume() < 1e-3, f'{nom} : l\'arrondi touche la bande des canaux'
        courses = []
        for piece in (avant_, ph):                                     # course de la charnière, avant et après
            amont = D.BASE if k == 0 else (D.PHALANGES if piece is avant_ else A.ARRONDIES)[k - 1].translate((-D.LONGUEURS[k - 1], 0, 0))
            libre = lambda a: (piece.rotate((0, a, 0)) ^ amont).volume() < 0.05
            courses.append((next((a + 1 for a in range(5, -41, -1) if not libre(a)), -40), next((a - 1 for a in range(5, 131) if not libre(a)), 130)))
        assert courses[0] == courses[1], f'{nom} : course changée {courses}'
        s0, s1 = surplomb(avant_), surplomb(ph)
        assert s1 <= s0 + 1.0, f'{nom} : {s1 - s0:.1f} mm² de surplomb en plus'
        D.mesh(ph.transform(R_IMPR)).export(D.OUT / (nom + '.stl'))
        r['phalanges'].append({'fichier': nom + '.stl', 'volume (cm3)': [round(avant_.volume() / 1000, 2), '→', round(ph.volume() / 1000, 2)],
                               'course (°)': list(courses[1]), 'surplomb à plus de 45° (mm2)': [round(s0, 1), '→', round(s1, 1)]})
    json.dump(r, open(D.OUT / 'verification_doigt_arrondi.json', 'w'), ensure_ascii=False, indent=1)
    print(json.dumps(r, ensure_ascii=False, indent=1))
