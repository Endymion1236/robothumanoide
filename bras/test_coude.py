"""Premier essai motorisé du coude, pas à pas et en sécurité.

1. Trouve la carte et le servo, affiche son état (position, butées, tension, température).
2. Si ses butées ne sont pas réglées, propose de les régler (908 et 3188 = ± 100° autour du milieu)
   et REFUSE tout mouvement tant que ce n'est pas fait.
3. Menu : centre, ± 30°, ± 90°, libre, infos, e = étalonner le milieu (avant-bras aligné à la main). Chaque mouvement est lent et surveillé.
En quittant, la force est coupée (le coude devient libre)."""
import argparse, sys
from servos import numero_coude
from servos import Bus, ErreurServo, degres, pas

MILIEU = 2048
ID_COUDE = 1                   # passera à 3 quand le bras complet sera assemblé
BUTEES_COUDE = (908, 3188)     # ± 100° : la fourche touche les colonnes du bras V1 à ± 109° (--course change cette valeur)
ALIGNE = ''

def afficher_etat(e):
    print(f"   position {e['position']} ({degres(e['position'] - MILIEU):+.0f}°) · butées {e['butee_min']}–{e['butee_max']}"
          f" · {e['tension']:.1f} V · {e['temperature']} °C · charge {e['charge']:+.0f} % · {e['courant_mA']} mA"
          f" · force {'oui' if e['force'] else 'non'}")

def etalonner(bus, i):
    """Le palonnier se monte par crans : servo à 2048, l'avant-bras n'est pas forcément dans l'axe du haut du bras (bras 2,
    04/12/2026 : avant-bras plié d'environ 50° à 2048, il butait d'un côté). On l'aligne à la main, le servo prend cette
    position comme milieu, et les butées se retrouvent à ± 100° de l'axe."""
    bus.relacher(i)
    print(f'\nÉtalonnage. La force est coupée : mets À LA MAIN {ALIGNE}, et tiens.')
    if not input('C\'est aligné ? Taper o puis Entrée (autre chose pour annuler) : ').strip().lower().startswith('o'):
        print('   annulé, rien n\'a changé'); return False
    pos = bus.etalonner_milieu(i)
    if abs(pos - MILIEU) > 10: print(f'   ⚠️  le servo lit {pos} au lieu de {MILIEU} : rien d\'autre n\'a été changé'); return False
    bus.regler_butees(i, *BUTEES_COUDE)
    print(f'   fait : cette position est le milieu ({MILIEU}), butées {BUTEES_COUDE[0]}–{BUTEES_COUDE[1]} = {degres(BUTEES_COUDE[1] - MILIEU):.0f}° de chaque côté.')
    return True

def main():
    ap = argparse.ArgumentParser(description='Essai du coude')
    ap.add_argument('--port', help='port COM (trouvé tout seul sinon)')
    ap.add_argument('--id', type=int, help='numéro du servo (cherché tout seul sinon)')
    ap.add_argument('--course', type=float, default=100.0, help='butées à ± tant de degrés du milieu (100 pour le coude, 35 pour le cou)')
    ap.add_argument('--aligne', default="l'avant-bras bien DANS L'AXE du haut du bras (les deux pièces en ligne droite, comme un bras tendu)",
                    help='ce qu\'il faut aligner à la main pour la commande e')
    a = ap.parse_args()
    global BUTEES_COUDE, ALIGNE
    if not 10 <= a.course <= 100: sys.exit('--course : entre 10 et 100 degrés')
    if a.course != 100: BUTEES_COUDE = (MILIEU - pas(a.course), MILIEU + pas(a.course))
    ALIGNE = a.aligne
    petit, grand = (30, 90) if a.course >= 100 else (round(a.course * 0.4), round(a.course * 0.85))
    try:
        bus = Bus(a.port)
    except ErreurServo as e:
        sys.exit(str(e))
    try:
        ident = a.id
        if ident is None:
            trouves = bus.chercher()
            print('Servos trouvés :', trouves or 'aucun')
            if len(trouves) == 1:
                ident = trouves[0]
            elif numero_coude(trouves) in trouves:
                ident = numero_coude(trouves)                      # coude + pince sur le même câble : on prend le coude
                print(f'Plusieurs servos : je pilote le coude, n° {ident}.')
            else:
                sys.exit(f'Servo du coude (n° {ID_COUDE}) introuvable : brancher le coude seul, ou préciser --id N.')
        e = bus.etat(ident); print(f'Servo n° {ident} :'); afficher_etat(e)
        if not bus.butees_reglees(e) or (e['butee_min'], e['butee_max']) != BUTEES_COUDE:
            print(f"\nLes butées du servo sont {e['butee_min']}–{e['butee_max']}. Ici, il faut {BUTEES_COUDE[0]}–{BUTEES_COUDE[1]}.")
            if input('Les régler maintenant ? (o/n) ').strip().lower().startswith('o'):
                bus.regler_butees(ident, *BUTEES_COUDE); e = bus.etat(ident); afficher_etat(e)
        if not bus.butees_reglees(e):
            sys.exit('Butées non réglées : aucun mouvement possible. Arrêt.')
        if not e['butee_min'] <= e['position'] <= e['butee_max']:
            print('\n⚠️  Le coude est HORS de ses butées. Couper le 12 V, le ramener à la main vers le milieu, relancer.')
            sys.exit()
        menu = {'c': ('centre', MILIEU), 'g': (f'{petit}° d\'un côté', MILIEU + pas(petit)),
                'd': (f'{petit}° de l\'autre côté', MILIEU - pas(petit)), 'G': (f'{grand}° d\'un côté', MILIEU + pas(grand)),
                'D': (f'{grand}° de l\'autre côté', MILIEU - pas(grand))}
        print('\nCommandes :', ' · '.join(f'{k} = {v[0]}' for k, v in menu.items()), '· l = libre · i = infos · e = étalonner le milieu · q = quitter')
        print('Plusieurs commandes d\'un coup : séparées par des espaces, par exemple « c g d c » (« et » est ignoré).')
        quitter = False
        while not quitter:
            mots = [m for m in input('> ').replace(',', ' ').split() if m.lower() != 'et']
            if not mots:
                continue
            inconnus = [m for m in mots if m not in menu and m not in ('q', 'l', 'i', 'e')]
            if inconnus:
                print('   commande inconnue :', ' '.join(inconnus), '(rien n\'a bougé)'); continue
            for choix in mots:
                if choix == 'q':
                    quitter = True; break
                if choix == 'l':
                    bus.relacher(ident); print('   force coupée : le coude est libre'); continue
                if choix == 'e':
                    etalonner(bus, ident); afficher_etat(bus.etat(ident)); continue
                if choix == 'i':
                    afficher_etat(bus.etat(ident)); continue
                nom, cible = menu[choix]
                print(f'   vers {nom} (position {cible})...')
                try:
                    bus.tenir(ident)
                    print('  ', bus.aller(ident, cible))
                except ErreurServo as err:
                    print('   refusé :', err, '— la suite de la série est annulée')
                    afficher_etat(bus.etat(ident)); break
                afficher_etat(bus.etat(ident))
    except KeyboardInterrupt:
        pass
    except ErreurServo as e:
        print('Problème :', e)
    finally:
        try:
            bus.relacher(ident); print('Force coupée. Au revoir.')
        except Exception:
            pass
        bus.fermer()

if __name__ == '__main__':
    main()
