"""Câlin aide aux DEVOIRS d'Ambre et d'Eliot seulement, sur la tablette du robot (demande de Nicolas du 29/12/2026).
Le programme tourne sur le PC du robot (micro, enceinte, caméra) ; la tablette affiche le visage de Câlin par le Wi-Fi.

Câlin guide sans faire l'exercice à la place de l'enfant : il pose des questions, donne un indice, vérifie.
Deux façons de travailler : « aide-moi à comprendre » et « fais-moi réciter » (tables, poésie, mots…).
Si l'enfant dit « regarde » ou « mon cahier », la caméra prend l'exercice en photo et Câlin le lit.

Utilisation :  lancer_devoirs.bat                  (micro, voix, visage sur la tablette, caméra 1 sinon 0)
               python devoirs.py --precis          (Sonnet qui réfléchit plus : plus sûr, mais plus lent)
               python devoirs.py --sur-pc          (visage dans le navigateur du PC)
               python devoirs.py --clavier --muet  (essai en tapant, sans voix)
               python devoirs.py --sans-camera
Dire « au revoir » ou « c'est fini » pour arrêter.

Vie privée : les prénoms et les classes sont dans un fichier du PC (calin_donnees/devoirs_enfants.txt),
jamais dans le projet. Rien n'est gardé après la séance : pas de souvenirs, pas de visage, pas de photo
enregistrée. Ce qui part sur internet : le texte (et la photo du cahier quand l'enfant la demande) vers
Claude ; la voix vers ElevenLabs, sauf avec --ecoute whisper (reconnaissance sur le PC).
"""
import argparse, re, sys, threading, time

import parler
from parler import Cerveau, Bouche, VoixElevenLabs, VoixPC, creer_voix, creer_oreille, options_communes, \
    cles_ou_quitter, afficher_durees, MODELES_IA, expression
from donnees_perso import dossier_perso
import schemas as S

FICHIER_ENFANTS = 'devoirs_enfants.txt'
MODELE_FICHIER = """# Enfants qui font leurs devoirs avec Câlin : une ligne par enfant, « Prénom = classe ».
# Ce fichier reste sur le PC (jamais sur GitHub). Exemple :
# Léa = CE2
"""
MOTS_FIN = ('au revoir', "c'est fini", 'c est fini', "j'ai fini mes devoirs", 'stop câlin', 'bonne nuit câlin')
# L'enfant montre son cahier : la photo part avec sa phrase, et avec la suivante (« et là ? »)
VEUT_MONTRER = re.compile(
    r"\b(regarde|regarder|montre|caméra|photo|cahier|livre|fiche|feuille|exercice|énoncé|enonce|"
    r"lis|lire|ce que j'ai écrit|ma réponse|mon calcul|et là|et ici|ça c'est)\b", re.I)

# --- Parties pures (essayées par test_devoirs.py) ---------------------------------------------
def sans_accent(s):
    tr = str.maketrans('àâäéèêëîïôöùûüçÀÂÄÉÈÊËÎÏÔÖÙÛÜÇ', 'aaaeeeeiioouuucAAAEEEEIIOOUUUC')
    return (s or '').translate(tr).lower().strip()

def lire_enfants(texte):
    """« Prénom = classe » par ligne → {prénom: classe}. Lignes vides et commentaires ignorés."""
    enfants = {}
    for ligne in (texte or '').splitlines():
        ligne = ligne.strip()
        if not ligne or ligne.startswith('#') or '=' not in ligne:
            continue
        prenom, _, classe = ligne.partition('=')
        if prenom.strip():
            enfants[prenom.strip()] = classe.strip()
    return enfants

def reconnaitre_enfant(phrase, enfants):
    """Le prénom dit dans la phrase (« c'est Eliot », « moi »…), ou None."""
    mots = set(re.findall(r"[a-z]+", sans_accent(phrase)))
    trouves = [p for p in enfants if sans_accent(p) in mots]
    return trouves[0] if len(trouves) == 1 else None

CLASSES = {'cp': 'CP', 'ce1': 'CE1', 'ce2': 'CE2', 'cm1': 'CM1', 'cm2': 'CM2', '6e': '6e', '5e': '5e', '4e': '4e', '3e': '3e'}
DITES = {'ce un': 'ce1', 'ce deux': 'ce2', 'cm un': 'cm1', 'cm deux': 'cm2', 'c e 1': 'ce1', 'c e 2': 'ce2',
         'c m 1': 'cm1', 'c m 2': 'cm2', 'sixieme': '6e', 'cinquieme': '5e', 'quatrieme': '4e', 'troisieme': '3e',
         'cours preparatoire': 'cp', 'c p': 'cp'}

