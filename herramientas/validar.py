#!/usr/bin/env python3
"""Valida datos.json y ficha.md de uno o varios estilos y CALCULA la marca de prueba de cada afirmación.
Uso: validar.py <id> [<id> ...] | --todos   [--raiz RUTA] [--detalle]"""
import json, os, re, sys

RAIZ = os.environ.get('CANON_RAIZ') or ('/mnt/user-data/outputs/canon' if os.path.isdir('/mnt/user-data/outputs/canon') else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'fichas'))
IDS = ['tradicional-americano','japones','blackwork','chicano','gotico-blackletter','neotradicional','fine-line','ornamental-mandala',
       'realismo','new-school','acuarela','trash-polka','biomecanico','cyber-sigilism','ignorant','ilustrativo']
BASES = ['piel-y-oficio', 'del-encargo-a-la-piel']   # fichas comunes a todos los estilos
ENUM = dict(
 clase={'estilo','subestilo','familia'}, tipo_af={'hecho','atribucion','leyenda','tecnica','oficial','catalogo','valoracion'},
 seccion={'etiqueta','historia','maestros','tecnica','motivos','normas','numeros','propiedad_intelectual','legal','salud','relaciones'},
 origen={'publicada','convencion_taller','medicion_propia'}, rol={'apoya','matiza','disputa'}, lectura={'integra','parcial','extracto','catalogo'},
 clase_f={'A','B','C','X'},
 tipo_f={'libro','capitulo','articulo','tesis','museo','objeto','ley','patente','registro','sentencia','prensa','prensa_sector','guia_sector','convencion','web_artista','entrevista','documental','catalogo','informe','fabricante'},
 rel={'deriva_de','influido_por','subestilo_de','se_confunde_con','comparte_recursos_con'}, base={'medicion','fuente','taller'},
 sens={'ninguna','baja','media','alta'})
EJES = ['linea_peso','linea_modulacion','negro','color','degradado','detalle','figuracion','deformacion','simetria','cobertura']
CLAVES = ['id','nombre','alias','clase','familia','version_ficha','fecha','nivel_verificacion','en_10_segundos','etiqueta','cronologia','maestros','principios',
          'rasgos_habituales','senales_para_revisar','perfil_visual','numeros','vocabulario','relaciones','piezas_de_referencia','propiedad_intelectual','sensibilidad','vacios','fuentes','afirmaciones']
CLAVES_BASE = ['id','nombre','clase','version_ficha','fecha','nivel_verificacion','en_10_segundos','apartados','avisos_para_apps','vacios','fuentes','afirmaciones']
PRIORIDAD = re.compile(r'\b(invent[oóa]\w*|el primer(o)?\b|la primera\b|primer[oa]? en\b|padre de|madre de|pioner[oa] absolut|cre[oó] el estilo)', re.I)

def clase(cita, fuentes):
    k = fuentes[cita['fuente']]['clase']
    return 'C' if cita.get('interesada') and k in 'AB' else k

def calcular(af, fuentes):
    """Devuelve (marca con emoji, código corto)."""
    if af['origen'] == 'medicion_propia': return '📏', 'M'
    if af['origen'] == 'convencion_taller': return '🛠', 'T'
    def calc(lecturas):
        v = [c for c in af.get('citas', []) if c['rol'] == 'apoya' and c['lectura'] in lecturas and c.get('localizador') and c['fuente'] in fuentes and clase(c, fuentes) in 'ABC']
        g = {}
        for c in v:
            gr = fuentes[c['fuente']]['grupo']; g[gr] = min(g.get(gr, 'Z'), clase(c, fuentes))
        return (min(g.values()), len(g)) if g else None
    todo = calc({'integra', 'parcial', 'extracto'}); directo = calc({'integra', 'parcial'})
    contra = any(c['rol'] == 'disputa' and c['lectura'] != 'catalogo' and c['fuente'] in fuentes and clase(c, fuentes) in 'ABC' for c in af.get('citas', []))
    if not todo: return '🔎' + ('≠' if contra else ''), 'P'
    k, n = todo
    if k in 'AB' and n >= 2: m = '✅'
    elif k == 'A' and af['tipo'] in ('oficial', 'catalogo'): m = '✅'
    elif n >= 2: m = '📰'
    else: m = '⚠️'
    return m + ('≠' if contra else ''), f'{k}{min(3, n)}' + ('*' if todo != directo else '') + ('≠' if contra else '')

def pal(t): return len(re.findall(r'\S+', t or ''))

