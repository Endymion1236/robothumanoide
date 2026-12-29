"""Schémas que Câlin affiche sur la tablette pendant les devoirs (demande de Nicolas, 29/12/2026, Ambre et Eliot en CM1).

Les schémas courants sont DESSINÉS PAR LE PROGRAMME (justes au pixel près, jamais la réponse) :
  fraction     « 3/4 », « 5/4 disque »                 → barres ou disques partagés, parts coloriées
  operation    « 347 + 258 », « 12,5 - 3,75 », « 47 x 23 », « 845 : 7 »  → opération posée, cases vides pour le résultat
  droite       « 0;3;0,5;1,25|2,5 »  (début;fin;pas;points)  → droite graduée, points A, B, C… à placer ou lire
  numeration   « 45 607,38 »                            → tableau de numération (classes, c d u, dixièmes…)
Pour le reste (géométrie, grammaire, frise…), Claude dessine lui-même : type « dessin », un SVG simple.
Le SVG est affiché comme une IMAGE (balise <img>) : un script éventuel n'y est jamais exécuté.
Module pur, sans réseau : essayé par test_schemas.py.
"""
import math, re

TYPES = ('fraction', 'operation', 'droite', 'numeration', 'dessin', 'effacer')
COULEUR, TRAIT, FOND, PALE = '#e8833a', '#5a4030', '#fffaf2', '#f6dcc4'
POLICE = "font-family='Comic Sans MS, Segoe UI, sans-serif'"
TAILLE_SVG_MAX = 30000

class SchemaRefuse(ValueError):
    pass

def _svg(l, h, corps):
    return (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {l:.0f} {h:.0f}' width='{l:.0f}' height='{h:.0f}'>"
            f"<rect width='100%' height='100%' fill='{FOND}'/>{corps}</svg>")

def _texte(x, y, t, taille=40, couleur=TRAIT, ancre='middle', gras=False):
    t = str(t).replace('&', '&amp;').replace('<', '&lt;')
    return (f"<text x='{x:.1f}' y='{y:.1f}' font-size='{taille}' fill='{couleur}' text-anchor='{ancre}' "
            f"{POLICE}{' font-weight=\"bold\"' if gras else ''}>{t}</text>")

def nombre(t):
    """« 2,5 », « 2.5 », « 3/4 », « -1 » → float. Lève SchemaRefuse sinon."""
    t = str(t).strip().replace(' ', '').replace('\u202f', '').replace(',', '.')
    m = re.fullmatch(r'(-?\d+)/(\d+)', t)
    if m:
        if int(m.group(2)) == 0:
            raise SchemaRefuse('division par zéro')
        return int(m.group(1)) / int(m.group(2))
    try:
        return float(t)
    except ValueError:
        raise SchemaRefuse(f'nombre illisible : {t}')

def ecrit(v):
    """2.5 → « 2,5 » ; 3.0 → « 3 »."""
    s = f'{v:.3f}'.rstrip('0').rstrip('.')
    return s.replace('.', ',')

