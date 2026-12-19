import json

class ComparadorPerfiles:

    def __init__(self, config_path='config.json'):
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = json.load(f)
        self.perfil = self.config['perfil_busqueda']
        print(f"🔍 Perfil cargado: {self.perfil['nombre']}")

    def calcular_puntaje(self, cv_data):
        desglose = {'experiencia': self._evaluar_experiencia(cv_data['experiencia']), 'educacion': self._evaluar_educacion(cv_data['educacion']), 'habilidades': self._evaluar_habilidades(cv_data['habilidades']), 'semantico': max(0.0, float(cv_data['similitud_semantica']))}
        pesos = self.perfil['pesos']
        suma_pesos = sum((pesos[k] for k in desglose))
        total = sum((desglose[k] * pesos[k] for k in desglose)) / suma_pesos
        faltantes = self.requisitos_faltantes(cv_data)
        umbral = self.config['config_sistema']['umbral_aceptacion']
        return {'total': total, 'desglose': desglose, 'requisitos_faltantes': faltantes, 'cumple_perfil': total >= umbral and (not faltantes)}

    def requisitos_faltantes(self, cv_data):
        req = self.perfil['requisitos']
        excluyentes = self.perfil.get('requisitos_excluyentes', [])
        faltantes = []
        if 'experiencia' in excluyentes and cv_data['experiencia'] < req['experiencia_minima']:
            faltantes.append(f"experiencia menor a {req['experiencia_minima']} años")
        if 'educacion' in excluyentes and (not any((cv_data['educacion'].get(n, False) for n in req['educacion']))):
            faltantes.append('sin formación de ' + ', '.join(req['educacion']))
        minimo = req.get('habilidades_minimas', 0)
        if 'habilidades' in excluyentes and len(cv_data['habilidades']) < minimo:
            faltantes.append(f'menos de {minimo} habilidades requeridas')
        return faltantes

    def _evaluar_experiencia(self, años_experiencia):
        requeridos = self.perfil['requisitos']['experiencia_minima']
        if requeridos <= 0:
            return 1.0
        return min(años_experiencia / requeridos, 1.0)

    def _evaluar_educacion(self, educacion):
        niveles = {'doctorado': 1.0, 'maestria': 0.8, 'especializacion': 0.7, 'licenciatura': 0.3}
        return max([v for k, v in niveles.items() if educacion.get(k, False)], default=0.0)

    def _evaluar_habilidades(self, habilidades_encontradas):
        requeridas = self.perfil['requisitos']['habilidades_tecnicas']
        if not requeridas:
            return 0.0
        return len(habilidades_encontradas) / len(requeridas)
