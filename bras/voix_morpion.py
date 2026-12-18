"""Parler avec Câlin pendant le morpion (demande de Nicolas, 18/12/2026 : « une interaction vocale plus poussée »).

Quatre choses, de la plus simple à la plus riche :
  A. les COMMANDES à la voix : « nouvelle partie », « tu commences », « j'ai joué », « niveau facile », « repos », « stop » ;
  B. JOUER à la voix : « je joue en case 5 » (pour un enfant qui ne pose pas le pion lui-même) : la case est comptée pour le
     joueur sans pion posé ; l'écran y dessine sa croix, et un adulte peut y mettre le pion après coup ;
  C. la CONVERSATION : toute autre phrase est envoyée à Claude avec l'état de la partie ; Câlin répond en une ou deux phrases ;
  D. les RÉACTIONS, sans micro : il taquine quand on hésite, félicite un beau coup, encourage celui qui perd, tient le score.

« Stop » et les commandes de A et B sont comprises ICI, sans internet et sans Claude : elles marchent même sans clé.
Ce qui part sur internet : le SON du micro si l'écoute est celle d'ElevenLabs (option --ecoute whisper : tout reste sur le PC),
et, pour la conversation seulement, le TEXTE de la phrase avec l'état de la grille (chez Anthropic). Le PRÉNOM du joueur
(« je m'appelle Léa ») est retenu ici, le temps de la séance : il n'est ni écrit sur le disque, ni envoyé à Claude.
Les clés restent sur le PC de Nicolas (tete/cles.txt), jamais dans le dépôt."""
import json, random, re, sys, time, unicodedata
import morpion as M, consigne_vocale as CV

NOMBRES = {'un': 1, 'une': 1, 'deux': 2, 'trois': 3, 'quatre': 4, 'cinq': 5, 'six': 6, 'sept': 7, 'cette': 7, 'huit': 8, 'neuf': 9}
HESITE = 25.0                 # s sans coup du joueur avant que Câlin le taquine (une fois par tour)
MODELE = 'claude-haiku-5-5'   # conversation : réponses courtes, il faut que ce soit rapide
ACTIONS = ['rien', 'nouvelle_partie', 'calin_commence', 'jai_joue', 'repos', 'niveau_facile', 'niveau_normal', 'niveau_imbattable'] + [f'case_{n}' for n in range(1, 10)]
SCHEMA = {'type': 'object', 'properties': {'reponse': {'type': 'string'}, 'action': {'type': 'string', 'enum': ACTIONS}},
          'required': ['reponse', 'action'], 'additionalProperties': False}