# --- Fractions ------------------------------------------------------------------------------------
def fraction(donnees):
    m = re.fullmatch(r'\s*(\d+)\s*/\s*(\d+)\s*(disque|barre|rond|cercle)?\s*', donnees or '', re.I)
    if not m:
        raise SchemaRefuse('fraction attendue, par exemple « 3/4 » ou « 3/4 disque »')
    num, den = int(m.group(1)), int(m.group(2))
    if not (1 <= den <= 12) or not (0 <= num <= 3 * den):
        raise SchemaRefuse('dénominateur de 1 à 12, numérateur jusqu\'à 3 unités')
    disque = (m.group(3) or '').lower() in ('disque', 'rond', 'cercle')
    unites = max(1, math.ceil(num / den))
    corps, reste = [], num
    if disque:
        R, ecart = 110, 260
        l, h = 60 + ecart * unites, 360
        for u in range(unites):
            cx, cy = 40 + R + 10 + u * ecart, 150
            for i in range(den):
                a0, a1 = -math.pi / 2 + 2 * math.pi * i / den, -math.pi / 2 + 2 * math.pi * (i + 1) / den
                plein = COULEUR if i < reste else FOND
                if den == 1:
                    corps.append(f"<circle cx='{cx}' cy='{cy}' r='{R}' fill='{plein}' stroke='{TRAIT}' stroke-width='4'/>")
                else:
                    x0, y0, x1, y1 = cx + R * math.cos(a0), cy + R * math.sin(a0), cx + R * math.cos(a1), cy + R * math.sin(a1)
                    grand = 1 if a1 - a0 > math.pi else 0
                    corps.append(f"<path d='M{cx},{cy} L{x0:.1f},{y0:.1f} A{R},{R} 0 {grand} 1 {x1:.1f},{y1:.1f} Z' "
                                 f"fill='{plein}' stroke='{TRAIT}' stroke-width='4'/>")
            reste -= den
        ybas = 330
    else:
        lb, hb = min(720, 60 * den), 90
        l, h = lb + 80, 60 + unites * (hb + 30) + 80
        for u in range(unites):
            y = 40 + u * (hb + 30)
            for i in range(den):
                plein = COULEUR if i < reste else FOND
                corps.append(f"<rect x='{40 + i * lb / den:.1f}' y='{y}' width='{lb / den:.1f}' height='{hb}' "
                             f"fill='{plein}' stroke='{TRAIT}' stroke-width='4'/>")
            reste -= den
        ybas = h - 30
    corps.append(_texte(l / 2, ybas, f'{num} / {den}', 44, TRAIT, gras=True))
    return _svg(l, h, ''.join(corps))

# --- Opérations posées --------------------------------------------------------------------------------
OPERATEURS = {'+': '+', '-': '−', '−': '−', 'x': '×', 'X': '×', '*': '×', '×': '×', ':': '÷', '/': '÷', '÷': '÷'}

def operation(donnees):
    m = re.fullmatch(r'\s*([\d ,.]+?)\s*([+\-−xX*×:/÷])\s*([\d ,.]+?)\s*', donnees or '')
    if not m:
        raise SchemaRefuse('opération attendue, par exemple « 347 + 258 » ou « 845 : 7 »')
    a, op, b = m.group(1).replace(' ', '').replace('.', ','), OPERATEURS[m.group(2)], m.group(3).replace(' ', '').replace('.', ',')
    for n in (a, b):
        if not re.fullmatch(r'\d{1,9}(,\d{1,3})?', n):
            raise SchemaRefuse(f'nombre trop long ou mal écrit : {n}')
    if op in '×÷' and (',' in a or ',' in b):
        raise SchemaRefuse('multiplication et division posées : nombres entiers seulement')
    C, H = 60, 76                                   # largeur d'une colonne, hauteur d'une ligne
    if op == '÷':
        return _division(a, b, C, H)
    if op in '+−':
        ent = max(len(n.split(',')[0]) for n in (a, b))
        dec = max(len(n.split(',')[1]) if ',' in n else 0 for n in (a, b))
        cols = ent + dec + 1                       # +1 : la retenue qui dépasse à gauche
        def place(n):
            e, _, d = n.partition(',')
            return {cols - dec - len(e) + i: c for i, c in enumerate(e)} | {cols - dec + i: c for i, c in enumerate(d)}
        lignes = [place(a), place(b)]
        resultat_cols = cols
    else:
        cols = len(a) + len(b)
        lignes = [{cols - len(a) + i: c for i, c in enumerate(a)}, {cols - len(b) + i: c for i, c in enumerate(b)}]
        dec, resultat_cols = 0, cols
    x0, y0 = 40 + C, 40
    l = x0 + cols * C + 40
    corps = []
    # cases des retenues (petites, en pointillés)
    for j in range(cols - 1):
        corps.append(f"<rect x='{x0 + j * C + 14}' y='{y0}' width='{C - 28}' height='26' fill='none' stroke='#c9b8a6' "
                     f"stroke-width='2' stroke-dasharray='4 4' rx='4'/>")
    y = y0 + 40
    for k, ligne in enumerate(lignes):
        for j, c in ligne.items():
            corps.append(_texte(x0 + j * C + C / 2, y + H - 18, c, 52))
        if k == 1:
            corps.append(_texte(x0 - C / 2, y + H - 18, op, 52, COULEUR, gras=True))
        y += H
    if dec:                                         # virgules alignées
        for yy in range(2):
            corps.append(_texte(x0 + (cols - dec) * C, y0 + 40 + yy * H + H - 14, ',', 52))
    def trait(yy):
        corps.append(f"<line x1='{x0 - C}' y1='{yy}' x2='{x0 + cols * C}' y2='{yy}' stroke='{TRAIT}' stroke-width='5'/>")
    def cases(yy, n, decale=0):
        for j in range(cols - n - decale, cols - decale):
            corps.append(f"<rect x='{x0 + j * C + 6}' y='{yy + 8}' width='{C - 12}' height='{H - 16}' fill='#fff' "
                         f"stroke='{COULEUR}' stroke-width='3' stroke-dasharray='8 6' rx='8'/>")
    trait(y + 4)
    if op == '×' and len(b) > 1:                    # une ligne par chiffre du multiplicateur, puis le total
        for k in range(len(b)):
            cases(y + 10, len(a) + 1 + k if len(a) + 1 + k <= cols else cols)
            y += H
        trait(y + 6)
    cases(y + 10, resultat_cols)
    y += H + 30
    return _svg(l, y, ''.join(corps))

