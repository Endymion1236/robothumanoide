"""Câlin joue au morpion contre Nicolas : la caméra lit le plateau, un petit programme choisit le coup (morpion.py), le bras
prend un de ses pions dans sa réserve et le pose dans la case. Essayé sur des servos simulés seulement.

Lancer : jouer_morpion.bat (FD et la fenêtre de contrôle fermés, 12 V, USB et caméra branchés ; camera\\regler_table.bat déjà fait).

Le matériel : 5 PETITS ronds (objets/objet_rond_petit.stl, Ø 28) pour Câlin, 5 GROS pions pour Nicolas (objet_carre.stl ou
objet_rond_grand.stl). Pas de plateau en papier (sur du papier blanc, la caméra verrait mal les pions gris) : la grille se
marque avec 4 bandes de ruban de masquage, en suivant les traits bleus que le programme dessine à l'écran.

Déroulement :
  1. bras au repos, table VIDE (rubans posés, aucun pion) : F, la photo du fond ;
  2. pose un petit rond de Câlin sur chacun des deux RONDS BLEUS dessinés à l'écran (sa réserve, de part et d'autre du plateau) ;
     tu en remets un quand il en a pris un : il lui en faut toujours au moins un ;
  3. N = nouvelle partie, tu commences (C = Câlin commence). Tu poses un gros pion dans une case et tu retires ta main :
     Câlin voit ton coup tout seul (J pour le forcer à regarder), joue le sien, et ainsi de suite.
Touches : F fond | N nouvelle partie | C Câlin commence | J j'ai joué | 1 2 3 = niveau facile, normal, imbattable | R repos |
ESPACE = ARRÊT (le bras reste tenu) | Q quitter."""
import argparse, math, sys, threading, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'camera'))
import cv2, numpy as np
import table as T, voir_table as V, objets as O
import voix_morpion as VM
import trier as TR, morpion as M, correction as C, geometrie as G, obstacles as OB, aller_point as A, consigne_vocale as CV
from servos import ErreurServo
from viser_camera import sans_accents, FLECHES

NIVEAUX = {'1': 'facile', '2': 'normal', '3': 'imbattable'}
# Les 4 ronds bleus : (angle depuis le socle, distance préférée). Deux à droite, deux à gauche. Avant le 29/11/2026 ils étaient à 32° et
# 46°, à 9 cm l'un de l'autre : deux pions posés un peu de travers se retrouvaient à 6 cm et la pince ouverte, en allant chercher
# l'un, aurait touché l'autre (partie de Nicolas : « trop entourée » alors que la case était libre). À 28° et 46° ils sont à
# 11,5 cm : chacun reste prenable même si l'autre est posé 15 mm de travers, colonne voisine du plateau pleine (calcul).
RESERVE = ((28.0, 370), (46.0, 360), (-28.0, 370), (-46.0, 360))
LARGEUR_PION = 28.0                           # diamètre des pions de Câlin
OUV_LARGE = 85.0                              # ouverture préférée pour prendre un pion (comme au tri) quand aucun voisin ne gêne
OUV_PION = 68.0                               # ouverture de la pince pour prendre un pion de Ø 28 (40 mm de marge)
PRES_DU_TRANSIT = 60.0                        # mm : le pion déplacé est celui vu à moins de ça du point de transit
LIBRE_AU_TRANSIT = 90.0                       # mm : rien d'autre à moins de ça du point de transit (pince ouverte)
FLECHE = 25.0                                 # mm : ce dont le bras allongé passe plus bas que par le calcul (il fléchit) ; marge ajoutée au-dessus des pièces à la pose
LEVE_HAUT = 15.0                              # mm : pion lâché d'autant plus haut quand la pince passerait trop bas au-dessus d'une pièce
AIDE = 'F = fond (table VIDE) | N = nouvelle partie | C = Calin commence | J = j ai joue | A = apprendre la visee (1 pion seul) | 1 2 3 = niveau | R repos | ESPACE = ARRET | Q quitter'