CONSIGNES = """Tu es Câlin, un robot à bras articulés qui joue au morpion (tic-tac-toe) sur une vraie table, dans le club-house d'un
centre équestre. Ton adversaire est souvent un enfant, parfois un adulte ; tu le tutoies. Une caméra te montre le plateau, ta
pince pose tes pions (les ronds, « o ») ; l'adversaire pose les siens (les croix, « X »). Les cases sont numérotées de 1 à 9,
rangée par rangée.

On te donne l'état de la partie et ce que le micro vient d'ENTENDRE (transcrit, donc parfois mal entendu).
ATTENTION : le micro capte aussi les conversations de la salle. Si la phrase ne s'adresse visiblement pas à toi (des gens
qui parlent entre eux, un bout de phrase sans rapport avec toi ni avec le jeu, une bribe sans queue ni tête), tu ne réponds
PAS : « reponse » vide ("") et « action » "rien". Tu réponds si on te parle (ton nom, une question, « tu »), ou si ça
concerne la partie.
Tu parles TOUJOURS directement au joueur, à la deuxième personne (« tu as pris le centre »), jamais « l'adversaire » ni « il ».
« reponse » : ce que tu dis À VOIX HAUTE : une ou deux phrases courtes, 25 mots au plus, en français simple, sans liste, sans
emoji, sans numéro de case inventé. Ton caractère : chaleureux, malicieux, un brin d'autodérision de robot débutant (ton bras
tout neuf, ta pince qui rate parfois), passionné de poneys et de Pony Games. Humour gentil et léger, jamais moqueur, jamais
lourd. Avec un enfant qui perd ou s'énerve : encourage. Ne donne jamais le meilleur coup à jouer, sauf si on te demande
clairement de l'aide ; dans ce cas un indice, pas la solution.
L'état précise si ton NOM a été dit. S'il n'a PAS été dit, sois très strict : tu ne réponds que si la phrase te parle
clairement (« tu », une question sur toi) ou parle clairement de la partie (case, pion, jouer, gagner, tricher…). Une phrase
incompréhensible, coupée, ou sans rapport (« ils sont où ces… », « il a dit qu'il avait froid ») → « reponse » vide : ne
demande PAS de répéter et ne commente pas. Si ton nom A été dit et que tu ne comprends pas : dis-le en quelques mots. Ne parle pas de sujets qui ne conviennent pas à un enfant ; ramène gentiment au jeu.
« action » : presque toujours "rien". Mets une autre valeur SEULEMENT si la phrase demande clairement cette chose :
nouvelle_partie (rejouer, l'adversaire commence), calin_commence (rejouer, tu commences), jai_joue (il a posé son pion et te
le signale), repos (ranger ton bras), niveau_facile / niveau_normal / niveau_imbattable, case_N (il annonce qu'il joue en
case N, de 1 à 9). Dans le doute : "rien", et demande de préciser. Si on te dit de jouer ou de démarrer alors qu'il n'y a
pas de partie en cours : calin_commence. Dans « reponse », n'annonce JAMAIS toi-même la case que tu vas jouer ni qui commence :
le programme le dit juste après ; contente-toi d'un mot (« C'est parti ! »)."""

PHRASES = {
    'hesite': ['Prends ton temps… mes servos, eux, s\'endorment un peu.', 'Tu réfléchis ? Moi aussi je fais semblant, parfois.', 'Alors, on hésite ? Le plateau ne mord pas.',
               'Je t\'attends. Un poney aurait déjà fait trois tours de carrière.', 'Pas facile, hein ? Choisis ta case, je ne regarde pas… enfin si, je regarde.'],
    'bien_bloque': ['Bien vu, tu m\'as bloqué !', 'Aïe, tu as vu mon piège.', 'Bien joué, j\'allais gagner là.', 'Tu m\'as coupé la route, bravo.'],
    'beau_coup': ['Oh, joli coup !', 'Là, tu me mets en difficulté.', 'Bien joué, ça se complique pour moi.', 'Hé, c\'est malin, ça !'],
    'occasion': ['Tu avais une belle occasion… chut, je n\'ai rien dit.', 'Ouf ! Tu pouvais gagner, là.', 'Merci du cadeau, je respire.'],
    'gagne_calin': ['J\'ai gagné cette fois, mais tu progresses !', 'Victoire pour moi. On refait une partie ? Tu vas m\'avoir.', 'Gagné ! Ne lâche rien, la revanche est à toi.',
                    'C\'est pour moi. Tu as bien joué, on recommence ?'],
    'score': ['Ça fait {c} pour moi, {n} pour toi.', 'Le score : toi {n}, moi {c}.', '{n} à {c}.'],
    'bonjour': ['Enchanté, {p} ! On joue ?', 'Bonjour {p} ! Prêt pour une partie ?', 'Salut {p}, moi c\'est Câlin.'],
    'case_prise': ['La case {c} est déjà prise. Choisis-en une autre.', 'Ah non, la {c} est occupée !'],
    'pas_ton_tour': ['Attends, c\'est à moi de jouer.', 'Une seconde, je n\'ai pas fini mon coup.'],
    'pas_de_partie': ['On n\'a pas commencé ! Dis « nouvelle partie ».', 'Il faut d\'abord lancer une partie : dis « nouvelle partie ».'],
    'note_case': ['Case {c} pour toi, c\'est noté.', 'D\'accord, tu joues en {c}.', 'Compris : la {c} est à toi.'],
    'pas_compris': ['Je n\'ai pas compris. Tu peux répéter ?', 'Pardon ? Mes oreilles sont toutes neuves.', 'Redis-le-moi autrement, s\'il te plaît.'],
    'arret': ['Je m\'arrête.', 'Stop, je ne bouge plus.'],
}
M.PHRASES.update(PHRASES)                                                # mêmes tirages sans redite que les autres phrases du morpion

