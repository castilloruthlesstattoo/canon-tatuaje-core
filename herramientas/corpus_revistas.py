#!/usr/bin/env python3
"""Cuenta los nombres de estilos en revistas de tatuaje escaneadas del Internet Archive.

Lee el texto reconocido (OCR) de cada número en memoria, cuenta y lo descarta: no guarda ni copia las revistas.
Uso: python corpus_revistas.py salida.json [contextos.json]
     python corpus_revistas.py --recalcula salida.json      (rehace la tabla con lo ya contado, sin volver a leer)
Solo hace falta Python 3. Tarda unos minutos.
"""
import collections, concurrent.futures as cf, datetime, json, re, sys, time, urllib.parse, urllib.request

AG = {'User-Agent': 'canon-tatuaje-core (medicion; https://github.com/castilloruthlesstattoo/canon-tatuaje-core)'}
G = r'[\s\-\u00ac\u2010-\u2014]*'      # espacio, guion o corte de linea entre dos partes de una palabra
g = r'[\s\-\u00ac\u2010-\u2014]+'
N = {  # nombre: (expresion, que cuenta)
 'american_traditional': (rf'\b(?:american{g}tra{G}di{G}tion{G}al|tra{G}di{G}tion{G}al{g}american)\b', 'American traditional'),
 'old_school': (rf'\bold{g}(?:school|skool)\b(?!{g}(?:year|building))', 'old school / old skool'),
 'new_school': (rf'\bnew{g}(?:school|skool)\b(?!{g}(?:year|for|of|building|university|district))', 'new school / new skool'),
 'neo_traditional': (rf'\bneo{G}tra{G}di{G}tion{G}al', 'neo-traditional'),
 'japanese': (r'\bjapanese\b', 'Japanese'),
 'oriental': (r'\boriental\b', 'Oriental'),
 'irezumi_horimono': (r'\b(?:irezumi|horimono|wabori|tebori)\b', 'irezumi, horimono, wabori, tebori'),
 'chicano': (r'\bchican[oa]s?\b', 'Chicano'),
 'black_and_gray': (rf"\b(?:black{G}(?:and|&|n|'n'){G}gr[ae]y|b\s?&\s?g)\b", 'black and gray'),
 'fine_line': (rf'\bfine{g}line(?:s|work)?\b(?!{g}between)|\bfineline\b', 'fine line (sin el giro "a fine line between")'),
 'single_needle': (rf'\bsingle{g}needle\b', 'single needle'),
 'realism': (rf'\b(?:photo|hyper){G}realis(?:m|tic)\b|\brealism\b|\brealistic{g}(?:tattoos?|portraits?|styles?|work|pieces?)\b|\b(?:best|most){g}realistic\b', 'realism, photo-realistic, realistic tattoo'),
 'portrait': (r'\bportrait(?:s|ure)?\b', 'portrait'),
 'biomechanical': (rf'\bbio{G}mech\w*', 'biomechanical'),
 'bio_organic': (rf'\bbio{G}organic', 'bio-organic'),
 'tribal': (r'\btribal\b', 'tribal'),
 'neo_tribal': (rf'\b(?:neo{G}tribal\w*|new{g}tribalis\w*)\b', 'neo-tribal, new tribalism'),
 'blackwork': (rf'\bblack{G}work(?!\w)', 'blackwork / black work'),
 'dotwork': (rf'\bdot{G}work(?!\w)', 'dotwork'),
 'stippling': (r'\bstippl\w*|\bpointillis\w*', 'stippling, pointillism'),
 'geometric': (r'\bgeometric\w*', 'geometric'),
 'ornamental': (r'\bornamental\b', 'ornamental'),
 'mandala': (r'\bmandalas?\b', 'mandala'),
 'celtic': (r'\bceltic\b', 'Celtic'),
 'lettering': (r'\blettering\b', 'lettering'),
 'old_english': (rf'\bold{g}english\b', 'Old English'),
 'illustrative': (r'\billustrative\b', 'illustrative'),
 'watercolor_style': (rf'\bwater{G}colou?r{g}(?:style|tattoos?|effect|look|technique)\b', 'watercolor style / tattoo / effect'),
 'trash_polka': (rf'\btrash{G}polka', 'trash polka'),
 'ignorant': (rf'\bignorant{g}(?:style|tattoo)\w*', 'ignorant style'),
 'cyber_sigilism': (rf'\bcyber{G}sigil\w*', 'cyber sigilism'),
}
RX = {k: re.compile(v[0], re.I) for k, v in N.items()}
LENG = {'en': r'\b(?:the|and|with)\b', 'es': r'\b(?:los|las|una|del|con)\b', 'it': r'\b(?:che|della|sono|anche)\b', 'pt': r'\b(?:não|uma|são|você)\b', 'fr': r'\b(?:les|des|est|dans|une)\b', 'de': r'\b(?:und|der|die|nicht)\b'}
# Fechas que el identificador no trae y se leen en el propio numero (Volume_N = revista Prick, gratuita, desde 2001)
ANIO = {'Prick_Magazine_02': 2011, 'Prick_Magazine_03': 2011, 'Prick_Magazine_06': 2012, 'Teen_Spirit_002': 2012, 'Teen_Spirit_005': 2012}
FUERA = re.compile(r'Inked_Girls|Calendar|Kalender|The_Japanese_Tattoo|Bizarre|MOVE_Magazine|Subculture', re.I)  # no son revistas de tatuaje

