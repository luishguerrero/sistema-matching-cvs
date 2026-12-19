import json
import numpy as np

class ComparadorPerfiles:
    def __init__(self, config_path="config.json"):
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = json.load(f)
        
        self.perfil = self.config["perfil_busqueda"]
        print(f"🔍 Perfil cargado: {self.perfil['nombre']}")
    
    def calcular_puntaje(self, cv_data):
        """Calcular puntaje total del CV según el perfil actualizado"""
        puntaje_experiencia = self._evaluar_experiencia(cv_data["experiencia"])
        puntaje_educacion = self._evaluar_educacion(cv_data["educacion"])
        puntaje_habilidades = self._evaluar_habilidades(cv_data["habilidades"])
        puntaje_semantico = cv_data["similitud_semantica"]
        
        # Combinar puntajes con pesos del perfil (0.5 experiencia, 0.5 educación, 0.1 habilidades)
        pesos = self.perfil["pesos"]
        puntaje_total = (
            puntaje_experiencia * pesos["experiencia"] +
            puntaje_educacion * pesos["educacion"] + 
            puntaje_habilidades * pesos["habilidades"] +
            puntaje_semantico * 0.3  # Peso fijo para similitud semántica
        )
        
        return {
            "total": puntaje_total,
            "desglose": {
                "experiencia": puntaje_experiencia,
                "educacion": puntaje_educacion,
                "habilidades": puntaje_habilidades,
                "semantico": puntaje_semantico
            }
        }
    
    def _evaluar_experiencia(self, años_experiencia):
        """Evaluar años de experiencia - Umbral: 3 años"""
        requeridos = self.perfil["requisitos"]["experiencia_minima"]  # 3 años
        
        if años_experiencia >= requeridos:
            return 1.0
        elif años_experiencia == 2:
            return 0.7
        elif años_experiencia == 1:
            return 0.4
        elif años_experiencia > 0:
            return 0.2
        else:
            return 0.0
    
    def _evaluar_educacion(self, educacion):
        """Evaluar nivel educativo - Buscar doctorado, especialización, maestría"""
        niveles_requeridos = self.perfil["requisitos"]["educacion"]
        puntaje = 0.0
        
        # Dar puntajes diferentes según el nivel
        if educacion.get("doctorado", False):
            puntaje += 1.0
        if educacion.get("especializacion", False):
            puntaje += 0.8
        if educacion.get("maestria", False):
            puntaje += 0.6
        
        # Si no tiene los niveles superiores, pero tiene licenciatura, dar algo de puntaje
        if puntaje == 0 and educacion.get("licenciatura", False):
            puntaje += 0.3
        
        return min(puntaje, 1.0)  # Máximo 1.0
    
    def _evaluar_habilidades(self, habilidades_encontradas):
        """Evaluar habilidades técnicas encontradas"""
        habilidades_requeridas = self.perfil["requisitos"]["habilidades_tecnicas"]
        
        if not habilidades_requeridas:
            return 0.0
        
        habilidades_encontradas_count = len(habilidades_encontradas)
        total_requeridas = len(habilidades_requeridas)
        
        return habilidades_encontradas_count / total_requeridas