def _division(a, b, C, H):
    na, nb = len(a), len(b)
    q = max(1, na - nb + 1)
    gauche = 40
    x_barre = gauche + na * C + 30
    l = x_barre + max(nb, q) * C + 60
    y_haut = 40
    corps = [_texte(gauche + j * C + C / 2, y_haut + H - 18, c, 52) for j, c in enumerate(a)]
    corps += [_texte(x_barre + 20 + j * C + C / 2, y_haut + H - 18, c, 52) for j, c in enumerate(b)]
    hauteur = y_haut + H * 4
    corps.append(f"<line x1='{x_barre}' y1='{y_haut}' x2='{x_barre}' y2='{hauteur}' stroke='{TRAIT}' stroke-width='5'/>")
    corps.append(f"<line x1='{x_barre}' y1='{y_haut + H}' x2='{l - 30}' y2='{y_haut + H}' stroke='{TRAIT}' stroke-width='5'/>")
    for j in range(q):                              # cases du quotient
        corps.append(f"<rect x='{x_barre + 20 + j * C + 6}' y='{y_haut + H + 14}' width='{C - 12}' height='{H - 16}' "
                     f"fill='#fff' stroke='{COULEUR}' stroke-width='3' stroke-dasharray='8 6' rx='8'/>")
    return _svg(l, hauteur + 20, ''.join(corps))