class Joueur(VM.Bavard, TR.Trieur):
    def __init__(self, pointeur, reglage, hauteur=O.HAUTEUR_OBJETS, attendre=False, niveau='normal'):
        super().__init__(pointeur, reglage, hauteur, attendre)
        self.bacs = {}                                   # pas de bac ici : on ne filtre aucune zone de la table
        self.grille, self.en_jeu, self.tour, self.niveau = [M.VIDE] * 9, False, None, niveau
        self.stable, self.depuis, self.averti = None, 0.0, None
        self.init_voix()

    # ---- ce que la caméra voit ----
    def voir(self, image):
        self.image = image.copy()
        centres, contours = TR.Poste.voir(self, image)
        if self.fond is not None and self.vus and self.h is not None and self.au_repos and self.fond.shape == image.shape:
            self.camera_bougee()
            self.objets = [o for o in O.trouver(image, self.fond, self.h, self.reglage, self.hauteur, h_fond=getattr(self, "h_fond", None)) if math.hypot(o['X'], o['Y']) >= TR.PRES_DU_SOCLE]
            if self.demande.is_set(): self.demande.clear(); self.reponse.set()
        return centres, contours

    def parler_et_dire(self, texte):
        self.dire(f'Câlin : {texte}'); self.parler(texte)

    # ---- la partie ----
    def nouvelle_partie(self, calin_commence):
        if self.occupe: self.dire('Le bras est occupé : attends, ou ESPACE.'); return
        if self.fond is None: self.dire('Il faut d\'abord la photo du fond : table VIDE (sans pion), bras au repos, touche F.'); return
        g, reserve = M.lire_plateau(self.objets, spots=self.spots(), zones=self.zones())
        if any(g): self.dire('Il reste des pions sur le plateau : vide les 9 cases, puis N.'); return
        if not reserve: self.dire('Il me faut au moins un pion dans mon rectangle bleu (ma réserve) : je ne prends que ceux-là, les autres sont trop loin pour ma pince.'); return
        self.grille, self.en_jeu, self.stable, self.averti = [M.VIDE] * 9, True, None, None; self.coup_prevu = None
        M.VIRTUELS.clear(); self.debut_tour, self.hesite_dit = time.time(), False
        self.dire(f'Nouvelle partie, niveau {self.niveau}.')
        if calin_commence: self.parler_et_dire(M.phrase('debut_calin')); self.tour = M.CALIN; self.lancer_coup()
        else: self.parler_et_dire(M.phrase('debut_nicolas')); self.tour = M.NICOLAS

    def obstacles(self, objets, sauf=None):
        """Comme au tri, mais les pièces de NICOLAS sont plus hautes que mes pions : le bras doit passer au-dessus d'elles, pas
        au-dessus d'un pion de 40 mm (Nicolas, 30/11/2026 : « il ne prend pas en compte que mes pièces sont plus hautes »)."""
        obs = super().obstacles(objets, sauf); haut = max(self.hauteur, getattr(self, 'hauteur_adverse', O.HAUTEUR_OBJETS)); i = 0
        for o in objets:
            if o is sauf: continue
            if not M.est_petit(o): obs[i]['hauteur'] = haut
            i += 1
        # Une case jouée dont la pièce n'est plus vue seule (collée à sa voisine, elle forme un « trop gros » que la caméra écarte)
        # reste un obstacle : le bras ne doit pas passer dedans parce que la caméra ne la compte plus.
        for k in range(9):
            if not self.grille[k] or k in M.VIRTUELS: continue                 # coup dit à la voix : il n'y a pas de pièce à éviter
            x, y = C.corriger(*M.centre_case(k), self.corrections)
            if all(math.hypot(o['X'] - x, o['Y'] - y) > 30 for o in obs):
                obs.append({'X': x, 'Y': y, 'rayon': 26.0 if self.grille[k] == M.NICOLAS else 16.0, 'hauteur': haut if self.grille[k] == M.NICOLAS else self.hauteur, 'nom': f'case {M.nom_case(k)}'})
        return obs

    def surveiller(self, forcer=False):
        """Appelé à chaque image : quand c'est à Nicolas, on attend que le plateau ne bouge plus (1,2 s) puis on cherche son coup."""
        self.vie_vocale()                                                     # ordres entendus au micro, petite taquinerie si le joueur hésite
        if not self.en_jeu or self.tour != M.NICOLAS or self.occupe or not self.au_repos or not self.vus: return
        vu, _ = M.lire_plateau(self.objets, connue=self.grille)
        gene = self.taches_genantes(vu)
        if vu != self.stable: self.stable, self.depuis = vu, time.time(); return
        if not forcer and time.time() - self.depuis < 1.2: return
        # Une main ou une ombre SUR LE PLATEAU : on attend. Ailleurs sur la table (un pion couché près de la réserve, une tache de
        # soleil), ça ne doit pas empêcher de lire le coup : la partie restait bloquée sans rien dire (Nicolas, 28/11/2026).
        if gene:
            if time.time() - self.depuis > 4 and self.averti != 'ombre':
                self.averti = 'ombre'; self.dire('Quelque chose de grand couvre le plateau (main, ombre, objet trop gros pour un pion) : je ne lis pas ton coup. Dégage le plateau.')
            return
        case, souci = M.coup_de_nicolas(self.grille, vu)
        if souci:
            if souci != self.averti: self.averti = souci; self.parler_et_dire(M.phrase('triche', raison=souci))
            return
        if self.averti:
            # Le souci est réglé. Ne PAS dire « à toi de jouer » : le plus souvent c'était la main du joueur, qui vient justement de
            # poser son pion (Nicolas, 18/12/2026 : « il me dit de jouer alors que j'ai déjà joué »). On lit le coup tout de suite.
            etait, self.averti = self.averti, None
            if etait == 'ombre': self.dire('Plateau dégagé : je lis ton coup.')
            elif case is None: self.parler_et_dire('C\'est bon, merci !')
        if case is None:
            if forcer: self.dire('Je ne vois pas de nouveau pion dans une case (à moins de 3 cm de son centre).')
            return
        self.coup_du_joueur(case)

    def coup_du_joueur(self, case, comment=''):
        """Le joueur a joué en `case` (pion vu par la caméra, ou coup dit à la voix) : Câlin réagit, puis joue."""
        avant = self.grille[:]
        self.grille[case] = M.NICOLAS; self.dire(f'Tu as joué en case {M.nom_case(case)}{" (" + comment + ")" if comment else ""}.   {M.dessin(self.grille)}')
        if self.fin_de_partie(): return
        mot = self.reaction_au_coup(avant, case)
        if mot: self.parler_et_dire(mot)
        self.tour = M.CALIN; self.lancer_coup()

    def taches_genantes(self, vu):
        """Les « choses trop grosses pour un pion » qui couvrent le plateau et empêchent de lire le coup de Nicolas. Exception : deux
        pièces DÉJÀ JOUÉES qui se touchent sont vues comme un seul gros objet ; cette tache-là ne gêne pas, et les cases qu'elle
        couvre gardent leurs pions dans `vu` (modifié sur place). Sans cela la partie restait bloquée jusqu'à ce qu'on écarte
        les pièces, sans que rien ne le dise (Nicolas, 30/11/2026 : « il était déjà bloqué, il ne fonctionnait plus »)."""
        d = 1.5 * M.CASE + 40; gene = []
        for l in (getattr(O.trouver, 'lumiere', None) or []):
            if not (abs(l[0] - M.CENTRE[0]) < d and abs(l[1] - M.CENTRE[1]) < d): continue
            couvertes = [k for k in range(9) if math.hypot(l[0] - M.centre_case(k)[0], l[1] - M.centre_case(k)[1]) <= l[2] / 2 + 15]
            if couvertes and all(self.grille[k] for k in couvertes):
                for k in couvertes: vu[k] = vu[k] or self.grille[k]
            else: gene.append(l)
        return gene

    def fin_de_partie(self):
        w = M.gagnant(self.grille)
        if not w: return False
        self.en_jeu = False
        self.parler_et_dire((M.phrase('nul') if w == 'nul' else M.phrase('perdu') if w == M.NICOLAS else M.phrase('gagne_calin')) + self.bilan(w))
        self.dire('Partie finie. Vide le plateau, remets mes pions dans ma réserve, puis N.')
        return True

    def lancer_coup(self):
        def geste():
            try: self.jouer_un_coup()
            except G.HorsDePortee as err:
                # Un calcul de geste hors de portée ne doit jamais arrêter la partie : Câlin demande de l'aide pour ce coup.
                self.dire(f'   Je ne peux pas faire ce geste ({err}).'); case = getattr(self, 'coup_prevu', None)
                if case is not None: self.parler_et_dire(M.phrase('aide', c=M.nom_case(case))); self.dire('Quand c\'est fait, appuie sur J.')
            finally: self.au_repos = True
        self._lancer('Câlin joue', geste)

    def jouer_un_coup(self):
        p, c = self.p, self.p.c; h = c.hauteur
        case = getattr(self, 'coup_prevu', None)
        if case is not None and self.grille[case]: case = None
        if case is None:                                                       # nouveau coup : on le choisit et on l'annonce une seule fois
            case = self.coup_prevu = M.choisir_coup(self.grille, self.niveau)
            bloque = any(M.gagnant(self.grille[:k] + [M.NICOLAS] + self.grille[k + 1:]) == M.NICOLAS for k in [case])
            gagne = M.gagnant(self.grille[:case] + [M.CALIN] + self.grille[case + 1:]) == M.CALIN
            self.parler_et_dire(M.phrase('gagne' if gagne else 'bloque' if bloque else 'coup', c=M.nom_case(case)))
        cible = M.centre_case(case); essais = 0; deplace = None
        while essais < 2:
            p.repos(); self.redresser(); objets = self.regarder()
            # Nicolas a posé le pion pour moi (je le lui avais demandé) : le coup est joué.
            if M.lire_plateau(objets, connue=self.grille)[0][case]:
                self.parler_et_dire(M.phrase('merci_aide', c=M.nom_case(case))); return self.apres_mon_coup(case)
            _, reserve = M.lire_plateau(objets, spots=self.spots(), zones=self.zones())
            if deplace:                                                          # je viens de déplacer mon pion : c'est lui que je reprends
                pres = sorted((math.hypot(o['X'] - deplace[0], o['Y'] - deplace[1]), id(o), o) for o in objets)
                if pres and pres[0][0] <= PRES_DU_TRANSIT: reserve = [pres[0][2]]
            plan = self.plan_du_coup(reserve, objets, cible)
            if plan is None and deplace is None and reserve:
                # Remède de fond demandé par Nicolas (18/12/2026, coup GAGNANT refusé en case 7 : « les inclinaisons de prise et de
                # pose ne se rejoignent pas ») : le pion est d'abord posé plus près ou plus loin, là où la pince le reprendra avec
                # l'inclinaison que demande la case.
                garde = (self.blocage, self.pourquoi); rp = self.plan_de_reprise(reserve, objets, cible); self.blocage, self.pourquoi = garde
                if rp:
                    self.dire(f'   Je déplace d\'abord mon pion en X {rp[3][0]:+.0f}, Y {rp[3][1]:+.0f} pour le reprendre sous un autre angle.')
                    if self.deplacer_pion(rp, objets): deplace = rp[3]
                    else: essais += 1
                    continue
            if plan is None:
                # Pas de pion sur un rond bleu, ou la case est entourée de pièces que la pince toucherait (plateau presque
                # plein, gros objets : partie de Nicolas du 28/11/2026, « il me dit qu'il n'a plus de pion » alors qu'il en
                # restait deux). Dans ce cas Câlin demande de l'aide au lieu de prétendre que sa réserve est vide.
                self.dire('   ' + self.raison_du_refus(case, reserve))
                self.parler_et_dire(M.phrase('aide_loin' if self.blocage == 'loin' else 'plus_de_pion' if not reserve else 'aide_prise' if self.blocage == 'prise' else 'aide', c=M.nom_case(case)))
                self.dire('Quand c\'est fait, appuie sur J.'); return
            o, visee, ip, q, iq, leve, ouv = plan
            pr = p.preparer(*visee, ip)
            if not pr: raise ErreurServo('prise impossible')
            self.au_repos = False
            self.ouvrir_a(ouv); p.aller(*pr); self.etape(p.prise is pr[0], 'l\'approche'); self.etape(p.descendre(), 'la descente')
            if self.hauteur < TR.OBJET_BAS: p.descendre_au_contact(*visee)        # pion bas : les mâchoires descendent jusqu'à sentir la table
            tenu, largeur = self.serrer(); self.etape(p.monter(), 'la remontée')
            if tenu: break
            self.ouvrir_a(OUV_PION); self.dire('   Prise ratée : je recommence avec un autre regard.'); essais += 1
        else:
            p.repos(); raise ErreurServo('je n\'arrive pas à prendre mon pion : refais l\'apprentissage de la visée (touche A de trier), puis J.')
        self.tenu = (ip, G.hauteur_prise(ip), self.hauteur, max(largeur, 20.0) / 2 + 2)
        pose = p.preparer(*q, iq, leve)
        if not pose: raise ErreurServo('pose impossible (pion en main : le bras reste tenu)')
        p.aller(*pose); self.etape(p.prise is pose[0], 'le transport'); self.etape(p.descendre(), 'la pose')
        # Lâcher : pince ouverte le plus large possible sans toucher les pions voisins (à 10 mm de chaque côté, une mâchoire
        # accrochait le pion en remontant et le couchait : Nicolas, 27/11/2026).
        larg = max(largeur, 20.0)
        self.lacher_doucement(larg, self.marge_de_lacher(pose[0]['socle'], pose[0], self.obstacles(objets, o), larg), appuyer=not leve); self.tenu = None; time.sleep(0.3)
        self.etape(p.monter(), 'la remontée'); p.repos()
        # contrôle : mon pion est-il bien dans sa case ?
        attendu = self.grille[:]; attendu[case] = M.CALIN; vu, _ = M.lire_plateau(self.regarder(), connue=attendu)
        if vu[case] != M.CALIN: self.parler_et_dire(M.phrase('rate', c=M.nom_case(case)))
        self.apres_mon_coup(case)

    def apres_mon_coup(self, case):
        """Mon pion est en `case` (posé par moi, ou par Nicolas à ma demande) : on note, et c'est à Nicolas."""
        self.grille[case] = M.CALIN; self.coup_prevu = None; self.dire(f'   {M.dessin(self.grille)}')
        if self.fin_de_partie(): return
        self.tour, self.stable = M.NICOLAS, None; self.debut_tour, self.hesite_dit = time.time(), False
        reste = M.lire_plateau(self.objets, spots=self.spots(), zones=self.zones())[1]
        self.parler_et_dire(M.phrase('a_toi') + ('' if reste else ' Et remets-moi un pion dans mon rectangle bleu, s\'il te plaît.'))

    def vue(self):
        """Le rectangle que la caméra regarde (mm), sans la planche des bras."""
        r = self.reglage; m = O.MARGE
        return (r['x0'] - m, r['x0'] + r['largeur'] + m, r['y0'] + 5, r['y0'] + r['profondeur'] + m)

    def plan_de_reprise(self, reserve, objets, cible):
        """Quand aucun pion ne peut aller DIRECTEMENT dans la case : (pion, visée, inclinaison de prise, point de transit, ouverture)
        ou None. Le point de transit est un endroit libre, hors des cases, des marqueurs et de la planche, où ce pion peut être
        posé avec l'inclinaison de sa prise et d'où `plan_du_coup` sait ensuite le mener dans la case. Cherché sur la ligne
        socle → pion et un peu de chaque côté (l'inclinaison de la pince dépend surtout de la distance au socle)."""
        h = self.p.c.hauteur; vue = self.vue(); cases = [M.centre_case(k) for k in range(9)]
        marqueurs = list(T.coins_table(self.reglage).values()); essais = []
        def possible(pt, incl, leve=0.0):
            try: return G.prise_et_approche(*pt, h, incl, leve)
            except G.HorsDePortee: return None
        for o in reserve:
            visee = TR.a_droite(C.corriger_prise(o['X'], o['Y'], self.corrections), getattr(self, 'decale_prise', 0.0) + TR.cote_prise(OUV_LARGE)); obs = self.obstacles(objets, o)
            d0 = math.hypot(o['X'], o['Y']); a0 = math.atan2(o['X'], o['Y']); autres = [x for x in objets if x is not o]
            for ip in inclinaisons_de_prise(self.hauteur):
                pr = possible(visee, ip)
                if not pr: continue
                ouv = next((w for w in (OUV_LARGE, OUV_PION) if not OB.geste_libre(pr[0]['socle'], [TR.REPOS, pr[1], pr[0]], obs, h, w)), None)
                if ouv is None: continue
                tenu = (ip, G.hauteur_prise(ip), self.hauteur, 16.0)
                for da in (0.0, 12.0, -12.0, 24.0, -24.0):
                    for d in range(180, 441, 20):
                        if abs(d - d0) < 40 and not da: continue                  # presque au même endroit : l'inclinaison ne changerait pas
                        a = a0 + math.radians(da); t = (round(d * math.sin(a)), round(d * math.cos(a)))
                        if not (vue[0] + 25 <= t[0] <= vue[1] - 25 and vue[2] + 25 <= t[1] <= vue[3] - 25): continue
                        if any(math.hypot(t[0] - x, t[1] - y) < LOIN_MARQUEUR_RESERVE for x, y in marqueurs): continue
                        if any(math.hypot(t[0] - x, t[1] - y) < M.CASE / 2 + 40.0 for x, y in cases): continue     # jamais dans une case : il serait lu comme un coup
                        if any(math.hypot(t[0] - x['X'], t[1] - x['Y']) < LIBRE_AU_TRANSIT for x in autres): continue
                        qt = TR.a_droite(C.corriger(*t, self.corrections), TR.cote_pose(LARGEUR_PION)); haut = [dict(ob, hauteur=ob['hauteur'] + FLECHE) for ob in obs]
                        # posé à l'inclinaison de la prise, ou à 15° près (pion alors lâché un peu plus haut, comme pour une case)
                        pose = next(((iq, leve) for iq, leve in ((ip, 0.0), (ip - TR.ECART_INCL, TR.LEVE_PENCHE), (ip + TR.ECART_INCL, TR.LEVE_PENCHE)) if -90.0 <= iq <= 0.0
                                     for po in [possible(qt, iq, leve)] if po and not OB.geste_libre(po[0]['socle'], [TR.REPOS, po[1], po[0]], haut, h, 0.0, tenu)), None)
                        if pose is None: continue
                        faux = dict(o, X=float(t[0]), Y=float(t[1]))
                        if self.plan_du_coup([faux], autres + [faux], cible) is None: continue
                        essais.append((pose[1] > 0, abs(d - d0) + 3 * abs(da), abs(ip), id(o), (o, visee, ip, (float(t[0]), float(t[1])), ouv, qt, *pose)))
        return min(essais)[-1] if essais else None

    def deplacer_pion(self, rp, objets):
        """Prend le pion de la réserve et le pose au point de transit. Vrai si c'est fait (bras revenu au repos)."""
        o, visee, ip, t, ouv, qt, iq, leve = rp; p = self.p
        pr = p.preparer(*visee, ip)
        if not pr: return False
        self.au_repos = False
        self.ouvrir_a(ouv); p.aller(*pr); self.etape(p.prise is pr[0], 'l\'approche'); self.etape(p.descendre(), 'la descente')
        if self.hauteur < TR.OBJET_BAS: p.descendre_au_contact(*visee)
        tenu, largeur = self.serrer(); self.etape(p.monter(), 'la remontée')
        if not tenu: self.ouvrir_a(OUV_PION); self.dire('   Prise ratée.'); return False
        self.tenu = (ip, G.hauteur_prise(ip), self.hauteur, max(largeur, 20.0) / 2 + 2)
        pose = p.preparer(*qt, iq, leve)
        if not pose: raise ErreurServo('pose impossible (pion en main : le bras reste tenu)')
        p.aller(*pose); self.etape(p.prise is pose[0], 'le transport'); self.etape(p.descendre(), 'la pose')
        larg = max(largeur, 20.0)
        self.lacher_doucement(larg, self.marge_de_lacher(pose[0]['socle'], pose[0], self.obstacles(objets, o), larg), appuyer=not leve); self.tenu = None; time.sleep(0.3)
        self.etape(p.monter(), 'la remontée'); p.repos(); return True

    def peut_reprendre(self, reserve, objets, cible):
        """Vrai si le coup devient possible en déplaçant d'abord un pion (sans toucher à la raison notée pour le refus direct)."""
        garde = (getattr(self, 'blocage', None), getattr(self, 'pourquoi', None))
        try: return bool(reserve) and self.plan_de_reprise(reserve, objets, cible) is not None
        finally: self.blocage, self.pourquoi = garde

    def spots(self):
        """Les deux emplacements de la réserve (calculés une fois) : de chaque côté du plateau, à la distance d'où un pion peut
        aller dans le plus de cases possible, correction de visée comprise."""
        if getattr(self, '_spots', None) is None:
            r = self.reglage; m = O.MARGE
            self._spots = emplacements(self.p.c.hauteur, self.corrections, self.hauteur, list(T.coins_table(r).values()),
                                       (r['x0'] - m, r['x0'] + r['largeur'] + m, r['y0'] + 5, r['y0'] + r['profondeur'] + m))   # jamais devant les marqueurs du bas : c'est la planche des bras (12/12/2026)
        return self._spots

    def zones(self):
        """Les rectangles de réserve (calculés une fois) : tout pion posé dedans est à Câlin."""
        if getattr(self, '_zones', None) is None or getattr(self, '_zones_de', None) is not self.spots():
            r = self.reglage; m = O.MARGE
            self._zones = zones_reserve(self.spots(), list(T.coins_table(r).values()),
                                        (r['x0'] - m, r['x0'] + r['largeur'] + m, r['y0'] + 5, r['y0'] + r['profondeur'] + m), self.p.c.hauteur, self.corrections)
            self._zones_de = self.spots()
        return self._zones

    def raison_du_refus(self, case, reserve):
        """Une ligne pour la fenêtre noire : ce qui a manqué au coup refusé (à copier à Claude)."""
        w = getattr(self, 'pourquoi', None) or {'prises': set(), 'poses': set(), 'genes': set()}
        deg = lambda e: ', '.join(f'{abs(v):.0f}°' for v in sorted(e, key=abs)) or 'aucune'
        if getattr(self, 'blocage', None) == 'loin': return f'Case {M.nom_case(case)} refusée : trop LOIN pour ce bras (aucune inclinaison de pince ne l\'atteint).'
        if not reserve: return f'Case {M.nom_case(case)} refusée : aucun de mes pions vu dans mon rectangle bleu.'
        return (f'Case {M.nom_case(case)} refusée : pose possible pince à {deg(w["poses"])} ; pion de réserve prenable à {deg(w["prises"])}'
                + (f' ; gêné par : {", ".join(sorted(w["genes"]))}' if w['genes'] else ' ; les inclinaisons de prise et de pose ne se rejoignent pas (15° d\'écart au plus)') + '.')

    def plan_du_coup(self, reserve, objets, cible):
        """Quel pion de la réserve prendre, et comment : (pion, visée, inclinaison de prise, point de pose, inclinaison de pose,
        levée) ou None. La pince doit poser avec l'inclinaison de la prise (à 15° près, le pion étant alors lâché 13 mm plus
        haut) : pour chaque pion, on cherche une inclinaison qui convient aux deux bouts du geste, sans rien heurter."""
        h = self.p.c.hauteur; q = TR.a_droite(C.corriger(*cible, self.corrections), TR.cote_pose(LARGEUR_PION)); meilleurs = []      # le pion tenu est contre la mâchoire fixe
        def possible(pt, incl, leve=0.0):
            try: return G.prise_et_approche(*pt, h, incl, leve)
            except G.HorsDePortee: return None
        self.blocage = 'prise'                                                   # ce qui manque quand aucun coup n'est possible : attraper un pion, ou le poser
        # Pourquoi un coup est refusé (Nicolas, 18/12/2026, bras 2 seul sur le plateau commun : « trop serré » dit pour une case
        # simplement trop LOIN) : on note ce qui a manqué, pour le dire juste et l'écrire dans la fenêtre noire.
        self.pourquoi = {'prises': set(), 'poses': set(), 'genes': set()}
        self.pourquoi['poses'] = {iq for iq in (-90.0, -75.0, -60.0, -45.0, -30.0, -15.0, 0.0) if possible(q, iq) or possible(q, iq, TR.LEVE_PENCHE)}
        if not self.pourquoi['poses']: self.blocage = 'loin'; return None      # la case est hors de portée, même plateau vide
        for o in reserve:
            visee = TR.a_droite(C.corriger_prise(o['X'], o['Y'], self.corrections), getattr(self, 'decale_prise', 0.0) + TR.cote_prise(OUV_LARGE)); obs = self.obstacles(objets, o)
            for ip in inclinaisons_de_prise(self.hauteur):
                pr = possible(visee, ip)
                if not pr: continue
                socle = pr[0]['socle']
                ouv = next((w for w in (OUV_LARGE, OUV_PION) if not OB.geste_libre(socle, [TR.REPOS, pr[1], pr[0]], obs, h, w)), None)   # la plus large qui ne touche aucun voisin
                if ouv is None: continue
                self.blocage = 'pose'                                            # au moins un pion est attrapable
                self.pourquoi['prises'].add(ip)
                for iq, leve in ((ip, 0.0), (ip, LEVE_HAUT), (ip - TR.ECART_INCL, TR.LEVE_PENCHE), (ip + TR.ECART_INCL, TR.LEVE_PENCHE)):
                    if not -90.0 <= iq <= 0.0: continue
                    po = possible(q, iq, leve)
                    if not po: continue
                    # L'angle du socle vient de la pose calculée juste au-dessus (avec sa levée). Avant le 30/11/2026 il était recalculé
                    # SANS la levée : sur une case proche, posée 13 mm plus haut, ce second calcul sortait de la course du coude et
                    # arrêtait la partie (« Erreur (HorsDePortee : coude à −91° ...) », capture de Nicolas, coup en case 7).
                    socle2 = po[0]['socle']
                    tenu = (ip, G.hauteur_prise(ip), self.hauteur, 16.0)
                    # Le bras allongé FLÉCHIT : en vrai la pince passe plus bas que par le calcul. Partie de Nicolas du 02/12/2026 : pose
                    # en case 2, le dessous des mâchoires heurte la pièce de la case 5, que le calcul voyait 28 mm plus bas. On
                    # demande donc FLECHE mm de plus au-dessus de chaque pièce ; si ça ne passe pas, le pion est lâché LEVE_HAUT plus haut.
                    gene = OB.geste_libre(socle2, [TR.REPOS, po[1], po[0]], [dict(ob, hauteur=ob['hauteur'] + FLECHE) for ob in obs], h, 0.0, tenu)
                    if gene: self.pourquoi['genes'].add(gene.get('nom', '?')); continue   # le bras ou le pion tenu toucherait une pièce du plateau
                    meilleurs.append((leve > 0, abs(ip), math.hypot(o['X'] - cible[0], o['Y'] - cible[1]), id(o), (o, visee, ip, q, iq, leve, ouv)))
        return min(meilleurs)[-1] if meilleurs else None

    # ---- touches et écran ----
    def touche(self, k):
        kk = chr(k).lower() if 0 < k < 128 else ''
        if kk == 'f':
            if self.fond_a_confirmer(): return True
            self.photo_fond(); self.en_jeu = False; return True
        if kk in ('n', 'c'): self.nouvelle_partie(kk == 'c'); return True
        if kk == 'j':
            if self.en_jeu and self.tour == M.CALIN and not self.occupe: self.lancer_coup()      # son coup avait échoué : il le retente
            else: self.surveiller(forcer=True)
            return True
        if kk in NIVEAUX: self.niveau = NIVEAUX[kk]; self.dire(f'Niveau {self.niveau}.'); return True
        if kk == 'r':
            def repos():
                self.p.repos(); self.redresser(); self.au_repos = True
            self._lancer('retour au repos', repos); return True
        if kk == 'a':
            if self.fond is None: self.dire('Il faut d\'abord la photo du fond : table VIDE, bras au repos, touche F.'); return True
            if self.en_jeu: self.dire('Partie en cours : finis-la (ou vide le plateau), puis A.'); return True
            def geste():
                try: self.apprendre_visee([*self.spots(), *(M.centre_case(k) for k in range(9))])
                finally: self.au_repos = True
            self._lancer('apprentissage de la visée du morpion', geste); return True
        if kk in ('t', 'o', 'd', 'm', 'e', 's', 'i', 'l', 'u', '\r', '\n') or k in FLECHES: return True
        return TR.Poste.touche(self, k)

    def clic(self, x, y): pass

    def dessiner(self, image, centres, contours):
        if self.h is not None:
            pt = lambda x, y: T.vers_image(self.h, x, y)
            cx, cy = M.CENTRE; d = 1.5 * M.CASE; bleu = (255, 160, 0)
            for s in (-0.5, 0.5):                                                # les 4 traits de la grille : là où coller les rubans
                cv2.line(image, pt(cx + s * M.CASE, cy - d + 10), pt(cx + s * M.CASE, cy + d - 10), bleu, 2)
                cv2.line(image, pt(cx - d + 10, cy + s * M.CASE), pt(cx + d - 10, cy + s * M.CASE), bleu, 2)
            for k in range(9):
                x, y = M.centre_case(k); v = self.grille[k]
                V.ecrire(image, M.nom_case(k), pt(x - 28, y + 28), (200, 200, 200), 0.45)
                if v == M.CALIN: cv2.circle(image, pt(x, y), 22, (0, 200, 0), 3)
                elif v == M.NICOLAS: cv2.drawMarker(image, pt(x, y), (0, 0, 255), cv2.MARKER_TILTED_CROSS, 44, 3)
            for z in self.zones():                                               # les rectangles de réserve : tout pion posé dedans est à Câlin
                coins = [pt(x, y) for x, y in z]
                for q1, q2 in zip(coins, [*coins[1:], coins[0]]): cv2.line(image, q1, q2, bleu, 2)
                V.ecrire(image, 'pions de Calin', (min(q[0] for q in coins) + 6, min(q[1] for q in coins) + 16), (255, 200, 80), 0.45)
            for x, y in self.spots():
                if self.zones(): cv2.circle(image, pt(x, y), 4, bleu, -1)        # les anciens ronds : simples repères (points de la visée, touche A)
                else: cv2.circle(image, pt(x, y), 26, bleu, 2); V.ecrire(image, 'pion de Calin', pt(x - 40, y - 34), (255, 200, 80), 0.45)
            for X, Y, _ in (getattr(O.trouver, 'lumiere', None) or []):              # ce que la caméra voit mais ne compte pas comme un objet
                q = pt(X, Y); cv2.circle(image, q, 8, (80, 80, 255), 2); V.ecrire(image, 'trop gros : pas un pion', (q[0] + 10, q[1] + 6), (80, 80, 255), 0.45)
            for o in self.objets:                                                # chaque pièce vue : à qui elle est, et la mesure qui le décide
                petit = M.est_petit(o); coul = (0, 255, 255) if petit else (0, 140, 255); q = pt(o['X'], o['Y'])
                cv2.circle(image, q, 5, coul, -1)
                V.ecrire(image, ('Calin ' if petit else 'toi ') + f'{o.get("etroit", o["largeur"]):.0f}', (q[0] + 8, q[1] + 6), coul, 0.45)
        haut = image.shape[0]; pas = int(30 * haut / 720)
        etat = ('Calin joue... ESPACE = ARRET' if self.occupe else 'Photo du fond manquante : table VIDE, bras au repos, touche F' if self.fond is None
                else 'A toi : pose un gros pion dans une case, puis retire ta main' if self.en_jeu and self.tour == M.NICOLAS
                else f'N = nouvelle partie (niveau {self.niveau})' if not self.en_jeu else '...')
        V.ecrire(image, sans_accents(etat), (10, 40), (0, 200, 255) if self.occupe or self.fond is None else (120, 255, 120))
        V.ecrire(image, AIDE, (10, haut - 14), (255, 255, 255), 0.5)
        m = getattr(self, 'micro', None)
        if m:                                                                 # le micro : Câlin m'entend-il ?
            V.ecrire(image, 'micro : ' + ('JE T ENTENDS' if m['parle'] else m['etat']), (image.shape[1] - 330, 40), (80, 220, 80) if m['parle'] else (220, 220, 220), 0.55)
        for n, m in enumerate(reversed(self.messages[-3:])):
            V.ecrire(image, sans_accents(m)[:110], (10, haut - 14 - (n + 1) * pas), (0, 230, 255) if n == 0 else (190, 190, 190), 0.55)