def validar(sid, raiz=RAIZ, detalle=False):
    E, A = [], []
    d = json.load(open(f'{raiz}/{sid}/datos.json', encoding='utf-8'))
    base = d.get('clase') == 'base'
    for k in (CLAVES_BASE if base else CLAVES):
        if k not in d: E.append(f'falta la clave «{k}»')
    if E: return d, E, A, {}
    if d['id'] != sid: E.append('id distinto de la carpeta')
    if not base and d['clase'] not in ENUM['clase']: E.append('clase no válida')
    F = {}
    for f in d['fuentes']:
        for k in ('id','apa','clase','motivo_clase','grupo','tipo','url'):
            if k not in f: E.append(f"fuente {f.get('id')}: falta {k}")
        if f['id'] in F: E.append(f"fuente repetida {f['id']}")
        if not re.match(r'^src:[a-z0-9-]+$', f['id']): E.append(f"id de fuente no válido {f['id']}")
        if f.get('clase') not in ENUM['clase_f']: E.append(f"clase de fuente no válida {f['id']}")
        if f.get('tipo') not in ENUM['tipo_f']: E.append(f"tipo de fuente no válido {f['id']}: {f.get('tipo')}")
        if 'wikipedia' in (f.get('url') or '').lower() and f.get('clase') != 'X': E.append(f"Wikipedia no puede contar: {f['id']}")
        F[f['id']] = f
    AF, usadas, marcas = {}, set(), {}
    for a in d['afirmaciones']:
        i = a.get('id', '?')
        if i in AF: E.append(f'afirmación repetida {i}')
        AF[i] = a
        if not re.match(rf'^{sid}/af/\d{{3}}$', i): E.append(f'id de afirmación no válido {i}')
        for k, en in (('seccion','seccion'),('tipo','tipo_af'),('origen','origen')):
            if a.get(k) not in ENUM[en]: E.append(f'{i}: {k} no válido ({a.get(k)})')
        if pal(a.get('texto')) > 50: A.append(f'{i}: texto de {pal(a["texto"])} palabras (máx. 45)')
        if a.get('origen') == 'publicada' and not a.get('citas'): A.append(f'{i}: publicada sin citas (saldrá 🔎)')
        for c in a.get('citas', []):
            if c.get('fuente') not in F: E.append(f"{i}: cita a fuente inexistente {c.get('fuente')}"); continue
            usadas.add(c['fuente'])
            if c.get('rol') not in ENUM['rol']: E.append(f'{i}: rol no válido')
            if c.get('lectura') not in ENUM['lectura']: E.append(f'{i}: lectura no válida ({c.get("lectura")})')
            if not c.get('localizador'): A.append(f"{i}: cita a {c['fuente']} sin localizador (no cuenta)")
        if any(e.startswith(i) for e in E): continue
        m, cod = calcular(a, F); a['marca'], a['prueba'] = m, cod; marcas[i] = m
        if a.get('marca_ficha') and a['marca_ficha'].replace('️','') != m.replace('️',''): E.append(f"{i}: la ficha dice {a['marca_ficha']} y sale {m} ({cod}) · {a['texto'][:70]}")
        if PRIORIDAD.search(a['texto']) and a['tipo'] not in ('atribucion','leyenda') and m[0] not in '✅📏': A.append(f'{i}: prioridad sin prueba suficiente ({cod}): {a["texto"][:80]}')
    for f in F:
        if f not in usadas and F[f]['clase'] != 'X': A.append(f'fuente sin usar {f}')
    def refs(lista, donde, obliga=True):
        for x in lista:
            r = x.get('af') if isinstance(x, dict) else None
            if obliga and not r: A.append(f'{donde}: sin afirmación que lo respalde: {json.dumps(x, ensure_ascii=False)[:70]}')
            for i in (r or []):
                if i not in AF: E.append(f'{donde}: remite a {i}, que no existe')
    if base:
        def ajena(i):   # una ficha base puede apoyarse en afirmaciones de otra ficha
            s = i.split('/')[0]; q = f'{raiz}/{s}/datos.json'
            return s != sid and os.path.exists(q) and any(a['id'] == i for a in json.load(open(q, encoding='utf-8'))['afirmaciones'])
        AF.update({i: None for l in d['apartados'].values() for x in l for i in x['af'] if ajena(i)})
        AF.update({i: None for e in d.get('por_estilo', {}).values() for x in e.values() for i in x['af'] if ajena(i)})
        for k, l in d['apartados'].items(): refs(l, f'apartados.{k}')
        for k, e in d.get('por_estilo', {}).items():
            if k not in IDS: E.append(f'por_estilo: estilo desconocido {k}')
            refs(list(e.values()), f'por_estilo.{k}')
        refs(d['avisos_para_apps'], 'avisos')
        citadas = {i for l in d['apartados'].values() for x in l for i in x['af']}
        for i in marcas:
            if i not in citadas: A.append(f'{i}: no la usa ningún apartado')
        return texto(sid, raiz, d, E, A, marcas, AF)
    refs([d['etiqueta']], 'etiqueta'); refs(d['cronologia'], 'cronologia'); refs(d['maestros'], 'maestros')
    for k in ('linea','color','sombreado','composicion','motivos'):
        if k not in d['principios']: E.append(f'principios: falta {k}')
        else: refs(d['principios'][k], f'principios.{k}')
    refs(d['rasgos_habituales'], 'rasgos'); refs(d['senales_para_revisar'], 'señales'); refs(d['numeros'], 'numeros', False)
    refs(d['relaciones'], 'relaciones'); refs(d['piezas_de_referencia'], 'piezas', False)
    for r in d['relaciones']:
        if r['tipo'] not in ENUM['rel']: E.append(f"relación no válida {r['tipo']}")
        if r['con'] not in IDS: E.append(f"relación con estilo desconocido {r['con']}")
    for e in EJES:
        v = d['perfil_visual'].get(e)
        if not v or not isinstance(v.get('valor'), int) or not 0 <= v['valor'] <= 4 or v.get('base') not in ENUM['base']: E.append(f'perfil_visual.{e} no válido')
    s = d['en_10_segundos']
    if pal(s['que_es']) > 38: A.append(f"en_10_segundos.que_es: {pal(s['que_es'])} palabras")
    if not 3 <= len(s['se_reconoce_por']) <= 5: A.append('se_reconoce_por: tienen que ser de 3 a 5')
    for x in s['no_confundir_con']:
        if x['id'] not in IDS: E.append(f"no_confundir_con: {x['id']} desconocido")
    if d['sensibilidad'].get('nivel') not in ENUM['sens']: E.append('sensibilidad no válida')
    if not 10 <= len(d['vocabulario']) <= 16: A.append(f"vocabulario: {len(d['vocabulario'])} términos (10–15)")
    if not 25 <= len(AF) <= 85: A.append(f'{len(AF)} afirmaciones (25–85)')
    return texto(sid, raiz, d, E, A, marcas, AF)

