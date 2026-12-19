import pdfplumber
from docx import Document
import spacy
import re
import unicodedata
from datetime import date
from pathlib import Path

class ProcesadorCVs:

    def __init__(self):
        try:
            self.nlp = spacy.load('es_core_news_sm')
        except OSError:
            print('❌ Modelo spaCy no encontrado. Ejecuta: python -m spacy download es_core_news_sm')
            raise

    def extraer_texto(self, archivo):
        extension = Path(archivo).suffix.lower()
        if extension == '.pdf':
            return self._extraer_pdf(archivo)
        elif extension == '.docx':
            return self._extraer_docx(archivo)
        else:
            raise ValueError(f'Formato no soportado: {extension}')

    def _extraer_pdf(self, archivo):
        texto = ''
        try:
            with pdfplumber.open(archivo) as pdf:
                for pagina in pdf.pages:
                    texto_pagina = pagina.extract_text()
                    if texto_pagina:
                        texto += texto_pagina + '\n'
        except Exception as e:
            print(f'❌ Error leyendo PDF {archivo}: {e}')
        return texto

    def _extraer_docx(self, archivo):
        try:
            doc = Document(archivo)
            return '\n'.join([para.text for para in doc.paragraphs if para.text])
        except Exception as e:
            print(f'❌ Error leyendo DOCX {archivo}: {e}')
            return ''

    def extraer_experiencia(self, texto):
        patrones = ['(\\d+)\\s*años?\\s*(?:de|en)\\s*experiencia', 'experiencia\\s*:\\s*(\\d+)\\s*años?', '(\\d+)\\s*años?\\s*en', 'más\\s+de\\s+(\\d+)\\s*años', '(\\d+)\\s*-\\s*(\\d+)\\s*años']
        declarada = 0
        for patron in patrones:
            for match in re.findall(patron, texto.lower()):
                numeros = match if isinstance(match, tuple) else (match,)
                for num in numeros:
                    if num.isdigit() and int(num) < 60:
                        declarada = max(declarada, int(num))
        return max(declarada, self._años_por_fechas(texto))

    def _años_por_fechas(self, texto):
        palabras_formacion = ('universidad', 'pregrado', 'maestr', 'magíster', 'magister', 'especializ', 'doctorado', 'colegio', 'bachiller', 'diplomado')
        actual = date.today().year
        periodos = []
        for linea in texto.lower().splitlines():
            if any((p in linea for p in palabras_formacion)):
                continue
            for ini, fin in re.findall('\\b((?:19|20)\\d{2})\\s*[-–]\\s*((?:19|20)\\d{2}|actualidad|actual|presente|hoy)\\b', linea):
                fin = actual if not fin.isdigit() else int(fin)
                if int(ini) <= fin <= actual + 1:
                    periodos.append((int(ini), fin))
        total, fin_previo = (0, None)
        for ini, fin in sorted(periodos):
            if fin_previo is not None and ini < fin_previo:
                ini = fin_previo
            if fin > ini:
                total += fin - ini
                fin_previo = fin if fin_previo is None else max(fin_previo, fin)
        return total

    def extraer_educacion(self, texto):
        t = self._normalizar(texto)

        def hay(*palabras):
            return any((re.search('\\b' + p + '\\b', t) for p in palabras))
        return {'doctorado': hay('doctorado', 'phd', 'doctor en', 'doctora en'), 'especializacion': hay('especializacion', 'especialista', 'especialidad', 'postgrado', 'posgrado'), 'maestria': hay('maestria', 'master', 'magister', 'mba'), 'licenciatura': hay('licenciatura', 'pregrado', 'profesional en', 'ingenier[oa]', 'contador[a]? public[oa]')}

    def extraer_habilidades(self, texto, habilidades_perfil):
        t = self._normalizar(texto)
        encontradas = []
        for habilidad in habilidades_perfil:
            partes = re.findall('[A-Z]?[a-z0-9]+|[A-Z]+(?![a-z])', habilidad) or [habilidad]
            patron = '\\b' + '[\\s\\-]*'.join((re.escape(self._normalizar(p)) for p in partes)) + '\\b'
            if re.search(patron, t):
                encontradas.append(habilidad)
        return encontradas

    @staticmethod
    def _normalizar(texto):
        sin_tildes = unicodedata.normalize('NFKD', texto)
        return ''.join((c for c in sin_tildes if not unicodedata.combining(c))).lower()