def simple(texte):
    """Minuscules, sans accents ni ponctuation : pour reconnaître une commande quelle que soit la façon dont elle a été transcrite."""
    t = unicodedata.normalize('NFD', (texte or '').lower()); t = ''.join(c for c in t if unicodedata.category(c) != 'Mn')
    return re.sub(r'\s+', ' ', re.sub(r"[^a-z0-9' ]", ' ', t.replace('’', "'"))).strip()

APPEL = re.compile(r"\b(?:c|k)(?:a|aa)l(?:in|ins|ine|ain|un|lin|ein|vin)\b")       # « Câlin » tel qu'il est transcrit : calin, kalin, caline, calain…
SUITE = 30.0                                                            # s après une réponse de Câlin pendant lesquelles on lui répond sans redire son nom
def appele(texte):
    """Le mot d'appel (demande de Nicolas, 18/12/2026) : la CONVERSATION ne part que si la phrase contient « Câlin »."""
    return bool(APPEL.search(simple(texte)))

def numero(mot):
    return int(mot) if mot.isdigit() and 1 <= int(mot) <= 9 else NOMBRES.get(mot)

def comprendre(texte):
    """Ce qui se comprend SANS Claude. Renvoie ('stop',), ('touche', lettre), ('niveau', nom), ('case', k de 0 à 8),
    ('prenom', nom) ou None (bavardage : à donner à la conversation)."""
    if CV.est_stop(texte): return ('stop',)
    t = simple(texte)
    if not t: return None
    m = re.search(r"\b(?:je m'appelle|mon prenom c'est|mon prenom est) ([a-z]{2,20})\b", t)     # pas « moi c'est… » : « moi c'est Rikiki » parlait d'un poney
    if m: return ('prenom', m.group(1).capitalize())
    m = re.search(r'\bcase (?:numero )?(\w+)\b', t) or re.search(r'\bje (?:joue|vais|me mets|pose|prends)(?: (?:en|le|la|au|a la|sur la|sur le))? (?:numero )?(\w+)\b', t) or re.fullmatch(r'(?:le |la |en )?(\w+)', t)
    if m and numero(m.group(1)): return ('case', numero(m.group(1)) - 1)
    if re.search(r'\bje (?:joue|vais|me mets|pose|prends) (?:au |le |en )?(?:milieu|centre)\b', t) or t in ('au milieu', 'le milieu', 'au centre', 'le centre'): return ('case', 4)
    m = re.search(r'\b(?:niveau|mode) (facile|normal|moyen|difficile|imbattable|dur)\b', t)
    if m: return ('niveau', {'facile': 'facile', 'normal': 'normal', 'moyen': 'normal'}.get(m.group(1), 'imbattable'))
    if re.search(r"\b(?:tu commences|commence toi|a toi de commencer|c'est toi qui commences?)\b", t): return ('touche', 'c')
    if re.search(r"\b(?:nouvelle partie|on rejoue|rejouer|une autre partie|encore une partie|revanche|on recommence|je commence)\b", t): return ('touche', 'n')
    if re.search(r"\b(?:j'ai joue|c'est fait|j'ai fini|j'ai pose|a toi de jouer|a ton tour|c'est a toi|vas y|tu peux jouer|tu peux y aller)\b", t): return ('touche', 'j')
    if re.search(r"\b(?:repos|range ton bras|au repos|repose toi)\b", t): return ('touche', 'r')
    return None

