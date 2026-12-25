#!/usr/bin/env python3
"""Construye las exportaciones del canon a partir de datos.json + ficha.md de cada estilo.
Uso: construir.py [--salida RUTA] [--version X.Y.Z] [--fecha AAAA-MM-DD]"""
import json, os, re, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import validar as V
def arg(n, d): return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d
OUT = arg('--salida', '/mnt/user-data/outputs/canon/export' if os.path.isdir('/mnt/user-data/outputs/canon') else 'salida'); VER = arg('--version', '2.0.0'); FECHA = arg('--fecha', '2026-12-25')
ORDEN = ['✅', '📏', '📰', '⚠️', '🔎', '🛠']
carga = lambda n: json.load(open(f'{AQUI}/{n}', encoding='utf-8'))
def peor(ms):
    ms = [m.replace('≠', '') for m in ms if m]
    return max(ms, key=lambda m: ORDEN.index(m)) if ms else 'sin marca'

D, malos = {}, []
for sid in V.IDS:
    if not os.path.exists(f'{V.RAIZ}/{sid}/datos.json'): continue
    d, E, A, M = V.validar(sid)
    if E: malos.append((sid, E)); continue
    D[sid] = d
if malos:
    for s, e in malos: print('✗', s, len(e), 'errores:', e[:3])
    if '--forzar' not in sys.argv: sys.exit(1)
B = {}
for sid in V.BASES:
    if not os.path.exists(f'{V.RAIZ}/{sid}/datos.json'): continue
    d, E, A, M = V.validar(sid)
    if E: print('✗', sid, E[:3]); sys.exit(1)
    B[sid] = d
TODO = {**B, **D}
NOM = carga('nombres.json'); FAM = carga('familias.json'); famde = {e: f for f in FAM for e in f['estilos']}
REV = carga('corpus-revistas.json')
MARCA = {a['id']: a['marca'] for d in TODO.values() for a in d['afirmaciones']}
PRUEBA = {a['id']: a['prueba'] for d in TODO.values() for a in d['afirmaciones']}

# ---------- registro único de fuentes ----------
FU, avisos = {}, []
LEC = ['catalogo', 'extracto', 'parcial', 'integra']
for sid, d in TODO.items():
    mejor = {}
    for a in d['afirmaciones']:
        for c in a.get('citas', []): mejor[c['fuente']] = max(mejor.get(c['fuente'], 'catalogo'), c['lectura'], key=LEC.index)
    for f in d['fuentes']:
        g = FU.setdefault(f['id'], {k: f.get(k) for k in ('id', 'apa', 'anio', 'clase', 'motivo_clase', 'grupo', 'tipo', 'idioma', 'url', 'acceso')} | {'lectura': 'catalogo', 'estilos': []})
        if g['clase'] != f['clase']: avisos.append(f"clase distinta en {f['id']}: {g['clase']} / {f['clase']} ({sid})")
        if g['grupo'] != f['grupo']: avisos.append(f"grupo distinto en {f['id']}: {g['grupo']} / {f['grupo']} ({sid})")
        g['estilos'].append(sid); g['lectura'] = max(g['lectura'], mejor.get(f['id'], 'catalogo'), key=LEC.index)
porurl = {}
for f in FU.values():
    u = re.sub(r'^https?://(www\.)?|/$', '', f['url'] or '')
    if u: porurl.setdefault(u, []).append(f['id'])
for u, ids in porurl.items():
    if len(ids) > 1: avisos.append(f'misma dirección, varios id: {ids}')

# ---------- JSON para apps ----------
def parte(x):
    r = {'texto': x['texto'], 'verificacion': peor([MARCA.get(i) for i in x.get('af', [])]), 'af': x.get('af', [])}
    for k in ('ambito', 'politica_relacionada', 'nota'):
        if x.get(k): r[k] = x[k]
    return r