def texto(sid, raiz, d, E, A, marcas, AF):
    p = f'{raiz}/{sid}/ficha.md'
    if os.path.exists(p):
        t = open(p, encoding='utf-8').read(); cuerpo = t.split('## ANEXO')[0]
        n = pal(cuerpo)
        if n > 1500: E.append(f'ficha: {n} palabras (máx. 1.500)')
        if '## ANEXO' not in t: E.append('ficha: falta «## ANEXO DE FUENTES»')
        for h in ('## 0.','## 1.','## 2.','## 3.','## 4.','## 5.','## 6.','## 7.'):
            if h not in cuerpo: E.append(f'ficha: falta el apartado {h}')
        for q in re.findall(r'[«“"]([^»”"]{20,400})[»”"]', cuerpo):
            if pal(q) >= 15: E.append(f'ficha: cita literal de {pal(q)} palabras: «{q[:60]}…»')
        todo = json.dumps(d, ensure_ascii=False)
        for y in sorted(set(re.findall(r'\b(1[4-9]\d\d|20[0-2]\d)\b', cuerpo))):
            if y not in todo: A.append(f'ficha: el año {y} no está en datos.json')
        for v in d.get('vocabulario', []):
            if v['en'].lower() not in cuerpo.lower(): A.append(f"vocabulario: «{v['en']}» no está en la ficha")
    else: E.append('falta ficha.md')
    return d, E, A, marcas

if __name__ == '__main__':
    ar = [a for a in sys.argv[1:] if not a.startswith('--')]
    raiz = RAIZ
    if '--raiz' in sys.argv: raiz = sys.argv[sys.argv.index('--raiz') + 1]; ar = [a for a in ar if a != raiz]
    if '--todos' in sys.argv: ar = [i for i in BASES + IDS if os.path.exists(f'{raiz}/{i}/datos.json')]
    mal = 0
    for sid in ar:
        try: d, E, A, M = validar(sid, raiz)
        except Exception as e: print(f'✗ {sid}: {type(e).__name__}: {e}'); mal += 1; continue
        c = {}
        for m in M.values(): c[m] = c.get(m, 0) + 1
        print(f"{'✗' if E else '✓'} {sid}: {len(M)} afirmaciones, {len(d.get('fuentes', []))} fuentes · " + ' '.join(f'{k} {v}' for k, v in sorted(c.items())))
        for e in E: print('   ERROR', e)
        for a in A: print('   aviso', a)
        mal += bool(E)
        if '--detalle' in sys.argv:
            for a in d['afirmaciones']: print('    ', a['id'][-3:], a.get('marca'), a.get('prueba'), a['texto'][:110])
    sys.exit(1 if mal else 0)