REPETIDOS = {'Skin_Deep_Tattoo_September_2015_UK': 'Skin_Deep_September_2015_UK'}  # el mismo numero (253), escaneado dos veces
FALSOS = {('Skin_Deep_2012-04', 'blackwork')}  # leido: habla de combinar rojo y negro, no del estilo

def pide(u, n=4):
    for k in range(n):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=AG), timeout=90) as r: return r.read()
        except Exception as e:
            err = e; time.sleep(3 * (k + 1))
    raise err
def busca(q):
    u = 'https://archive.org/advancedsearch.php?' + urllib.parse.urlencode({'q': q, 'fl[]': 'identifier', 'rows': 1000, 'output': 'json'})
    return [d['identifier'] for d in json.loads(pide(u))['response']['docs']]
def anio(i, t, d):
    m = re.match(r'Volume_(\d+)_', i)
    if m: return 2000 + int(m[1])
    if i in ANIO: return ANIO[i]
    if i == 'tburst0904': return 2004
    for s in (i, t, d):
        m = re.search(r'(19[6-9]\d|20[0-2]\d)', str(s))
        if m: return int(m[1])
    return None
def lee(i):
    m = json.loads(pide('https://archive.org/metadata/' + i)); M = m.get('metadata', {})
    fs = [f['name'] for f in m.get('files', []) if f['name'].endswith('djvu.txt')]
    t = ' '.join(pide(f'https://archive.org/download/{i}/' + urllib.parse.quote(f)).decode('utf-8', 'replace') for f in fs)
    L = t.lower(); lg = max(LENG, key=lambda k: len(re.findall(LENG[k], L))) if t else None
    cu, cx = {}, {}
    for k, r in RX.items():
        ms = list(r.finditer(t))
        if ms:
            cu[k] = len(ms); cx[k] = [re.sub(r'\s+', ' ', t[max(0, x.start() - 160):x.end() + 160]) for x in ms[:6]]
    y = anio(i, M.get('title', ''), M.get('date', ''))
    return {'id': i, 'titulo': M.get('title'), 'anio': y, 'idioma': lg, 'caracteres': len(t), 'cuenta': cu}, cx

TRAMOS = [('1986–1989', 1986, 1989), ('1997–2005', 1997, 2005), ('2007–2009', 2007, 2009), ('2010–2012', 2010, 2012), ('2013–2016', 2013, 2016)]
MIDE = 'En cuántos números de revista aparece cada nombre, no cuántos tatuajes hay de cada estilo.'
LIMITES = [
 'Cuenta también los anuncios, que se repiten de un número a otro, y algún uso corriente de la palabra («fine lines», «black work»).',
 'Es un mínimo: lo que el texto reconocido lee mal no se cuenta.',
 'Cada número vale uno, aunque algunos tengan muy poco texto.',
 'No es toda la prensa del tatuaje, sino lo digitalizado en el Internet Archive. De 2010 a 2012, un tercio es de una sola casa británica, la de Skin Deep.',
]
def guarda(R, E, sal):
    vistos = {}
    for a in R:
        k = (a['caracteres'] // 200, a['anio'], json.dumps(a['cuenta'], sort_keys=True))
        a['uso'] = 'sin texto' if not a['caracteres'] else 'fuera' if FUERA.search(a['id']) else 'duplicado' if k in vistos or a['id'] in REPETIDOS else 'sin fecha' if not a['anio'] else 'otro idioma' if a['idioma'] != 'en' else 'tabla'
        vistos.setdefault(k, a['id'])
    tabla = {'tramos': [], 'nombres': {k: [] for k in N}}
    for n, a, b in TRAMOS:
        S = [x for x in R if x['uso'] == 'tabla' and a <= x['anio'] <= b]; tabla['tramos'].append({'tramo': n, 'numeros': len(S)})
        for k in N: tabla['nombres'][k].append(sum(1 for x in S if k in x['cuenta'] and (x['id'], k) not in FALSOS))
    json.dump({'fecha': datetime.date.today().isoformat(), 'origen': 'https://archive.org/details/tattoomagazines', 'que_mide': MIDE, 'limites': LIMITES, 'nombres': {k: {'cuenta': v[1], 'expresion': v[0]} for k, v in N.items()}, 'tabla': tabla, 'numeros': sorted(R, key=lambda x: (x['anio'] or 0, x['id'])), 'sin_leer': E}, open(sal, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('leidos', len(R), 'fallos', len(E), collections.Counter(x['uso'] for x in R)); print(tabla['tramos'])
    for k, v in tabla['nombres'].items(): print(k, v)

def main():
    if sys.argv[1] == '--recalcula':
        d = json.load(open(sys.argv[2], encoding='utf-8')); return guarda(d['numeros'], d['sin_leer'], sys.argv[2])
    ids = sorted(set(busca('collection:tattoomagazines') + busca('collection:zines AND title:(tattoo OR "skin & ink" OR "skin and ink")')))
    R, X, E = [], {}, []
    with cf.ThreadPoolExecutor(5) as p:
        for f, i in [(p.submit(lee, i), i) for i in ids]:
            try: a, b = f.result(); R.append(a); X[i] = b
            except Exception as e: E.append([i, str(e)[:120]])
            if (len(R) + len(E)) % 25 == 0: print(len(R) + len(E), 'de', len(ids), flush=True)
    guarda(R, E, sys.argv[1])
    if len(sys.argv) > 2: json.dump(X, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
main()