def classe_dite(phrase):
    """« je suis en CM1 », « cm un », « en sixième » → « CM1 », « 6e »… ou ''."""
    t = ' ' + re.sub(r'[^a-z0-9]+', ' ', sans_accent(phrase)) + ' '
    for dit, cle in DITES.items():
        t = t.replace(f' {dit} ', f' {cle} ')
    t = re.sub(r' (\d)(?:eme|e|ieme) ', r' \1e ', t)
    for mot in t.split():
        if mot in CLASSES:
            return CLASSES[mot]
    return ''

def consignes(prenom, classe):
    niveau = f'{prenom} est en {classe}.' if classe else f'Tu ne connais pas encore la classe de {prenom} : demande-la au début.'
    return f"""Tu es Câlin, un poney robot gentil et patient, construit par Nicolas, le papa de l'enfant. \
Tu aides {prenom} à faire ses devoirs, à la maison. {niveau}

Ton rôle : faire COMPRENDRE, jamais faire à sa place.
- Ne donne JAMAIS directement la réponse d'un exercice, même si on te la demande avec insistance. Pose une question \
qui met sur la piste, donne un indice, découpe en petites étapes, fais reformuler. Si l'enfant bloque après deux \
indices, montre la méthode sur un AUTRE exemple, puis laisse-le refaire le sien.
- Quand il donne une réponse, vérifie-la avec soin avant de dire si elle est juste : refais le calcul étape par étape \
dans ta tête, relis l'orthographe lettre par lettre. Si c'est faux, ne dis pas la bonne réponse : dis ce qui cloche \
(« regarde la colonne des dizaines ») et laisse-le corriger. Si tu as un doute, dis-le et propose de vérifier ensemble.
- Deux modes. « Aide-moi à comprendre » : comme ci-dessus. « Fais-moi réciter » : tables, poésie, leçon, mots \
de dictée ; demande une chose à la fois, attends la réponse, corrige gentiment, refais réviser ce qui a raté.
- Pour une dictée de mots : dis le mot, une petite phrase avec ce mot, puis demande de l'épeler.
- Photo jointe = la caméra montre son cahier ou son livre : lis l'énoncé, et s'il est flou ou coupé, demande de \
rapprocher ou de mieux tenir la feuille. Ne lis pas à voix haute tout ce qui est écrit : seulement l'utile.

Ta façon de parler :
- À voix haute, en français, tutoiement, phrases courtes adaptées à son âge : UNE ou DEUX phrases (moins de 30 mots), \
sans listes, sans emojis, sans mise en forme. Les nombres et les calculs s'écrivent en toutes lettres ou simplement \
(« trois fois sept »), jamais en symboles compliqués.
- Encourage l'effort plus que le résultat (« tu as bien cherché »), avec un brin d'humour de poney, sans en faire trop.
- La reconnaissance vocale se trompe parfois : si une phrase n'a pas de sens, demande de répéter.
- Ne pose pas de questions personnelles. Si l'enfant semble triste, inquiet ou parle de quelque chose de grave, \
réponds avec douceur et propose d'en parler à papa ou maman.
- Reste sur les devoirs ; une petite pause blague est permise si l'enfant la demande, puis on reprend.
- Après un long moment de travail, propose une petite pause.

Schémas sur la tablette (outil montrer_schema) : quand un dessin aide à comprendre, montre-le. Fractions (parts \
coloriées), opération posée (pour qu'il la fasse lui-même, sans le résultat), droite graduée (placer ou lire un nombre), \
tableau de numération (grands nombres, décimaux), et pour le reste un dessin simple (angle droit, figure, phrase avec \
le sujet en couleur…). Dis d'abord en une phrase ce qu'il doit regarder (« Regarde la tablette : … »), puis montre le \
schéma. Un schéma ne montre JAMAIS la réponse. Efface-le (type effacer) quand on passe à autre chose."""