# --- Droite graduée ----------------------------------------------------------------------------------
def droite(donnees):
    morceaux = [m.strip() for m in (donnees or '').split(';')]
    if len(morceaux) < 3:
        raise SchemaRefuse('droite attendue : « début;fin;pas » ou « début;fin;pas;point|point »')
    debut, fin, pas = (nombre(m) for m in morceaux[:3])
    points = [nombre(p) for p in morceaux[3].split('|') if p.strip()] if len(morceaux) > 3 and morceaux[3] else []
    if fin <= debut or pas <= 0:
        raise SchemaRefuse('la fin doit dépasser le début, et le pas être positif')
    n = round((fin - debut) / pas)
    if not 1 <= n <= 40 or abs(n * pas - (fin - debut)) > 1e-6:
        raise SchemaRefuse('il faut de 1 à 40 graduations tombant juste sur la fin')
    if len(points) > 6 or any(p < debut - 1e-9 or p > fin + 1e-9 for p in points):
        raise SchemaRefuse('6 points au plus, entre le début et la fin')
    l, ecart = 1000, 900 / n
    y, corps = 200, []
    corps.append(f"<line x1='40' y1='{y}' x2='{l - 30}' y2='{y}' stroke='{TRAIT}' stroke-width='5'/>")
    corps.append(f"<path d='M{l - 30},{y - 12} L{l - 10},{y} L{l - 30},{y + 12} Z' fill='{TRAIT}'/>")
    tous = n <= 20
    for i in range(n + 1):
        x = 50 + i * ecart
        grand = tous or i % 2 == 0 or i == n
        corps.append(f"<line x1='{x:.1f}' y1='{y - (18 if grand else 10)}' x2='{x:.1f}' y2='{y + (18 if grand else 10)}' "
                     f"stroke='{TRAIT}' stroke-width='4'/>")
        if grand and (i in (0, n) or n <= 12):
            corps.append(_texte(x, y + 60, ecrit(debut + i * pas), 32 if n <= 12 else 26))
    for k, p in enumerate(points):
        x = 50 + (p - debut) / pas * ecart
        lettre = chr(ord('A') + k)
        corps.append(f"<path d='M{x:.1f},{y - 20} L{x - 12:.1f},{y - 50} L{x + 12:.1f},{y - 50} Z' fill='{COULEUR}'/>")
        corps.append(_texte(x, y - 64, lettre, 40, COULEUR, gras=True))
    return _svg(l, 300, ''.join(corps))

# --- Tableau de numération --------------------------------------------------------------------------------
def numeration(donnees):
    n = (donnees or '').replace(' ', '').replace('\u202f', '').replace('.', ',')
    if not re.fullmatch(r'\d{1,9}(,\d{1,3})?', n):
        raise SchemaRefuse('nombre attendu, par exemple « 45 607,38 » (9 chiffres avant la virgule, 3 après)')
    ent, _, dec = n.partition(',')
    ent = ent.lstrip('0') or '0'
    classes = ['unités'] + (['mille'] if len(ent) > 3 else []) + (['millions'] if len(ent) > 6 else [])
    classes.reverse()
    colonnes = [(c, s) for c in classes for s in ('c', 'd', 'u')]
    dec_noms = ['dixièmes', 'centièmes', 'millièmes'][:len(dec)]
    C, H = 70, 70
    nb = len(colonnes) + len(dec_noms)
    l, x0, corps = 40 * 2 + nb * C, 40, []
    chiffres = {len(colonnes) - len(ent) + i: c for i, c in enumerate(ent)}
    chiffres |= {len(colonnes) + i: c for i, c in enumerate(dec)}
    y = 30
    for k, cl in enumerate(classes):                 # 1re ligne : les classes
        x = x0 + k * 3 * C
        corps.append(f"<rect x='{x}' y='{y}' width='{3 * C}' height='{H - 14}' fill='{PALE}' stroke='{TRAIT}' stroke-width='3'/>")
        corps.append(_texte(x + 1.5 * C, y + 40, cl, 26))
    if dec_noms:
        x = x0 + len(colonnes) * C
        corps.append(f"<rect x='{x}' y='{y}' width='{len(dec_noms) * C}' height='{H - 14}' fill='#e6efe0' "
                     f"stroke='{TRAIT}' stroke-width='3'/>")
        corps.append(_texte(x + len(dec_noms) * C / 2, y + 40, 'décimales' if len(dec_noms) > 1 else 'déc.', 22))
    y += H - 14
    entetes = [s for _, s in colonnes] + [d[:4] + '.' for d in dec_noms]
    for j in range(nb):                               # 2e ligne : c d u, dixièmes… ; 3e : les chiffres
        x = x0 + j * C
        corps.append(f"<rect x='{x}' y='{y}' width='{C}' height='{H - 20}' fill='#fff' stroke='{TRAIT}' stroke-width='3'/>")
        corps.append(_texte(x + C / 2, y + 34, entetes[j], 26 if j < len(colonnes) else 18))
        corps.append(f"<rect x='{x}' y='{y + H - 20}' width='{C}' height='{H + 10}' fill='#fff' stroke='{TRAIT}' stroke-width='3'/>")
        if j in chiffres:
            corps.append(_texte(x + C / 2, y + H + 42, chiffres[j], 54, COULEUR, gras=True))
    if dec_noms:                                      # la virgule : trait rouge entre unités et dixièmes
        x = x0 + len(colonnes) * C
        corps.append(f"<line x1='{x}' y1='{y}' x2='{x}' y2='{y + 2 * H - 10}' stroke='#c0392b' stroke-width='7'/>")
    return _svg(l, y + 2 * H + 20, ''.join(corps))

