#!/usr/bin/env python3
import sys
import os
import json
import numpy as np
from pathlib import Path
from datetime import datetime
sys.path.append(str(Path(__file__).parent))
from procesador import ProcesadorCVs
from embedding import ModeloEmbedding
from comparador import ComparadorPerfiles
import rag

def main():
    try:
        comparador = ComparadorPerfiles()
        req = comparador.perfil['requisitos']
        print(f"🔍 Sistema de Matching de CVs - PERFIL: {comparador.perfil['nombre']}")
        print('=' * 60)
        print('📋 Requisitos:')
        print(f"   - {req['experiencia_minima']}+ años de experiencia")
        print(f"   - Formación: {', '.join(req['educacion'])}")
        print(f"   - Habilidades: {', '.join(req['habilidades_tecnicas'])}")
        print('=' * 60)
        procesador = ProcesadorCVs()
        modelo_embedding = ModeloEmbedding(comparador.config['config_sistema']['modelo_embedding'])
        perfil_texto = comparador.perfil['descripcion']
        print('📊 Generando embedding del perfil de búsqueda...')
        embedding_perfil = modelo_embedding.generar_embedding(perfil_texto)
        resultados = []
        textos = {}
        carpeta_cvs = Path('datos/cvs')
        archivos_cv = list(carpeta_cvs.glob('*.pdf')) + list(carpeta_cvs.glob('*.docx'))
        print(f'📄 Procesando {len(archivos_cv)} CVs...')
        for archivo in archivos_cv:
            try:
                print(f'  📋 Procesando: {archivo.name}')
                texto = procesador.extraer_texto(archivo)
                if not texto.strip():
                    print(f'     ⚠️  Archivo vacío o no se pudo extraer texto')
                    continue
                textos[archivo.name] = texto
                experiencia = procesador.extraer_experiencia(texto)
                educacion = procesador.extraer_educacion(texto)
                habilidades = procesador.extraer_habilidades(texto, comparador.perfil['requisitos']['habilidades_tecnicas'])
                print(f'     📊 Experiencia detectada: {experiencia} años')
                print(f"     🎓 Educación: Doctorado({educacion['doctorado']}) Especialización({educacion['especializacion']}) Maestría({educacion['maestria']})")
                print(f"     💼 Habilidades encontradas: {(', '.join(habilidades) if habilidades else 'Ninguna')}")
                embedding_cv = modelo_embedding.generar_embedding(texto)
                similitud_semantica = float(modelo_embedding.calcular_similitud(embedding_perfil, embedding_cv))
                cv_data = {'archivo': archivo.name, 'texto': texto, 'experiencia': experiencia, 'educacion': educacion, 'habilidades': habilidades, 'similitud_semantica': similitud_semantica}
                puntaje = comparador.calcular_puntaje(cv_data)
                resultados.append({'archivo': archivo.name, 'puntaje_total': float(puntaje['total']), 'experiencia': float(puntaje['desglose']['experiencia']), 'educacion': float(puntaje['desglose']['educacion']), 'habilidades': float(puntaje['desglose']['habilidades']), 'semantico': float(puntaje['desglose']['semantico']), 'cumple_perfil': bool(puntaje['cumple_perfil']), 'requisitos_faltantes': puntaje['requisitos_faltantes'], 'detalles': {'años_experiencia': int(experiencia), 'educacion_niveles': {k: bool(v) for k, v in educacion.items()}, 'habilidades_encontradas': habilidades}})
                print(f"     ✅ Procesado - Puntaje Total: {puntaje['total']:.3f}")
                print()
            except Exception as e:
                print(f'     ❌ Error procesando {archivo.name}: {str(e)}')
                print()
        resultados.sort(key=lambda x: x['puntaje_total'], reverse=True)
        resultados_dir = Path('datos/resultados')
        resultados_dir.mkdir(exist_ok=True)
        with open(resultados_dir / 'mejor_candidato.txt', 'w', encoding='utf-8') as f:
            f.write('=' * 60 + '\n')
            f.write('MEJOR CANDIDATO ENCONTRADO\n')
            f.write('=' * 60 + '\n\n')
            if resultados:
                mejor = resultados[0]
                f.write(f"🏆 ARCHIVO: {mejor['archivo']}\n")
                f.write(f"⭐ PUNTAJE TOTAL: {mejor['puntaje_total']:.3f}\n")
                f.write(f"✅ CUMPLE PERFIL: {('SÍ' if mejor['cumple_perfil'] else 'NO')}\n\n")
                f.write('DETALLES DEL MEJOR CANDIDATO:\n')
                f.write('-' * 40 + '\n')
                f.write(f"• Años de experiencia: {mejor['detalles']['años_experiencia']}\n")
                educ = mejor['detalles']['educacion_niveles']
                educ_encontrada = []
                if educ['doctorado']:
                    educ_encontrada.append('Doctorado')
                if educ['especializacion']:
                    educ_encontrada.append('Especialización')
                if educ['maestria']:
                    educ_encontrada.append('Maestría')
                if educ['licenciatura']:
                    educ_encontrada.append('Licenciatura')
                f.write(f"• Educación: {(', '.join(educ_encontrada) if educ_encontrada else 'No especificada')}\n")
                habilidades = mejor['detalles']['habilidades_encontradas']
                f.write(f"• Habilidades encontradas: {(', '.join(habilidades) if habilidades else 'Ninguna')}\n")
                f.write(f"• Habilidades requeridas: {len(habilidades)}/{len(comparador.perfil['requisitos']['habilidades_tecnicas'])}\n\n")
                f.write('DESGLOSE DE PUNTAJE:\n')
                f.write('-' * 40 + '\n')
                f.write(f"• Experiencia: {mejor['experiencia']:.3f}\n")
                f.write(f"• Educación: {mejor['educacion']:.3f}\n")
                f.write(f"• Habilidades: {mejor['habilidades']:.3f}\n")
                f.write(f"• Similitud semántica: {mejor['semantico']:.3f}\n\n")
                f.write('RANKING COMPLETO:\n')
                f.write('-' * 40 + '\n')
                for i, resultado in enumerate(resultados, 1):
                    estado = 'CUMPLE' if resultado['cumple_perfil'] else 'NO CUMPLE'
                    falta = f" (falta: {'; '.join(resultado['requisitos_faltantes'])})" if resultado['requisitos_faltantes'] else ''
                    f.write(f"{i:2d}. {resultado['archivo']} - Puntaje: {resultado['puntaje_total']:.3f} - {estado}{falta}\n")
                f.write(f"\n📅 Reporte generado: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f'📊 Total de CVs procesados: {len(resultados)}\n')
                f.write(f"🎯 Perfil buscado: {comparador.perfil['nombre']}\n")
            else:
                f.write('❌ No se encontraron CVs para procesar.\n')
        print('\n📊 RESULTADOS FINALES:')
        print('=' * 60)
        cumplen = [r for r in resultados if r['cumple_perfil']]
        no_cumplen = [r for r in resultados if not r['cumple_perfil']]
        print(f'✅ CVs que cumplen el perfil: {len(cumplen)}')
        print(f'❌ CVs que no cumplen: {len(no_cumplen)}')
        print()
        for i, resultado in enumerate(resultados, 1):
            estado = '✅ CUMPLE' if resultado['cumple_perfil'] else '❌ NO CUMPLE'
            print(f"{i:2d}. {resultado['archivo']}")
            print(f"     Puntaje: {resultado['puntaje_total']:.3f} - {estado}")
            if resultado['requisitos_faltantes']:
                print(f"     Falta: {'; '.join(resultado['requisitos_faltantes'])}")
            print(f"     Desglose: Exp({resultado['experiencia']:.3f}) Edu({resultado['educacion']:.3f}) Hab({resultado['habilidades']:.3f}) Sem({resultado['semantico']:.3f})")
            detalles = resultado['detalles']
            print(f"     Detalles: {detalles['años_experiencia']} años exp, Habilidades: {len(detalles['habilidades_encontradas'])}/{len(comparador.perfil['requisitos']['habilidades_tecnicas'])}")
            print()
        if resultados:
            mejor = resultados[0]
            print('🏆 MEJOR CANDIDATO ENCONTRADO:')
            print('=' * 40)
            print(f"📁 Archivo: {mejor['archivo']}")
            print(f"⭐ Puntaje: {mejor['puntaje_total']:.3f}")
            print(f"📊 Experiencia: {mejor['detalles']['años_experiencia']} años")
            print(f"🎓 Educación: {len([v for v in mejor['detalles']['educacion_niveles'].values() if v])} niveles")
            print(f"💼 Habilidades: {len(mejor['detalles']['habilidades_encontradas'])}/{len(comparador.perfil['requisitos']['habilidades_tecnicas'])}")
        print(f'\n💾 Resultado guardado en: datos/resultados/mejor_candidato.txt')
        config_rag = comparador.config.get('rag', {})
        if resultados and config_rag.get('activo') and ('--sin-rag' not in sys.argv):
            print('\n🧠 Generando justificaciones con RAG (modelo local)...')
            justificaciones = rag.justificar_candidatos(resultados, textos, comparador.perfil, modelo_embedding, config_rag)
            if justificaciones:
                ruta = resultados_dir / 'justificaciones.md'
                rag.escribir_reporte(justificaciones, comparador.perfil, config_rag['modelo_llm'], ruta)
                print(f'💾 Justificaciones guardadas en: {ruta}')
    except Exception as e:
        print(f'❌ Error general del sistema: {str(e)}')
        import traceback
        traceback.print_exc()
if __name__ == '__main__':
    main()
