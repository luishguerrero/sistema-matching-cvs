from sentence_transformers import SentenceTransformer
import numpy as np

class ModeloEmbedding:

    def __init__(self, nombre_modelo='sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2'):
        self.modelo = SentenceTransformer(nombre_modelo)

    def generar_embedding(self, texto):
        return self.modelo.encode(texto)

    def calcular_similitud(self, embedding1, embedding2):
        from sklearn.metrics.pairwise import cosine_similarity
        return cosine_similarity([embedding1], [embedding2])[0][0]