def inclinaisons_de_prise(hauteur_pion):
    """Pion bas : seulement pince inclinée (moins de 50 mm) ou raide (moins de 40 mm), pour que le bout des mâchoires le tienne."""
    return G.inclinaisons_pour(hauteur_pion) or G.INCLINAISONS

def cases_servies(pt, h_epaule, corrections, hauteur_pion=O.HAUTEUR_OBJETS):
    """Les cases où peut aller un pion posé en `pt` (sans compter les voisins) : pose à l'inclinaison de la prise, à 15° près."""
    v = C.corriger(*pt, corrections); cases = set()
    for ip in inclinaisons_de_prise(hauteur_pion):
        try: G.prise_et_approche(*v, h_epaule, ip)
        except G.HorsDePortee: continue
        for k in range(9):
            q = C.corriger(*M.centre_case(k), corrections)
            for iq, leve in ((ip, 0.0), (ip - TR.ECART_INCL, TR.LEVE_PENCHE), (ip + TR.ECART_INCL, TR.LEVE_PENCHE)):
                if not -90.0 <= iq <= 0.0: continue
                try: G.prise_et_approche(*q, h_epaule, iq, leve); cases.add(k)
                except G.HorsDePortee: pass
    return cases

LOIN_MARQUEUR_RESERVE = 90.0                  # mm entre un rond bleu et le CENTRE d'un marqueur (la feuille fait ≈ 8 × 10 cm, plus le pion)
LOIN_CASE_RESERVE = 75.0                      # mm entre un rond bleu et le centre d'une case (demi-case 35 + demi-pion + marge)
ECART_RESERVE = 110.0                         # mm au moins entre deux ronds bleus (pince ouverte en allant chercher l'un, sans toucher l'autre)
RESERVE_LOIN = 0.0                            # réglage RESERVE_LOIN : mm EN PLUS entre les ronds de réserve et le plateau (Nicolas, 18/12/2026 : « un peu proches »)
def regler_case(mm, reserve_loin=None):
    """Réglage CASE (demande de Nicolas, 12/12/2026 : « le plateau pourrait être plus grand ») : taille d'une case, 60 à 100 mm.
    Ce qui en dépend suit : un pion compte dans une case jusqu'à 6 mm de son bord (30 mm du centre au moins, comme avant), et
    un rond de réserve reste à une demi-case + 40 mm du centre de chaque case. À 70 mm : exactement les valeurs d'avant."""
    global LOIN_CASE_RESERVE, RESERVE_LOIN
    M.CASE = max(60.0, min(100.0, float(mm or 70.0)))
    if reserve_loin is not None: RESERVE_LOIN = max(0.0, min(60.0, float(reserve_loin or 0.0)))
    M.RAYON_CASE = max(30.0, M.CASE / 2 - 6.0); LOIN_CASE_RESERVE = M.CASE / 2 + 40.0 + RESERVE_LOIN
    return M.CASE

