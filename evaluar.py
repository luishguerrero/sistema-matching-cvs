#!/usr/bin/env python3
import sys
import tempfile
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent / 'datos' / 'ejemplos'))
from comparador import ComparadorPerfiles
from crear_cvs_ficticios import crear
import cvs_ficticios
import cvs_ficticios_validacion
from embedding import ModeloEmbedding
from procesador import ProcesadorCVs

def proporcion(a, b):
    return a / b if b else float('nan')

def metricas_binarias(pred, real):
    vp = sum((p and r for p, r in zip(pred, real)))
    fp = sum((p and (not r) for p, r in zip(pred, real)))
    fn = sum((r and (not p) for p, r in zip(pred, real)))
    vn = sum((not p and (not r) for p, r in zip(pred, real)))
    return {'exactitud': proporcion(vp + vn, len(real)), 'precision': proporcion(vp, vp + fp), 'sensibilidad': proporcion(vp, vp + fn), 'vp': vp, 'fp': fp, 'fn': fn, 'vn': vn}

def metricas_habilidades(pred, real):
    vp = fp = fn = 0
    for p, r in zip(pred, real):
        p = {h.lower() for h in p}
        r = {h.lower() for h in r}
        vp += len(p & r)
        fp += len(p - r)
        fn += len(r - p)
    precision, sensibilidad = (proporcion(vp, vp + fp), proporcion(vp, vp + fn))
    f1 = proporcion(2 * precision * sensibilidad, precision + sensibilidad)
    return {'precision': precision, 'sensibilidad': sensibilidad, 'f1': f1}

def orden_correcto(puntajes, aptos):
    pares = [(a, b) for a, ea in zip(puntajes, aptos) for b, eb in zip(puntajes, aptos) if ea and (not eb)]
    return proporcion(sum((a > b for a, b in pares)), len(pares))

def evaluar_reglas(procesador, modelo, comparador, carpeta, CVS):
    req = comparador.perfil['requisitos']
    perfil_emb = modelo.generar_embedding(comparador.perfil['descripcion'])
    umbral = comparador.config['config_sistema']['umbral_aceptacion']
    filas, textos = ([], {})
    for cv in CVS:
        texto = procesador.extraer_texto(carpeta / cv['archivo'])
        textos[cv['archivo']] = texto
        try:
            habilidades = procesador.extraer_habilidades(texto, req['habilidades_tecnicas'])
        except TypeError:
            habilidades = procesador.extraer_habilidades(texto)
        datos = {'experiencia': procesador.extraer_experiencia(texto), 'educacion': procesador.extraer_educacion(texto), 'habilidades': habilidades, 'similitud_semantica': float(modelo.calcular_similitud(perfil_emb, modelo.generar_embedding(texto)))}
        puntaje = comparador.calcular_puntaje(datos)
        filas.append({'archivo': cv['archivo'], 'etiqueta': cv['etiqueta'], 'experiencia': datos['experiencia'], 'posgrado': any((datos['educacion'].get(n, False) for n in req['educacion'])), 'habilidades': habilidades, 'puntaje_total': float(puntaje['total']), 'cumple_perfil': bool(puntaje.get('cumple_perfil', puntaje['total'] >= umbral))})
    return (filas, textos)

def resumen_reglas(filas, minimo):
    real = [f['etiqueta'] for f in filas]
    return {'experiencia': metricas_binarias([f['experiencia'] >= minimo for f in filas], [r['experiencia'] >= minimo for r in real]), 'error_años': sum((abs(f['experiencia'] - r['experiencia']) for f, r in zip(filas, real))) / len(filas), 'posgrado': metricas_binarias([f['posgrado'] for f in filas], [r['posgrado'] for r in real]), 'habilidades': metricas_habilidades([f['habilidades'] for f in filas], [r['habilidades'] for r in real]), 'decision': metricas_binarias([f['cumple_perfil'] for f in filas], [r['apto'] for r in real]), 'orden': orden_correcto([f['puntaje_total'] for f in filas], [r['apto'] for r in real])}

def evaluar_rag(filas, textos, comparador, modelo, minimo):
    import rag
    config = dict(comparador.config['rag'], top_candidatos=None)
    inicio = time.time()
    salida = rag.justificar_candidatos(filas, textos, comparador.perfil, modelo, config)
    duracion = time.time() - inicio
    if not salida:
        return (None, [])
    por_archivo = {s['archivo']: s for s in salida}
    real, ver = ([], [])
    sin_veredicto = 0
    for f in filas:
        s = por_archivo.get(f['archivo'])
        if not s or not s['veredicto']:
            sin_veredicto += 1
            continue
        real.append(f['etiqueta'])
        ver.append(s['veredicto'])
    citas_validas = sum((len(s['citas_validas']) for s in salida))
    citas_invalidas = sum((len(s['citas_invalidas']) for s in salida))
    resumen = {'experiencia': metricas_binarias([v['experiencia'] for v in ver], [r['experiencia'] >= minimo for r in real]), 'posgrado': metricas_binarias([v['formacion'] for v in ver], [r['posgrado'] for r in real]), 'habilidades': metricas_habilidades([v['habilidades'] for v in ver], [r['habilidades'] for r in real]), 'decision': metricas_binarias([v['avanzar'] for v in ver], [r['apto'] for r in real]), 'sin_veredicto': sin_veredicto, 'sin_citas': sum((not s['citas_validas'] for s in salida)), 'citas_validas': proporcion(citas_validas, citas_validas + citas_invalidas), 'segundos_por_cv': duracion / len(salida), 'modelo': config['modelo_llm']}
    return (resumen, salida)

