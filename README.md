# Identificador Inteligente de Hojas de Vida

Este sistema en Python (2025, ampliado en 2026) compara hojas de vida con el perfil de un cargo y elige al mejor candidato. Hace cuatro cosas:

1. **Lectura.** Extrae el texto de archivos PDF (`pdfplumber`) y Word (`python-docx`).
2. **Extracción de información.** Encuentra los años de experiencia (declarados o calculados con las fechas de cada cargo), el nivel de formación (pregrado, especialización, maestría o doctorado) y las habilidades técnicas del perfil con spaCy (`es_core_news_sm`) y expresiones regulares.
3. **Similitud semántica.** Compara cada hoja de vida con la descripción del perfil mediante embeddings de Sentence-Transformers (`paraphrase-multilingual-MiniLM-L12-v2`) y similitud coseno.
4. **Puntuación.** Combina experiencia, formación, habilidades y similitud semántica en un promedio ponderado entre 0 y 1. Un candidato cumple el perfil si supera el umbral y además cumple los requisitos excluyentes (por defecto, la experiencia mínima, el posgrado y al menos dos de las habilidades). Luego ordena a los candidatos y escribe `datos/resultados/mejor_candidato.txt`, con los requisitos que le faltan a cada uno.

El perfil buscado, los pesos, el umbral y los requisitos excluyentes se definen en [`config.json`](config.json). El ejemplo incluido es un perfil de *Contador Senior*.

### Justificación con RAG y un modelo de lenguaje local (2026)

Después del ranking, el sistema puede explicar por qué cada uno de los mejores candidatos encaja o no en el cargo. Lo hace con *retrieval-augmented generation* (RAG) en [`rag.py`](rag.py):

1. **Recuperación.** Divide cada hoja de vida en fragmentos y los representa con el mismo modelo de embeddings. Para cada requisito del perfil (experiencia, formación, cada habilidad) recupera los fragmentos más parecidos.
2. **Generación.** Un modelo de lenguaje local servido por [Ollama](https://ollama.com) redacta la justificación usando solo esos fragmentos. Cada afirmación cita su fragmento con una etiqueta `[F1]`, `[F2]`, etc.
3. **Verificación.** El programa comprueba que cada cita apunte a un fragmento que existe y avisa si la respuesta no cita nada.

El resultado queda en `datos/resultados/justificaciones.md`, con los fragmentos recuperados al final de cada candidato para revisar cada cita. Todo corre en el equipo: no hace falta internet ni claves de API, y las hojas de vida no salen de la máquina.

La sección `rag` de `config.json` define la dirección de Ollama, el modelo (por defecto `qwen3.8:27b`), cuántos candidatos justificar y cuántos fragmentos recuperar. Para usarla:

```bash
ollama pull qwen3.8:27b     # una sola vez; sirve cualquier otro modelo de Ollama
ollama serve                # si Ollama no corre ya como servicio
```

Si Ollama no está disponible, el sistema avisa y entrega solo el ranking. Para omitir este paso, ejecute `python ejecutar.py --sin-rag` o ponga `"activo": false` en la configuración.

Para probarlo sin datos reales, `python datos/ejemplos/crear_cvs_ficticios.py` crea doce hojas de vida inventadas en `datos/cvs/`. Con `qwen3.8:27b` en una GPU NVIDIA RTX 5000 Ada, cada justificación tarda unos 5 segundos. Puede ver un resultado real en [`datos/ejemplos/justificaciones_ejemplo.md`](datos/ejemplos/justificaciones_ejemplo.md).

## Instalación y uso

Hace falta Python 3.8 o superior. El instalador crea un entorno virtual en `entorno/`, instala las dependencias y descarga los modelos de IA, que pesan unos 500 MB.

```bash
python setup.py
# Copie las hojas de vida (PDF o DOCX) en datos/cvs/
./ejecutar_linux.sh        # en Linux
ejecutar_windows.bat       # en Windows
```

### Evaluación (diciembre de 2026)

[`evaluar.py`](evaluar.py) compara el sistema con hojas de vida ficticias etiquetadas a mano (`datos/ejemplos/`). Mide la extracción de experiencia, posgrado y habilidades, y la decisión apto / no apto. Con `--rag` también evalúa el veredicto del modelo local.

```bash
python evaluar.py --rag                # conjunto principal (12 casos)
python evaluar.py --validacion --rag   # conjunto de validación (8 casos)
```

**Correcciones del sistema de reglas.** La versión de 2025 tenía estos fallos:

- los pesos sumaban 1,4, así que el puntaje pasaba de 1 y casi todos superaban el umbral;
- el umbral era la única condición, y aceptaba a un ingeniero de sistemas sin formación contable;
- la lista de habilidades estaba fija en el código y buscaba subcadenas: no encontraba "Power BI" con espacio y contaba "excelente" como Excel;
- no reconocía "Magíster" ni "Especialista", y solo leía la experiencia escrita como "N años".

**Resultados de la decisión apto / no apto (exactitud).**

| Conjunto | Reglas 2025 | Reglas corregidas | Modelo local (RAG) |
|---|---|---|---|
| Principal, 12 casos | 0,42 | 1,00 | 1,00 |
| Validación, 8 casos | 0,25 | 0,50 | 0,75 |

El conjunto principal se escribió junto con las correcciones e incluye a propósito los casos que fallaban, así que su 1,00 solo confirma que se corrigieron. El de validación se escribió después y se evaluó una sola vez sin cambiar el código: es la medida más honesta.

En validación, las reglas aún fallan con títulos en inglés ("MSc", "Ph.D."), números en letras ("cinco años"), fechas como "desde 2019 hasta la fecha", estudios en curso y personas de otra profesión que cumplen los requisitos de forma literal. El modelo local resolvió la mayoría de esos casos: identificó todos los años de experiencia y todas las habilidades. Se equivocó en dos: tomó una especialización en curso como posgrado terminado, y recomendó avanzar con cautela a una candidata que solo menciona "hojas de cálculo y sistemas ERP". En todas las respuestas, cada cita apuntó a un fragmento existente.

Los reportes completos están en [`datos/ejemplos/evaluacion.md`](datos/ejemplos/evaluacion.md) y [`datos/ejemplos/evaluacion_validacion.md`](datos/ejemplos/evaluacion_validacion.md). Son 20 casos ficticios, una muestra pequeña: sirven para comparar versiones, no para estimar el desempeño con hojas de vida reales.

La guía paso a paso está en `Instrucciones Linux.txt` e `Instrucciones Windows.txt`.

Por privacidad, el repositorio no incluye hojas de vida reales.

Autor: Luis Herney Guerrero Osorio.
