"""Premier essai motorisé de la pince V5 (grande pince à engrenages du bras 2, servo n° 14), en sécurité.

La V5 n'a que 33° de course au servo (la V3 / V4 : 68°) : avec `test_pince.py` elle forcerait en bout de course.
Ce programme reprend `test_pince.py` tel quel (mêmes commandes, mêmes sécurités) avec les cotes de la V5 :
  - étalonnage : mâchoires réglées à la main à 68 mm au creux = milieu de la course (2048) ;
  - butées 1866–2230 (16° de chaque côté ; la course calculée est de 16,5°) : ≈ 24 mm fermée, ≈ 109 mm ouverte ;
  - fichier du sens à part (sens_pince_v5_<n°>.json) : rien de la pince du bras 1 n'est touché.
Le bras 1 doit être DÉBRANCHÉ de la carte. PROTOTYPE : essayé sur un servo simulé seulement."""
import math, sys
from pathlib import Path
import test_pince as P
from servos import degres

ID_V5 = 14
PHI_MILIEU, DEMI_COURSE = -1.5, 16.0                    # ° : milieu de la course (−18 à +15), demi-course gardée (0,5° de marge par bout)
BUTEES_V5 = (P.MILIEU - round(DEMI_COURSE * 4096 / 360), P.MILIEU + round(DEMI_COURSE * 4096 / 360))     # 1866–2230
AX, AY, XM_MIL, W0 = 40.0, 15.0, 117.0, 72.0            # pince/generer_pince_v5.py : axe de A, milieu des mâchoires, écart à φ = 0

def ecart_phi(phi):
    """Écart au creux des mâchoires (mm) pour l'angle φ des engrenages (φ = 0 : mâchoires parallèles, 72 mm)."""
    a = math.radians(phi)
    return 2 * (AY + (XM_MIL - AX) * math.sin(a) + (W0 / 2 - AY) * math.cos(a))
ECART_MILIEU = round(ecart_phi(PHI_MILIEU))             # 68 mm

def ecart_mm(position, ouvert):
    signe = 1 if ouvert > P.MILIEU else -1
    return ecart_phi(PHI_MILIEU + signe * degres(position - P.MILIEU))

def etalonner(bus, ident):
    bus.relacher(ident)
    print('\nÉtalonnage du milieu (pince V5). La force est coupée : ouvre ou ferme la pince à la main (ça résiste un peu).')
    print(f'Règle-la au pied à coulisse : {ECART_MILIEU} mm entre les deux mâchoires, au creux de l\'arrondi, au milieu de leur')
    print(f'longueur ({ECART_MILIEU - 4} mm si les tapis antidérapants de 2 mm sont collés). Les deux doigts sont symétriques.')
    if not input('Réglée ? Taper o puis Entrée (autre chose pour annuler) : ').strip().lower().startswith('o'):
        print('   étalonnage annulé'); return False
    pos = bus.etalonner_milieu(ident)
    if abs(pos - P.MILIEU) > 10:
        print(f'   ⚠️  le servo lit {pos} au lieu de {P.MILIEU} : étalonnage refusé par le servo ?'); return False
    print(f'   fait : cette position est maintenant le milieu ({pos}). Butées {BUTEES_V5[0]}–{BUTEES_V5[1]}.')
    return True

def installer(ident, reel=None):
    """Remplace dans test_pince les cotes de la V3 / V4 par celles de la V5 (pour cette exécution seulement).
    reel : vrai numéro du servo, pour le nom du fichier du sens, quand `ident` est un numéro traduit (bras2.py)."""
    P.BUTEES_PINCE, P.ID_PINCE = BUTEES_V5, ident
    P.SENS = Path(__file__).with_name(f'sens_pince_v5_{reel or ident}.json')
    P.ecart_mm, P.etalonner, P.version_pince = ecart_mm, etalonner, lambda: 5

if __name__ == '__main__':
    ident = ID_V5
    if '--id' in sys.argv: ident = int(sys.argv[sys.argv.index('--id') + 1])
    else: sys.argv += ['--id', str(ident)]
    installer(ident)
    print(f'Pince V5 (bras 2), servo n° {ident} : butées {BUTEES_V5[0]}–{BUTEES_V5[1]}, de ≈ {ecart_phi(PHI_MILIEU - DEMI_COURSE):.0f} à ≈ {ecart_phi(PHI_MILIEU + DEMI_COURSE):.0f} mm.')
    P.main()
