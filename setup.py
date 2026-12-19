#!/usr/bin/env python3
import os
import subprocess
import sys
import platform
from pathlib import Path

def verificar_python():
    version = sys.version_info
    print(f'✅ Python {version.major}.{version.minor}.{version.micro}')
    return True

def crear_estructura():
    carpetas = ['modelos']
    for carpeta in carpetas:
        Path(carpeta).mkdir(parents=True, exist_ok=True)
        print(f'📁 Carpeta creada: {carpeta}')

def verificar_requirements():
    if not Path('requirements.txt').exists():
        print('❌ No se encuentra requirements.txt')
        return False
    return True

def crear_entorno_virtual():
    if platform.system() == 'Windows':
        comando = 'python -m venv entorno'
        activar = 'entorno\\Scripts\\activate'
    else:
        comando = 'python3 -m venv entorno'
        activar = 'source entorno/bin/activate'
    print('🔧 Creando entorno virtual...')
    result = subprocess.run(comando, shell=True)
    if result.returncode != 0:
        print('❌ Error creando entorno virtual')
        return None
    return activar

def instalar_dependencias():
    if platform.system() == 'Windows':
        pip = 'entorno\\Scripts\\pip'
        python = 'entorno\\Scripts\\python'
    else:
        pip = 'entorno/bin/pip'
        python = 'entorno/bin/python'
    print('📦 Actualizando pip...')
    subprocess.run([pip, 'install', '--upgrade', 'pip'], check=False)
    print('📦 Instalando dependencias...')
    paquetes = ['pdfplumber==0.10.3', 'python-docx==1.1.0', 'pypdf2==3.0.1', 'numpy>=1.26.0', 'pandas>=2.2.0', 'scikit-learn>=1.4.0', 'tqdm>=4.66.0']
    for paquete in paquetes:
        print(f'   📦 Instalando {paquete}...')
        result = subprocess.run([pip, 'install', paquete], check=False)
        if result.returncode != 0:
            print(f'   ⚠️  Problema con {paquete}, continuando...')
    print('📦 Instalando PyTorch...')
    result = subprocess.run([pip, 'install', 'torch', 'torchvision', 'torchaudio', '--index-url', 'https://download.pytorch.org/whl/cpu'], check=False)
    if result.returncode != 0:
        print('⚠️  Intentando instalación alternativa de PyTorch...')
        subprocess.run([pip, 'install', 'torch', '--force'], check=False)
    print('📦 Instalando transformers...')
    subprocess.run([pip, 'install', 'transformers>=4.37.0'], check=False)
    print('📦 Instalando sentence-transformers...')
    subprocess.run([pip, 'install', 'sentence-transformers>=2.7.0'], check=False)
    print('📦 Instalando spaCy...')
    subprocess.run([pip, 'install', 'spacy>=3.7.0'], check=False)
    print('🔧 Descargando modelo de spaCy...')
    result = subprocess.run([python, '-m', 'spacy', 'download', 'es_core_news_sm'], check=False)
    if result.returncode != 0:
        print('⚠️  No se pudo descargar modelo spaCy automáticamente')
        print('💡 Ejecuta manualmente después: python -m spacy download es_core_news_sm')
    return True

def verificar_instalacion():
    if platform.system() == 'Windows':
        python = 'entorno\\Scripts\\python'
    else:
        python = 'entorno/bin/python'
    test_script = '\ntry:\n    import torch\n    import transformers\n    import spacy\n    from sentence_transformers import SentenceTransformer\n    print("✅ Todas las dependencias principales están instaladas")\nexcept ImportError as e:\n    print(f"❌ Error de importación: {e}")\n'
    result = subprocess.run([python, '-c', test_script], capture_output=True, text=True)
    print(result.stdout)
    if result.stderr:
        print('Errores:', result.stderr)
if __name__ == '__main__':
    print('🚀 Configurando sistema de matching de CVs...')
    print('💡 Usando versiones compatibles con Python 3.13')
    verificar_python()
    crear_estructura()
    if not verificar_requirements():
        print('❌ requirements.txt no encontrado. Creando...')
        with open('requirements.txt', 'w') as f:
            f.write('pdfplumber==0.10.3\npython-docx==1.1.0\npypdf2==3.0.1\n\ntorch>=2.2.0 --index-url https://download.pytorch.org/whl/cpu\ntransformers>=4.37.0\nsentence-transformers>=2.7.0\nscikit-learn>=1.4.0\nspacy>=3.7.0\n\nnumpy>=1.26.0\npandas>=2.2.0\ntqdm>=4.66.0\n')
        print('✅ requirements.txt creado')
    activar = crear_entorno_virtual()
    if activar and instalar_dependencias():
        print('\n🔍 Verificando instalación...')
        verificar_instalacion()
        print('\n✅ Configuración completada!')
        print(f'\nPara activar el entorno virtual:')
        if platform.system() == 'Windows':
            print(f'  entorno\\Scripts\\activate')
            print(f'\nPara ejecutar el sistema:')
            print(f'  entorno\\Scripts\\python ejecutar.py')
        else:
            print(f'  source entorno/bin/activate')
            print(f'\nPara ejecutar el sistema:')
            print(f'  entorno/bin/python ejecutar.py')
    else:
        print('\n⚠️  La configuración encontró algunos problemas.')
        print('💡 Puedes intentar instalar manualmente:')
        print('   source entorno/bin/activate')
        print('   pip install -r requirements.txt --force')
        print('   python -m spacy download es_core_news_sm')