# --- Dessin libre de Claude ---------------------------------------------------------------------------------
INTERDIT = re.compile(r'<\s*(script|foreignobject|iframe|object|embed|image|use)\b|\bon\w+\s*=|javascript:|https?:|data:', re.I)

def dessin(svg):
    s = (svg or '').strip()
    if not s.lower().startswith('<svg') or not s.rstrip().lower().endswith('</svg>'):
        raise SchemaRefuse('le dessin doit être un SVG complet (<svg …> … </svg>)')
    if len(s) > TAILLE_SVG_MAX:
        raise SchemaRefuse('dessin trop long')
    if INTERDIT.search(s):
        raise SchemaRefuse('dessin refusé : script, lien ou image externe')
    if 'xmlns=' not in s[:300]:
        s = s.replace('<svg', "<svg xmlns='http://www.w3.org/2000/svg'", 1)
    return s

def faire_schema(type_, donnees='', svg=''):
    """→ texte SVG, ou None pour « effacer ». Lève SchemaRefuse si les données ne vont pas."""
    t = (type_ or '').strip().lower()
    if t == 'effacer':
        return None
    if t == 'fraction': return fraction(donnees)
    if t == 'operation': return operation(donnees)
    if t == 'droite': return droite(donnees)
    if t == 'numeration': return numeration(donnees)
    if t == 'dessin': return dessin(svg)
    raise SchemaRefuse(f'type de schéma inconnu : {type_}')

OUTIL_SCHEMA = {
    'name': 'montrer_schema',
    'description': "Afficher un schéma sur la tablette, à côté du visage de Câlin, pour aider l'enfant à comprendre. "
                   "fraction : donnees « 3/4 » ou « 3/4 disque ». operation : opération POSÉE sans le résultat, donnees "
                   "« 347 + 258 », « 12,5 - 3,75 », « 47 x 23 », « 845 : 7 ». droite : droite graduée, donnees "
                   "« début;fin;pas » ou « début;fin;pas;point|point » (points nommés A, B, C…). numeration : tableau de "
                   "numération, donnees « 45 607,38 ». dessin : un SVG simple écrit par toi dans svg (géométrie, frise, "
                   "phrase colorée…), gros traits et gros textes lisibles par un enfant, viewBox ≈ 800 × 500, sans image ni lien. "
                   "effacer : retire le schéma. Le schéma ne doit JAMAIS montrer la réponse de l'exercice.",
    'input_schema': {'type': 'object', 'properties': {
        'type': {'type': 'string', 'enum': list(TYPES)},
        'titre': {'type': 'string', 'description': 'titre court affiché au-dessus, ou chaîne vide'},
        'donnees': {'type': 'string', 'description': 'données du schéma selon le type, ou chaîne vide'},
        'svg': {'type': 'string', 'description': 'le SVG pour le type dessin, sinon chaîne vide'}},
        'required': ['type', 'titre', 'donnees', 'svg'], 'additionalProperties': False},
    'strict': True, 'eager_input_streaming': True,
}
