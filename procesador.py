import pdfplumber
from docx import Document
import spacy
import re
from pathlib import Path

class ProcesadorCVs:
    def __init__(self):
        try:
            self.nlp = spacy.load("es_core_news_sm")
        except OSError:
            print("❌ Modelo spaCy no encontrado. Ejecuta: python -m spacy download es_core_news_sm")
            raise
    
    def extraer_texto(self, archivo):
        """Extraer texto de PDF o DOCX"""
        extension = Path(archivo).suffix.lower()
        
        if extension == '.pdf':
            return self._extraer_pdf(archivo)
        elif extension == '.docx':
            return self._extraer_docx(archivo)
        else:
            raise ValueError(f"Formato no soportado: {extension}")
    
    def _extraer_pdf(self, archivo):
        texto = ""
        try:
            with pdfplumber.open(archivo) as pdf:
                for pagina in pdf.pages:
                    texto_pagina = pagina.extract_text()
                    if texto_pagina:
                        texto += texto_pagina + "\n"
        except Exception as e:
            print(f"❌ Error leyendo PDF {archivo}: {e}")
        return texto
    
    def _extraer_docx(self, archivo):
        try:
            doc = Document(archivo)
            return "\n".join([para.text for para in doc.paragraphs if para.text])
        except Exception as e:
            print(f"❌ Error leyendo DOCX {archivo}: {e}")
            return ""
    
    def extraer_experiencia(self, texto):
        """Extraer años de experiencia usando regex - Actualizado para perfil de 3 años"""
        patrones = [
            r'(\d+)\s*años?\s*(?:de|en)\s*experiencia',
            r'experiencia\s*:\s*(\d+)\s*años?',
            r'(\d+)\s*años?\s*en',
            r'más\s+de\s+(\d+)\s*años',  # Para "más de 3 años"
            r'(\d+)\s*-\s*(\d+)\s*años',  # Para rangos como "3-5 años"
        ]
        
        max_experiencia = 0
        
        for patron in patrones:
            coincidencias = re.findall(patron, texto.lower())
            if coincidencias:
                for match in coincidencias:
                    if isinstance(match, tuple):
                        # Para rangos, tomar el máximo
                        for num in match:
                            if num.isdigit():
                                max_experiencia = max(max_experiencia, int(num))
                    else:
                        if match.isdigit():
                            max_experiencia = max(max_experiencia, int(match))
        
        return max_experiencia
    
    def extraer_educacion(self, texto):
        """Detectar nivel educativo - Actualizado para doctorado, especialización, maestría"""
        educacion = {
            "doctorado": False,
            "especializacion": False, 
            "maestria": False,
            "licenciatura": False  # Mantenemos por si acaso
        }
        
        texto_lower = texto.lower()
        
        # Buscar doctorado
        educacion["doctorado"] = any(palabra in texto_lower 
                                   for palabra in ["doctorado", "phd", "doctor", "doctoral"])
        
        # Buscar especialización
        educacion["especializacion"] = any(palabra in texto_lower 
                                         for palabra in ["especializacion", "especialización", "especialidad", "postgrado"])
        
        # Buscar maestría
        educacion["maestria"] = any(palabra in texto_lower 
                                  for palabra in ["maestría", "maestria", "master", "máster"])
        
        # Buscar licenciatura (aunque no está en requisitos, puede ser útil)
        educacion["licenciatura"] = any(palabra in texto_lower 
                                      for palabra in ["licenciatura", "pregrado", "universidad", "carrera"])
        
        return educacion
    
    def extraer_habilidades(self, texto):
        """Extraer habilidades técnicas del perfil"""
        habilidades_perfil = ["excel", "quickbooks", "sap", "blockchain", "powerbi"]
        texto_lower = texto.lower()
        
        habilidades_encontradas = []
        for habilidad in habilidades_perfil:
            if habilidad in texto_lower:
                habilidades_encontradas.append(habilidad)
        
        return habilidades_encontradas
