import json
import re
import urllib.error
import urllib.request
import numpy as np
SISTEMA = "Eres un asistente de selección de personal. Respondes en español y solo con base en los fragmentos de la hoja de vida que se te entregan. Cada afirmación sobre el candidato debe citar el fragmento que la respalda con su etiqueta, por ejemplo [F2]. Si un requisito no aparece en los fragmentos, escribe 'sin evidencia'; no lo supongas ni lo inventes."

def dividir_en_fragmentos(texto, max_caracteres=350):
    lineas = [l.strip() for l in texto.splitlines() if l.strip()]
    fragmentos, actual = ([], '')
    for linea in lineas:
        if actual and len(actual) + len(linea) + 1 > max_caracteres:
            fragmentos.append(actual)
            actual = linea
        else:
            actual = f'{actual} {linea}'.strip()
    if actual:
        fragmentos.append(actual)
    return fragmentos

def consultas_del_perfil(perfil):
    req = perfil['requisitos']
    consultas = [perfil['descripcion'], f"{req['experiencia_minima']} años de experiencia laboral", 'formación académica: ' + ', '.join(req['educacion'])]
    consultas += [f'conocimiento de {h}' for h in req['habilidades_tecnicas']]
    if perfil.get('palabras_clave'):
        consultas.append(', '.join(perfil['palabras_clave']))
    return consultas

def recuperar(modelo_embedding, texto_cv, perfil, por_consulta=2, maximo=8):
    fragmentos = dividir_en_fragmentos(texto_cv)
    if not fragmentos:
        return []
    emb_frag = modelo_embedding.modelo.encode(fragmentos, normalize_embeddings=True)
    emb_cons = modelo_embedding.modelo.encode(consultas_del_perfil(perfil), normalize_embeddings=True)
    similitud = emb_cons @ emb_frag.T
    mejor_puntaje = {}
    for fila in similitud:
        for i in np.argsort(-fila)[:por_consulta]:
            mejor_puntaje[int(i)] = max(mejor_puntaje.get(int(i), -1.0), float(fila[i]))
    elegidos = sorted(mejor_puntaje, key=lambda i: -mejor_puntaje[i])[:maximo]
    elegidos.sort()
    return [{'texto': fragmentos[i], 'similitud': mejor_puntaje[i]} for i in elegidos]

def armar_mensaje(perfil, fragmentos):
    req = perfil['requisitos']
    bloque = '\n'.join((f"[F{i}] {f['texto']}" for i, f in enumerate(fragmentos, 1)))
    return f"Cargo: {perfil['nombre']}\nDescripción: {perfil['descripcion']}\nRequisitos:\n- Experiencia mínima: {req['experiencia_minima']} años\n- Formación: {', '.join(req['educacion'])}\n- Habilidades técnicas: {', '.join(req['habilidades_tecnicas'])}\n\nFragmentos de la hoja de vida:\n{bloque}\n\nEscribe:\n1. Un párrafo de tres a cinco frases que explique por qué el candidato encaja o no en el cargo, con citas [F#].\n2. Una lista con cada requisito marcado como 'cumple', 'parcial' o 'sin evidencia', con la cita que lo respalda.\n3. Una frase final con tu recomendación.\n4. Como última línea, exactamente con este formato:\nVEREDICTO: experiencia=<cumple|no cumple>; formacion=<cumple|no cumple>; habilidades=<las habilidades requeridas con evidencia, separadas por comas, o ninguna>; recomendacion=<avanzar|no avanzar>"

def consultar_ollama(url, modelo, sistema, mensaje, temperatura=0.2, timeout=900):
    cuerpo = {'model': modelo, 'messages': [{'role': 'system', 'content': sistema}, {'role': 'user', 'content': mensaje}], 'stream': False, 'think': False, 'options': {'temperature': temperatura, 'num_ctx': 8192}}
    for intento in range(2):
        peticion = urllib.request.Request(url.rstrip('/') + '/api/chat', data=json.dumps(cuerpo).encode('utf-8'), headers={'Content-Type': 'application/json'})
        try:
            with urllib.request.urlopen(peticion, timeout=timeout) as r:
                respuesta = json.loads(r.read().decode('utf-8'))
            break
        except urllib.error.HTTPError as e:
            if intento == 0 and 'think' in e.read().decode('utf-8', 'ignore'):
                cuerpo.pop('think')
                continue
            raise
    texto = respuesta['message']['content']
    return re.sub('<think>.*?</think>', '', texto, flags=re.S).strip()