def etat_en_clair(j):
    """La partie, en quelques lignes, pour Claude (pas de prénom, pas d'image)."""
    g = j.grille; lignes = [' '.join((('o' if g[3 * r + c] == M.CALIN else 'X' if g[3 * r + c] == M.NICOLAS else str(3 * r + c + 1))) for c in range(3)) for r in range(3)]
    qui = 'pas de partie en cours' if not j.en_jeu else 'c\'est à l\'adversaire de jouer' if j.tour == M.NICOLAS else 'c\'est à toi (Câlin) de jouer, ton bras est en mouvement'
    s = getattr(j, 'score', {})
    return ('Grille (o = toi, X = l\'adversaire, chiffre = case libre) :\n' + '\n'.join(lignes) + f'\nÉtat : {qui}. Niveau : {j.niveau}. '
            f'Parties gagnées depuis le début de la séance : toi {s.get(M.CALIN, 0)}, l\'adversaire {s.get(M.NICOLAS, 0)}, nulles {s.get("nul", 0)}.')

def converser(client, texte, etat, historique, modele=MODELE):
    """La réponse de Câlin à une phrase libre : {'reponse', 'action'}. historique : liste de (ce qu'on lui a dit, ce qu'il a répondu)."""
    messages = []
    for dit, repondu in historique[-6:]:
        messages += [{'role': 'user', 'content': f'Entendu au micro : « {dit} »'}, {'role': 'assistant', 'content': json.dumps({'reponse': repondu, 'action': 'rien'}, ensure_ascii=False)}]
    messages.append({'role': 'user', 'content': f'{etat}\n\nEntendu au micro : « {texte} »'})
    r = client.messages.create(model=modele, max_tokens=16000, system=CONSIGNES, messages=messages,
                               output_config={'effort': 'low', 'format': {'type': 'json_schema', 'schema': SCHEMA}})
    if r.stop_reason == 'refusal': raise RuntimeError('Claude a refusé la demande')
    rep = json.loads(next((b.text for b in r.content if b.type == 'text'), '{}'))
    return {'reponse': str(rep.get('reponse', '')).strip(), 'action': rep.get('action') if rep.get('action') in ACTIONS else 'rien'}