def bloque(l):
    p = [parte(x) for x in l]
    return {'texto': ' '.join(x['texto'].rstrip('.') + '.' for x in p), 'verificacion': peor([x['verificacion'] for x in p if x['verificacion'] != 'sin marca']), 'partes': p}
def estilo(d):
    o = {k: d[k] for k in ('id', 'nombre', 'alias', 'clase')}
    o['familia'] = famde[d['id']]['id']; o['version_ficha'] = d['version_ficha']; o['actualizado'] = d['fecha']
    o['nivel_verificacion'] = d['nivel_verificacion']; o['presencia_en_listas'] = next({'listas': e['listas'], 'de': e['de']} for e in NOM['estilos'] if e['ficha'] == d['id'])
    for e in NOM['desde_cuando']:
        if e['ficha'] == d['id']: o['desde_cuando'] = {k: e[k] for k in ('visible', 'donde', 'sentido', 'af')}
    c = {}
    for a in d['afirmaciones']: c[a['marca'].replace('≠', '')] = c.get(a['marca'].replace('≠', ''), 0) + 1
    o['recuento_de_pruebas'] = {m: c.get(m, 0) for m in ORDEN}
    o['en_10_segundos'] = d['en_10_segundos']
    o['etiqueta'] = parte(d['etiqueta'])
    o['cronologia'] = [{**{k: x[k] for k in ('visible', 'inicio', 'fin', 'hecho')}, 'verificacion': peor([MARCA.get(i) for i in x.get('af', [])]), 'af': x.get('af', [])} for x in d['cronologia']]
    o['maestros'] = [{**{k: x.get(k, '') for k in ('nombre', 'vida', 'papel')}, 'verificacion': peor([MARCA.get(i) for i in x.get('af', [])]), 'af': x.get('af', [])} for x in d['maestros']]
    o['principios'] = {k: bloque(v) for k, v in d['principios'].items() if v}
    o['rasgos_habituales'] = [parte(x) for x in d['rasgos_habituales']]
    o['senales_para_revisar'] = [parte(x) for x in d['senales_para_revisar']]
    o['perfil_visual'] = d['perfil_visual']
    o['numeros'] = []
    for n in d['numeros']:
        m = peor([MARCA.get(i) for i in n.get('af', [])])
        o['numeros'].append({'parametro': n['parametro'], 'valor': n['valor'], 'verificacion': m, 'validado': m == '✅' and n['valor'] is not None, 'nota': n.get('nota', ''), 'af': n.get('af', []), **{k: n[k] for k in ('alcance', 'ambito') if n.get(k)}})
    o['vocabulario'] = d['vocabulario']
    o['relaciones'] = [{'tipo': r['tipo'], 'con': r['con'], 'texto': r['texto'], 'verificacion': peor([MARCA.get(i) for i in r.get('af', [])]), 'af': r.get('af', [])} for r in d['relaciones']]
    o['vecinos'] = sorted({r['con'] for r in d['relaciones']} | {s for s, x in D.items() for r in x['relaciones'] if r['con'] == d['id']})
    o['piezas_de_referencia'] = d['piezas_de_referencia']
    o['propiedad_intelectual'] = d['propiedad_intelectual']; o['sensibilidad'] = d['sensibilidad']
    for k in ('subestilos', 'tradiciones_vivas', 'terminos_relacionados', 'informacion_legal', 'notas_estilo', 'salud_informacion_cliente', 'nota_sentidos'):
        if d.get(k): o[k] = d[k]
    mesa = B['del-encargo-a-la-piel']['por_estilo'][d['id']]; o['en_la_mesa'] = {k: parte(mesa[k]) for k in ('primero', 'vigila')}
    o['vacios'] = d['vacios']
    return o
def base(d):
    return {**{k: d[k] for k in ('id', 'nombre', 'clase', 'ambito', 'version_ficha')}, 'actualizado': d['fecha'], 'nivel_verificacion': d['nivel_verificacion'], 'en_10_segundos': d['en_10_segundos'],
            'apartados': {k: [parte(x) for x in l] for k, l in d['apartados'].items()},
            'avisos_para_apps': [{**{k: x[k] for k in ('cuando', 'aviso', 'accion')}, 'verificacion': peor([MARCA.get(i) for i in x['af']]), 'af': x['af']} for x in d['avisos_para_apps']], 'vacios': d['vacios']}