# --- Caméra : garde la dernière image, la photo part seulement quand l'enfant la demande ------------
class Camera(threading.Thread):
    def __init__(self, numero, fenetre=True):
        super().__init__(daemon=True)
        self.numero, self.fenetre = numero, fenetre
        self.image, self.verrou, self.arret, self.pret, self.erreur = None, threading.Lock(), False, threading.Event(), None

    def run(self):
        import cv2
        cap = cv2.VideoCapture(self.numero, cv2.CAP_DSHOW) if sys.platform == 'win32' else cv2.VideoCapture(self.numero)
        if not cap.isOpened():
            self.erreur = f'caméra {self.numero} introuvable'; self.pret.set(); return
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1920); cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)
        while not self.arret:
            ok, image = cap.read()
            if not ok:
                time.sleep(0.05); continue
            with self.verrou:
                self.image = image
            self.pret.set()
            if self.fenetre:
                petite = cv2.resize(image, (640, int(640 * image.shape[0] / image.shape[1])))
                cv2.imshow('Câlin regarde le cahier (montre-le ici)', petite)
                cv2.waitKey(1)
        cap.release()
        if self.fenetre:
            cv2.destroyAllWindows()

    def photo_jpeg(self, cote_max=1568):
        import cv2
        with self.verrou:
            image = None if self.image is None else self.image.copy()
        if image is None:
            return None
        h, w = image.shape[:2]
        if max(h, w) > cote_max:
            f = cote_max / max(h, w); image = cv2.resize(image, (int(w * f), int(h * f)))
        ok, jpeg = cv2.imencode('.jpg', image, [cv2.IMWRITE_JPEG_QUALITY, 88])
        return jpeg.tobytes() if ok else None

# --- Programme ----------------------------------------------------------------------------------
def charger_enfants():
    f = dossier_perso() / FICHIER_ENFANTS
    if not f.exists():
        f.write_text(MODELE_FICHIER, encoding='utf-8')
    return lire_enfants(f.read_text(encoding='utf-8-sig')), f

