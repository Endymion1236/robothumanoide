"""Essais de schemas.py (schémas des devoirs sur la tablette), sans réseau : python test_schemas.py."""
import re, sys
import schemas as S

essais = []
def essai(f):
    essais.append(f); return f

def refuse(type_, donnees='', svg=''):
    try: S.faire_schema(type_, donnees, svg)
    except S.SchemaRefuse: return True
    return False

@essai
def fractions():
    s = S.faire_schema('fraction', '3/4')
    assert s.count(S.COULEUR) == 3 and '3 / 4' in s          # 3 parts coloriées sur 4
    d = S.faire_schema('fraction', '5/4 disque')
    assert d.count("fill='" + S.COULEUR) == 5 and d.count('<path') == 8   # deux disques de 4 parts
    assert refuse('fraction', '3/0') and refuse('fraction', '40/12') and refuse('fraction', 'trois quarts')

@essai
def operations_sans_le_resultat():
    for op, interdit in (('347 + 258', '605'), ('12,5 - 3,75', '8,75'), ('47 x 23', '1081'), ('845 : 7', '120')):
        s = S.faire_schema('operation', op)
        chiffres = ''.join(re.findall(r'>(\d|,)</text>', s))
        assert interdit.replace(',', '') not in chiffres.replace(',', ''), (op, chiffres)
        assert s.startswith('<svg')
    assert refuse('operation', '4,5 x 3') and refuse('operation', '1234567890 + 1') and refuse('operation', 'deux plus deux')

@essai
def droite_graduee():
    s = S.faire_schema('droite', '0;3;0,5;1,25|2,5')
    assert '>A<' in s and '>B<' in s and '>0,5<' in s
    assert refuse('droite', '0;3;0,7') and refuse('droite', '0;3;0,5;4') and refuse('droite', '3;0;1')
    assert S.faire_schema('droite', '0;1;1/10;3/10').count('<line') == 12    # axe + 11 graduations

@essai
def tableau_de_numeration():
    s = S.faire_schema('numeration', '45 607,38')
    assert 'mille' in s and 'unités' in s and 'millions' not in s and 'dixi.' in s
    assert 'millions' in S.faire_schema('numeration', '3 045 607')
    assert refuse('numeration', '1,2345') and refuse('numeration', 'abc')

@essai
def dessin_de_claude_filtre():
    bon = "<svg viewBox='0 0 800 500'><line x1='0' y1='0' x2='100' y2='100' stroke='black'/></svg>"
    assert 'xmlns' in S.faire_schema('dessin', svg=bon)
    for mauvais in ("<svg><script>alert(1)</script></svg>", "<svg onload='x()'></svg>",
                    "<svg><image href='https://x.fr/a.png'/></svg>", 'pas un svg', '<svg>' + 'a' * 40000 + '</svg>'):
        assert refuse('dessin', svg=mauvais), mauvais
    assert S.faire_schema('effacer') is None and refuse('camembert')

@essai
def outil_bien_decrit():
    o = S.OUTIL_SCHEMA
    assert o['name'] == 'montrer_schema' and set(o['input_schema']['properties']['type']['enum']) == set(S.TYPES)

if __name__ == '__main__':
    echecs = 0
    for f in essais:
        try: f()
        except Exception as e:
            echecs += 1; print(f'❌ {f.__name__} : {e!r}')
    if echecs: sys.exit(f'{echecs} essai(s) en échec')
    print(f'✅ {len(essais)} essais passés')