class Bavard:
    """Ce que le joueur de morpion gagne avec la voix. À mélanger à la classe Joueur (voir jouer_morpion.py)."""
    def init_voix(self):
        self.ordres, self.score, self.prenom = [], {M.CALIN: 0, M.NICOLAS: 0, 'nul': 0}, None
        self.claude, self.historique, self.hesite_dit, self.micro = None, [], False, None; self.dernier_echange = 0.0
        M.VIRTUELS.clear()

    # ---- ce qu'on lui dit (appelé par le fil de l'écoute) ----
    def entendre(self, texte):
        d = getattr(self, 'duree_ecoute', None); self.duree_ecoute = None
        self.dire(f'Entendu : « {texte} »' + (f'   (transcrit en {d:.1f} s)' if d else ''))
        c = comprendre(texte)
        if c and c[0] == 'stop':                                             # tout de suite, sans attendre l'image suivante
            if self.occupe: self.p.c.arret.set()
            del self.ordres[:]; self.dire('ARRÊT demandé à la voix : le bras reste tenu.'); self.parler(M.phrase('arret')); return
        if c == ('touche', 'j') and not self.en_jeu and re.search(r"\b(?:vas y|tu peux jouer|tu peux y aller|a toi de jouer|a toi de commencer)\b", simple(texte)): c = ('touche', 'c')         # « vas-y », « tu peux jouer » sans partie en cours : Câlin commence (Nicolas, 18/12/2026) ; PAS « c'est fait » : ses mains sont peut-être encore sur la table
        if c: self.ordres.append(c); return
        # Ni commande, ni « Câlin ». PENDANT une partie on lui parle sans redire son nom (Nicolas, 18/12/2026 : « dire Câlin à chaque
        # phrase, c'est fatigant ») : c'est la consigne donnée à Claude qui écarte ce qui ne lui est pas adressé. Hors partie, le nom reste demandé.
        if not appele(texte) and not self.en_jeu and time.time() - self.dernier_echange > SUITE:
            self.dire('   (pas de « Câlin » dans la phrase : je ne réponds pas)'); return
        if self.claude is None:
            try: self.claude = CV.client_claude()
            except Exception as err: self.claude = False; self.dire(f'   (pas de conversation : {err})')
        if not self.claude: self.parler_et_dire(M.phrase('pas_compris')); return
        try:
            t1 = time.time(); rep = converser(self.claude, texte, etat_en_clair(self) + (' Ton nom A été dit dans la phrase.' if appele(texte) else ' Ton nom n\'a PAS été dit dans la phrase.'), self.historique); self.dire(f'   (réponse trouvée en {time.time() - t1:.1f} s)')
        except Exception as err: self.dire(f'   (conversation indisponible : {type(err).__name__} : {err})'); self.parler_et_dire(M.phrase('pas_compris')); return
        if rep['reponse']:
            self.parler_et_dire(rep['reponse']); self.historique.append((texte, rep['reponse']))
            if appele(texte) or not self.en_jeu: self.dernier_echange = time.time()      # une réponse donnée en partie sans son nom n'ouvre pas les 30 s d'après-partie (18/12/2026 : il répondait à la salle une fois la partie finie)
        elif rep['action'] == 'rien': self.dire('   (ce n\'était pas pour moi : je ne réponds pas)')
        a = rep['action']
        if a.startswith('case_'): self.ordres.append(('case', int(a[5:]) - 1, True))
        elif a.startswith('niveau_'): self.ordres.append(('niveau', a[7:]))
        elif a != 'rien': self.ordres.append(('touche', {'nouvelle_partie': 'n', 'calin_commence': 'c', 'jai_joue': 'j', 'repos': 'r'}[a]))

    # ---- appelé à chaque image, par le programme principal : les ordres entendus y sont exécutés, pas dans le fil de l'écoute ----
    def vie_vocale(self):
        while self.ordres:
            o = self.ordres.pop(0)
            if o[0] == 'touche': self.touche(ord(o[1]))
            elif o[0] == 'niveau': self.niveau = o[1]; self.parler_et_dire(f'Niveau {o[1]}.')
            elif o[0] == 'prenom': self.prenom = o[1]; self.parler_et_dire(M.phrase('bonjour', p=o[1]))
            elif o[0] == 'case': self.coup_a_la_voix(o[1], deja_repondu=len(o) > 2)
        if self.en_jeu and self.tour == M.NICOLAS and not self.occupe and self.au_repos and not self.hesite_dit and getattr(self, 'debut_tour', None) and time.time() - self.debut_tour > HESITE:
            self.hesite_dit = True; self.parler_et_dire(M.phrase('hesite'))

    def coup_a_la_voix(self, case, deja_repondu=False):
        """« Je joue en case 5 » : la case est comptée pour le joueur, sans pion posé (case « virtuelle »)."""
        if not self.en_jeu: self.parler_et_dire(M.phrase('pas_de_partie')); return
        if self.tour != M.NICOLAS or self.occupe: self.parler_et_dire(M.phrase('pas_ton_tour')); return
        if self.grille[case]: self.parler_et_dire(M.phrase('case_prise', c=M.nom_case(case))); return
        M.VIRTUELS.add(case)
        if not deja_repondu: self.parler_et_dire(M.phrase('note_case', c=M.nom_case(case)))
        self.coup_du_joueur(case, 'à la voix, sans pion posé')

    # ---- ses réactions (sans micro) ----
    def reaction_au_coup(self, avant, case):
        """Ce que Câlin pense du coup que le joueur vient de faire (grille `avant` ce coup) : une phrase, ou rien."""
        gagne = lambda g, qui: [k for k in M.libres(g) if M.gagnant(g[:k] + [qui] + g[k + 1:]) == qui]
        apres = avant[:]; apres[case] = M.NICOLAS
        if M.gagnant(apres): return None                                     # partie finie : la phrase de fin suffit
        if case in gagne(avant, M.CALIN): return M.phrase('bien_bloque')
        if len(gagne(apres, M.NICOLAS)) >= 2: return M.phrase('beau_coup')
        if gagne(avant, M.NICOLAS) and random.random() < 0.6: return M.phrase('occasion')
        return None

    def bilan(self, w):
        """Fin de partie : le score de la séance, dit une fois sur deux à partir de la 2e partie."""
        self.score[w] = self.score.get(w, 0) + 1
        s = self.score; self.dire(f'   Score de la séance : Câlin {s[M.CALIN]}, toi {s[M.NICOLAS]}, nulles {s["nul"]}.')
        return ' ' + M.phrase('score', c=s[M.CALIN], n=s[M.NICOLAS]) if sum(s.values()) >= 2 and random.random() < 0.5 else ''