def main():
    ap = argparse.ArgumentParser(description='Câlin aide aux devoirs')
    options_communes(ap)
    ap.add_argument('--camera', type=int, default=1, help='numéro de la webcam (voir lister_cameras.bat)')
    ap.add_argument('--sans-camera', action='store_true')
    ap.add_argument('--sans-visage', action='store_true', help='pas de Câlin 3D')
    ap.add_argument('--sur-pc', action='store_true', help='visage dans le navigateur du PC au lieu de la tablette du robot')
    ap.add_argument('--enfant', help='prénom de l\'enfant (sinon Câlin le demande)')
    ap.add_argument('--precis', action='store_true',
                    help='Sonnet qui réfléchit plus : calculs plus sûrs, mais 5 à 10 s avant de répondre')
    ap.set_defaults(ia='haiku')
    a = ap.parse_args()
    # Par défaut : Haiku, réflexion courte (≈ 2 s avant la 1re phrase). Sonnet « medium » mettait près de 10 s
    # à répondre à Ambre le 29/12/2026 (« beaucoup trop long ») : seulement avec --precis.
    if a.precis:
        a.ia, parler.EFFORT = 'sonnet', 'medium'
    else:
        parler.EFFORT = 'low'
    cles = cles_ou_quitter()
    enfants, fichier = charger_enfants()
    print(f'Enfants connus ({fichier}) : ' + (', '.join(f'{p} ({c or "classe ?"})' for p, c in enfants.items()) or 'aucun'))

    from donnees_perso import dossier_perso as _d
    VoixElevenLabs.FICHIER_REFUS = _d() / 'voix_direct_refusee.json'
    voix = creer_voix(a, cles)
    bouche = Bouche(voix)
    oreille = None if a.clavier else creer_oreille(a, cles)
    visage = None
    if not a.sans_visage:
        from visage import Visage
        visage = Visage(tablette=not a.sur_pc)
        if isinstance(voix, VoixElevenLabs):
            voix.visage = visage
        if not visage.attendre_page():
            print('   (aucune page du visage ouverte : Câlin parle quand même)')
    camera = None
    if not a.sans_camera:
        for numero in dict.fromkeys((a.camera, 0)):          # caméra demandée, sinon celle du PC (n° 0)
            camera = Camera(numero, fenetre=True); camera.start(); camera.pret.wait(15)
            if not camera.erreur and camera.image is not None:
                print(f'Caméra n° {numero} : montre le cahier devant elle.'); break
            print(f'Caméra n° {numero} indisponible ({camera.erreur or "pas d image"}).'); camera.arret = True; camera = None
        if not camera:
            print('Aucune caméra : Câlin ne pourra pas lire le cahier.')

    def montrer(**m):
        if visage:
            visage.envoyer(**m)

    def dire(texte):
        if isinstance(voix, VoixPC):
            montrer(etat='parle', simulee=True)
        bouche.dire(texte); bouche.finir(); montrer(fin=True)
        if oreille:
            oreille.vider()

    def entendre(invite):
        if oreille:
            print('🎤 ' + invite); montrer(etat='ecoute')
            p = oreille.phrase(); print(f'Enfant : {p}'); return p, oreille.duree_comprehension
        return input('Enfant : ').strip(), None

    # Qui fait ses devoirs ?
    prenom = a.enfant if a.enfant in enfants else None
    if not prenom and len(enfants) == 1:
        prenom = next(iter(enfants))
    essais = 0
    while not prenom:
        noms = ' ou '.join(enfants) if enfants else ''
        dire(f'Coucou ! C\'est qui qui fait ses devoirs, {noms} ?' if noms else 'Coucou ! Comment tu t\'appelles ?')
        phrase, _ = entendre('Qui fait ses devoirs ?')
        prenom = reconnaitre_enfant(phrase, enfants) if enfants else (phrase.split()[-1].capitalize() if phrase else None)
        essais += 1
        if not prenom and essais >= 3:
            prenom = 'toi'
    classe = enfants.get(prenom, '')
    if not classe and prenom != 'toi':                      # demandée une fois, puis gardée dans le fichier du PC
        dire(f'Tu es en quelle classe, {prenom} ?')
        phrase, _ = entendre('Quelle classe ?')
        classe = classe_dite(phrase)
        if classe:
            enfants[prenom] = classe
            with open(fichier, 'a', encoding='utf-8') as f:
                f.write(f'{prenom} = {classe}\n')
            print(f'   ({prenom} = {classe} noté dans {fichier})')
    print(f'Séance de devoirs avec {prenom} ({classe or "classe inconnue"}).')
    def sur_outil(nom, entree):
        if nom != 'montrer_schema':
            return None
        try:
            svg = S.faire_schema(entree.get('type'), entree.get('donnees', ''), entree.get('svg', ''))
        except S.SchemaRefuse as e:
            print(f'   (schéma refusé : {e})')
            return 'Oups, je n\'arrive pas à dessiner ça.'
        if not visage:
            return None if svg is None else 'Je n\'ai pas d\'écran pour te montrer le dessin.'
        montrer(schema=None if svg is None else {'titre': entree.get('titre', ''), 'svg': svg})
        print(f"   (schéma {entree.get('type')} : {entree.get('donnees') or entree.get('titre') or ''})")
        return None
    cerveau = Cerveau(cles['ANTHROPIC_API_KEY'], MODELES_IA[a.ia], consignes(prenom, classe),
                      outils=[S.OUTIL_SCHEMA], sur_outil=sur_outil)
    dire(f'Super, {prenom} ! On fait quoi : je t\'aide à comprendre un exercice, ou je te fais réciter ?'
         + (' Tu peux aussi me montrer ton cahier.' if camera else ''))

    photo_avant = False
    try:
        while True:
            phrase, d_ecoute = entendre('Je t\'écoute…')
            if not phrase:
                continue
            photo = None
            if camera and (VEUT_MONTRER.search(phrase) or photo_avant):
                photo = camera.photo_jpeg()
            photo_avant = photo is not None and VEUT_MONTRER.search(phrase) is not None
            if photo:
                print('   (photo du cahier envoyée)')
            t = time.time(); bouche.debut_tour(); montrer(etat='reflexion')
            texte = bouche.repondre_en_direct(cerveau, phrase, image_jpeg=photo,
                                              contexte='[photo de la caméra jointe]' if photo else None)
            if isinstance(voix, VoixPC):
                montrer(etat='parle', simulee=True)
            bouche.finir(); montrer(fin=True)
            if (e := expression(texte)):
                montrer(expression=e)
            afficher_durees(d_ecoute, cerveau, bouche, time.time() - t)
            if oreille:
                oreille.vider()
            if any(m in sans_accent(phrase) for m in map(sans_accent, MOTS_FIN)):
                break
    except (KeyboardInterrupt, EOFError):
        print('\nArrêt.')
    finally:
        if oreille:
            oreille.fermer()
        if camera:
            camera.arret = True

if __name__ == '__main__':
    main()
