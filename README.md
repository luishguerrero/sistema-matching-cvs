# Identificador Inteligente de Hojas de Vida

Este sistema en Python (2025) compara hojas de vida con el perfil de un cargo y elige al mejor candidato. Hace cuatro cosas:

1. **Lectura.** Extrae el texto de archivos PDF (`pdfplumber`) y Word (`python-docx`).
2. **Extracción de información.** Encuentra los años de experiencia, el nivel de formación (licenciatura, especialización, maestría o doctorado) y las habilidades técnicas con spaCy (`es_core_news_sm`) y expresiones regulares.
3. **Similitud semántica.** Compara cada hoja de vida con la descripción del perfil mediante embeddings de Sentence-Transformers (`paraphrase-multilingual-MiniLM-L12-v2`) y similitud coseno.
4. **Puntuación.** Combina experiencia, formación, habilidades y similitud semántica con pesos configurables. Luego aplica un umbral de aceptación, ordena a los candidatos y escribe `datos/resultados/mejor_candidato.txt`.

El perfil buscado, los pesos y el umbral se definen en [`config.json`](config.json). El ejemplo incluido es un perfil de *Contador Senior*.

## Instalación y uso

Hace falta Python 3.8 o superior. El instalador crea un entorno virtual en `entorno/`, instala las dependencias y descarga los modelos de IA, que pesan unos 500 MB.

```bash
python setup.py
# Copie las hojas de vida (PDF o DOCX) en datos/cvs/
./ejecutar_linux.sh        # en Linux
ejecutar_windows.bat       # en Windows
```

La guía paso a paso está en `Instrucciones Linux.txt` e `Instrucciones Windows.txt`.

Por privacidad, el repositorio no incluye hojas de vida reales.

Autor: Luis Herney Guerrero Osorio.