CAB = carga('cabecera.json')
APP = [{k: x[k] for k in ('nombre', 'otros_nombres', 'clase', 'va_a', 'nota', 'politica') if k in x} for x in NOM['nombres']]
LEYENDA = {'✅': 'dos o más fuentes independientes, una al menos de clase A o B; o documento oficial sobre lo que él mismo acredita', '📏': 'medición u observación propia de Ruthless, sin revisión externa',
 '📰': 'solo fuentes del sector del tatuaje (dos o más independientes)', '⚠️': 'una sola fuente independiente', '🔎': 'pendiente: sin cita válida', '🛠': 'convención de taller, sin fuente',
 'verificacion': 'si hay varias pruebas, es la más débil', 'validado': 'true solo si todas sus pruebas son ✅', 'valor null': 'no hay valor: no rellenar ni estimar',
 'af': 'identificadores de las afirmaciones que lo respaldan; el detalle y las fuentes están en datos/afirmaciones.json y datos/fuentes.json'}
RES = {'version': VER, 'fecha': FECHA, 'fuente': 'CANON-TATUAJE-CORE',
 'esquema': {'cambia_respecto_a': '2026-12-23', 'compatibilidad': 'Se conservan las claves que ya existían; las nuevas se añaden. En Blackwork, rasgos_habituales pasa de objeto a lista, y en numeros la rama va en ambito y no en el nombre del parámetro.',
  'cambios': ['version pasa a ser semántica (2.0.0) y la fecha va en fecha', 'cada dato remite a sus afirmaciones con af', 'nuevo por estilo: clase, familia, en_10_segundos, etiqueta, cronologia, maestros, perfil_visual, relaciones, vecinos, piezas_de_referencia, sensibilidad, recuento_de_pruebas, vacios',
   'nuevo global: base_comun (piel, curación, tintas y avisos para apps, comunes a todos los estilos), familias, mapa_relaciones, clave_identificacion, regla_de_clasificacion, escalas_perfil_visual', '2.1.0: base_proceso (del encargo al retoque) e indice_de_nombres (adónde va cada nombre); por estilo, en_la_mesa y presencia_en_listas', '2.2.0: por estilo, desde_cuando (uso más antiguo leído del nombre)', 'estilos nuevos', 'las marcas las calcula un programa a partir de las fuentes']},
 'estado': 'Aprobado internamente, con nivel de verificación declarado. Sin revisión externa por personas todavía.', **CAB,
 'leyenda_verificacion': LEYENDA,
 'regla_de_clasificacion': carga('regla.json'), 'escalas_perfil_visual': carga('escalas.json'),
 'politicas_globales': carga('politicas.json'), 'base_comun': base(B['piel-y-oficio']), 'base_proceso': base(B['del-encargo-a-la-piel']), 'indice_de_nombres': APP, 'familias': [{**f, 'estilos': [e for e in f['estilos'] if e in D]} for f in FAM],
 'mapa_relaciones': [{'de': s, 'tipo': r['tipo'], 'a': r['con'], 'verificacion': peor([MARCA.get(i) for i in r.get('af', [])])} for s, d in D.items() for r in d['relaciones']],
 'clave_identificacion': carga('clave.json'), 'estilos': [estilo(d) for d in D.values()]}
