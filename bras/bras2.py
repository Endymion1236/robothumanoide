"""BRAS 2 : lance les programmes du bras 1 (pilotage au clavier, fenêtre de commande, protocole d'essai, contrôle des butées)
sur le deuxième bras, sans les réécrire.

Principe : les programmes continuent de parler aux numéros du bras 1 (socle 1, épaule 2, coude 3, pince 4, rotation 5,
flexion 6) ; ici chaque numéro est TRADUIT en lui ajoutant 10 (11 à 16) juste avant de partir sur le câble. Les servos du
bras 1 (1 à 6) ne reçoivent donc jamais rien. À l'écran, les numéros affichés sont ceux du bras 1 : ajouter 10.
Ce qui change en plus pour le bras 2 :
  - épaule STS3095 (trois fois plus forte) : sa force est plafonnée à 40 %, quoi que demande le programme ;
  - pince V5 à engrenages : butées, étalonnage et largeur de test_pince_v5.py ;
  - fichiers d'étalonnage du bras 2 (sens_epaule_12, sens_flexion_16, poignet_etalonne_15, sens_pince_v5_14, sens_coude_13) ;
  - axe de l'épaule à 199 mm de la table (socle vissé sur la planche de 20 mm) ; pince tournée : 70 mm sous son axe.
Lancer : piloter_bras2.bat (une première fois : il apprend le sens du coude), controle_bras2.bat, protocole_bras2.bat.
UN SEUL BRAS SOUS TENSION À LA FOIS : rien n'empêche encore les deux bras de se toucher.
PROTOTYPE : essayé sur des servos simulés seulement."""
import sys
from pathlib import Path
import servos

DECALAGE = 10                       # numéro du bras 2 = numéro du bras 1 + 10
FORCE_EPAULE = 40                   # % : plafond de force du STS3095 de l'épaule (réglage des essais du 04/12/2026)
HAUTEUR = 199.0                     # mm : axe de l'épaule au-dessus de la table (179 + planche de 20)
SOUS_PINCE_TOURNEE = 70.0           # mm : la V5 ouverte fait 136 mm de large ; tournée d'un quart de tour, elle descend à 68 mm sous son axe
SANS_NUMERO = ('getTxRxResult', 'getRxPacketError', 'scs_tohost', 'scs_toscs')      # appels qui ne visent aucun servo

class Traducteur:
    """Se glisse entre servos.Bus et le câble : ajoute DECALAGE au numéro de servo de chaque demande."""
    def __init__(self, paquets): self._p = paquets
    def __getattr__(self, nom):
        f = getattr(self._p, nom)
        if nom in SANS_NUMERO or not callable(f): return f
        return lambda ident, *a, **k: f(ident + DECALAGE, *a, **k)

class BusBras2(servos.Bus):
    def __init__(self, *a, **k):
        super().__init__(*a, **k); self.p = Traducteur(self.p)
    def limiter_force(self, ident, pourcent):
        super().limiter_force(ident, min(pourcent, FORCE_EPAULE) if ident == 2 else pourcent)

def installer():
    """À appeler AVANT d'importer les programmes du bras : ils prennent alors le bus traduit et les réglages du bras 2."""
    servos.Bus = BusBras2
    import test_epaule as E, test_pince as P, piloter_bras as B, test_flexion as TF, test_pince_v5 as V
    ici = Path(__file__)
    E.SENS = ici.with_name(f'sens_epaule_{2 + DECALAGE}.json'); E.FORCE = FORCE_EPAULE
    TF.SENS = ici.with_name(f'sens_flexion_{6 + DECALAGE}.json')
    B.SENS_COUDE = ici.with_name(f'sens_coude_{3 + DECALAGE}.json'); B.ID_COUDE = 3
    B.FICHIER_POIGNET = ici.with_name(f'poignet_etalonne_{5 + DECALAGE}.json')
    B.HAUTEUR_SOCLE, B.SOUS_PINCE_POIGNET, B.Bus = HAUTEUR, SOUS_PINCE_TOURNEE, BusBras2
    V.installer(4, reel=4 + DECALAGE)
    return B

AIDE = {'tester_epaule': 'tester_epaule_bras2', 'tester_coude': 'tester_coude_bras2', 'tester_pince': 'tester_pince_bras2', 'tester_socle': 'tester_socle_bras2',
        'tester_flexion': 'tester_flexion_bras2', 'tester_poignet': 'tester_poignet_bras2', 'piloter_bras': 'piloter_bras2', 'controle_bras': 'controle_bras2'}
def pour_bras2(texte):
    """Dans un message d'erreur écrit pour le bras 1, remplace le nom des lanceurs par ceux du bras 2."""
    for a, b in AIDE.items(): texte = texte.replace(a + '.bat', b + '.bat')
    return texte + '\n(BRAS 2 : les numéros de servo cités sont ceux du bras 1, ajoute 10.)'

def main():
    quoi = sys.argv[1] if len(sys.argv) > 1 else ''
    if quoi not in ('piloter', 'controle', 'protocole', 'butees'):
        sys.exit('Usage : bras2.py piloter | controle | protocole | butees   (voir les lanceurs *_bras2.bat)')
    del sys.argv[1]
    B = installer()
    print(f'=== BRAS 2 === servos {1 + DECALAGE} à {6 + DECALAGE} (affichés 1 à 6 : ajouter {DECALAGE}) · épaule plafonnée à {FORCE_EPAULE} % · pince V5 · épaule à {HAUTEUR:.0f} mm de la table')
    print('Le bras 1 doit être HORS TENSION : rien n\'empêche encore les deux bras de se toucher.\n')
    try:
        if quoi == 'piloter': B.main()
        elif quoi == 'butees':
            import verifier_butees; verifier_butees.main()
        elif quoi == 'protocole':
            import protocole_bras; return protocole_bras.main()
        else:
            import controle_bras as C
            C.TITRE = 'BRAS 2 de Câlin — commande (servos 11 à 16)'
            try: ctrl = C.Controleur()
            except servos.ErreurServo as err:
                try:
                    import tkinter as tk; from tkinter import messagebox
                    r = tk.Tk(); r.withdraw(); messagebox.showerror('Bras 2 de Câlin', pour_bras2(str(err)))
                except Exception: pass
                raise
            C.fenetre(ctrl)
    except SystemExit as err:
        if isinstance(err.code, str): sys.exit(pour_bras2(err.code))
        raise
    except servos.ErreurServo as err: sys.exit(pour_bras2(str(err)))

if __name__ == '__main__':
    sys.exit(main())