def verificar_citas(texto, n_fragmentos):
    citadas = sorted({int(n) for n in re.findall('\\[F(\\d+)\\]', texto)})
    validas = [n for n in citadas if 1 <= n <= n_fragmentos]
    invalidas = [n for n in citadas if n not in validas]
    return (validas, invalidas)

def leer_veredicto(texto, habilidades_requeridas):
    m = re.search('VEREDICTO:\\s*(.+)', texto, flags=re.I)
    if not m:
        return None
    campos = {}
    for parte in m.group(1).split(';'):
        if '=' in parte:
            clave, valor = parte.split('=', 1)
            campos[clave.strip().lower()] = valor.strip().strip('*.` ').lower()

    def si(clave, positivo):
        valor = campos.get(clave, '')
        return valor.startswith(positivo)
    texto_hab = re.sub('[\\s\\-]', '', campos.get('habilidades', ''))
    return {'experiencia': si('experiencia', 'cumple'), 'formacion': si('formacion', 'cumple') or si('formación', 'cumple'), 'habilidades': [h for h in habilidades_requeridas if h.lower() in texto_hab], 'avanzar': si('recomendacion', 'avanzar') or si('recomendación', 'avanzar')}

def servidor_disponible(url, modelo, timeout=5):
    try:
        with urllib.request.urlopen(url.rstrip('/') + '/api/tags', timeout=timeout) as r:
            nombres = [m['name'] for m in json.loads(r.read().decode('utf-8'))['models']]
    except (urllib.error.URLError, OSError, ValueError):
        return (False, 'no se pudo conectar con Ollama en ' + url)
    if modelo not in nombres and f'{modelo}:latest' not in nombres:
        return (False, f"el modelo '{modelo}' no está descargado (ollama pull {modelo})")
    return (True, '')

def justificar_candidatos(resultados, textos, perfil, modelo_embedding, config_rag):
    url = config_rag['url_ollama']
    modelo = config_rag['modelo_llm']
    ok, motivo = servidor_disponible(url, modelo)
    if not ok:
        print(f'⚠️  RAG desactivado: {motivo}')
        return []
    salida = []
    limite = config_rag.get('top_candidatos') or len(resultados)
    for candidato in resultados[:limite]:
        print(f"  🧠 Justificando: {candidato['archivo']} con {modelo}...")
        fragmentos = recuperar(modelo_embedding, textos[candidato['archivo']], perfil, por_consulta=config_rag['fragmentos_por_consulta'], maximo=config_rag['max_fragmentos'])
        if not fragmentos:
            continue
        texto = consultar_ollama(url, modelo, SISTEMA, armar_mensaje(perfil, fragmentos), temperatura=config_rag['temperatura'])
        validas, invalidas = verificar_citas(texto, len(fragmentos))
        salida.append({'archivo': candidato['archivo'], 'puntaje_total': candidato['puntaje_total'], 'justificacion': texto, 'fragmentos': fragmentos, 'citas_validas': validas, 'citas_invalidas': invalidas, 'veredicto': leer_veredicto(texto, perfil['requisitos']['habilidades_tecnicas'])})
    return salida

def escribir_reporte(justificaciones, perfil, modelo, ruta):
    with open(ruta, 'w', encoding='utf-8') as f:
        f.write(f"# Justificación de candidatos: {perfil['nombre']}\n\n")
        f.write(f'Generado con el modelo local `{modelo}` (Ollama). Cada afirmación cita un fragmento de la hoja de vida; los fragmentos están al final de cada candidato.\n\n')
        for i, j in enumerate(justificaciones, 1):
            f.write(f"## {i}. {j['archivo']} (puntaje {j['puntaje_total']:.3f})\n\n")
            f.write(j['justificacion'] + '\n\n')
            if not j['citas_validas']:
                f.write('> ⚠️ La respuesta no cita ningún fragmento; revísela con cuidado.\n\n')
            if j['citas_invalidas']:
                citas = ', '.join((f'[F{n}]' for n in j['citas_invalidas']))
                f.write(f'> ⚠️ Citas a fragmentos inexistentes: {citas}.\n\n')
            f.write('<details><summary>Fragmentos recuperados</summary>\n\n')
            for k, frag in enumerate(j['fragmentos'], 1):
                marca = '✔' if k in j['citas_validas'] else ' '
                f.write(f"- {marca} **[F{k}]** (similitud {frag['similitud']:.2f}) {frag['texto']}\n")
            f.write('\n</details>\n\n')