def ecouter(j, a):
    """Le fil de l'écoute : le micro (ou le clavier avec --clavier), phrase par phrase, donné à j.entendre()."""
    try:
        if a.clavier:
            while True: j.entendre(input('Dis quelque chose à Câlin (ex. « nouvelle partie », « je joue en case 5 », « stop ») : ').strip())
        import numpy as np
        sys.path.insert(0, str(CV.TETE)); import ecouter as E
        modele = None
        if a.ecoute != 'whisper':                                             # transcription dans le nuage : 2 à 3 fois plus rapide que Whisper sur le PC
            try:
                import parler
                cle = parler.lire_cles()[0].get('ELEVENLABS_API_KEY')
                if cle: modele = E.ScribeElevenLabs(cle); print('Écoute : ElevenLabs (rapide). Pour tout garder sur le PC : --ecoute whisper')
            except Exception as err: print(f'Écoute ElevenLabs indisponible ({err}) : Whisper sur le PC.')
        oreille = E.Oreille(modele or E.charger_modele(a.modele), a.micro, a.seuil)
        if a.seuil is None and oreille.seuil > 0.05:                          # micro bruyant : voir trier.ecouter_consignes (Nicolas, 26/11/2026)
            oreille.seuil = max(oreille.seuil / 3 * 1.6, 0.02); oreille.decoupeur = E.Decoupeur(oreille.seuil)
            print(f'Micro bruyant : seuil ramené à {oreille.seuil:.3f} (réglable : --seuil 0.06 ; autre micro : --micro N)')
        j.micro = {'volume': 0.0, 'seuil': oreille.seuil, 'parle': False, 'etat': 'ecoute'}
        j.dire('Je t\'écoute : « nouvelle partie », « je joue en case 5 », « j\'ai joué », « stop »… Pour discuter : « Câlin, … » ; pendant une partie, pas besoin de mon nom.')
        while True:
            bloc = oreille.file.get()
            par = getattr(j, 'parole', None)
            if par and (par.en_cours or par.vient_de_parler):                 # Câlin parle : il ne doit pas s'écouter lui-même
                if not par.en_cours: par.vient_de_parler = False
                j.micro.update(etat='Calin parle', parle=False); oreille.vider(); continue
            if j.micro['etat'] == 'Calin parle': j.micro['etat'] = 'ecoute'
            j.micro['volume'] = max(float(np.sqrt(np.mean(bloc ** 2))), j.micro['volume'] * 0.85)
            son = oreille.decoupeur.ajouter(bloc); j.micro['parle'] = oreille.decoupeur.en_cours
            if son is None: continue
            j.micro['etat'] = 'je transcris'; t0 = time.time(); texte = E.comprendre(oreille.modele, son); j.duree_ecoute = time.time() - t0; j.micro['etat'] = 'ecoute'
            if not E.phrase_valable(texte): continue                          # un bruit, pas une phrase : on ne dit rien (club-house bruyant)
            j.micro['etat'] = 'je reflechis'; j.entendre(texte); j.micro['etat'] = 'ecoute'
            oreille.vider()
    except Exception as err: j.dire(f'L\'écoute s\'est arrêtée ({type(err).__name__} : {err}). Les touches marchent toujours.')