os.makedirs(f'{OUT}/datos', exist_ok=True)
def escribe(n, o): json.dump(o, open(f'{OUT}/{n}', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(RES, open(f'{OUT}/canon-resumido.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
escribe('datos/fuentes.json', {'version': VER, 'fecha': FECHA, 'clases': {'A': 'documento u objeto de época, ley, patente, registro, academia, catálogo de museo o archivo', 'B': 'autor y medio de calidad ajenos al tatuaje', 'C': 'sector del tatuaje, o fuente que habla de su propio mérito', 'X': 'solo para localizar; no cuenta'},
 'lectura': {'integra': 'texto completo', 'parcial': 'pasajes literales', 'extracto': 'resumen de una herramienta', 'catalogo': 'solo la ficha bibliográfica'}, 'fuentes': sorted(FU.values(), key=lambda f: f['id'])})
escribe('datos/afirmaciones.json', {'version': VER, 'fecha': FECHA, 'codigo': 'letra = clase de la mejor fuente · cifra = fuentes independientes (3 = tres o más) · * = apoyo leído solo en extracto · ≠ = hay fuente en contra · M = medición propia · T = taller · P = pendiente',
 'afirmaciones': [{k: a[k] for k in ('id', 'seccion', 'tipo', 'texto', 'origen', 'marca', 'prueba', 'citas') if k in a} for d in TODO.values() for a in d['afirmaciones']]})

# ---------- Markdown ----------
def demote(t, n): return re.sub(r'^(#{1,5}) ', lambda m: '#' * (len(m.group(1)) + n) + ' ', t, flags=re.M)
def ficha(s):
    t = open(f'{V.RAIZ}/{s}/ficha.md', encoding='utf-8').read()
    t = re.sub(r'\s*\(?[^().\n]*`?(dosier|cambios-v\d+|ficha-v\d+|auditoria-\d+)[^().\n`]*`?[^().\n]*\)?', '', t) if False else t
    return re.sub(r'\n{3,}', '\n\n', t).strip()
ancla = lambda t: re.sub(r'[^\w\s-]', '', t.lower()).replace(' ', '-')
EJES = [('linea_peso', 'Peso de línea'), ('linea_modulacion', 'Línea variable'), ('negro', 'Negro'), ('color', 'Color'), ('degradado', 'Degradado'), ('detalle', 'Detalle'), ('figuracion', 'Realismo'), ('deformacion', 'Deformación'), ('simetria', 'Simetría'), ('cobertura', 'Cobertura')]
def tabla_perfil():
    o = ['| Estilo | ' + ' | '.join(n for _, n in EJES) + ' |', '|---|' + '---|' * len(EJES)]
    for d in D.values(): o.append(f"| {d['nombre']} | " + ' | '.join(str(d['perfil_visual'][k]['valor']) + {'medicion': ' 📏', 'fuente': '', 'taller': ''}[d['perfil_visual'][k]['base']] for k, _ in EJES) + ' |')
    return '\n'.join(o)
def clave_md():
    c = carga('clave.json'); o = [f"*{c['caracter']}*\n"]
    for p in c['pasos']:
        o.append(f"**{p['n']}. {p['pregunta']}**\n")
        for r in p['respuestas']: o.append(f"- {r['si']} → " + (f"paso {r['paso']}" if 'paso' in r else ' o '.join('**' + (D[e]['nombre'] if e in D else e) + '**' for e in r['estilos'])))
        o.append('')
    return '\n'.join(o)
LEY = '\n'.join(['| Marca | Significado |', '|---|---|'] + [f'| {m} | {LEYENDA[m][0].upper()+LEYENDA[m][1:]} |' for m in ORDEN] + ['| ≠ | Hay una fuente válida que lo contradice |'])
USO = f"> **Las normas de estilo orientan y nunca sirven para rechazar un diseño.** Los valores 🛠 y 📏 tampoco son límites.\n>\n> **Información legal** a {FECHA[8:]}-{FECHA[5:7]}-{FECHA[:4]}. No es asesoramiento legal.\n"
reg = carga('regla.json')
REGLA = '\n'.join(f"{i}. **{p['clase']}**: {p['criterio']}" for i, p in enumerate(reg['pasos'], 1))
def indice():
    o = []
    for f in FAM:
        e = [x for x in f['estilos'] if x in D]
        if e: o.append(f"- **{f['nombre']}:** " + ' · '.join(f"[{D[x]['nombre']}](#{ancla(D[x]['nombre'])})" for x in e))
    return '\n'.join(o)
total = len(MARCA); cu = {}
for m in MARCA.values(): cu[m.replace('≠', '')] = cu.get(m.replace('≠', ''), 0) + 1
RECU = ' · '.join(f'{m} {cu.get(m, 0)}' for m in ORDEN)
def completo():
    o = ['# CANON-TATUAJE-CORE · Canon completo de estilos de tatuaje', '', f'**Versión {VER}** · {FECHA} · {len(D)} estilos y {len(B)} fichas base · {total} afirmaciones con su prueba · {len(FU)} fuentes registradas', '',
         'Aprobado internamente. Todavía sin revisión externa por personas.', '', USO, '## Índice por familias', '', indice(), '', '## Leyenda', '', LEY, '', f'Recuento actual: {RECU}.', '',
         '## Qué es un estilo y qué no', '', reg['texto'], '', REGLA, '', '## Clave de identificación', '', clave_md(), '', '## Comparador visual', '', 'Escala de 0 a 4. Es criterio de taller salvo donde lleva 📏.', '', tabla_perfil(), '']
    for s, d in B.items(): o += ['---', '', f"## {d['nombre']}: base común a todos los estilos", '', demote(re.sub(r'^# .*\n', '', ficha(s)), 1), '']
    for s, d in D.items(): o += ['---', '', f"## {d['nombre']}", '', demote(re.sub(r'^# .*\n', '', ficha(s)), 1), '']
    return '\n'.join(o) + '\n'
def secc(t, n):
    m = re.search(rf'^## {n}\. [^\n]*\n(.*?)(?=^## |\Z)', t, re.M | re.S); return re.sub(r'\n---\s*$', '', m.group(1).strip()) if m else ''
def academia():
    o = ['# Ruthless Academy · Fichas didácticas de estilos de tatuaje', '', f'**Fuente:** CANON-TATUAJE-CORE {VER} · {FECHA}', '', 'Todo sale del canon; aquí no se añade ningún dato. Cada marca dice cuánto está probado lo que lees: distinguir un hecho de una atribución o de una costumbre de taller forma parte de lo que se aprende.', '',
         USO, '> Los vetos de términos se aplican solo al **generar imágenes**: no limitan estas clases.', '', '## Índice', '', indice(), '', '## Leyenda', '', LEY, '', '## Qué es un estilo y qué no', '', REGLA, '', '## Ejercicio: clave de identificación', '', clave_md(), '']
    for s, d in B.items(): o += ['---', '', f"## {d['nombre']}: base común a todos los estilos", '', demote(re.sub(r'^# .*\n', '', ficha(s)).split('## ANEXO')[0], 1).strip(), '']
    for s, d in D.items():
        t = ficha(s); usos = {}
        for a in d['afirmaciones']:
            for c in a.get('citas', []): usos[c['fuente']] = usos.get(c['fuente'], 0) + 1
        top = sorted([f for f in d['fuentes'] if f['clase'] in 'AB' and usos.get(f['id'])], key=lambda f: (-usos[f['id']], f['clase']))[:8]
        o += ['---', '', f"## {d['nombre']}", '', '### En 10 segundos', '', secc(t, 0), '', '### Historia y maestros', '', secc(t, 1), '', '### Principios técnicos', '', secc(t, 2), '', '### Rasgos habituales y señales para revisar', '', secc(t, 3), '',
              '### Vocabulario técnico (inglés — español)', '', secc(t, 5), '', '### Para ampliar', ''] + [f"{i}. {f['apa']}" for i, f in enumerate(top, 1)] + ['']
    return '\n'.join(o) + '\n'
TF = {**{s: d['nombre'] for s, d in D.items()}, **{s: d['nombre'] for s, d in B.items()}}
def fechas():
    T = REV['tabla']; tr = T['tramos']; n = T['nombres']; tot = sum(x['numeros'] for x in tr)
    V = [('Tribal', 'tribal'), ('Black and gray', 'black_and_gray'), ('Japanese', 'japanese'), ('Oriental', 'oriental'), ('Fine line', 'fine_line'), ('Old school', 'old_school'), ('American traditional', 'american_traditional'), ('New school', 'new_school'), ('Neo-traditional', 'neo_traditional'), ('Realism', 'realism'), ('Biomechanical', 'biomechanical'), ('Blackwork', 'blackwork'), ('Dotwork', 'dotwork'), ('Geometric', 'geometric'), ('Illustrative', 'illustrative'), ('Chicano', 'chicano'), ('Ornamental', 'ornamental'), ('Trash polka', 'trash_polka'), ('Ignorant style', 'ignorant'), ('Cyber sigilism', 'cyber_sigilism')]
    return ['## Desde cuándo consta cada nombre', '', 'Es lo más antiguo que se ha leído, no el origen. Cada fecha está en su ficha, con la fuente.', '', '| Estilo | Desde | Dónde | Qué quería decir |', '|---|---|---|---|'] + [f"| {x['nombre']} | {x['visible']} | {x['donde']} | {x['sentido']} |" for x in NOM['desde_cuando']] + ['',
            'El japonés queda fuera: es un nombre de origen, no una etiqueta con fecha.', '', '## Nombres que han cambiado de sentido', ''] + [f"- **{x['nombre']}.** {x['texto']}" for x in NOM['cambios_de_sentido']] + ['',
            f'## En las revistas, de {tr[0]["tramo"][:4]} a {tr[-1]["tramo"][-4:]}', '', f'Medición propia 📏: en cuántos números sale cada nombre, de {tot} números de revistas de tatuaje en inglés leídos en el Internet Archive. No dice cuántos tatuajes hay de cada estilo. Es un mínimo: lo que el texto reconocido lee mal no se cuenta. Cada número vale uno, aunque tenga muy poco texto. Entran también los anuncios, que se repiten, y algún uso corriente de la palabra. Antes de 2010 hay pocos números: orientan, no prueban. De 2010 a 2012, un tercio es de una sola casa británica, la de *Skin Deep*. El método y las cuentas, en `datos/corpus-revistas.json`.', '',
            '| Nombre | ' + ' | '.join(f"{x['tramo']} ({x['numeros']})" for x in tr) + ' |', '|---|' + '---|' * len(tr)] + [f"| {a} | " + ' | '.join(str(y) for y in n[k]) + ' |' for a, k in V] + ['',
            '- **Black and gray** y **fine line** salen en los cinco números de los 80. El primero sigue en la mayoría; el segundo baja a dos de diez hacia 2008 y después vuelve a subir.', '- **Tribal** pasa de uno de cinco, en los 80, a diez de once entre 1997 y 2005.', '- **Blackwork** y **new school** pesan más en la casa de *Skin Deep*: de 2010 a 2012 son suyos 12 de los 15 números con el primero y 36 de los 69 con el segundo.', '- **New school** no sale en los 80; **dotwork** no sale antes de 2010, y **neo-traditional** apenas.', '',
            '## Qué premiaban los concursos', '', 'Categorías que nombran un aspecto. Se dejan fuera las de tamaño, zona, color o conjunto.', '', '| Año | Concurso | Categorías | Fuente |', '|---|---|---|---|'] + [f"| {x['anio']} | {x['concurso']} | {x['categorias_de_estilo']} | {x['fuente']} |" for x in NOM['concursos']] + ['',
            'En los ocho concursos leídos de 1994 a 2002 no hay premio para japonés, new school, biomecánico ni neotradicional. Lo más cercano al tradicional es «Nostalgic», una vez; en 1995, un foro pone «traditional» entre sus ejemplos de categorías, sin decir si es el americano.', '']
def nombres():
    e = NOM['estilos']; L_ = NOM['listas']; n = {l['id']: l for l in L_}
    va = lambda x: '; '.join(TF[v['ficha']] + (f" ({v['rama']})" if v.get('rama') else '') for v in x['va_a']) or 'ninguna ficha'
    def como(x):
        g = {}
        for v in x['nombre_en_cada_lista'].values(): g.setdefault(re.sub(r'[\s-]', '', v.lower()).rstrip('s'), []).append(v)
        return ', '.join(max(sorted(set(l)), key=l.count) for l in sorted(g.values(), key=lambda l: (-len(l), l[0])))
    trib = sum(any('ribal' in y for y in l['nombres']) for l in L_)
    o = ['# Nombres de estilos: quién usa cuál y adónde va cada uno', '', f'**Versión {VER}** · {FECHA}', '', 'El mismo tatuaje se llama de varias maneras, y no todo lo que se pide como «estilo» lo es. Aquí está qué nombre usan ' + str(len(L_)) + ' listas publicadas entre 1997 y 2026, y a qué ficha del canon va cada nombre.', '',
         '> Que un nombre salga en una lista prueba que circula, no que sea un estilo coherente. El recuento es propio 📏. A qué clase pertenece cada nombre es criterio del canon 🛠, con la regla de `canon-completo.md`.', '',
         '## Los dieciséis del canon, en ' + str(len(L_)) + ' listas', '', '| Estilo | Listas | Cómo lo llaman |', '|---|---|---|'] + [f"| {x['nombre']} | {x['listas']} de {x['de']} | {como(x)} |" for x in e] + ['',
         '- **Tres están en todas:** japonés, realismo y tradicional americano.', '- **El chicano sale con su nombre en dos.** Las demás listas hablan de negro y gris o de realismo, sin decir de dónde viene.', '- **Cyber sigilism e ignorant** apenas salen: en dos listas y en una.', '',
         *fechas(),
         '## Por qué no hay ficha de «tribal»', '', f'Es uno de los nombres más repetidos: está en {trib} de las {len(L_)} listas. Pero junta dos cosas distintas:', '', '- **Tradiciones vivas** de pueblos concretos: maorí, samoana, kalinga, iban. No son un estilo que se elige. El canon las nombra y no las ofrece.', '- **Un movimiento occidental de los años 80**, el «New Tribalism», de negro grueso que sigue el cuerpo. Está en la ficha Blackwork.', '', 'Si alguien lo pide, pregunta cuál de las dos quiere.', '',
         '## Adónde va cada nombre', '', '| Nombre | También | Qué es | Ficha | Nota |', '|---|---|---|---|---|'] + [f"| {x['nombre']} | {', '.join(x['otros_nombres']) or '—'} | {x['clase']} | {va(x)} | {x.get('nota', '')} |" for x in sorted(NOM['nombres'], key=lambda x: x['nombre'].lower().replace('á','a').replace('é','e'))] + ['',
         '## Las listas', '', '| Año | De quién | Clase | Entradas | Referencia |', '|---|---|---|---|---|'] + [f"| {l['anio']} | {l['de_quien']} | {l['clase']} | {len(l['nombres'])} | {l['referencia']} {l['url']} |" for l in L_] + ['', 'Clase: A, academia; B, autor o medio ajeno al sector, o tesis de quien también tatúa; C, sector. Los nombres de cada lista, sin sus subtítulos, están en `datos/nombres.json`.']
    return '\n'.join(o) + '\n'
escribe('datos/corpus-revistas.json', REV); escribe('datos/nombres.json', {'version': VER, 'fecha': FECHA, **{k: v for k, v in NOM.items() if k != 'version_datos'}}); open(f'{OUT}/NOMBRES.md', 'w', encoding='utf-8').write(nombres())
open(f'{OUT}/canon-completo.md', 'w', encoding='utf-8').write(completo()); open(f'{OUT}/canon-academia.md', 'w', encoding='utf-8').write(academia())
print(f'{len(D)} estilos y {len(B)} fichas base · {total} afirmaciones · {len(FU)} fuentes · {RECU}')
for a in avisos: print('  aviso', a)
