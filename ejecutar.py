#!/usr/bin/env python3
import sys
import os
import json
import numpy as np
from pathlib import Path
from datetime import datetime

# Agregar src al path
sys.path.append(str(Path(__file__).parent))

from procesador import ProcesadorCVs
from embedding import ModeloEmbedding
from comparador import ComparadorPerfiles

def main():
    print("🔍 Sistema de Matching de CVs - PERFIL: Contador Senior")
    print("=" * 60)
    print("📋 Requisitos:")
    print("   - 3+ años de experiencia")
    print("   - Doctorado, Especialización o Maestría")
    print("   - Habilidades: Excel, QuickBooks, SAP, Blockchain, PowerBI")
    print("=" * 60)
    
    try:
        # Inicializar componentes
        procesador = ProcesadorCVs()
        modelo_embedding = ModeloEmbedding()
        comparador = ComparadorPerfiles()
        
        # Generar embedding del perfil
        perfil_texto = comparador.perfil["descripcion"]
        print("📊 Generando embedding del perfil de búsqueda...")
        embedding_perfil = modelo_embedding.generar_embedding(perfil_texto)
        
        # Procesar CVs
        resultados = []
        carpeta_cvs = Path("datos/cvs")
        
        archivos_cv = list(carpeta_cvs.glob("*.pdf")) + list(carpeta_cvs.glob("*.docx"))
        
        print(f"📄 Procesando {len(archivos_cv)} CVs...")
        
        for archivo in archivos_cv:
            try:
                print(f"  📋 Procesando: {archivo.name}")
                
                # Extraer texto
                texto = procesador.extraer_texto(archivo)
                
                if not texto.strip():
                    print(f"     ⚠️  Archivo vacío o no se pudo extraer texto")
                    continue
                
                # Extraer información estructurada
                experiencia = procesador.extraer_experiencia(texto)
                educacion = procesador.extraer_educacion(texto)
                habilidades = procesador.extraer_habilidades(texto)
                
                print(f"     📊 Experiencia detectada: {experiencia} años")
                print(f"     🎓 Educación: Doctorado({educacion['doctorado']}) "
                      f"Especialización({educacion['especializacion']}) "
                      f"Maestría({educacion['maestria']})")
                print(f"     💼 Habilidades encontradas: {', '.join(habilidades) if habilidades else 'Ninguna'}")
                
                # Calcular similitud semántica
                embedding_cv = modelo_embedding.generar_embedding(texto)
                similitud_semantica = float(modelo_embedding.calcular_similitud(embedding_perfil, embedding_cv))
                
                # Preparar datos del CV
                cv_data = {
                    "archivo": archivo.name,
                    "texto": texto,
                    "experiencia": experiencia,
                    "educacion": educacion,
                    "habilidades": habilidades,
                    "similitud_semantica": similitud_semantica
                }
                
                # Calcular puntaje completo
                puntaje = comparador.calcular_puntaje(cv_data)
                
                resultados.append({
                    "archivo": archivo.name,
                    "puntaje_total": float(puntaje["total"]),
                    "experiencia": float(puntaje["desglose"]["experiencia"]),
                    "educacion": float(puntaje["desglose"]["educacion"]),
                    "habilidades": float(puntaje["desglose"]["habilidades"]),
                    "semantico": float(puntaje["desglose"]["semantico"]),
                    "cumple_perfil": bool(puntaje["total"] >= comparador.config["config_sistema"]["umbral_aceptacion"]),
                    "detalles": {
                        "años_experiencia": int(experiencia),
                        "educacion_niveles": {k: bool(v) for k, v in educacion.items()},
                        "habilidades_encontradas": habilidades
                    }
                })
                
                print(f"     ✅ Procesado - Puntaje Total: {puntaje['total']:.3f}")
                print()
                
            except Exception as e:
                print(f"     ❌ Error procesando {archivo.name}: {str(e)}")
                print()
        
        # Ordenar resultados
        resultados.sort(key=lambda x: x["puntaje_total"], reverse=True)
        
        # Crear archivo TXT con el mejor candidato
        resultados_dir = Path("datos/resultados")
        resultados_dir.mkdir(exist_ok=True)
        
        # Escribir archivo TXT
        with open(resultados_dir / "mejor_candidato.txt", "w", encoding="utf-8") as f:
            f.write("=" * 60 + "\n")
            f.write("MEJOR CANDIDATO ENCONTRADO\n")
            f.write("=" * 60 + "\n\n")
            
            if resultados:
                mejor = resultados[0]
                f.write(f"🏆 ARCHIVO: {mejor['archivo']}\n")
                f.write(f"⭐ PUNTAJE TOTAL: {mejor['puntaje_total']:.3f}\n")
                f.write(f"✅ CUMPLE PERFIL: {'SÍ' if mejor['cumple_perfil'] else 'NO'}\n\n")
                
                f.write("DETALLES DEL MEJOR CANDIDATO:\n")
                f.write("-" * 40 + "\n")
                f.write(f"• Años de experiencia: {mejor['detalles']['años_experiencia']}\n")
                
                # Educación
                educ = mejor['detalles']['educacion_niveles']
                educ_encontrada = []
                if educ['doctorado']:
                    educ_encontrada.append("Doctorado")
                if educ['especializacion']:
                    educ_encontrada.append("Especialización")
                if educ['maestria']:
                    educ_encontrada.append("Maestría")
                if educ['licenciatura']:
                    educ_encontrada.append("Licenciatura")
                
                f.write(f"• Educación: {', '.join(educ_encontrada) if educ_encontrada else 'No especificada'}\n")
                
                # Habilidades
                habilidades = mejor['detalles']['habilidades_encontradas']
                f.write(f"• Habilidades encontradas: {', '.join(habilidades) if habilidades else 'Ninguna'}\n")
                f.write(f"• Habilidades requeridas: {len(habilidades)}/{len(comparador.perfil['requisitos']['habilidades_tecnicas'])}\n\n")
                
                f.write("DESGLOSE DE PUNTAJE:\n")
                f.write("-" * 40 + "\n")
                f.write(f"• Experiencia: {mejor['experiencia']:.3f}\n")
                f.write(f"• Educación: {mejor['educacion']:.3f}\n")
                f.write(f"• Habilidades: {mejor['habilidades']:.3f}\n")
                f.write(f"• Similitud semántica: {mejor['semantico']:.3f}\n\n")
                
                f.write("RANKING COMPLETO:\n")
                f.write("-" * 40 + "\n")
                for i, resultado in enumerate(resultados, 1):
                    estado = "CUMPLE" if resultado["cumple_perfil"] else "NO CUMPLE"
                    f.write(f"{i:2d}. {resultado['archivo']} - Puntaje: {resultado['puntaje_total']:.3f} - {estado}\n")
                
                f.write(f"\n📅 Reporte generado: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"📊 Total de CVs procesados: {len(resultados)}\n")
                f.write(f"🎯 Perfil buscado: {comparador.perfil['nombre']}\n")
            else:
                f.write("❌ No se encontraron CVs para procesar.\n")
        
        # Mostrar resumen en consola
        print("\n📊 RESULTADOS FINALES:")
        print("=" * 60)
        
        cumplen = [r for r in resultados if r["cumple_perfil"]]
        no_cumplen = [r for r in resultados if not r["cumple_perfil"]]
        
        print(f"✅ CVs que cumplen el perfil: {len(cumplen)}")
        print(f"❌ CVs que no cumplen: {len(no_cumplen)}")
        print()
        
        # Mostrar ranking completo en consola
        for i, resultado in enumerate(resultados, 1):
            estado = "✅ CUMPLE" if resultado["cumple_perfil"] else "❌ NO CUMPLE"
            print(f"{i:2d}. {resultado['archivo']}")
            print(f"     Puntaje: {resultado['puntaje_total']:.3f} - {estado}")
            print(f"     Desglose: Exp({resultado['experiencia']:.3f}) "
                  f"Edu({resultado['educacion']:.3f}) "
                  f"Hab({resultado['habilidades']:.3f}) "
                  f"Sem({resultado['semantico']:.3f})")
            
            # Mostrar detalles específicos
            detalles = resultado["detalles"]
            print(f"     Detalles: {detalles['años_experiencia']} años exp, "
                  f"Habilidades: {len(detalles['habilidades_encontradas'])}/{len(comparador.perfil['requisitos']['habilidades_tecnicas'])}")
            print()
        
        # Mostrar el mejor candidato de manera destacada
        if resultados:
            mejor = resultados[0]
            print("🏆 MEJOR CANDIDATO ENCONTRADO:")
            print("=" * 40)
            print(f"📁 Archivo: {mejor['archivo']}")
            print(f"⭐ Puntaje: {mejor['puntaje_total']:.3f}")
            print(f"📊 Experiencia: {mejor['detalles']['años_experiencia']} años")
            print(f"🎓 Educación: {len([v for v in mejor['detalles']['educacion_niveles'].values() if v])} niveles")
            print(f"💼 Habilidades: {len(mejor['detalles']['habilidades_encontradas'])}/{len(comparador.perfil['requisitos']['habilidades_tecnicas'])}")
        
        print(f"\n💾 Resultado guardado en: datos/resultados/mejor_candidato.txt")
        
    except Exception as e:
        print(f"❌ Error general del sistema: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