def emplacements(h_epaule, corrections, hauteur_pion=O.HAUTEUR_OBJETS, marqueurs=(), vue=None, autres=()):
    """Où poser les pions de Câlin : pour chaque rond, la distance au socle d'où un pion atteint le plus de cases, MAIS jamais sur
    un marqueur, jamais hors de la vue de la caméra, jamais collé à un autre rond. Sans ces trois règles, la distance « idéale »
    changeait avec la visée apprise et les ronds extérieurs se sont retrouvés sur les marqueurs (capture de Nicolas, 29/11/2026) :
    la caméra n'y voit pas un pion, et l'apprentissage ne pouvait rien y mesurer.
    marqueurs : centres des marqueurs (mm) ; vue : (x mini, x maxi, y mini, y maxi) de ce que la caméra regarde.
    Plateau partagé par deux bras (12/12/2026) : le plateau n'est plus droit devant le socle (réglages PLATEAU_X / PLATEAU_Y), un
    rond à l'angle habituel tomberait SUR les cases ou hors de la vue. Règle en plus : à LOIN_CASE_RESERVE mm au moins du centre de
    chaque case ; et si aucune distance ne convient dans la direction prévue, on tourne de 4° en 4° (90° au plus) jusqu'à en
    trouver une. Plateau droit devant (réglage par défaut) : mêmes ronds qu'avant.
    autres : ronds de l'AUTRE bras (morpion à deux bras), tenus à ECART_RESERVE comme les miens."""
    out = []
    cases = [M.centre_case(k) for k in range(9)]
    sens = -1.0 if M.CENTRE[0] < 0 else 1.0                    # plateau à gauche du bras : mêmes ronds, en miroir
    # Plateau commun aux deux bras : un rond ne va ni sur la planche (derrière les marqueurs du bas) ni là d'où aucune case n'est
    # servie. Journal de Nicolas du 12/12/2026 : « depuis mes 4 ronds bleus, j'atteins au moins 0 cases sur 9 », un rond inutilisable.
    decale = M.CENTRE[0] != 0; bas_table = min((y for _, y in marqueurs), default=0.0) - 20.0
    for a, pref in ((sens * a, pref) for a, pref in RESERVE):
        notes = []
        for da in range(0, 91, 4):
            for a2 in sorted({a + da, a - da}):
                for R in range(200 if da else 260, 451, 10):
                    pt = G.point_dans_direction(a2, R)
                    libre = min((math.hypot(pt[0] - x, pt[1] - y) for x, y in marqueurs), default=999.0)
                    ok = (libre >= LOIN_MARQUEUR_RESERVE and all(math.hypot(pt[0] - x, pt[1] - y) >= ECART_RESERVE for x, y in [*out, *autres])
                          and all(math.hypot(pt[0] - x, pt[1] - y) >= LOIN_CASE_RESERVE for x, y in cases)
                          and (vue is None or (vue[0] + 25 <= pt[0] <= vue[1] - 25 and vue[2] + 25 <= pt[1] <= vue[3] - 25))
                          and (not decale or pt[1] >= bas_table))           # plateau commun : jamais sur la planche des bras
                    n_cases = len(cases_servies(pt, h_epaule, corrections, hauteur_pion)) if ok else 0
                    ok = ok and ((da == 0 and not decale) or n_cases >= 3)   # rond déplacé, ou plateau commun : seulement là d'où le bras sert au moins 3 cases
                    notes.append((ok, -da if ok else 0, n_cases if ok else min(libre, 200.0), -abs(R - pref), a2, R))
            if max(notes)[0]: break                                # direction la plus proche de celle prévue qui convient
        n = max(notes)
        if not n[0] and decale: continue   # plateau décalé : pas de rond plutôt qu'un rond sur une case ou hors de vue
        out.append(G.point_dans_direction(n[4], n[5]))             # rien de permis : le point le plus éloigné des marqueurs
    return out

