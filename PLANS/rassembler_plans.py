"""Copie tous les plans de montage du robot dans ce dossier, numérotés dans l'ordre du montage d'un bras.
Lancer après avoir refait un plan : python PLANS/rassembler_plans.py
Les originaux restent dans chaque dossier (`sortie/`) : ce sont eux que les programmes refont."""
import shutil
from pathlib import Path
RACINE = Path(__file__).resolve().parent.parent
PLANS = [
    ('socle/sortie/plan_montage_socle.pdf',               '01_bras_socle.pdf'),
    ('epaule/sortie/plan_montage_epaule.pdf',             '02a_bras1_epaule_STS3215.pdf'),
    ('epaule/sortie/plan_montage_epaule_3095.pdf',        '02b_bras2_epaule_STS3095.pdf'),
    ('epaule/sortie/plan_montage_coude_bras2.pdf',        '03_bras2_coude.pdf'),
    ('poignet/sortie/plan_montage_flexion.pdf',           '04_poignet_flexion.pdf'),
    ('poignet/sortie/plan_montage_poignet.pdf',           '05_poignet_rotation.pdf'),
    ('pince/sortie/plan_montage_pince_v4.pdf',            '06a_pince_V4_bras1_machoire_fixe.pdf'),
    ('pince/sortie/plan_montage_pince_v5.pdf',            '06b_pince_V5_bras2_engrenages.pdf'),
    ('main/sortie/plan_montage_phalanges.pdf',            '07a_main_phalanges.pdf'),
    ('main/sortie/plan_montage_doigt.pdf',                '07b_main_banc_du_doigt.pdf'),
    ('main/sortie/plan_montage_essai_paume.pdf',          '07c_main_paume_essai_un_doigt.pdf'),
    ('main/sortie/plan_montage_main.pdf',                 '07d_main_complete_4_doigts.pdf'),
    ('cou/sortie/plan_montage_cou.pdf',                   '08_cou.pdf'),
    ('pince/sortie/plan_montage.pdf',                     'ancien_pince_V3.pdf'),
    ('pince/sortie/plan_montage_pince_echecs.pdf',        'ancien_pince_echecs_non_retenue.pdf'),
    ('camera/sortie/marqueurs_table.pdf',                 'a_imprimer_marqueurs_de_la_table.pdf'),
]
for src, dst in PLANS:
    s = RACINE / src
    if s.exists(): shutil.copy2(s, Path(__file__).parent / dst); print('ok  ', dst)
    else: print('MANQUE', src)