def fmt(x):
    return '—' if x != x else f'{x:.2f}'

def escribir_reporte(ruta, reglas, filas, llm, salida_llm, minimo):

    def bloque(titulo, r):
        lineas = [f'### {titulo}\n', '| Criterio | Exactitud | Precisión | Sensibilidad |', '|---|---|---|---|']
        for clave, nombre in (('experiencia', f'Experiencia ≥ {minimo} años'), ('posgrado', 'Posgrado'), ('decision', 'Decisión apto / no apto')):
            m = r[clave]
            lineas.append(f"| {nombre} | {fmt(m['exactitud'])} | {fmt(m['precision'])} | {fmt(m['sensibilidad'])} |")
        h = r['habilidades']
        lineas.append(f"| Habilidades (por habilidad) | — | {fmt(h['precision'])} | {fmt(h['sensibilidad'])} |")
        d = r['decision']
        lineas.append(f"\nMatriz de la decisión: {d['vp']} aptos aceptados, {d['fn']} aptos rechazados, {d['fp']} no aptos aceptados, {d['vn']} no aptos rechazados.\n")
        return '\n'.join(lineas)
    with open(ruta, 'w', encoding='utf-8') as f:
        f.write(f'# Evaluación con {len(filas)} hojas de vida ficticias etiquetadas\n\n')
        f.write(bloque('Sistema de reglas', reglas))
        f.write(f"\nError medio en años de experiencia: {reglas['error_años']:.2f}. Pares (apto, no apto) bien ordenados por puntaje: {fmt(reglas['orden'])}.\n\n")
        if llm:
            f.write(bloque(f"Modelo local `{llm['modelo']}` (RAG)", llm))
            f.write(f"\nCitas que apuntan a un fragmento existente: {fmt(llm['citas_validas'])}. Respuestas sin citas: {llm['sin_citas']}. Respuestas sin veredicto legible: {llm['sin_veredicto']}. Tiempo medio: {llm['segundos_por_cv']:.1f} s por hoja de vida.\n\n")
        f.write('### Detalle por caso\n\n| Archivo | Apto (etiqueta) | Reglas | Modelo local | Puntaje |\n|---|---|---|---|---|\n')
        ver = {s['archivo']: s['veredicto'] for s in salida_llm}
        for fila in filas:
            v = ver.get(fila['archivo'])
            txt_llm = '—' if not v else 'avanzar' if v['avanzar'] else 'no avanzar'
            f.write(f"| {fila['archivo']} | {('sí' if fila['etiqueta']['apto'] else 'no')} | {('cumple' if fila['cumple_perfil'] else 'no cumple')} | {txt_llm} | {fila['puntaje_total']:.3f} |\n")

def main():
    validacion = '--validacion' in sys.argv
    CVS = cvs_ficticios_validacion.CVS if validacion else cvs_ficticios.CVS
    sufijo = '_validacion' if validacion else ''
    comparador = ComparadorPerfiles()
    minimo = comparador.perfil['requisitos']['experiencia_minima']
    procesador = ProcesadorCVs()
    nombre_emb = comparador.config.get('config_sistema', {}).get('modelo_embedding')
    modelo = ModeloEmbedding(nombre_emb) if nombre_emb else ModeloEmbedding()
    with tempfile.TemporaryDirectory() as tmp:
        crear(tmp, CVS)
        filas, textos = evaluar_reglas(procesador, modelo, comparador, Path(tmp), CVS)
    reglas = resumen_reglas(filas, minimo)
    llm, salida_llm = (None, [])
    if '--rag' in sys.argv:
        print('🧠 Evaluando el modelo local en todas las hojas de vida...')
        llm, salida_llm = evaluar_rag(filas, textos, comparador, modelo, minimo)
    ruta = Path('datos/resultados')
    ruta.mkdir(parents=True, exist_ok=True)
    escribir_reporte(ruta / f'evaluacion{sufijo}.md', reglas, filas, llm, salida_llm, minimo)
    if salida_llm:
        import rag
        rag.escribir_reporte(salida_llm, comparador.perfil, llm['modelo'], ruta / f'justificaciones_evaluacion{sufijo}.md')
    print((ruta / f'evaluacion{sufijo}.md').read_text(encoding='utf-8'))
if __name__ == '__main__':
    main()
