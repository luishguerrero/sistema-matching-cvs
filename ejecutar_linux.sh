#!/bin/bash

# Cambiar al directorio del script
cd "$(dirname "$0")"

echo "========================================"
echo "   SISTEMA DE MATCHING - PALOVERDE.IN"
echo "========================================"
echo ""

# Verificar que el entorno existe
if [ ! -d "entorno" ]; then
    echo "❌ Error: Entorno virtual no encontrado."
    echo "   Ejecuta primero: python3 setup.py"
    exit 1
fi

# Activar entorno
echo "[1/3] 🚀 Activando entorno virtual..."
source entorno/bin/activate

# Verificar que hay CVs para procesar
if [ -z "$(ls -A datos/cvs/*.pdf datos/cvs/*.docx 2>/dev/null)" ]; then
    echo "❌ Error: No hay CVs en datos/cvs/"
    echo "   Coloca archivos PDF o DOCX en esa carpeta"
    exit 1
fi

# Ejecutar análisis
echo "[2/3] 📊 Ejecutando análisis de CVs..."
entorno/bin/python ejecutar.py

# Mostrar resultados
echo "[3/3] 📄 Mostrando resultados..."
echo ""
echo "========== MEJOR CANDIDATO =========="
cat datos/resultados/mejor_candidato.txt

echo ""
echo "✅ Análisis completado!"
echo "📁 Resultados guardados en: datos/resultados/mejor_candidato.txt"