ZONE_AUTOUR = 45.0                            # le rectangle de réserve déborde de 45 mm de côté autour des ronds calculés
ZONE_EN_LONG = 70.0                           # 70 mm dans le sens de la profondeur (de la place pour 3 pions l'un derrière l'autre)
ZONE_MARQUEUR = 60.0                          # et reste à 60 mm au moins du centre d'un marqueur (un pion posé là le cacherait)
def zones_reserve(spots, marqueurs=(), vue=None, h_epaule=None, corrections=None):
    """Les RECTANGLES de réserve (demande de Nicolas, 18/12/2026 : « deux rectangles sur les côtés dans lesquels on met les
    pions, ce sera moins pénible que les petits cercles »). Un rectangle par côté du plateau où il y a des ronds : il entoure ces
    ronds avec 45 mm de marge, puis il est rogné pour ne toucher ni le plateau, ni un marqueur, ni le bord de la vue, ni un
    endroit que la pince n'atteint pas. Chaque rectangle : ses 4 coins, dans l'ordre du tour."""
    cx, cy = M.CENTRE; bord = 1.5 * M.CASE + 30.0 + RESERVE_LOIN / 2; out = []
    def atteint(x, y):
        if h_epaule is None: return True
        try: G.choisir_inclinaison(*C.corriger(x, y, corrections or {}), h_epaule); return True
        except G.HorsDePortee: return False
    for cote in (-1, 1):
        pts = [s for s in spots if (s[0] - cx) * cote > 0]
        if not pts: continue
        x0, x1 = min(x for x, _ in pts) - ZONE_AUTOUR, max(x for x, _ in pts) + ZONE_AUTOUR
        y0, y1 = min(y for _, y in pts) - ZONE_EN_LONG, max(y for _, y in pts) + ZONE_EN_LONG
        if cote < 0: x1 = min(x1, cx - bord)                                  # jamais sur le plateau
        else: x0 = max(x0, cx + bord)
        if vue is not None: x0, x1, y0, y1 = max(x0, vue[0] + 25), min(x1, vue[1] - 25), max(y0, vue[2] + 25), min(y1, vue[3] - 25)
        for mx, my in marqueurs:                                               # un marqueur trop près : on recule le côté qui coûte le moins
            if max(x0 - mx, mx - x1, 0.0) < ZONE_MARQUEUR and max(y0 - my, my - y1, 0.0) < ZONE_MARQUEUR and math.hypot(max(x0 - mx, mx - x1, 0.0), max(y0 - my, my - y1, 0.0)) < ZONE_MARQUEUR:
                choix = [(x0, x1, my + ZONE_MARQUEUR, y1), (x0, x1, y0, my - ZONE_MARQUEUR), (mx + ZONE_MARQUEUR, x1, y0, y1), (x0, mx - ZONE_MARQUEUR, y0, y1)]
                x0, x1, y0, y1 = max(choix, key=lambda c: max(0.0, min(c[1], x1) - max(c[0], x0)) * max(0.0, min(c[3], y1) - max(c[2], y0)))
        for _ in range(40):                                                    # un coin hors de portée : on rogne de 10 mm, sans passer sous les ronds
            loin = [(x, y) for x in (x0, x1) for y in (y0, y1) if not atteint(x, y)]
            if not loin: break
            x, y = max(loin, key=lambda q: math.hypot(*q)); avant = (x0, x1, y0, y1)
            if abs(y) >= abs(x):
                if y == y1 and y1 - 10 >= max(q[1] for q in pts) + 20: y1 -= 10
                elif y == y0 and y0 + 10 <= min(q[1] for q in pts) - 20: y0 += 10
            if (x0, x1, y0, y1) == avant:
                if x == x1 and x1 - 10 >= max(q[0] for q in pts) + 20: x1 -= 10
                elif x == x0 and x0 + 10 <= min(q[0] for q in pts) - 20: x0 += 10
            if (x0, x1, y0, y1) == avant: break
        if x1 - x0 >= 60 and y1 - y0 >= 60: out.append([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    return out

def verifier_plateau(h_epaule, corrections):
    """Chaque case doit être à portée de la pince, correction de visée comprise. Renvoie la liste des cases hors de portée."""
    hors = []
    for k in range(9):
        try: G.choisir_inclinaison(*C.corriger(*M.centre_case(k), corrections), h_epaule)
        except G.HorsDePortee: hors.append(M.nom_case(k))
    return hors

def options(argv=None):
    """Les options de la ligne de commande, puis (avec --reglages) celles du fichier de réglages."""
    ap = argparse.ArgumentParser(); ap.add_argument('--camera', type=int, default=1); ap.add_argument('--fenetre', type=int, default=700)
    ap.add_argument('--reglages', action='store_true', help='lire les réglages de la pince et des pions dans mes_reglages.txt (double-clic dessus pour les modifier)')
    ap.add_argument('--niveau', default='normal', choices=list(NIVEAUX.values()))
    ap.add_argument('--hauteur', type=float, default=O.HAUTEUR_OBJETS, help='hauteur des pions en mm (60 pour les objets d\'essai ; à donner si tu les as raccourcis)')
    ap.add_argument('--decale', type=float, default=TR.DECALE_LACHER, help='après un lâcher, décalage de la pince vers sa droite avant de monter, en mm (négatif = gauche, 0 = aucun)')
    ap.add_argument('--decale-prise', type=float, default=0.0, help='pour SAISIR, la pince vise ce nombre de mm plus à droite (négatif = gauche)')
    ap.add_argument('--machoire-fixe', type=float, default=TR.MACHOIRE_FIXE, help='distance (mm) de la mâchoire FIXE à l\'axe du bras, positive à droite vu de derrière, négative à gauche, 0 = pince symétrique')
    ap.add_argument('--appui', type=float, default=12.0, help='avant de lâcher, la pince descend encore de ce nombre de mm au plus pour appuyer l\'objet sur la table (0 = aucun appui)')
    ap.add_argument('--muet', action='store_true', help='Câlin écrit ses phrases sans les dire')
    ap.add_argument('--voix-pc', action='store_true', help='voix de Windows au lieu d\'ElevenLabs')
    ap.add_argument('--voix', action='store_true', help='écouter le micro : « nouvelle partie », « je joue en case 5 », « stop », ou bavarder')
    ap.add_argument('--clavier', action='store_true', help='taper les phrases dans la fenêtre noire au lieu de les dire')
    ap.add_argument('--micro', type=int, default=None, help='numéro du micro (tete\\lister_micros.bat) ; sans rien : celui du PC')
    ap.add_argument('--seuil', type=float, default=None, help='volume à partir duquel une phrase commence')
    ap.add_argument('--ecoute', default='auto', choices=['auto', 'whisper'], help='auto = ElevenLabs si la clé est là (rapide), whisper = tout sur le PC')
    ap.add_argument('--modele', default='small', help='modèle Whisper')
    ap.add_argument('--port', default=None, help='port COM de la carte de servos (sinon : la première trouvée)'); a = ap.parse_args(argv)
    if a.reglages:                                                           # les valeurs du fichier remplacent celles par défaut
        import reglages as RG
        opts, texte = RG.charger(); print(texte)
        for k, v in opts.items(): setattr(a, k, v)
    return a

def appliquer_reglages(a):
    """Les réglages qui valent pour tout le programme (pince, visée, plateau)."""
    C.DISTANCE_A_LA_PRISE = bool(getattr(a, 'prise_distance', 1.0))          # réglage PRISE_DISTANCE : voir correction.py
    C.AVANCE = float(getattr(a, 'avance', 0.0) or 0.0)                       # réglage AVANCE : voir correction.py
    globals()['OUV_LARGE'] = max(OUV_PION, 30.0 + TR.regler_ecart(getattr(a, 'ecart', None)))   # réglage ECART : 85 mm par défaut, comme avant
    TR.VISEE_COTE = bool(getattr(a, 'visee_cote', 0)) or '--visee-cote' in sys.argv
    globals()['LEVE_HAUT'] = max(0.0, min(30.0, float(getattr(a, 'pose_haute', LEVE_HAUT))))   # réglage POSE_HAUTE : lâcher plus haut derrière une pièce (30 mm au plus)
    A.B.MARGE_TABLE = 20.0 + max(0.0, min(15.0, float(getattr(a, 'lever', 0.0) or 0.0)))   # réglage LEVER : garde au-dessus de la table (20 mm + LEVER, 15 au plus)
    regler_case(getattr(a, 'case', M.CASE), getattr(a, 'reserve_loin', 0.0))                                  # réglage CASE : taille d'une case (avant le centre et les ronds)
    M.CENTRE = (float(getattr(a, 'plateau_x', M.CENTRE[0])), float(getattr(a, 'plateau_y', M.CENTRE[1])))   # réglages PLATEAU_X / PLATEAU_Y
    return a

def creer_joueur(a, p, reglage, classe=None):
    """Le joueur, avec les réglages propres au bras (rehausse, lâcher, mâchoire fixe, pièces adverses)."""
    p.c.hauteur += max(0.0, min(40.0, float(getattr(a, 'rehausse', 0.0) or 0.0)))   # réglage REHAUSSE : socle posé plus haut que la table des pions (planche), 40 mm au plus
    t = (classe or Joueur)(p, reglage, a.hauteur, niveau=a.niveau)
    t.decale_lacher = a.decale; t.decale_prise = a.decale_prise; t.appui = a.appui; TR.MACHOIRE_FIXE = a.machoire_fixe
    t.hauteur_adverse = float(getattr(a, 'hauteur_adverse', O.HAUTEUR_OBJETS) or O.HAUTEUR_OBJETS)
    p.c.reglages['vitesse'] = int(max(150.0, min(600.0, float(getattr(a, 'vitesse', 300.0) or 300.0))))   # réglage VITESSE (18/12/2026) : grands mouvements seulement ; pince et gestes fins inchangés
    print(f"Vitesse des grands mouvements : {p.c.reglages['vitesse']} (réglage VITESSE ; 300 = vitesse d'origine).")
    return t

def lancer_ecoute(t, a):
    """Avec --voix (micro) ou --clavier (phrases tapées) : le fil qui écoute, à côté de la fenêtre."""
    if getattr(a, 'voix', False) or getattr(a, 'clavier', False): threading.Thread(target=VM.ecouter, args=(t, a), daemon=True).start()

def main():
    a = appliquer_reglages(options())
    reglage = T.charger()
    if not reglage: print('Réglage de la table introuvable : lance d\'abord camera\\regler_table.bat'); return 1
    cam = cv2.VideoCapture(a.camera, cv2.CAP_DSHOW) if sys.platform == 'win32' else cv2.VideoCapture(a.camera)
    if not cam.isOpened(): print(f'Caméra n° {a.camera} introuvable : essaie --camera 0.'); return 1
    cam.set(cv2.CAP_PROP_FRAME_WIDTH, 1280); cam.set(cv2.CAP_PROP_FRAME_HEIGHT, 960)
    try: p = A.Pointeur(port=a.port)
    except ErreurServo as err: print('Impossible de commencer :', err); cam.release(); return 1
    t = creer_joueur(a, p, reglage)
    servies = [len(cases_servies(sp, p.c.hauteur, t.corrections, a.hauteur)) for sp in t.spots()]
    t.dire(f'Pions de {a.hauteur:.0f} mm de haut' + (' (prise au contact, pince raide)' if a.hauteur < TR.OBJET_BAS else '') + f' ; depuis mes {len(servies)} ronds bleus, j\'atteins au moins {min(servies)} cases sur 9.')
    if not a.muet: t.parole = CV.Parole(a.voix_pc)
    lancer_ecoute(t, a)
    hors = verifier_plateau(p.c.hauteur, t.corrections)
    if hors: t.dire(f'ATTENTION : les cases {", ".join(hors)} sont hors de portée de la pince (correction de visée comprise). Refais la visée (touche A de trier).')
    cv2.namedWindow('Calin joue au morpion')
    t.dire('Bras au repos (R), table VIDE avec les rubans : F. Puis mes 5 petits pions dans ma réserve, et N.' if t.fond is None else 'Mes petits pions dans ma réserve (cadre bleu), puis N pour jouer.')
    try:
        while True:
            ok, image = cam.read()
            if not ok: print('La caméra ne répond plus.'); break
            centres, contours = t.voir(image); t.surveiller(); t.dessiner(image, centres, contours)
            ech = V.ech_fenetre(image.shape[0], a.fenetre)
            cv2.imshow('Calin joue au morpion', image if ech == 1.0 else cv2.resize(image, None, fx=ech, fy=ech, interpolation=cv2.INTER_AREA))
            k = cv2.waitKeyEx(1); k = k if k in FLECHES else (k & 0xFF if k != -1 else 255)
            if k != 255 and not t.touche(k): break
    except KeyboardInterrupt: print('\nInterrompu : le bras reste tenu.')
    cam.release(); cv2.destroyAllWindows()
    return A.terminer(p)

if __name__ == '__main__': sys.exit(main())
